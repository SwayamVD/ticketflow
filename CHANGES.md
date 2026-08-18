# ConfiTicketAI — Changes Summary

This document outlines all changes made to implement the requirements.

---

## 1. Platform Name Change

Changed from **"AI Support Tickets"** to **"ConfiTicketAI"** across the entire codebase:

### Frontend Changes

- `frontend/src/App.jsx` — Updated header title and footer
- `frontend/src/index.css` — Platform branding references updated

### Backend Changes

- `backend/main.py` — Updated FastAPI title reference
- `README.md` — Updated project title and descriptions

---

## 2. User Types and Permissions

Implemented a role-based permission system with two user types:

### New Backend Service: `user_service.py`

**Location:** `backend/services/user_service.py`

Defines two user roles:

- **`normal_user`**: Can submit tickets and view similar past tickets
- **`support_engineer`**: Has full access to all platform features

Permission mappings:

- `can_submit_ticket()` — Both roles ✓
- `can_view_similar_tickets()` — Both roles ✓
- `can_access_all_tickets()` — Support Engineers only ✓
- `can_resolve_ticket()` — Support Engineers only ✓
- `can_run_ai_analysis()` — Support Engineers only ✓
- `can_view_analytics()` — Support Engineers only ✓
- `can_view_dashboard()` — Support Engineers only ✓

### Backend API Changes

#### Updated Models

- **`TicketCreate`** — Added `user_role` field (default: "normal_user")
- **`TicketResponse`** — Added `user_role` field to response schema

#### Updated Endpoints

All endpoints now enforce role-based access control:

1. **POST `/api/tickets`** (Create)
   - Permission check: `can_submit_ticket(user_role)`
   - Stores `user_role` in ticket document

2. **GET `/api/tickets`** (List)
   - Permission check: `can_access_all_tickets(user_role)`
   - Normal Users → 403 Forbidden
   - Support Engineers → Can list all tickets

3. **GET `/api/tickets/{id}`** (Get Single)
   - No new restrictions (users can view their own tickets)

4. **PATCH `/api/tickets/{id}/resolve`** (Resolve)
   - Permission check: `can_resolve_ticket(user_role)`
   - Normal Users → 403 Forbidden
   - Stores solution in ChromaDB

5. **POST `/api/tickets/{id}/ai-analysis`** (Run AI Analysis)
   - Permission check: `can_run_ai_analysis(user_role)`
   - Normal Users → 403 Forbidden
   - Support Engineers → Can re-run Ollama agents

6. **GET `/api/analytics/summary`** (Analytics)
   - Permission check: `can_view_analytics(user_role)`
   - Normal Users → 403 Forbidden
   - Support Engineers → Can view full analytics

### Frontend Changes

#### App.jsx

- Added user role state management with dropdown selector in header
- Normal User / Support Engineer toggle visible to all users
- Dashboard navigation only shows for Support Engineers
- All role context passed to child components

#### Page Components

- **SubmitTicket.jsx** — Receives and passes `userRole` to child components
- **Dashboard.jsx** — Receives `userRole`, conditionally rendered for Support Engineers
- **TicketView.jsx** — Receives `userRole`, passes to TicketDetail

#### Component Updates

- **TicketForm.jsx** — Includes `user_role` in POST payload
- **TicketList.jsx** — Passes `user_role` query param to API
- **Analytics.jsx** — Passes `user_role` query param to API
- **TicketDetail.jsx** — Role-based UI:
  - Action buttons (Mark In Progress, Mark Resolved, etc.) hidden from Normal Users
  - Normal Users can only find similar tickets
  - Support Engineers see full management interface
- **OllamaAnalysis.jsx** — Receives `userRole` for permission checks

#### API Client (`api.js`)

- Updated `resolveTicket()` — Passes `user_role` query param
- Updated `runAiAnalysis()` — Passes `user_role` query param
- Updated `getAnalytics()` — Passes `user_role` query param

---

## 3. Ticket Classification

**No changes** — Both classification methods remain active:

1. **Trained Model (ML Classifier)**
   - Uses scikit-learn TF-IDF + Logistic Regression
   - 84.4% accuracy across 10 categories
   - Unchanged workflow

2. **Ollama LLM**
   - Zero-shot classification via local LLM
   - Three agents (Response, Security, Classifier)
   - Unchanged workflow

Both methods coexist and are independent.

---

## 4. Custom Confidence Score — Trained Model

Created a **dedicated, single-location** function for the Trained Model confidence score calculation.

### New Function: `calculate_custom_confidence()`

**Location:** `backend/services/classifier_service.py` (lines ~1–60)

