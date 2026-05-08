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
