# 🛡️ CrimeWatch AI — Crime Pattern Prediction & Visualization System

An AI-driven, full-stack application for proactive crime management. Built for law enforcement and urban planners to predict crime hotspots, visualize patterns, and deploy resources effectively.

![Tech Stack](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=flat&logo=mongodb&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-F7931E?style=flat&logo=scikit-learn&logoColor=white)

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔮 **Predictive Analytics** | ML pipeline (Random Forest + Gradient Boosting) that ingests historical data to forecast crime hotspots for the next 24–72 hours |
| 🗺️ **Geospatial Visualization** | Interactive Leaflet map with heatmaps, risk zone polygons, and clustered crime markers |
| 🤖 **Command Chatbot** | LLM-powered assistant (OpenAI) for natural language queries like "Where should I deploy patrols tonight?" |
| 📊 **Analytics Dashboard** | Chart.js visualizations — daily trends, category distribution, hourly patterns, sector breakdown |
| 🎨 **Command Center UI** | Professional dark-themed, fully responsive "Command Center" aesthetic |

## 🏗️ Architecture

```
Frontend (React + Vite)          Backend (FastAPI)           Database (MongoDB)
┌──────────────────────┐    ┌─────────────────────┐    ┌──────────────────┐
│  Leaflet Map         │    │  /api/crimes        │    │  crimes          │
│  Chart.js Analytics  │◄──►│  /api/predictions   │◄──►│  predictions     │
│  Command Chatbot     │    │  /api/analytics     │    │  chat_logs       │
│  Filter Sidebar      │    │  /api/chat          │    │  (2dsphere idx)  │
└──────────────────────┘    │  ML Pipeline        │    └──────────────────┘
                            └─────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- **Node.js** (v16+)
- **Python** (3.9+)
- **MongoDB** (running locally on port 27017)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Copy env file and configure
copy .env.example .env       # Edit with your API keys

# Seed the database with synthetic data
python seed_data.py

# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

### Access the Application
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/crimes/` | Fetch crimes with filters |
| `POST` | `/api/crimes/` | Create a crime record |
| `GET` | `/api/crimes/heatmap` | Get heatmap coordinate data |
| `GET` | `/api/crimes/stats` | Dashboard overview stats |
| `GET` | `/api/crimes/sectors` | Sector breakdown |
| `POST` | `/api/predictions/train` | Train the ML model |
| `GET` | `/api/predictions/generate` | Generate predictions |
| `GET` | `/api/predictions/active` | Get active predictions |
| `GET` | `/api/predictions/zones` | Get map-ready risk zones |
| `GET` | `/api/analytics/full` | Complete analytics data |
| `POST` | `/api/chat/` | Chat with the AI assistant |

## 🧪 External APIs

| API | Purpose | Required |
|-----|---------|----------|
| [OpenAI](https://platform.openai.com/) | Command Chatbot LLM | Optional (has fallback) |
| [OpenStreetMap / CARTO](https://carto.com/) | Map tiles | Free |
| [OpenWeather](https://openweathermap.org/) | Weather correlation | Optional |
| [Nominatim](https://nominatim.org/) | Reverse geocoding | Free |

## 📁 Project Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Environment config
│   │   ├── database.py          # MongoDB connection
│   │   ├── schemas.py           # Pydantic models
│   │   ├── models/
│   │   │   └── prediction_model.py  # ML pipeline
│   │   ├── routes/
│   │   │   ├── crimes.py        # Crime CRUD + geospatial
│   │   │   ├── predictions.py   # ML predictions
│   │   │   ├── analytics.py     # Analytics aggregations
│   │   │   └── chat.py          # Chatbot endpoint
│   │   └── services/
│   │       └── chatbot_service.py   # LLM + fallback logic
│   ├── seed_data.py             # Database seeder
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Main dashboard
│   │   ├── components/
│   │   │   ├── Header.jsx       # Top bar
│   │   │   ├── Sidebar.jsx      # Filters + stats
│   │   │   ├── CrimeMap.jsx     # Leaflet map
│   │   │   ├── AnalyticsPanel.jsx   # Chart.js charts
│   │   │   └── CommandChatbot.jsx   # AI chatbot
│   │   ├── services/
│   │   │   └── api.js           # API client
│   │   └── index.css            # Dark theme design system
│   └── package.json
└── docs/
    └── ARCHITECTURE.md          # Full architecture docs
```

## 📄 License

MIT License — built for educational and research purposes.
