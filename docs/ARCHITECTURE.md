# 🏗️ AI-Driven Crime Pattern Prediction & Visualization System

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React.js)                         │
│  ┌──────────┐  ┌──────────────┐  ┌───────────┐  ┌──────────────┐  │
│  │ Leaflet  │  │  Chart.js    │  │  Command  │  │  Analytics   │  │
│  │ Heatmap  │  │  Analytics   │  │  Chatbot  │  │  Panels      │  │
│  │ + Risk   │  │  Dashboard   │  │  (LLM)    │  │  + Filters   │  │
│  │ Zones    │  │              │  │           │  │              │  │
│  └────┬─────┘  └──────┬───────┘  └─────┬─────┘  └──────┬───────┘  │
│       │               │                │               │          │
│       └───────────────┼────────────────┼───────────────┘          │
│                       │     REST API   │                          │
└───────────────────────┼────────────────┼──────────────────────────┘
                        │                │
                        ▼                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     BACKEND (FastAPI - Python)                      │
│  ┌──────────────┐  ┌───────────────┐  ┌──────────────────────────┐ │
│  │  Crime API   │  │  Prediction   │  │  Chatbot Service         │ │
│  │  /api/crimes │  │  Engine       │  │  /api/chat               │ │
│  │  CRUD + Geo  │  │  /api/predict │  │  OpenAI Integration      │ │
│  └──────┬───────┘  └───────┬───────┘  └────────────┬─────────────┘ │
│         │                  │                       │               │
│         │          ┌───────┴───────┐               │               │
│         │          │  ML Pipeline  │               │               │
│         │          │  Random Forest│               │               │
│         │          │  + Feature    │               │               │
│         │          │  Engineering  │               │               │
│         │          └───────┬───────┘               │               │
│         │                  │                       │               │
│         └──────────────────┼───────────────────────┘               │
│                            │                                       │
└────────────────────────────┼───────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    DATABASE (MongoDB)                               │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  crimes Collection                                          │   │
│  │  { type, category, location: { type: "Point",               │   │
│  │    coordinates: [lng, lat] }, timestamp, sector, severity }  │   │
│  │  Index: 2dsphere on location                                │   │
│  └─────────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  predictions Collection                                     │   │
│  │  { grid_id, risk_score, predicted_category, valid_from,     │   │
│  │    valid_until, center: { type: "Point", coordinates },     │   │
│  │    boundary: { type: "Polygon", coordinates } }             │   │
│  └─────────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  chat_logs Collection                                       │   │
│  │  { user_id, query, response, context, timestamp }           │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

## Data Flow

1. **Historical Data Ingestion** → Crime records loaded into MongoDB with GeoJSON points
2. **ML Pipeline** → Feature engineering (hour, day, month, sector, lag features) → Random Forest training
3. **Prediction API** → Model predicts risk scores for grid cells → Stored as prediction documents
4. **Frontend Fetch** → React fetches predictions + historical data via REST
5. **Map Rendering** → Leaflet renders heatmaps (historical) + risk zone polygons (predictions)
6. **Chatbot** → User queries sent to backend → Context enriched with crime stats → LLM generates answer

## External APIs

| API | Purpose | Integration Point |
|-----|---------|-------------------|
| OpenAI GPT API | Command Chatbot intelligence | Backend `/api/chat` |
| OpenStreetMap Tiles | Base map tiles (free) | Frontend Leaflet |
| OpenWeather API | Weather correlation analysis | Backend feature engineering |
| Nominatim (OSM) | Reverse geocoding | Frontend location search |

## MongoDB Schema Details

### crimes Collection
```json
{
  "_id": "ObjectId",
  "crime_id": "string (unique)",
  "category": "string (theft|assault|burglary|vandalism|robbery|fraud|drug_offense|other)",
  "description": "string",
  "location": {
    "type": "Point",
    "coordinates": [longitude, latitude]
  },
  "address": "string",
  "sector": "string (e.g., Sector-1, Sector-4)",
  "timestamp": "ISODate",
  "hour_of_day": "int (0-23)",
  "day_of_week": "int (0-6)",
  "severity": "int (1-5)",
  "status": "string (reported|investigating|resolved)",
  "weather_conditions": {
    "temperature": "float",
    "humidity": "float",
    "precipitation": "float"
  },
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```
**Indexes:** `2dsphere` on `location`, compound index on `(sector, category, timestamp)`

### predictions Collection
```json
{
  "_id": "ObjectId",
  "grid_id": "string",
  "center": {
    "type": "Point",
    "coordinates": [longitude, latitude]
  },
  "boundary": {
    "type": "Polygon",
    "coordinates": [[[lng1,lat1], [lng2,lat2], ...]]
  },
  "risk_score": "float (0.0 - 1.0)",
  "predicted_category": "string",
  "crime_count_predicted": "int",
  "confidence": "float",
  "valid_from": "ISODate",
  "valid_until": "ISODate",
  "model_version": "string",
  "features_used": {
    "historical_density": "float",
    "time_weight": "float",
    "seasonal_factor": "float"
  },
  "created_at": "ISODate"
}
```
**Indexes:** `2dsphere` on `center` and `boundary`, TTL index on `valid_until`

## Frontend Component Tree

```
<App>
├── <Header />                    # Top bar with logo, time, alerts
├── <MainLayout>
│   ├── <Sidebar>
│   │   ├── <FilterPanel />       # Crime type, date range, sector filters
│   │   ├── <StatsOverview />     # Quick stats cards
│   │   └── <PredictionControl /> # Toggle predictions, time horizon
│   ├── <MapContainer>
│   │   ├── <CrimeHeatmap />      # Leaflet heatmap layer
│   │   ├── <PredictionZones />   # Risk zone polygons
│   │   ├── <MarkerCluster />     # Individual crime markers
│   │   └── <MapControls />       # Zoom, layer toggle, legend
│   └── <RightPanel>
│       ├── <AnalyticsPanel>
│       │   ├── <TrendChart />    # Chart.js line chart
│       │   ├── <CategoryPie />   # Chart.js doughnut
│       │   └── <HourlyBar />     # Chart.js bar chart
│       └── <CommandChatbot />    # LLM-powered assistant
└── <Footer />
```
