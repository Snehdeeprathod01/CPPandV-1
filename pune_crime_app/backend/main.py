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
