# 🎫 AI Support Ticket System

A simplified intelligent support ticket management system that uses **machine learning** to automatically:

- **Classify** tickets into categories (Network, Software, Hardware, Access, Billing)
- **Prioritize** tickets based on urgency (Critical, High, Medium, Low)
- **Suggest** automated response templates

---

## 🏗️ Architecture

### Backend (FastAPI + scikit-learn)

- **FastAPI** REST API with async MongoDB
- **TF-IDF + Logistic Regression** classifier (250 training samples)
- Rule-based priority assignment
- Template-based response generation

### Frontend (React + Tailwind CSS)

- Submit tickets with real-time ML classification
- Dashboard with analytics and filtering
- Ticket management with status transitions

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- MongoDB (local or cloud)

### 1. Train the ML Model

```bash
cd backend
pip install -r requirements.txt
python ml/train_classifier.py
```

This creates `ml/artifacts/vectorizer.pkl` and `ml/artifacts/model.pkl`.

### 2. Start MongoDB

**Option A: Docker**

```bash
docker run -d -p 27017:27017 --name mongodb mongo:7
```

**Option B: Local installation**  
Download from [mongodb.com](https://www.mongodb.com/try/download/community)

### 3. Start Backend

```bash
cd backend
python main.py
```

Backend runs at `http://localhost:8000`

### 4. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000`

---

## 📂 Project Structure

```
prototype_v2/
├── backend/
│   ├── ml/
│   │   ├── train_classifier.py      # Train TF-IDF + LogReg model
│   │   └── artifacts/                # Generated .pkl files
│   ├── services/
│   │   ├── classifier_service.py    # ML prediction service
│   │   ├── priority_service.py      # Rule-based priority
│   │   └── response_service.py      # Response templates
│   ├── main.py                       # FastAPI application
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── components/              # React components
    │   ├── pages/                   # Page layouts
    │   └── services/api.js          # Axios API client
    ├── package.json
    └── vite.config.js
```

---

## 🎓 ML Model Details

### Training Data

- **250 sample tickets** (50 per category)
- Categories: Network, Software, Hardware, Access, Billing
- Real-world examples with domain-specific keywords

### Features

- **TF-IDF** vectorization (1000 features, unigrams + bigrams)
- **Logistic Regression** (multinomial, L2 regularization)
- ~85-90% accuracy on test set

### Fallback

If model files are missing, a keyword-based classifier is used automatically.

---

## 📊 API Endpoints

### Tickets

- `POST /api/tickets` — Create ticket (auto-classifies)
- `GET /api/tickets` — List tickets (with filters)
- `GET /api/tickets/{id}` — Get single ticket
- `PATCH /api/tickets/{id}/status` — Update status

### Analytics

- `GET /api/analytics/summary` — Counts by category/priority/status

### Health

- `GET /health` — Service health check

---

## 🛠️ Environment Variables

### Backend

```bash
MONGO_URL=mongodb://localhost:27017  # Default
```

### Frontend

API base URL is set in `src/services/api.js` (default: `http://localhost:8000`)

---

## 📝 Usage Flow

1. **Submit a Ticket**  
   Enter subject, description, and optional email → ML predicts category & priority

2. **View Dashboard**  
   See analytics (charts) and list of all tickets with filters

3. **Manage Ticket**  
   View details, read AI-suggested response, transition status (open → in_progress → resolved → closed)

---

## 🔧 Customization

### Add More Categories

1. Update training data in `ml/train_classifier.py`
2. Retrain: `python ml/train_classifier.py`
3. Add response template in `services/response_service.py`

### Improve ML Model

- Add more training examples (aim for 500+)
- Experiment with different classifiers (Random Forest, SVM)
- Tune hyperparameters (C, max_features, ngram_range)

### Extend Priority Rules

Edit `services/priority_service.py` to add custom keywords or category-specific logic.

---

## 📦 Deployment

### Backend

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Frontend

```bash
npm run build
# Serve the dist/ folder with nginx or similar
```

### Docker (Optional)

Create `Dockerfile` for backend:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 🐛 Troubleshooting

### ML Model Not Loading

- Run `python ml/train_classifier.py` first
- Check that `ml/artifacts/*.pkl` files exist

### MongoDB Connection Error

- Ensure MongoDB is running on port 27017
- Update `MONGO_URL` environment variable if using cloud MongoDB

### CORS Errors

- Ensure backend `allow_origins` includes your frontend URL
- Default: `http://localhost:3000`

---

## 📄 License

MIT — Free to use and modify

---

## 👨‍💻 Author

Built as a prototype for an AI support ticket system.
