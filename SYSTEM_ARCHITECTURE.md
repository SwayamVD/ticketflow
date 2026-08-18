# ConfiTicketAI - System Architecture Document

## 1. Project Overview

ConfiTicketAI is an intelligent support ticket management system that combines machine learning classification, semantic search, and AI-powered analysis to automate and enhance support ticket handling. The system implements role-based access control with two user types: Normal Users and Support Engineers.

Project Name: ConfiTicketAI (formerly AI Support Tickets)
Version: 2.0.0
Status: Prototype
Tech Stack: FastAPI (Backend), React (Frontend), MongoDB (Database), ChromaDB (Vector Store), Ollama (Local LLM)

## 2. System Architecture Overview

The system is divided into three main layers:

1. Frontend Layer - React-based user interface
2. Backend Layer - FastAPI REST API with ML/AI services
3. Data Layer - MongoDB (tickets), ChromaDB (knowledge base), ML artifacts

## 3. Detailed Architecture

### 3.1 Frontend Architecture

Location: prototype_v2/frontend

Technology Stack:

- React 18 with Vite
- Tailwind CSS for styling
- Axios for HTTP requests
- React Router for navigation

Directory Structure:

- src/
  - App.jsx - Main application component with routing
  - main.jsx - Entry point
  - index.css - Global styles
  - pages/ - Page components
    - SubmitTicket.jsx - User ticket submission page
    - Dashboard.jsx - Support Engineer dashboard
    - TicketView.jsx - Individual ticket detail view
  - components/ - Reusable React components
    - TicketForm.jsx - Ticket submission form
    - TicketList.jsx - List of tickets with filters
    - TicketDetail.jsx - Ticket detail view with management
    - Analytics.jsx - Dashboard analytics and statistics
    - OllamaAnalysis.jsx - Display for 6 Ollama agents
    - SimilarTickets.jsx - Similar tickets from ChromaDB
    - StatusBadge.jsx - Status display badge
    - PriorityBadge.jsx - Priority display badge
    - OllamaAnalysis.jsx - Ollama agent results
  - services/
    - api.js - Axios API client configuration
  - utils/
    - icons.jsx - SVG icon library

Key Features:

- Role-based UI rendering (Normal User vs Support Engineer)
- User role selector dropdown in header
- Conditional navigation (Dashboard only for Support Engineers)
- Permission-based button visibility in ticket management
- Loading states and error handling

### 3.2 Backend Architecture

Location: prototype_v2/backend

Technology Stack:

- FastAPI 0.104+
- Motor (async MongoDB driver)
- scikit-learn (ML classification)
- joblib (Model serialization)
- httpx (Async HTTP client for Ollama)
- Pydantic (Data validation)

Core Modules:

3.2.1 Main Application (main.py)

- FastAPI application initialization
- CORS middleware configuration
- MongoDB client setup
- All REST API endpoints
- Request/response handling
- Permission enforcement

  3.2.2 Machine Learning (ml/)

ml/train_classifier.py:

- Model training pipeline
- Dataset loading and preprocessing
- Stratified train/val/test split (70/15/15)
- Model selection: Logistic Regression or Random Forest
- Vectorization with TF-IDF (2000 features, bigrams)
- Model evaluation and metrics
- Model artifact saving

ML Configuration:

- MODEL_TYPE variable controls classifier: "logistic" or "random_forest"
- TF-IDF parameters:
  - max_features: 2000
  - ngram_range: (1, 2)
  - min_df: 2
  - stop_words: 'english'
- Dataset: 10,000 samples, 10 categories
- Categories: Network, Software, Hardware, Access, Billing, Email, Security, ServiceRequest, Database, Auth

ml/data_loader.py:

- Loads real and synthetic training data
- Data preprocessing and normalization
- Category balancing
- Handles missing data

ml/sla_model.py:

- SLA-related models and rules
- SLA calculation utilities

ml/evaluate_model.py:

- Model evaluation and performance metrics
- Confusion matrix generation
- Accuracy assessment

ml/artifacts/:

- model.pkl - Trained classifier (Logistic Regression or Random Forest)
- vectorizer.pkl - TF-IDF vectorizer

  3.2.3 Services (services/)

services/classifier_service.py:

