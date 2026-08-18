# How classifier_service, priority_service, and response_service Work Together

## Overview

These 3 services form the **IMMEDIATE TICKET INTAKE PIPELINE** that runs when a user submits a ticket. They provide instant categorization, priority assignment, and a response suggestion BEFORE the optional Ollama AI agents run.

Think of it like this:

- **Fast Path** (immediate, always available): classifier → priority → response services
- **AI Path** (optional, on-demand, requires Ollama): 6 Ollama agents run later

---

## 1. classifier_service.py — The Gatekeeper

### What it does

Predicts what **category** the ticket belongs to and assigns a confidence score.

### How it works

```
Input: ticket text (subject + description)
         ↓
Load ML model + vectorizer from disk
         ↓
Convert text → numerical features (TF-IDF)
         ↓
Run prediction through trained classifier
         ↓
Output: {
  "category": "Network",           # which of 10 categories
  "confidence": 0.92,              # how confident (0-1)
  "all_probabilities": {...}       # scores for all categories
}
```

### The 10 Categories

Network, Software, Hardware, Access, Billing, Email, Security, ServiceRequest, Database, Auth

### Example

```
User submits: "WiFi is not working in the office"

classifier_service.predict(text)
→ category: "Network" (because WiFi, office, connection keywords)
→ confidence: 0.95 (high certainty, clear network issue)
```

### Code Location

`backend/services/classifier_service.py` → `ClassifierService.predict()`

---

## 2. priority_service.py — The Urgency Detector

### What it does

Assigns a priority level (Critical, High, Medium, Low) based on keywords and category.

### How it works

```
Input: ticket text + category (from classifier_service)
         ↓
Check for CRITICAL keywords:
  "down", "outage", "critical", "emergency", "production",
  "ransomware", "data loss", "all users"
         ↓
If found → return "Critical"
         ↓
If not, check for HIGH keywords:
  "asap", "broken", "cannot", "blocked", "preventing work"
         ↓
If found → return "High"
         ↓
If not, check for LOW keywords:
  "question", "how to", "feature request", "when possible"
         ↓
If not found, use CATEGORY DEFAULTS:
  Network → "High"
  Software → "Medium"
  Hardware → "Medium"
  (etc.)
         ↓
Output: priority string
```

### Example

```
User submits: "Email is DOWN for all users! Production blocked!"

priority_service.assign_priority(text, "Email")
→ Finds critical keywords: "DOWN", "all users", "Production"
→ Returns: "Critical"
```

### Code Location

`backend/services/priority_service.py` → `assign_priority()`

---

## 3. response_service.py — The Quick Reply Generator

### What it does

Returns a pre-written response template for the category. This is a **quick fallback** response if:

- Ollama is offline
- User needs an instant response template
- Support engineer wants a starting point

### How it works

```
Input: category (from classifier_service)
         ↓
Lookup hardcoded templates dict:
  {
    "Network": "Thank you for reporting... Here are troubleshooting steps...",
    "Software": "Thank you for reporting... Please try restarting...",
    ...
  }
         ↓
Output: template string with 5-6 step-by-step instructions
```

### Example

```
User submits ticket with category="Network"

response_service.generate_response("Network")
→ Returns template:
   "Thank you for reporting this network issue...
    1. Disconnect and reconnect to WiFi
    2. Restart your router/modem
    3. Check if other devices affected
    ..."
```

### Code Location

`backend/services/response_service.py` → `generate_response()`

---

## How They Work Together in the Ticket Creation Flow

### Step-by-step when user submits ticket:

