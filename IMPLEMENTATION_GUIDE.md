# ConfiTicketAI — Implementation Guide

## Quick Reference

### 1. Platform Name

**ConfiTicketAI** — Updated throughout frontend, backend, and documentation.

---

### 2. User Roles

#### How to Switch Roles

1. Look at the top-right header
2. Use the dropdown selector: **"Normal User"** or **"Support Engineer"**
3. Changes take effect immediately

#### Normal User

- ✓ Can submit tickets
- ✓ Can view "Similar Past Tickets" for their submissions
- ✗ Cannot access Dashboard
- ✗ Cannot resolve tickets
- ✗ Cannot run AI analysis
- ✗ Cannot view analytics

#### Support Engineer

- ✓ Full platform access
- ✓ Can view Dashboard with all tickets
- ✓ Can manage ticket status (open → in progress → resolved → closed)
- ✓ Can resolve tickets and store solutions in knowledge base
- ✓ Can run Ollama AI analysis on demand
- ✓ Can view analytics and knowledge base statistics

---

### 3. Ticket Classification

**Both methods active:**

1. **Trained ML Model**
   - Uses scikit-learn (TF-IDF + Logistic Regression)
   - 84.4% accuracy
   - Runs automatically on ticket creation
   - Uses custom confidence score formula

2. **Ollama LLM**
   - Local LLM-based classification
   - Three parallel agents:
     - Response Generator
     - Security Threat Detector
     - Zero-Shot Classifier
   - Optional: Re-run on demand from ticket details page

---

### 4. Custom Confidence Score Formula

**Location:** `backend/services/classifier_service.py` (lines 1–50)

**Function:** `calculate_custom_confidence(raw_probability: float) -> float`

#### Current Implementation

```python
confidence_score = float(raw_probability)
confidence_score = max(0.0, min(1.0, confidence_score))
return confidence_score
```

Currently uses raw ML probability directly (no modifications).

#### How to Modify

1. Open `backend/services/classifier_service.py`
2. Find the `calculate_custom_confidence()` function
3. Edit the formula inside the function
4. Restart backend to apply changes

#### Example Modifications

**Apply sigmoid transformation:**

```python
import math
def calculate_custom_confidence(raw_probability: float) -> float:
    # Sigmoid transformation to smooth edges
    x = (raw_probability - 0.5) * 6
    sigmoid = 1 / (1 + math.exp(-x))
    return sigmoid
```

**Add category boost (requires parameter change):**

```python
def calculate_custom_confidence(raw_probability: float, category: str = None) -> float:
    # Boost confidence for high-accuracy categories
    high_accuracy_cats = {"Database", "Email", "Security"}
    boost = 0.1 if category in high_accuracy_cats else 0.0
    score = raw_probability + boost
    return max(0.0, min(1.0, score))
```

**Threshold-based confidence:**

```python
def calculate_custom_confidence(raw_probability: float) -> float:
    # Mark low-confidence predictions for manual review
    if raw_probability < 0.65:
        return 0.5  # Mark for review
    return raw_probability
```

---

### 5. Backend API Changes

#### New Endpoints Behavior

All endpoints now include optional `user_role` query parameter:

```bash
# Examples
GET /api/tickets?user_role=support_engineer
POST /api/tickets/ticket-id/resolve?user_role=support_engineer
GET /api/analytics/summary?user_role=support_engineer
```

#### Permission Checks

- **Normal Users** get 403 Forbidden when accessing restricted endpoints
- **Support Engineers** have full access
- Default role is `normal_user` if not specified

#### Error Responses

```json
{
  "detail": "Only Support Engineers can view analytics."
}
```

---

### 6. Frontend Role-Based UI

#### Components Affected

| Component            | Changes                                       |
| -------------------- | --------------------------------------------- |
| `App.jsx`            | Added role selector dropdown in header        |
| `TicketForm.jsx`     | Includes user_role in ticket creation payload |
| `TicketList.jsx`     | Passes user_role to API                       |
| `TicketDetail.jsx`   | Shows/hides action buttons based on role      |
| `Analytics.jsx`      | Passes user_role to analytics endpoint        |
| `OllamaAnalysis.jsx` | Receives user_role for analysis runs          |

#### Role Selector

Located in top-right corner of header:

```
[Normal User ▼] or [Support Engineer ▼]
```

The selected role is passed to all child components.

---

### 7. File Structure

