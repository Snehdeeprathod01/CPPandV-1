"""
Crime Prediction ML Pipeline
- Feature engineering from historical crime data
- Random Forest model for spatial-temporal crime density prediction
- Grid-based prediction output for risk zone visualization
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, accuracy_score
import joblib
from app.config import settings


class CrimePredictionModel:
    """ML model for predicting crime hotspots using spatial-temporal features."""

    def __init__(self):
        self.risk_model = None
        self.category_model = None
        self.label_encoder = LabelEncoder()
        self.feature_columns = [
            "hour", "day_of_week", "month", "is_weekend",
            "grid_x", "grid_y", "historical_density",
            "sector_encoded", "severity_avg",
            "crimes_last_7d", "crimes_last_30d",
            "hour_sin", "hour_cos", "day_sin", "day_cos"
        ]
        self.is_trained = False
        self.model_dir = settings.MODEL_PATH

    def _engineer_features(self, crimes_df: pd.DataFrame, grid_resolution: float = 0.01) -> pd.DataFrame:
        """Transform raw crime data into ML features."""
        df = crimes_df.copy()

        # Temporal features
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df["hour"] = df["timestamp"].dt.hour
        df["day_of_week"] = df["timestamp"].dt.dayofweek
        df["month"] = df["timestamp"].dt.month
        df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

        # Cyclical time encoding
        df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
        df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
        df["day_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
        df["day_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)

        # Spatial grid features
        df["grid_x"] = (df["longitude"] / grid_resolution).round().astype(int)
        df["grid_y"] = (df["latitude"] / grid_resolution).round().astype(int)

        # Sector encoding
        if "sector" in df.columns:
            sectors = df["sector"].unique()
            sector_map = {s: i for i, s in enumerate(sorted(sectors))}
            df["sector_encoded"] = df["sector"].map(sector_map)
        else:
            df["sector_encoded"] = 0

        # Historical density per grid cell
        grid_counts = df.groupby(["grid_x", "grid_y"]).size().reset_index(name="historical_density")
        df = df.merge(grid_counts, on=["grid_x", "grid_y"], how="left")

        # Severity average per grid cell
        severity_avg = df.groupby(["grid_x", "grid_y"])["severity"].mean().reset_index(name="severity_avg")
        df = df.merge(severity_avg, on=["grid_x", "grid_y"], how="left")

        # Rolling crime counts per grid cell
        df = df.sort_values("timestamp")
        now = df["timestamp"].max()
        last_7d = now - timedelta(days=7)
        last_30d = now - timedelta(days=30)

        crimes_7d = df[df["timestamp"] >= last_7d].groupby(
            ["grid_x", "grid_y"]
        ).size().reset_index(name="crimes_last_7d")

        crimes_30d = df[df["timestamp"] >= last_30d].groupby(
            ["grid_x", "grid_y"]
        ).size().reset_index(name="crimes_last_30d")

        df = df.merge(crimes_7d, on=["grid_x", "grid_y"], how="left")
        df = df.merge(crimes_30d, on=["grid_x", "grid_y"], how="left")

        df["crimes_last_7d"] = df["crimes_last_7d"].fillna(0)
        df["crimes_last_30d"] = df["crimes_last_30d"].fillna(0)

        return df

    def train(self, crimes_data: list, grid_resolution: float = 0.01):
        """Train the prediction model on historical crime data."""
        if not crimes_data or len(crimes_data) < 10:
            print("⚠️ Not enough data to train (need at least 10 records)")
            return False

        # Convert to DataFrame
        records = []
        for crime in crimes_data:
            coords = crime.get("location", {}).get("coordinates", [0, 0])
            records.append({
                "longitude": coords[0],
                "latitude": coords[1],
                "timestamp": crime.get("timestamp", datetime.now()),
                "category": crime.get("category", "other"),
                "sector": crime.get("sector", "unknown"),
                "severity": crime.get("severity", 3),
            })

        df = pd.DataFrame(records)
        df = self._engineer_features(df, grid_resolution)

        # Aggregate to grid level for risk prediction
        grid_df = df.groupby(["grid_x", "grid_y"]).agg({
            "historical_density": "first",
            "severity_avg": "first",
            "crimes_last_7d": "first",
            "crimes_last_30d": "first",
            "hour": "mean",
            "day_of_week": lambda x: x.mode().iloc[0] if len(x) > 0 else 0,
            "month": lambda x: x.mode().iloc[0] if len(x) > 0 else 1,
            "is_weekend": "mean",
            "hour_sin": "mean",
            "hour_cos": "mean",
            "day_sin": "mean",
            "day_cos": "mean",
            "sector_encoded": "first",
            "category": lambda x: x.mode().iloc[0] if len(x) > 0 else "other",
            "longitude": "mean",
            "latitude": "mean",
        }).reset_index()

        # Target: normalized crime density (risk score 0-1)
        max_density = grid_df["historical_density"].max()
        if max_density > 0:
            grid_df["risk_score"] = grid_df["historical_density"] / max_density
        else:
            grid_df["risk_score"] = 0

        # Prepare features
        feature_cols = [c for c in self.feature_columns if c in grid_df.columns]
        X = grid_df[feature_cols].fillna(0)
        y_risk = grid_df["risk_score"]

        # Encode categories for classification
        self.label_encoder.fit(grid_df["category"])
        y_category = self.label_encoder.transform(grid_df["category"])

        # Split data
        X_train, X_test, y_risk_train, y_risk_test = train_test_split(
            X, y_risk, test_size=0.2, random_state=42
        )
        _, _, y_cat_train, y_cat_test = train_test_split(
            X, y_category, test_size=0.2, random_state=42
        )

        # Train Risk Score Model (Regression)
        self.risk_model = RandomForestRegressor(
            n_estimators=100,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        self.risk_model.fit(X_train, y_risk_train)

        risk_pred = self.risk_model.predict(X_test)
        rmse = np.sqrt(mean_squared_error(y_risk_test, risk_pred))
        print(f"📊 Risk Model RMSE: {rmse:.4f}")

        # Train Category Model (Classification)
        self.category_model = GradientBoostingClassifier(
            n_estimators=80,
            max_depth=10,
            random_state=42
        )
        self.category_model.fit(X_train, y_cat_train)

        cat_pred = self.category_model.predict(X_test)
        accuracy = accuracy_score(y_cat_test, cat_pred)
        print(f"📊 Category Model Accuracy: {accuracy:.4f}")

        self.is_trained = True

        # Save models
        os.makedirs(self.model_dir, exist_ok=True)
        joblib.dump(self.risk_model, os.path.join(self.model_dir, "risk_model.pkl"))
        joblib.dump(self.category_model, os.path.join(self.model_dir, "category_model.pkl"))
        joblib.dump(self.label_encoder, os.path.join(self.model_dir, "label_encoder.pkl"))
        print("💾 Models saved to disk")

        return True

    def load_models(self):
        """Load pre-trained models from disk."""
        try:
            risk_path = os.path.join(self.model_dir, "risk_model.pkl")
            cat_path = os.path.join(self.model_dir, "category_model.pkl")
            enc_path = os.path.join(self.model_dir, "label_encoder.pkl")

            if all(os.path.exists(p) for p in [risk_path, cat_path, enc_path]):
                self.risk_model = joblib.load(risk_path)
                self.category_model = joblib.load(cat_path)
                self.label_encoder = joblib.load(enc_path)
                self.is_trained = True
                print("✅ Models loaded from disk")
                return True
        except Exception as e:
            print(f"⚠️ Failed to load models: {e}")

        return False

    def predict(
        self,
        center_lng: float,
        center_lat: float,
        radius_deg: float = 0.05,
        grid_resolution: float = 0.01,
        hours_ahead: int = 24,
        crimes_data: list = None,
    ) -> list:
        """
        Generate risk predictions for grid cells around a center point.
        Returns list of predictions with risk scores and categories.
        """
        if not self.is_trained:
            print("⚠️ Model not trained, returning synthetic predictions")
            return self._synthetic_predictions(
                center_lng, center_lat, radius_deg, grid_resolution, hours_ahead
            )

        predictions = []
        now = datetime.utcnow()
        valid_until = now + timedelta(hours=hours_ahead)

        # Create prediction grid
        lng_range = np.arange(
            center_lng - radius_deg,
            center_lng + radius_deg,
            grid_resolution
        )
        lat_range = np.arange(
            center_lat - radius_deg,
            center_lat + radius_deg,
            grid_resolution
        )

        # Pre-compute historical stats if crimes_data provided
        hist_density = {}
        hist_severity = {}
        hist_7d = {}
        hist_30d = {}

        if crimes_data:
            for crime in crimes_data:
                coords = crime.get("location", {}).get("coordinates", [0, 0])
                gx = round(coords[0] / grid_resolution)
                gy = round(coords[1] / grid_resolution)
                key = (gx, gy)
                hist_density[key] = hist_density.get(key, 0) + 1
                sev = crime.get("severity", 3)
                if key not in hist_severity:
                    hist_severity[key] = []
                hist_severity[key].append(sev)

                ts = crime.get("timestamp", now)
                if isinstance(ts, str):
                    ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                if (now - ts).days <= 7:
                    hist_7d[key] = hist_7d.get(key, 0) + 1
                if (now - ts).days <= 30:
                    hist_30d[key] = hist_30d.get(key, 0) + 1

        target_hour = (now.hour + hours_ahead // 2) % 24
        target_dow = (now.weekday() + hours_ahead // 24) % 7

        for lng in lng_range:
            for lat in lat_range:
                gx = round(lng / grid_resolution)
                gy = round(lat / grid_resolution)
                key = (gx, gy)

                features = {
                    "hour": target_hour,
                    "day_of_week": target_dow,
                    "month": now.month,
                    "is_weekend": 1 if target_dow >= 5 else 0,
                    "grid_x": gx,
                    "grid_y": gy,
                    "historical_density": hist_density.get(key, 0),
                    "sector_encoded": 0,
                    "severity_avg": (
                        np.mean(hist_severity[key])
                        if key in hist_severity else 3.0
                    ),
                    "crimes_last_7d": hist_7d.get(key, 0),
                    "crimes_last_30d": hist_30d.get(key, 0),
                    "hour_sin": np.sin(2 * np.pi * target_hour / 24),
                    "hour_cos": np.cos(2 * np.pi * target_hour / 24),
                    "day_sin": np.sin(2 * np.pi * target_dow / 7),
                    "day_cos": np.cos(2 * np.pi * target_dow / 7),
                }

                feature_cols = [c for c in self.feature_columns if c in features]
                X_pred = pd.DataFrame([{c: features[c] for c in feature_cols}])

                risk_score = float(self.risk_model.predict(X_pred)[0])
                risk_score = max(0.0, min(1.0, risk_score))

                cat_idx = int(self.category_model.predict(X_pred)[0])
                predicted_category = self.label_encoder.inverse_transform([cat_idx])[0]

                if risk_score < 0.05:
                    continue

                half_res = grid_resolution / 2
                prediction = {
                    "grid_id": f"grid_{gx}_{gy}",
                    "center": {
                        "type": "Point",
                        "coordinates": [round(lng, 6), round(lat, 6)],
                    },
                    "boundary": {
                        "type": "Polygon",
                        "coordinates": [[
                            [lng - half_res, lat - half_res],
                            [lng + half_res, lat - half_res],
                            [lng + half_res, lat + half_res],
                            [lng - half_res, lat + half_res],
                            [lng - half_res, lat - half_res],
                        ]],
                    },
                    "risk_score": round(risk_score, 4),
                    "predicted_category": predicted_category,
                    "crime_count_predicted": max(1, int(risk_score * 10)),
                    "confidence": round(0.6 + risk_score * 0.3, 4),
                    "valid_from": now.isoformat(),
                    "valid_until": valid_until.isoformat(),
                    "model_version": "rf_v1.0",
                }
                predictions.append(prediction)

        # Sort by risk score descending
        predictions.sort(key=lambda p: p["risk_score"], reverse=True)
        return predictions

    def _synthetic_predictions(
        self,
        center_lng: float,
        center_lat: float,
        radius_deg: float,
        grid_resolution: float,
        hours_ahead: int,
    ) -> list:
        """Generate synthetic predictions when model is not trained (demo mode)."""
        predictions = []
        now = datetime.utcnow()
        valid_until = now + timedelta(hours=hours_ahead)
        categories = ["theft", "assault", "burglary", "vandalism", "robbery"]

        np.random.seed(42)
        num_hotspots = 8

        for i in range(num_hotspots):
            lng = center_lng + np.random.uniform(-radius_deg, radius_deg)
            lat = center_lat + np.random.uniform(-radius_deg, radius_deg)
            risk = np.random.uniform(0.3, 0.95)
            half_res = grid_resolution / 2

            predictions.append({
                "grid_id": f"grid_synth_{i}",
                "center": {
                    "type": "Point",
                    "coordinates": [round(lng, 6), round(lat, 6)],
                },
                "boundary": {
                    "type": "Polygon",
                    "coordinates": [[
                        [lng - half_res, lat - half_res],
                        [lng + half_res, lat - half_res],
                        [lng + half_res, lat + half_res],
                        [lng - half_res, lat + half_res],
                        [lng - half_res, lat - half_res],
                    ]],
                },
                "risk_score": round(risk, 4),
                "predicted_category": np.random.choice(categories),
                "crime_count_predicted": max(1, int(risk * 10)),
                "confidence": round(0.5 + risk * 0.3, 4),
                "valid_from": now.isoformat(),
                "valid_until": valid_until.isoformat(),
                "model_version": "synthetic_demo",
            })

        predictions.sort(key=lambda p: p["risk_score"], reverse=True)
        return predictions


# Singleton instance
prediction_model = CrimePredictionModel()
