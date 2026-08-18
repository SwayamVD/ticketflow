# ConfiTicketAI

An intelligent support ticket management system powered by machine learning, semantic search, and local LLM agents.

## What It Does

- **AI Classification**: Automatically classifies tickets into 10 categories (Network, Auth, Software, Hardware, Access, Billing, Email, Security, ServiceRequest, Database)
- **Priority Assignment**: Rule-based priority determination (Critical, High, Medium, Low)
- **Knowledge Base**: ChromaDB-powered semantic search for similar resolved tickets
- **Smart Responses**: Suggests response templates and AI-generated responses using local Ollama LLM
- **Security Analysis**: Detects potential threats and suspicious patterns
- **Real-time Analytics**: Dashboard with category, priority, and status breakdowns

## ML Model

**Classification Accuracy: 84.40%**

- **Algorithm**: TF-IDF (2,000 features, bigrams) + Logistic Regression
- **Training Data**: 9,180 balanced samples (918 per category)
- **Categories**: 10 (Network, Auth, Software, Hardware, Access, Billing, Email, Security, ServiceRequest, Database)
- **Inference Time**: <2ms per ticket
- **Performance**: Database, Email, Security = 100% accuracy | Network, Hardware, Auth = 99%+ | Billing, ServiceRequest = 47%
- **Improvement Strategy**: Rule-based keywords for ambiguous categories + confidence threshold for manual review

## Tech Stack

### Backend

- **FastAPI** — Async REST API
- **MongoDB** — Ticket storage
- **scikit-learn** — ML classifier (TF-IDF + Logistic Regression)
- **ChromaDB** — Vector database for semantic search
- **Ollama** — Local LLM for AI agents (llama3.1)

### Frontend

- **React 18** — Component-based UI
- **Tailwind CSS** — Dark theme styling
- **Vite** — Fast build tool
- **Axios** — API client
- **DM Sans** — Modern typography

### Design

- **Professional Dark Theme** — `#0f0f0f` background
- **SVG Icons** — 20+ minimalist professional icons
- **WCAG AA Accessibility** — High contrast, semantic HTML

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- MongoDB (local or cloud)
- Ollama (optional, for AI agents)

### 1. Train ML Model

```bash
cd backend
pip install -r requirements.txt
python ml/train_classifier.py
```

Creates trained model in `ml/artifacts/`

### 2. Start MongoDB

```bash
# Docker
docker run -d -p 27017:27017 --name mongodb mongo:7

# Or use local installation
# Download: https://www.mongodb.com/try/download/community
```

### 3. Start Backend

```bash
cd backend
python main.py
```

Runs at `http://localhost:8000`

### 4. Start Ollama (Optional - for AI Agents)

```bash
ollama serve
# In another terminal:
ollama pull llama3.1
```

Runs at `http://localhost:11434`

### 5. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Runs at `http://localhost:3000`

## Project Structure

```
prototype_v2/
├── backend/
│   ├── ml/
│   │   ├── data_loader.py           # 10,000 synthetic training samples
│   │   ├── train_classifier.py      # Training pipeline
│   │   └── artifacts/               # Generated model files
│   ├── services/
│   │   ├── classifier_service.py    # ML prediction
│   │   ├── priority_service.py      # Priority rules
│   │   ├── response_service.py      # Response templates
│   │   ├── chroma_service.py        # Semantic search
│   │   ├── confidence_service.py    # Confidence scoring
│   │   └── ollama_agents.py         # AI agents (response, security, classifier)
│   ├── main.py                      # FastAPI application
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── components/              # React components
    │   ├── pages/                   # Page layouts
    │   ├── utils/icons.jsx          # SVG icon library
    │   └── services/api.js          # API client
    ├── package.json
    ├── tailwind.config.js           # Dark theme config
    └── vite.config.js
```

## Key Features

### ML Classification

- **10 Categories**: Network, Auth, Software, Hardware, Access, Billing, Email, Security, ServiceRequest, Database
- **Balanced Dataset**: 9,180 samples (918 per category) from real + synthetic data
- **Training Pipeline**:
  - Step 1: Load real tickets (prepared_tickets.csv) + generate 10,000 synthetic samples
  - Step 2: Balance all categories to equal representation
  - Step 3: Stratified 70/15/15 train/val/test split
  - Step 4: Train TF-IDF vectorizer (2000 features, bigrams)
  - Step 5: Train Logistic Regression classifier
