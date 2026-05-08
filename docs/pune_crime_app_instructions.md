# Smart AI Crime Pattern Prediction and Visualization System

Here is the complete, full-stack code for your Pune City Crime Prediction project. 

## Step 1: AI Model & Backend (Python + FastAPI)

Below is the complete generic Python backend script. It handles generating a mock dataset, training a Random Forest model on the fly, and spinning up a FastAPI server. 

Save this to a file named `main.py` in your backend directory.

```python
# main.py
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import random
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

# ---------------------------------------------------------
# 1. Generate Realistic Mock Dataset
# ---------------------------------------------------------
pune_areas = {
    "Kothrud": [18.5362, 73.8056],
    "Hadapsar": [18.5089, 73.9259],
    "Viman Nagar": [18.5665, 73.9122],
    "Hinjewadi": [18.5998, 73.7441],
    "Baner": [18.5590, 73.7868],
    "Wakad": [18.5994, 73.7626],
    "Kharadi": [18.5515, 73.9348],
    "Magarpatta": [18.5152, 73.9272],
    "Shivajinagar": [18.5314, 73.8446],
    "Kalyani Nagar": [18.5484, 73.9016],
    "Koregaon Park": [18.5362, 73.8939],
    "Swargate": [18.5018, 73.8586],
    "Yerawada": [18.5601, 73.8860],
    "Pimple Saudagar": [18.5921, 73.7915],
    "Chinchwad": [18.6277, 73.7845],
    "Pimpri": [18.6298, 73.7997],
    "Sinhagad Road": [18.4552, 73.8203],
    "Katraj": [18.4529, 73.8601],
    "Dhankawadi": [18.4688, 73.8540],
    "Aundh": [18.5606, 73.8076]
}

crime_categories = ["Theft", "Assault", "Vandalism", "Burglary", "Cybercrime", "Fraud"]

data = []
start_date = datetime(2023, 1, 1)

# Generate 5000 mock records
for _ in range(5000):
    area_name = random.choice(list(pune_areas.keys()))
    lat, lng = pune_areas[area_name]
    date = start_date + timedelta(days=random.randint(0, 365))
    hour = random.randint(0, 23)
    crime = random.choice(crime_categories)
    severity = random.randint(1, 5)
    
    # Simple mock logic: nights have higher severity for specific crimes
    if (hour >= 20 or hour <= 5) and crime in ["Theft", "Burglary", "Assault"]:
        severity = random.randint(3, 5)
            
    data.append([date.strftime("%Y-%m-%d"), f"{hour:02d}:00", area_name, lat, lng, crime, severity, hour])

df = pd.DataFrame(data, columns=["Date", "Time", "Area", "Lat", "Lng", "Crime_Category", "Severity", "Hour"])

# ---------------------------------------------------------
# 2. Train the Machine Learning Model
# ---------------------------------------------------------
# Features: Area (encoded as integer) and Hour
le_area = LabelEncoder()
df["Area_Code"] = le_area.fit_transform(df["Area"])

X = df[["Area_Code", "Hour"]]
y_cat = df["Crime_Category"]
y_sev = df["Severity"]

# Train Model for Crime Category Prediction
clf_cat = RandomForestClassifier(n_estimators=50, random_state=42)
clf_cat.fit(X, y_cat)

# Train Model for Crime Severity Prediction
clf_sev = RandomForestClassifier(n_estimators=50, random_state=42)
clf_sev.fit(X, y_sev)

# ---------------------------------------------------------
# 3. FastAPI Server Setup
# ---------------------------------------------------------
app = FastAPI(title="Smart AI Crime Pattern Prediction API")

# Enable CORS for React integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all frontend origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictRequest(BaseModel):
    area: str
    time: str  # Time sent as "HH:00"

@app.get("/")
def read_root():
    return {"status": "success", "message": "FastAPI is running and model is trained!"}

@app.get("/areas")
def get_areas():
    """Return all supported Pune areas"""
    return [{"name": name, "lat": coords[0], "lng": coords[1]} for name, coords in pune_areas.items()]

@app.post("/predict")
def predict_crime(req: PredictRequest):
    """Predict crime category and severity based on location and time"""
    if req.area not in pune_areas:
        return {"error": "Area not found"}
        
    # Extract integer hour from time string
    hour = int(req.time.split(":")[0])
    area_code = le_area.transform([req.area])[0]
    
    # Predict using the trained models
    pred_cat = clf_cat.predict([[area_code, hour]])[0]
    pred_sev = clf_sev.predict([[area_code, hour]])[0]
    
    coords = pune_areas[req.area]
    
    return {
        "area": req.area,
        "lat": coords[0],
        "lng": coords[1],
        "predicted_category": str(pred_cat),
        "predicted_severity": int(pred_sev),
        "time": req.time
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

## Step 2: Frontend & Map (React.js)

Assuming a React App created via Vite (`npm create vite@latest frontend -- --template react`), use the following code for `src/App.jsx` and `src/App.css`.

### `src/App.jsx`
```jsx
// src/App.jsx
import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import './App.css';

