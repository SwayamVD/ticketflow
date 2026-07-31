# 🔧 Setup Guide — AI Support Ticket System

Follow these steps to get the system running on your Windows machine.

---

## Prerequisites Check

Open PowerShell or Command Prompt and verify:

```bash
python --version   # Should be 3.9 or higher
node --version     # Should be 18 or higher
npm --version      # Should be 9 or higher
```

If any are missing, install:

- **Python**: https://www.python.org/downloads/
- **Node.js**: https://nodejs.org/ (includes npm)

---

## Step 1: Install MongoDB

### Option A: MongoDB Cloud (Easiest)

1. Go to https://www.mongodb.com/cloud/atlas
2. Create a free account and cluster
3. Get your connection string (looks like: `mongodb+srv://username:password@cluster.mongodb.net/`)
4. Create `backend/.env` file:
   ```
   MONGO_URL=your_connection_string_here
   ```

### Option B: Local MongoDB with Docker

```bash
docker run -d -p 27017:27017 --name mongodb mongo:7
```

### Option C: Local MongoDB Installation

1. Download from: https://www.mongodb.com/try/download/community
2. Install and run MongoDB service
3. Default connection: `mongodb://localhost:27017`

---

## Step 2: Backend Setup

Open a terminal in the project root:

```bash
# Navigate to backend
cd backend

# Install Python dependencies (includes chromadb)
pip install -r requirements.txt

# Train the ML model (IMPORTANT!)
python ml/train_classifier.py
```

> **ChromaDB** runs embedded — no separate server needed.
> It auto-creates a `backend/chroma_data/` folder on first run.

**Expected output:**

```
Loading training data...
Total samples: 250
Categories: ['Access', 'Billing', 'Hardware', 'Network', 'Software']
...
Test Accuracy: 87.00%
✓ Models saved to ml/artifacts/
```

**Verify artifacts were created:**

- `backend/ml/artifacts/vectorizer.pkl`
- `backend/ml/artifacts/model.pkl`

---

## Step 3: Frontend Setup

Open a **new terminal** (keep backend terminal open):

```bash
# Navigate to frontend
cd frontend

# Install Node dependencies
npm install
```

This will download React, Vite, Tailwind CSS, and other dependencies.

---

## Step 4: Start the System

### Terminal 1: Backend

```bash
cd backend
python main.py
```

**Expected output:**

```
✓ ML models loaded successfully
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Test: Open http://localhost:8000/health in your browser — you should see:

```json
{ "status": "healthy", "ml_loaded": true }
```

### Terminal 2: Frontend

```bash
cd frontend
npm run dev
```

**Expected output:**

```
VITE v5.x.x  ready in 500 ms
➜  Local:   http://localhost:3000/
```

---

## Step 5: Test the System

1. Open http://localhost:3000 in your browser
2. Click **"Submit Ticket"**
3. Fill in:
   - **Subject**: "Cannot connect to VPN"
   - **Description**: "I've been trying to connect to the company VPN for the past hour but keep getting timeout errors. Need urgent help."
   - **Email** (optional): your.email@example.com
4. Click **Submit**

You should see:

- ✅ Ticket created
- **Category**: Network (predicted by ML)
- **Priority**: High (detected "urgent")
- **Confidence**: ~85-95%
- **Suggested Response**: VPN troubleshooting steps

5. Click **"View full ticket"** or go to **Dashboard** to see all tickets

---

## Common Issues

### Issue: "ML models not found"

**Solution:** You forgot to train the model!

```bash
cd backend
python ml/train_classifier.py
```

### Issue: "MongoDB connection refused"

**Solution:**

- Make sure MongoDB is running (check Docker or MongoDB service)
- Verify connection string in `.env` or default `mongodb://localhost:27017`

### Issue: "PowerShell script execution disabled"

**Solution:** You can either:

1. Use Command Prompt (cmd) instead of PowerShell
2. Or in PowerShell (admin): `Set-ExecutionPolicy RemoteSigned`

### Issue: "npm/node not found"

**Solution:**

- Install Node.js from https://nodejs.org/
- Restart your terminal after installation

### Issue: "Port 8000 or 3000 already in use"

**Solution:**

- Kill the process using that port
- Or change the port:
  - Backend: Edit `main.py` → `uvicorn.run(... port=8001)`
  - Frontend: Edit `vite.config.js` → `server: { port: 3001 }`

### Issue: CORS errors in browser

**Solution:**

- Make sure backend is running on port 8000
- Check `backend/main.py` → `allow_origins` includes your frontend URL
- Default is `http://localhost:3000`

---

## Verify Setup Checklist

- [ ] Python 3.9+ installed
- [ ] Node.js 18+ and npm installed
- [ ] MongoDB running (local or cloud)
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] ML model trained (`python ml/train_classifier.py`)
- [ ] Model artifacts exist (`ml/artifacts/*.pkl`)
- [ ] Frontend dependencies installed (`npm install`)
- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] Can access http://localhost:3000
- [ ] Can submit and view tickets

---

## Next Steps

Once everything is working:

1. **Test different ticket types**:
   - Hardware: "My laptop screen is flickering"
   - Software: "Application crashes when I click save"
   - Access: "Forgot my password and cannot log in"
   - Billing: "Invoice amount is incorrect"

2. **Explore the dashboard**:
   - View analytics charts
   - Filter tickets by status, category, priority
   - Update ticket status

3. **Improve the ML model**:
   - Add more training examples in `ml/train_classifier.py`
   - Retrain: `python ml/train_classifier.py`
   - Restart backend to load new model

4. **Customize responses**:
   - Edit templates in `services/response_service.py`
   - Restart backend

---

## Quick Reference

### Backend Commands

```bash
cd backend
pip install -r requirements.txt        # Install dependencies
python ml/train_classifier.py          # Train model
python main.py                          # Start server
```

### Frontend Commands

```bash
cd frontend
npm install           # Install dependencies
npm run dev           # Start dev server
npm run build         # Build for production
```

### MongoDB Commands (Docker)

```bash
docker run -d -p 27017:27017 --name mongodb mongo:7   # Start
docker stop mongodb                                    # Stop
docker start mongodb                                   # Restart
docker logs mongodb                                    # View logs
```

---

## Support

If you encounter issues not covered here:

1. Check the terminal output for error messages
2. Verify all prerequisites are installed correctly
3. Ensure ports 3000 and 8000 are available
4. Check MongoDB is accessible

---

Good luck! 🚀