```python
def calculate_custom_confidence(raw_probability: float) -> float:
    """
    CUSTOM CONFIDENCE FORMULA for the Trained Model.

    This function is the single location where the confidence score calculation
    for the trained model is defined. Modify this formula to adjust how confidence
    scores are computed.

    Current Formula:
    ────────────────
    Uses raw probability directly (no transformations).

    Examples of modifications:
      - Add confidence threshold adjustments
      - Apply mathematical transformations (e.g., sigmoid, scaling)
      - Adjust based on category-specific rules
      - Add penalty/boost factors
    """
    confidence_score = float(raw_probability)
    confidence_score = max(0.0, min(1.0, confidence_score))
    return confidence_score
```

### Integration

The `ClassifierService.predict()` method now calls this function:

```python
# Use the custom confidence formula
raw_confidence = float(probabilities.max())
confidence = calculate_custom_confidence(raw_confidence)
```

### Why This Design

1. **Single Point of Change** — The formula is in one clearly labeled location
2. **Easy to Modify** — Change only the `calculate_custom_confidence()` function
3. **Clear Documentation** — Comments explain what can be modified
4. **Separated from Classification Logic** — No need to touch other code
5. **No Behavioral Change** — Existing behavior preserved with current formula

### How to Modify

To change the confidence scoring formula:

1. Open `backend/services/classifier_service.py`
2. Find the `calculate_custom_confidence()` function (around line 1)
3. Edit the formula (currently just returns raw probability)
4. Examples:
   - Add category-specific boosts
   - Apply sigmoid transformation
   - Add confidence thresholds
   - Adjust based on text quality signals

---

## 5. Files Modified

### Backend

- `backend/main.py` — Added user_role to API, permission checks on endpoints
- `backend/services/classifier_service.py` — Added `calculate_custom_confidence()` function
- `backend/services/user_service.py` — **NEW** — User role management

### Frontend

- `frontend/src/App.jsx` — User role selector, conditional navigation
- `frontend/src/pages/SubmitTicket.jsx` — Pass userRole to components
- `frontend/src/pages/Dashboard.jsx` — Pass userRole to components
- `frontend/src/pages/TicketView.jsx` — Pass userRole to components
- `frontend/src/components/TicketForm.jsx` — Include user_role in payload
- `frontend/src/components/TicketList.jsx` — Pass user_role to API
- `frontend/src/components/Analytics.jsx` — Pass user_role to API
- `frontend/src/components/TicketDetail.jsx` — Role-based UI rendering
- `frontend/src/components/OllamaAnalysis.jsx` — Receive user_role
- `frontend/src/services/api.js` — Updated API methods with user_role

### Documentation

- `README.md` — Updated platform name from "AI Support Tickets" to "ConfiTicketAI"

---

## 6. Testing the Changes

### Test User Role Permissions

1. **Normal User Submitting Ticket:**
   - Set user role to "normal_user" in App header
   - Submit ticket on Submit Ticket page
   - Verify ticket is created with `user_role: "normal_user"`

2. **Normal User Cannot Access Dashboard:**
   - Set user role to "normal_user"
   - Navigate to "/" (Submit page) — should work
   - Dashboard link should NOT appear in header
   - Manual navigation to "/dashboard" should show no tickets (permission denied)

3. **Support Engineer Access:**
   - Set user role to "support_engineer"
   - Dashboard link appears in header
   - Can view all tickets, analytics
   - Can mark tickets as "In Progress"
   - Can resolve tickets with solutions
   - Can run AI analysis

4. **Custom Confidence Formula:**
   - Current behavior unchanged (uses raw probability)
   - To modify: Edit `calculate_custom_confidence()` in classifier_service.py
   - Test by submitting tickets and verifying confidence scores

---

## 7. Summary of Changes

| Requirement                        | Status      | Details                                            |
| ---------------------------------- | ----------- | -------------------------------------------------- |
| Platform name → ConfiTicketAI      | ✓ Complete  | Updated in frontend, backend, README               |
| Two user types                     | ✓ Complete  | Normal User and Support Engineer                   |
| Normal User permissions            | ✓ Complete  | Submit + View similar tickets only                 |
| Support Engineer permissions       | ✓ Complete  | Full access to all features                        |
| Both classification methods        | ✓ Unchanged | Trained Model + Ollama LLM both active             |
| Custom confidence formula location | ✓ Complete  | Dedicated `calculate_custom_confidence()` function |
| No extra features                  | ✓ Complete  | Only requested changes implemented                 |
| Clean code structure               | ✓ Complete  | Separated concerns, clear permission system        |

---

## 8. Notes

- No existing Support Engineer services were removed
- The weighted ensemble confidence scoring service (`confidence_service.py`) remains in place but unused
- All changes are backward compatible at the API level (user_role defaults to "normal_user")
- The custom confidence function can be easily modified without affecting other code
- Both ML and Ollama classification methods continue to work independently