- **Performance**:
  - Perfect (100% F1): Database, Email, Security
  - Excellent (99%+): Network, Hardware, Auth
  - Moderate (50%+): Software
  - Needs work: Billing & ServiceRequest (both ~47%) - overlap in vocabulary
- **How to Improve**: (1) Add rule-based keywords to disambiguate Billing/ServiceRequest, (2) Collect real support tickets and retrain, (3) Try Random Forest for 90%+ accuracy

### ChromaDB Knowledge Base

- Stores resolved tickets with solutions
- Semantic similarity search
- Returns top 3 similar past tickets
- Similarity threshold: 0.35 (adjustable)

### Three Ollama AI Agents

- **Agent 1**: Generates personalized support responses
- **Agent 2**: Detects security threats and suspicious patterns
- **Agent 3**: Zero-shot ticket classification

### Professional UI

- Dark theme with teal accents
- 20+ SVG icons (no emojis)
- Responsive design
- WCAG AA accessibility compliance

## API Endpoints

### Tickets

```
POST   /api/tickets                 # Create ticket (auto-classifies, searches similar)
GET    /api/tickets                 # List tickets (with filters)
GET    /api/tickets/{id}            # Get ticket details
PATCH  /api/tickets/{id}/status     # Update status
PATCH  /api/tickets/{id}/resolve    # Mark resolved + store in ChromaDB
POST   /api/tickets/{id}/ai-analysis # Run Ollama agents on demand
GET    /api/tickets/search/similar  # Semantic search
```

### Analytics

```
GET    /api/analytics/summary       # Counts by category, priority, status
```

### Health

```
GET    /health                      # Service status
```

## Configuration

### Environment Variables

```bash
# Backend
MONGO_URL=mongodb://localhost:27017
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
OLLAMA_TIMEOUT=120
```

### API Base URL (Frontend)

Edit `src/services/api.js`:

```javascript
const api = axios.create({
  baseURL: "http://localhost:8000",
});
```

## Workflow

1. **Submit Ticket** → ML classifies + searches similar + generates template response
2. **View Dashboard** → See analytics and all tickets
3. **Manage Ticket** → View details, read AI analysis (optional), manage status
4. **Resolve Ticket** → Write solution → stored in ChromaDB for future use
5. **Similar Future Tickets** → Automatically show past solutions

## Customization

### Add More Categories

1. Update `ml/data_loader.py` with new categories
2. Run `python ml/train_classifier.py`
3. Add templates in `services/response_service.py`

### Improve ML Accuracy

- Increase training samples (currently 10,000)
- Adjust TF-IDF parameters: `max_features`, `ngram_range`
- Try different classifiers (Random Forest, SVM)

### Adjust Priority Rules

Edit `services/priority_service.py` to customize keyword matching

### Change Dark Theme Colors

Update `tailwind.config.js` color palette and `src/index.css`

## Troubleshooting

### ML Model Not Loaded

```bash
python ml/train_classifier.py  # Train first
```

### MongoDB Connection Error

- Ensure MongoDB is running on port 27017
- Check `MONGO_URL` environment variable

### Ollama Agents Return 500 Error

- Ensure `ollama serve` is running
- Check model is pulled: `ollama pull llama3.1`
- Verify base URL: `http://localhost:11434`

### CORS Errors

- Backend allows `http://localhost:3000` by default
- Update `CORSMiddleware` in `main.py` if needed

### ChromaDB Not Storing Tickets

- Ensure MongoDB is running
- Manually test: `POST /api/tickets/{id}/resolve` with solution

## Deployment

### Backend

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Frontend

```bash
npm run build
# Serve dist/ folder with nginx or similar
```

### Docker

```bash
docker build -t ai-tickets-backend ./backend
docker run -p 8000:8000 -e MONGO_URL=mongodb://host.docker.internal:27017 ai-tickets-backend
```

## Performance Notes

- ML inference: <100ms per ticket
- ChromaDB search: <500ms (depends on DB size)
- Ollama agent response: 10-30 seconds per ticket
- Dashboard load: <2 seconds with 1000+ tickets

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+
- Mobile browsers (responsive design)

## Future Enhancements

- Light theme toggle
- Custom accent colors
- User authentication
- Ticket assignment to agents
- Email notifications
- Bulk import/export
- Advanced analytics (trends, SLA tracking)

## License

MIT

## Author

AI Support Ticket System · Powered by FastAPI + scikit-learn + ChromaDB