// Fix for default leaflet marker icons in React
import iconUrl from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';
let DefaultIcon = L.icon({
  iconUrl: iconUrl,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
});
L.Marker.prototype.options.icon = DefaultIcon;

// Map center for Pune
const PUNE_CENTER = [18.5204, 73.8567];

// Component to dynamically re-center the map when an area is selected
function MapUpdater({ center }) {
  const map = useMap();
  useEffect(() => {
    if (center) {
      map.flyTo(center, 14, { animate: true });
    }
  }, [center, map]);
  return null;
}

function App() {
  const [areas, setAreas] = useState([]);
  const [selectedArea, setSelectedArea] = useState('');
  const [selectedTime, setSelectedTime] = useState('12:00');
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [mapCenter, setMapCenter] = useState(PUNE_CENTER);

  // Fetch areas on load
  useEffect(() => {
    fetch('http://127.0.0.1:8000/areas')
      .then((res) => res.json())
      .then((data) => {
        setAreas(data);
        if(data.length > 0) setSelectedArea(data[0].name);
      })
      .catch((err) => console.error("Error fetching areas:", err));
  }, []);

  const handlePredict = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await fetch('http://127.0.0.1:8000/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          area: selectedArea,
          time: selectedTime,
        }),
      });
      const data = await response.json();
      setPrediction(data);
      setMapCenter([data.lat, data.lng]);
    } catch (error) {
      console.error("Prediction failed:", error);
      alert("Failed to connect to the prediction server. Is FastAPI running?");
    } finally {
      setLoading(false);
    }
  };

  // Help determine severity level color representation
  const getSeverityColor = (severity) => {
    if (severity <= 2) return '#00b894'; // Low risk
    if (severity <= 3) return '#fdcb6e'; // Medium risk
    return '#d63031'; // High risk
  };

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <h1>Smart AI Crime Pattern Prediction</h1>
        <p>Pune City Forecasting & Visualization</p>
      </header>

      <main className="dashboard-main">
        {/* Left Side: Control Panel */}
        <section className="control-panel">
          <form onSubmit={handlePredict} className="prediction-form">
            <div className="form-group">
              <label htmlFor="area-select">Select Location (Pune)</label>
              <select 
                id="area-select" 
                value={selectedArea} 
                onChange={(e) => setSelectedArea(e.target.value)}
              >
                {areas.map((area) => (
                  <option key={area.name} value={area.name}>
                    {area.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="time-select">Select Time</label>
              <input 
                type="time" 
                id="time-select" 
                value={selectedTime} 
                onChange={(e) => setSelectedTime(e.target.value)} 
                step="3600" // Restrict exactly to hours
                required 
              />
            </div>

            <button type="submit" className="btn-predict" disabled={loading}>
              {loading ? "Analyzing..." : "Generate Prediction"}
            </button>
          </form>

          {prediction && (
            <div className="prediction-result" style={{ borderLeftColor: getSeverityColor(prediction.predicted_severity) }}>
              <h3>Prediction Report</h3>
              <div className="result-item">
                <span className="label">Location:</span>
                <span className="value">{prediction.area}</span>
              </div>
              <div className="result-item">
                <span className="label">Time:</span>
                <span className="value">{prediction.time}</span>
              </div>
              <div className="result-item">
                <span className="label">Predicted Crime:</span>
                <span className="value highlight">{prediction.predicted_category}</span>
              </div>
              <div className="result-item">
                <span className="label">Severity Level:</span>
                <span className="value" style={{ color: getSeverityColor(prediction.predicted_severity), fontWeight: "bold" }}>
                  {prediction.predicted_severity} / 5
                </span>
              </div>
            </div>
          )}
        </section>

        {/* Right Side: Interactive Map */}
        <section className="map-view">
          <MapContainer center={PUNE_CENTER} zoom={12} scrollWheelZoom={true} className="leaflet-container">
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
            />
            {prediction && (
              <Marker position={[prediction.lat, prediction.lng]}>
                <Popup>
                  <strong>{prediction.area}</strong><br />
                  Time: {prediction.time}<br />
                  Crime: {prediction.predicted_category}<br />
                  <span style={{color: getSeverityColor(prediction.predicted_severity)}}>Severity: {prediction.predicted_severity} / 5</span>
                </Popup>
              </Marker>
            )}
            <MapUpdater center={prediction ? [prediction.lat, prediction.lng] : null} />
          </MapContainer>
        </section>
      </main>
    </div>
  );
}

export default App;
```

### `src/App.css`
```css
/* src/App.css */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  --bg-color: #f4f7f6;
  --panel-bg: #ffffff;
  --text-primary: #2d3436;
  --text-secondary: #636e72;
  --primary-color: #0984e3;
  --primary-hover: #74b9ff;
  --border-color: #dfe6e9;
  --shadow: 0 10px 25px rgba(0,0,0,0.05);
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: 'Inter', sans-serif;
  background-color: var(--bg-color);
  color: var(--text-primary);
}

.dashboard-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

.dashboard-header {
  margin-bottom: 20px;
  padding: 20px;
  background: var(--panel-bg);
  border-radius: 12px;
  box-shadow: var(--shadow);
  text-align: center;
}

.dashboard-header h1 {
  font-size: 1.8rem;
  color: var(--primary-color);
  margin-bottom: 5px;
}

.dashboard-header p {
  color: var(--text-secondary);
  font-weight: 500;
}

.dashboard-main {
  display: flex;
  flex: 1;
  gap: 20px;
  min-height: 0;
}

.control-panel {
  width: 350px;
  background: var(--panel-bg);
  border-radius: 12px;
  padding: 20px;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow-y: auto;
}

.form-group {
  display: flex;
  flex-direction: column;
  margin-bottom: 15px;
}

.form-group label {
  font-size: 0.9rem;
  font-weight: 600;
  margin-bottom: 8px;
  color: var(--text-secondary);
}

.form-group select,
.form-group input {
  padding: 12px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 1rem;
  font-family: inherit;
  transition: all 0.3s ease;
}

.form-group select:focus,
.form-group input:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(9, 132, 227, 0.1);
}