- Loads trained ML model and vectorizer
- Provides prediction interface
- Fallback keyword-based classification if model unavailable
- Integrates custom confidence score calculation
- Function: calculate_custom_confidence(raw_probability)
  - Ensures confidence in range [0, 1]
  - Can be modified for custom scoring logic
  - Called for each ML prediction

services/priority_service.py:

- Rule-based priority assignment
- Priority levels: Critical, High, Medium, Low
- Keyword matching for urgency indicators
- Business impact assessment

services/response_service.py:

- Template-based response generation
- Category-specific response suggestions
- Fallback responses for all categories

services/confidence_service.py:

- Weighted ensemble confidence calculation (currently disabled)
- Components: model confidence, similarity score, keyword boost, text quality, tier trust
- Penalties: sentiment, SLA breach probability
- Confidence breakdown generation

services/chroma_service.py:

- ChromaDB integration for semantic search
- Stores resolved tickets in vector database
- Similarity search for past tickets
- Knowledge base management
- Cosine similarity matching
- Threshold-based filtering (0.35 default)

services/ollama_agents.py:

- Six Ollama LLM agents running in parallel
- Async execution using asyncio.gather()
- JSON response parsing with fallback extraction

Agent 1 - Response Generator:

- Generates personalized support responses
- Input: subject, description, category, priority
- Output: response text, status

Agent 2 - Security Threat Detector:

- Detects security threats and suspicious patterns
- Input: subject, description
- Output: threat_detected (bool), threat_level, threat_types[], indicators[], recommendation
- Returns "none" for normal technical issues

Agent 3 - Zero-Shot Classifier (Enhanced):

- Evidence-based ticket classification into 10 categories
- Input: subject, description
- Output: category, category_confidence, reasoning, keywords_found[], alternative_category
- High accuracy (95%+) on clear cases
- Lower confidence on ambiguous tickets

Agent 4 - Sentiment Analyzer:

- Analyzes user emotional tone and frustration
- Input: subject, description
- Output: sentiment_level (Positive/Neutral/Negative), frustration_score, detected_emotions[], user_satisfaction, recommendation

Agent 5 - Priority Predictor:

- Predicts ticket priority based on business impact
- Input: subject, description, category
- Output: predicted_priority, confidence, urgency_signals[], impact_assessment, recommendation
- Does NOT default to High/Critical

Agent 6 - SLA Deadline Predictor:

- Predicts response and resolution deadlines
- Input: subject, description, category, priority
- Output: response_deadline_hours, resolution_deadline_hours, sla_level, adjusted_for_category, escalation_rule
- Adjusts based on category (Security -50%, Database +50%)

services/text_validation_service.py:

- Input validation for ticket content
- Rejection of gibberish and invalid input
- Minimum word count validation

services/user_service.py:

- User role management
- Two roles: normal_user, support_engineer
- Permission checking functions
- Normal User permissions: submit tickets, view similar tickets
- Support Engineer permissions: full system access

### 3.3 Database Architecture

3.3.1 MongoDB (Tickets Collection)
Database: ticket_system
Collection: tickets

Document Schema:
{
"\_id": ObjectId,
"ticket_id": "TKT-XXXXXX",
"subject": string,
"description": string,
"category": string (10 categories),
"priority": string (Critical/High/Medium/Low),
"confidence": float (0-1),
"status": string (open/in_progress/resolved/closed),
"suggested_response": string,
"ollama_analysis": object (all 6 agent results),
"final_solution": string,
"user_email": string,
"user_role": string (normal_user/support_engineer),
"created_at": datetime,
"updated_at": datetime,
"resolved_at": datetime,
"metadata": {
"word_count": integer,
"all_probabilities": object,
"user_tier": string
}
}

Indexes:

- ticket_id (unique)
- created_at (for sorting)
- status (for filtering)
- category (for filtering)
- priority (for filtering)

  3.3.2 ChromaDB (Knowledge Base)
  Purpose: Semantic search over resolved tickets
  Storage: chroma_data/ directory
  Collection: Stores resolved tickets with solutions
  Features:

- Cosine similarity matching
- Customizable similarity threshold (0.35 default)
- Returns top-3 similar tickets
- Indexed when ticket is resolved

### 3.4 ML Pipeline

Training Pipeline:

