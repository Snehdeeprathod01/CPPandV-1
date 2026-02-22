# 🚀 Quick Start Guide — CrimeWatch AI

## Prerequisites Installation

### 1. Install MongoDB (Required for data persistence)

**Windows:**
```powershell
# Download MongoDB Community Server from:
# https://www.mongodb.com/try/download/community

# Or install via Chocolatey:
choco install mongodb

# Start MongoDB service:
net start MongoDB
```

**Mac:**
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community
```

**Linux (Ubuntu):**
```bash
wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/6.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list
sudo apt-get update
sudo apt-get install -y mongodb-org
sudo systemctl start mongod
```

### 2. Verify MongoDB is Running

```bash
# Check if MongoDB is running
mongo --version
# Or test connection
mongosh --eval "db.adminCommand('ping')"
```

---

## Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and add your API keys (OpenAI is optional)

# Seed the database with 2000 sample crime records
python seed_data.py

# Start the FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Backend will run on:** http://localhost:8000
**API Documentation:** http://localhost:8000/docs

---

## Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

**Frontend will run on:** http://localhost:5173

---

## 🎯 Usage Workflow

1. **Seed Data** (first time only):
   ```bash
   cd backend
   python seed_data.py
   ```

2. **Train ML Model** (via UI or API):
   - Open http://localhost:5173
   - Click "🧠 Train ML Model" in the sidebar
   - Wait ~10 seconds for training to complete

3. **Generate Predictions**:
   - Select time horizon (24h, 48h, or 72h)
   - Click "🚀 Generate Predictions"
   - Toggle "Show Risk Zones" to visualize

4. **Explore Features**:
   - **Map**: View heatmap, risk zones, and individual crimes
   - **Analytics Tab**: See trends, category distribution, hourly patterns
   - **Command AI Tab**: Ask questions like "Where should I deploy patrols tonight?"

---

## 🐛 Troubleshooting

### MongoDB Connection Error
```
ERROR: Unable to connect to MongoDB
```
**Solution:**
- Ensure MongoDB is running: `net start MongoDB` (Windows) or `brew services start mongodb-community` (Mac)
- Check `.env` file has correct `MONGODB_URL=mongodb://localhost:27017`

### Backend Import Errors
```
ModuleNotFoundError: No module named 'fastapi'
```
**Solution:**
- Activate virtual environment: `venv\Scripts\activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### Frontend Build Errors
```
Error: Cannot find module 'react'
```
**Solution:**
- Delete `node_modules`: `rm -rf node_modules`
- Reinstall: `npm install`

### Node.js Version Issues
The project requires **Node.js v16+**. Vite 4 is configured for compatibility.

If using Node v16, the project will work. For Node v18+, you can upgrade to Vite 5:
```bash
npm install vite@5 @vitejs/plugin-react@4 --save-dev
```

---

## 📊 Sample API Requests

### Get Crime Stats
```bash
curl http://localhost:8000/api/crimes/stats
```

### Generate Predictions
```bash
curl -X GET "http://localhost:8000/api/predictions/generate?hours_ahead=24&center_lng=-73.9857&center_lat=40.7484"
```

### Chat with AI
```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "Where should I deploy patrols tonight?"}'
```

---

## 🔑 Environment Variables

### Backend (.env)
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=crime_prediction
OPENAI_API_KEY=sk-...          # Optional (chatbot has fallback)
OPENWEATHER_API_KEY=...        # Optional
MODEL_PATH=./ml_models
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
```

---

## 📚 Next Steps

- **Add Real Data**: Replace `seed_data.py` with actual crime data import
- **Deploy**: Use Docker Compose for production deployment
- **Enhance ML**: Fine-tune Random Forest hyperparameters or try LSTM for time-series
- **Add Auth**: Implement JWT authentication for multi-user access
- **Mobile App**: Build React Native companion app using the same API

For detailed architecture documentation, see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).
