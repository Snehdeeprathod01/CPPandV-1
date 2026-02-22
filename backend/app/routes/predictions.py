"""Prediction API — trains the ML model and generates risk zone predictions."""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Query
from app.database import get_database
from app.models.prediction_model import prediction_model

router = APIRouter(prefix="/api/predictions", tags=["Predictions"])


@router.post("/train")
async def train_model():
    """Train the prediction model using all historical crime data."""
    db = get_database()
    crimes = await db.crimes.find({}).to_list(length=50000)

    if not crimes:
        return {"status": "error", "message": "No crime data available for training"}

    success = prediction_model.train(crimes)

    return {
        "status": "success" if success else "failed",
        "records_used": len(crimes),
        "model_trained": success,
    }


@router.get("/generate")
async def generate_predictions(
    hours_ahead: int = Query(default=24, ge=1, le=72),
    center_lng: float = Query(default=73.8567),  # Default: Pune, Maharashtra
    center_lat: float = Query(default=18.5204),
    radius_deg: float = Query(default=0.05),
    grid_resolution: float = Query(default=0.01),
):
    """Generate crime risk predictions for a given area and time horizon."""
    db = get_database()

    # Load models if not already loaded
    if not prediction_model.is_trained:
        prediction_model.load_models()

    # Fetch recent crime data for feature computation
    now = datetime.utcnow()
    recent_crimes = await db.crimes.find(
        {"timestamp": {"$gte": now - timedelta(days=60)}}
    ).to_list(length=10000)

    # Generate predictions
    predictions = prediction_model.predict(
        center_lng=center_lng,
        center_lat=center_lat,
        radius_deg=radius_deg,
        grid_resolution=grid_resolution,
        hours_ahead=hours_ahead,
        crimes_data=recent_crimes,
    )

    # Store predictions in database
    if predictions:
        # Clear old predictions
        try:
            await db.predictions.delete_many({})
        except Exception:
            pass

        # Prepare predictions for DB insert (deep copy to avoid mutating originals)
        import copy
        db_predictions = copy.deepcopy(predictions)
        for pred in db_predictions:
            pred["created_at"] = datetime.utcnow()
            pred["valid_from"] = datetime.fromisoformat(pred["valid_from"])
            pred["valid_until"] = datetime.fromisoformat(pred["valid_until"])

        try:
            await db.predictions.insert_many(db_predictions)
        except Exception as e:
            print(f"Warning: Failed to store predictions in DB: {e}")

    return {
        "status": "success",
        "predictions_count": len(predictions),
        "hours_ahead": hours_ahead,
        "model_trained": prediction_model.is_trained,
        "predictions": predictions[:50],  # Return top 50 (clean, no _id)
    }


@router.get("/active")
async def get_active_predictions(
    min_risk: float = Query(default=0.0, ge=0.0, le=1.0),
):
    """Get all currently active predictions."""
    db = get_database()
    now = datetime.utcnow()

    query = {"valid_until": {"$gte": now}}
    if min_risk > 0:
        query["risk_score"] = {"$gte": min_risk}

    cursor = db.predictions.find(query).sort("risk_score", -1).limit(200)
    predictions = await cursor.to_list(length=200)

    for p in predictions:
        p["_id"] = str(p["_id"])

    return {"predictions": predictions, "count": len(predictions)}


@router.get("/zones")
async def get_risk_zones():
    """Get risk zones formatted for map polygon rendering."""
    db = get_database()
    now = datetime.utcnow()

    cursor = db.predictions.find(
        {"valid_until": {"$gte": now}, "risk_score": {"$gte": 0.1}},
        {
            "boundary": 1,
            "center": 1,
            "risk_score": 1,
            "predicted_category": 1,
            "grid_id": 1,
            "confidence": 1,
            "crime_count_predicted": 1,
            "_id": 0,
        },
    ).sort("risk_score", -1).limit(100)

    zones = await cursor.to_list(length=100)
    return {"zones": zones, "count": len(zones)}