1. Load 10,000 synthetic and real training samples
2. Stratified split: 70% train, 15% validation, 15% test
3. TF-IDF vectorization (2000 features, bigrams)
4. Train classifier:
   - Option A: Logistic Regression (fast, 84-85% accuracy)
   - Option B: Random Forest (slower, 90-95% accuracy)
5. Evaluate on test set
6. Save model.pkl and vectorizer.pkl

Prediction Pipeline:

1. User submits ticket
2. Text validation
3. ML classifier predicts category and raw probability
4. Custom confidence formula applied
5. Rule-based priority assignment
6. ChromaDB similarity search for related tickets
7. Store in MongoDB
8. Optional: Run 6 Ollama agents for analysis

## 4. API Endpoints

### 4.1 Ticket Management

POST /api/tickets

- Create new ticket
- Request body: subject, description, user_email (optional), user_tier (optional), user_role
- Returns: ticket_id, category, priority, confidence, similar_tickets, ML analysis
- Permission: Both roles
- Side effects: ML classification, priority assignment, ChromaDB search

GET /api/tickets

- List all tickets with filters
- Query params: status, category, priority, limit, user_role
- Returns: Array of tickets
- Permission: Support Engineers only
- Error: 403 for Normal Users

GET /api/tickets/{ticket_id}

- Get single ticket by ID
- Returns: Full ticket details
- Permission: Any authenticated user

PATCH /api/tickets/{ticket_id}/status

- Update ticket status
- Request body: status (open/in_progress/resolved/closed)
- Returns: Status update confirmation
- Permission: Support Engineers only

PATCH /api/tickets/{ticket_id}/resolve

- Mark ticket resolved and store solution
- Request body: final_solution
- Returns: Confirmation, knowledge_base_size
- Permission: Support Engineers only
- Side effects: Stores solution in ChromaDB

POST /api/tickets/{ticket_id}/ai-analysis

- Re-run all 6 Ollama agents
- Query param: user_role
- Returns: All 6 agent results
- Permission: Support Engineers only
- Error: 403 for Normal Users

### 4.2 Search and Analytics

GET /api/tickets/search/similar

- Search for similar resolved tickets
- Query params: subject, description, n (number of results), user_role
- Returns: Array of similar tickets with solutions
- Permission: Any user

GET /api/analytics/summary

- Get analytics dashboard data
- Query param: user_role
- Returns: Ticket counts by status/category/priority, knowledge_base_size
- Permission: Support Engineers only
- Error: 403 for Normal Users

### 4.3 Health Check

GET /health

- System health status
- Returns: Service status, ML loaded, knowledge base size, Ollama model info

## 5. User Roles and Permissions

5.1 Normal User

- Can submit new tickets
- Can view their own ticket details
- Can view "Similar Past Tickets" for self-submitted tickets
- Cannot access Dashboard
- Cannot resolve tickets
- Cannot run Ollama AI analysis
- Cannot view system analytics
- Cannot manage other users' tickets

  5.2 Support Engineer

- Can submit tickets (like Normal User)
- Can view Dashboard
- Can view all tickets (list/filter)
- Can manage ticket status
- Can resolve tickets (mark resolved + store solution)
- Can run Ollama AI analysis on demand
- Can view system analytics
- Can access knowledge base statistics
- Full platform access

## 6. Data Flow

6.1 Ticket Creation Flow

1. Normal User/Support Engineer submits ticket form
2. Frontend sends POST /api/tickets with user_role
3. Backend receives and validates input
4. Text validation checks for gibberish
5. ML classifier predicts category + confidence
6. Custom confidence formula applied
7. Rule-based priority assignment
8. ChromaDB searches for similar resolved tickets
9. Store ticket in MongoDB
10. Return created ticket with ML analysis and similar tickets to frontend
11. Display "Ticket Created" confirmation with similar solutions

6.2 Ticket Resolution Flow

1. Support Engineer opens ticket details
2. Clicks "Mark In Progress" (status: open -> in_progress)
3. Clicks "Mark Resolved" button
4. Enters final solution text
5. Frontend sends PATCH /api/tickets/{id}/resolve with user_role
6. Backend stores solution in MongoDB (status: resolved)
7. Solution indexed in ChromaDB for future searches
8. Return confirmation to frontend