```
USER SUBMITS: "My account works from home but not from office"
                          ↓
                   [Text Validation]
           (Check it's not gibberish/spam)
                          ↓
          ┌─────────────────────────────────┐
          │   CLASSIFIER_SERVICE RUNS       │
          │ ─────────────────────────────── │
          │ Input: combined text            │
          │ Process: ML model prediction    │
          │ Output:                         │
          │  - category: "Network"          │
          │  - confidence: 0.89             │
          └─────────────────────────────────┘
                          ↓
          ┌─────────────────────────────────┐
          │   PRIORITY_SERVICE RUNS         │
          │ ─────────────────────────────── │
          │ Input: text + category          │
          │ Process: keyword matching       │
          │ Output:                         │
          │  - priority: "High"             │
          │    (because network issues are  │
          │     usually High priority)      │
          └─────────────────────────────────┘
                          ↓
          ┌─────────────────────────────────┐
          │   RESPONSE_SERVICE RUNS         │
          │ ─────────────────────────────── │
          │ Input: category ("Network")     │
          │ Process: lookup template        │
          │ Output:                         │
          │  - suggested_response: template │
          │    with WiFi troubleshooting    │
          │    steps                        │
          └─────────────────────────────────┘
                          ↓
          ┌─────────────────────────────────┐
          │   CHROMADB SEARCH               │
          │ ─────────────────────────────── │
          │ Find similar RESOLVED tickets   │
          │ (e.g., past solutions that     │
          │  might apply)                   │
          └─────────────────────────────────┘
                          ↓
          ┌─────────────────────────────────┐
          │   TICKET STORED IN MONGODB      │
          │ ─────────────────────────────── │
          │ {                               │
          │   ticket_id: "TKT-ABC123",      │
          │   category: "Network",          │
          │   priority: "High",             │
          │   confidence: 0.89,             │
          │   suggested_response: "...",    │
          │   status: "open"                │
          │ }                               │
          └─────────────────────────────────┘
                          ↓
              TICKET READY FOR ENGINEER
                          ↓
        (Optional: Engineer clicks "Run AI Analysis"
         → 6 Ollama agents run for deeper insights)
```

---

## Key Points

### Why do we have BOTH fast services AND Ollama agents?

| Aspect           | Fast Services                           | Ollama Agents                  |
| ---------------- | --------------------------------------- | ------------------------------ |
| **Speed**        | <100ms                                  | 10-30 seconds                  |
| **Availability** | Always (no dependencies)                | Requires Ollama running        |
| **Quality**      | Good (keyword/ML-based)                 | Excellent (AI reasoning)       |
| **Use Case**     | Instant categorization for every ticket | Deep analysis on demand        |
| **When used**    | Ticket creation (automatic)             | Dashboard (user clicks button) |

### The Redundancy is Intentional

- **Classifier_service** (ML): Fast, always works. Fast category prediction.
- **Priority_service** (rules): Fast, always works. Rule-based priority.
- **Response_service** (templates): Fast, always works. Instant response.

**vs.**

- **Agent 3** (Classifier Agent - Ollama): AI reasoning, slower, better quality. Runs on demand.
- **Agent 5** (Priority Agent - Ollama): AI reasoning, slower, better quality. Runs on demand.
- **Agent 1** (Response Agent - Ollama): AI generated, slower, personalized. Runs on demand.

### Why not just use Ollama?

Because if Ollama goes offline, tickets would still be stuck without category/priority/response. With the fast services as fallback:

- ✅ Tickets still get categorized instantly
- ✅ Support engineers still see priority
- ✅ Users get a response suggestion immediately
- ✅ Then later, when Ollama is back, engineers can request AI analysis for deeper insights

---

## In Practice: Example Ticket Flow

```
TIME: 2:00 PM

2:00 - User submits: "WiFi not working in office"
       ↓
       classifier_service → "Network" (confidence: 0.95)
       priority_service → "High"
       response_service → "Try restarting router..." template

       → Ticket created and displayed to engineer in <200ms
       ↓
2:05 - Support Engineer opens ticket in dashboard
       ↓
       Sees: Category=Network, Priority=High, Template response ready
       ↓
2:15 - Engineer clicks "Run AI Analysis" button
       ↓
       Ollama agents (all 6) run:
       - Agent 1: Generates personalized response
       - Agent 2: Checks for security threats
       - Agent 3: Confirms Network classification with AI reasoning
       - Agent 4: Analyzes sentiment (frustrated? calm?)
       - Agent 5: AI-powered priority (confirms High)
       - Agent 6: Predicts SLA deadline
       ↓
       Results displayed side-by-side with fast service results
       ↓
2:30 - Engineer compares both analyses and decides action
```

---

## Summary

| Service                | What                       | When            | Speed | Fallback?                  |
| ---------------------- | -------------------------- | --------------- | ----- | -------------------------- |
| **classifier_service** | Predicts category          | Ticket creation | <50ms | No (essential)             |
| **priority_service**   | Assigns priority level     | Ticket creation | <10ms | No (essential)             |
| **response_service**   | Provides response template | Ticket creation | <5ms  | Yes (fallback for Agent 1) |

**All 3 run automatically on ticket creation.** They're not optional—they ensure every ticket gets basic intelligence even if Ollama is offline. The Ollama agents run separately, on-demand, for deeper AI analysis.