.btn-predict {
  width: 100%;
  padding: 14px;
  background-color: var(--primary-color);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.3s ease;
  margin-top: 10px;
}

.btn-predict:hover {
  background-color: var(--primary-hover);
}

.btn-predict:disabled {
  background-color: var(--border-color);
  cursor: not-allowed;
}

.prediction-result {
  background-color: #fafbfc;
  border: 1px solid var(--border-color);
  border-left: 6px solid var(--primary-color);
  padding: 20px;
  border-radius: 8px;
  animation: slideFadeIn 0.4s ease-out;
}

@keyframes slideFadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.prediction-result h3 {
  margin-bottom: 15px;
  font-size: 1.2rem;
  color: var(--text-primary);
}

.result-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  padding-bottom: 10px;
  border-bottom: 1px dashed var(--border-color);
}

.result-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.result-item .label {
  color: var(--text-secondary);
  font-weight: 500;
}

.result-item .value {
  font-weight: 600;
  color: var(--text-primary);
}

.result-item .highlight {
  color: var(--primary-color);
}

.map-view {
  flex: 1;
  background: var(--panel-bg);
  border-radius: 12px;
  box-shadow: var(--shadow);
  overflow: hidden;
  position: relative;
}

.leaflet-container {
  width: 100%;
  height: 100%;
  border-radius: 12px;
}

/* Responsiveness */
@media (max-width: 900px) {
  .dashboard-main {
    flex-direction: column;
  }
  .control-panel {
    width: 100%;
  }
  .map-view {
    min-height: 400px;
  }
}
```

## Step 3: Execution Steps

Follow these exact terminal commands to set up and run the system locally.

### Terminal 1: Setting up the Backend (Python/FastAPI)

1. Create a `backend` folder and jump right into it:
   ```bash
   mkdir backend
   cd backend
   ```
2. Set up a virtual environment and activate it:
   - For Windows:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
   - For Mac/Linux:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install the required Python dependencies:
   ```bash
   pip install fastapi uvicorn pandas scikit-learn "pydantic<2.0.0" 
   ```
   *(Note: You can swap `pydantic<2.0.0` with the broader `pydantic` if you prefer, but older forms often avoid v1/v2 mismatches quickly. The provided code works flawlessly on v2 as well).*
4. Run the Python backend server:
   ```bash
   # Make sure main.py has been created in this folder!
   python main.py
   ```
   *Your server will now be listening on `http://127.0.0.1:8000`.*

### Terminal 2: Setting up the Frontend (React.js)

1. Create the React app folder using Vite:
   ```bash
   npx create-vite@latest frontend --template react
   ```
2. Go into the folder and install core frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```
3. Install necessary map and HTTP client libraries:
   ```bash
   npm install react-leaflet leaflet axios
   ```
4. *Important Note*: Ensure `App.jsx` and `App.css` (from Step 2 above) have been copied into your `frontend/src/` directory.
5. Run the frontend development server:
   ```bash
   npm run dev
   ```
   
Open your web browser and navigate to `http://localhost:5173`. You should now see your AI Crime Dashboard running successfully!