```
backend/
├── services/
│   ├── user_service.py          ← NEW: Role management
│   ├── classifier_service.py    ← UPDATED: Custom confidence function
│   ├── priority_service.py
│   ├── response_service.py
│   ├── chroma_service.py
│   ├── ollama_agents.py
│   └── ...
├── main.py                      ← UPDATED: Permission checks
└── ml/
    └── artifacts/

frontend/
├── src/
│   ├── App.jsx                  ← UPDATED: Role selector, conditional nav
│   ├── pages/
│   │   ├── SubmitTicket.jsx    ← UPDATED: Pass userRole
│   │   ├── Dashboard.jsx        ← UPDATED: Pass userRole
│   │   └── TicketView.jsx       ← UPDATED: Pass userRole
│   ├── components/
│   │   ├── TicketForm.jsx       ← UPDATED: Include user_role
│   │   ├── TicketList.jsx       ← UPDATED: Pass user_role
│   │   ├── Analytics.jsx        ← UPDATED: Pass user_role
│   │   ├── TicketDetail.jsx     ← UPDATED: Role-based UI
│   │   └── OllamaAnalysis.jsx   ← UPDATED: Receive user_role
│   └── services/
│       └── api.js               ← UPDATED: Pass user_role params
└── ...

CHANGES.md                        ← Detailed changelog
IMPLEMENTATION_GUIDE.md           ← This file
```

---

### 8. Testing Scenarios

#### Test 1: Normal User Cannot Access Dashboard

1. Select "Normal User" from header dropdown
2. Try to navigate to `/dashboard`
3. **Expected:** No Dashboard link visible
4. **Expected:** Permission error if accessed via URL

#### Test 2: Normal User Can Submit and View Similar

1. Select "Normal User"
2. Submit a ticket from Submit Ticket page
3. View created ticket details
4. Click "Find Similar Solutions"
5. **Expected:** Similar tickets shown if available

#### Test 3: Support Engineer Can Resolve Tickets

1. Select "Support Engineer"
2. Go to Dashboard
3. Click on a ticket
4. Click "Mark In Progress"
5. Click "Mark Resolved"
6. Enter a solution
7. **Expected:** Ticket status updates, solution stored in ChromaDB

#### Test 4: Custom Confidence Formula

1. Edit `calculate_custom_confidence()` in backend
2. Restart backend
3. Submit new ticket
4. **Expected:** New formula applied to confidence score

---

### 9. Deployment Notes

- **No database migration needed** — `user_role` field added automatically to new tickets
- **Backward compatible** — Existing tickets work fine (user_role defaults to "normal_user")
- **Frontend-only role switching** — In production, roles would come from authentication system
- **Secret management** — Currently no authentication; in production, integrate with auth system

---

### 10. Troubleshooting

#### Dashboard shows "Permission Denied"

- Make sure you've selected "Support Engineer" in the header dropdown
- Check browser console for API errors
- Verify backend is running and accessible

#### Confidence score doesn't change after editing formula

- Make sure you restarted the backend (`python main.py`)
- Clear browser cache
- Verify changes were saved to classifier_service.py

#### Similar tickets not showing

- Need resolved tickets in ChromaDB first
- Support Engineer must resolve at least one ticket with a solution
- Try resolving a few tickets, then submitting new ones

#### Ollama agents not running

- Make sure `ollama serve` is running
- Check that llama3.1 is pulled: `ollama pull llama3.1`
- Try re-running analysis from ticket details page

---

### 11. Key Code Locations

| Feature                   | File                                       | Lines             |
| ------------------------- | ------------------------------------------ | ----------------- |
| Custom confidence formula | `backend/services/classifier_service.py`   | 1–60              |
| User permissions          | `backend/services/user_service.py`         | Full file         |
| API permission checks     | `backend/main.py`                          | Various endpoints |
| Role selector UI          | `frontend/src/App.jsx`                     | ~40–50            |
| Role-based button hiding  | `frontend/src/components/TicketDetail.jsx` | ~180–230          |

---

### 12. Summary

✓ **ConfiTicketAI** — Platform renamed  
✓ **Two user types** — Normal User + Support Engineer  
✓ **Permission system** — Role-based access control  
✓ **Custom confidence** — Single function for easy modification  
✓ **Both classifiers** — Trained Model + Ollama LLM active  
✓ **Clean implementation** — No extra features, clear separation