6.3 AI Analysis Flow

1. Support Engineer clicks "Re-run AI Analysis"
2. Frontend sends POST /api/tickets/{id}/ai-analysis with user_role
3. Backend checks user_role (must be support_engineer)
4. Run 6 agents in parallel using asyncio.gather():
   - Agent 1: Generate response
   - Agent 2: Security analysis
   - Agent 3: Classification
   - Agent 4: Sentiment analysis
   - Agent 5: Priority prediction
   - Agent 6: SLA deadline prediction
5. Parse JSON responses from each agent
6. Store results in ollama_analysis field
7. Return all agent results to frontend
8. Display 6 agent panels with analysis

## 7. Configuration and Environment Variables

Backend Configuration:

- MONGO_URL: MongoDB connection string (default: mongodb://localhost:27017)
- OLLAMA_BASE_URL: Ollama server URL (default: http://localhost:11434)
- OLLAMA_MODEL: Ollama model name (default: llama3.1)
- OLLAMA_TIMEOUT: Timeout for Ollama requests in seconds (default: 120)

Frontend Configuration:

- API_BASE_URL: Backend API URL (default: http://localhost:8000)

ML Configuration (train_classifier.py):

- MODEL_TYPE: "logistic" or "random_forest" (default: random_forest)
- TF-IDF parameters: max_features=2000, ngram_range=(1,2)
- Train/val/test split: 70/15/15
- Class weight: balanced (handles class imbalance)

## 8. Technology Stack Summary

Frontend:

- React 18
- Vite (build tool)
- Tailwind CSS (styling)
- Axios (HTTP client)
- React Router (navigation)
- React Hot Toast (notifications)

Backend:

- FastAPI
- Motor (async MongoDB)
- scikit-learn
- joblib
- ChromaDB
- httpx
- Pydantic

External Services:

- MongoDB (local or cloud)
- Ollama (local LLM, llama3.1)
- ChromaDB (vector database)

## 9. Performance Characteristics

ML Model Inference:

- Classification speed: <5ms per ticket
- Vectorization: <2ms per ticket
- Total ML prediction: <10ms

ChromaDB Search:

- Similarity search (top-3): <500ms
- Depends on knowledge base size
- Cosine similarity calculation

Ollama Agents:

- Average execution: 10-30 seconds for all 6 agents in parallel
- Response Agent: 5-15 seconds
- Security Agent: 3-8 seconds
- Other agents: 2-5 seconds each
- Parallel execution reduces total time

API Response Times:

- POST /tickets: ~1-2 seconds (ML + ChromaDB search)
- GET /tickets: <500ms
- POST /ai-analysis: 10-30 seconds

Dashboard Load:

- Analytics: <2 seconds with 1000+ tickets
- Ticket list: <1 second with filters

## 10. Security Considerations

Authentication:

- Currently no auth system (prototype)
- User role passed in query parameters
- In production: implement JWT, OAuth, or session-based auth

Authorization:

- Role-based access control enforced at API level
- 403 Forbidden responses for unauthorized access
- Frontend and backend permission checks

Data Protection:

- MongoDB connection string in environment variables
- Ollama runs locally (no external network exposure)
- CORS configured for localhost only

Input Validation:

- Text validation service checks for gibberish
- Minimum word count requirements
- Email format validation
- Pydantic models for request validation

## 11. Deployment

Local Development:

1. Start MongoDB: mongod (local installation or docker)
2. Start Ollama: ollama serve (separate terminal)
3. Start Backend: cd backend && python main.py
4. Start Frontend: cd frontend && npm run dev
5. Access at http://localhost:3000

Production Deployment:

- Backend: uvicorn main:app --host 0.0.0.0 --port 8000
- Frontend: npm run build && serve dist/
- Use Docker for containerization
- Setup environment variables in .env files
- Use cloud MongoDB (MongoDB Atlas)
- Deploy Ollama on separate GPU server if needed

## 12. Monitoring and Logging

Current Implementation:

- Print statements for ML model loading
- Ollama request/response logging
- FastAPI access logs
- Error handling with appropriate HTTP status codes

Production Considerations:

- Implement structured logging (JSON format)
- Log all API requests with timestamps
- Monitor Ollama availability
- Track ML model prediction performance
- Monitor database connection health
- Set up alerts for critical failures

## 13. Future Enhancements

Planned Features:

- User authentication and session management
- Ticket assignment to support engineers
- Email notifications
- Batch ticket import/export
- Custom alert rules
- SLA tracking and reporting
- Ticket history and audit logs
- Advanced analytics and trends
- Light theme toggle
- Custom color schemes
- Ticket templates
- Canned responses library
- Multi-language support
- Performance optimization (caching, indexing)

Potential Improvements:

- Retrain models with real support tickets
- Implement active learning
- Add more ML features (text length, urgency markers)
- Implement ticket routing based on expertise
- Add ticket assignment round-robin
- Implement ticket escalation rules
- Add SLA breach predictions
- Implement feedback loop for model improvement

## 14. Troubleshooting

Common Issues:

ML Model Not Loading:

- Run: python ml/train_classifier.py
- Check artifacts directory exists
- Verify model.pkl and vectorizer.pkl present

MongoDB Connection Error:

- Ensure MongoDB running on port 27017
- Check MONGO_URL environment variable
- Verify network connectivity

Ollama Agents Return 500 Error:

- Ensure ollama serve running
- Verify model pulled: ollama pull llama3.1
- Check OLLAMA_BASE_URL configuration
- Increase OLLAMA_TIMEOUT if needed

ChromaDB Search Not Working:

- Check chroma_data directory exists
- Verify MongoDB running
- Ensure tickets were resolved (stored in knowledge base)

Frontend CORS Errors:

- Check FastAPI CORS middleware configuration
- Verify frontend URL in allow_origins
- Check if backend is running on correct port

## 15. File Structure

prototype_v2/
├── backend/
│ ├── main.py (FastAPI application)
│ ├── requirements.txt (Python dependencies)
│ ├── .env.example (Environment template)
│ ├── ml/
│ │ ├── train_classifier.py (Model training)
│ │ ├── data_loader.py (Dataset loading)
│ │ ├── evaluate_model.py (Model evaluation)
│ │ ├── sla_model.py (SLA models)
│ │ ├── datasets/ (Training data)
│ │ └── artifacts/ (Trained models)
│ └── services/
│ ├── classifier_service.py (ML classification)
│ ├── priority_service.py (Priority assignment)
│ ├── response_service.py (Response templates)
│ ├── confidence_service.py (Confidence calculation)
│ ├── chroma_service.py (Vector search)
│ ├── ollama_agents.py (6 Ollama agents)
│ ├── text_validation_service.py (Input validation)
│ └── user_service.py (User permissions)
├── frontend/
│ ├── src/
│ │ ├── App.jsx (Main component)
│ │ ├── main.jsx (Entry point)
│ │ ├── index.css (Global styles)
│ │ ├── pages/ (Page components)
│ │ ├── components/ (Reusable components)
│ │ ├── services/ (API client)
│ │ └── utils/ (Icons, helpers)
│ ├── package.json (Dependencies)
│ ├── vite.config.js (Build config)
│ ├── tailwind.config.js (Tailwind config)
│ └── postcss.config.js (PostCSS config)
├── SYSTEM_ARCHITECTURE.md (This file)
├── README.md (Project overview)
├── ML_MODEL_UPGRADE.md (Model selection guide)
├── AGENT3_IMPROVEMENTS.md (Agent 3 enhancements)
└── AI_AGENT_BEHAVIOR_RULES.md (Agent behavior guidelines)

## 16. Version History

v2.0.0 (Current):

- Renamed to ConfiTicketAI
- Implemented role-based access control
- Added 6 Ollama agents (Response, Security, Classifier, Sentiment, Priority, SLA)
- Enhanced Agent 3 for better classification
- Implemented AI behavior rules
- Random Forest option for ML model
- Custom confidence score formula
- User role selector in frontend
- Permission enforcement on all endpoints

v1.0.0:

- Initial implementation
- 3 Ollama agents
- Logistic Regression classifier
- Basic ticket management

## 17. Contact and Support

Project: ConfiTicketAI - AI Support Ticket Management System
Status: Active Prototype
Maintained By: AI Support Team

For issues, improvements, or questions regarding the system architecture, refer to documentation in project root directory.
