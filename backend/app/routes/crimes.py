"""Crime data CRUD and geospatial query endpoints."""

import uuid
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Query, HTTPException
from app.database import get_database
from app.schemas import CrimeCreate, CrimeResponse

router = APIRouter(prefix="/api/crimes", tags=["Crimes"])


@router.post("/", response_model=dict)
async def create_crime(crime: CrimeCreate):
    """Create a new crime record with GeoJSON location."""
    db = get_database()
    ts = crime.timestamp or datetime.utcnow()

    doc = {
        "crime_id": str(uuid.uuid4()),
        "category": crime.category.value,
        "description": crime.description,
        "location": {
            "type": "Point",
            "coordinates": [crime.longitude, crime.latitude],
        },
        "address": crime.address,
        "sector": crime.sector,
        "timestamp": ts,
        "hour_of_day": ts.hour,
        "day_of_week": ts.weekday(),
        "severity": crime.severity,
        "status": "reported",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    result = await db.crimes.insert_one(doc)
    return {"id": str(result.inserted_id), "crime_id": doc["crime_id"], "status": "created"}


@router.get("/")
async def get_crimes(
    category: Optional[str] = None,
    sector: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    severity_min: Optional[int] = None,
    severity_max: Optional[int] = None,
    longitude: Optional[float] = None,
    latitude: Optional[float] = None,
    radius_km: Optional[float] = 5.0,
    limit: int = Query(default=500, le=5000),
    skip: int = 0,
):
    """Fetch crimes with filtering, geospatial, and pagination support."""
    db = get_database()
    query = {}

    if category:
        query["category"] = category
    if sector:
        query["sector"] = sector
    if severity_min or severity_max:
        query["severity"] = {}
        if severity_min:
            query["severity"]["$gte"] = severity_min
        if severity_max:
            query["severity"]["$lte"] = severity_max

    if start_date or end_date:
        query["timestamp"] = {}
        if start_date:
            query["timestamp"]["$gte"] = datetime.fromisoformat(start_date)
        if end_date:
            query["timestamp"]["$lte"] = datetime.fromisoformat(end_date)

    # Geospatial query
    if longitude is not None and latitude is not None:
        query["location"] = {
            "$nearSphere": {
                "$geometry": {
                    "type": "Point",
                    "coordinates": [longitude, latitude],
                },
                "$maxDistance": radius_km * 1000,  # Convert km to meters
            }
        }

    cursor = db.crimes.find(query).sort("timestamp", -1).skip(skip).limit(limit)
    crimes = await cursor.to_list(length=limit)

    # Convert ObjectId to string
    for crime in crimes:
        crime["_id"] = str(crime["_id"])

    return {"crimes": crimes, "count": len(crimes)}


@router.get("/heatmap")
async def get_heatmap_data(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    sector: Optional[str] = None,
    severity_min: Optional[int] = None,
    severity_max: Optional[int] = None,
):
    """Get lightweight coordinate data for heatmap rendering."""
    db = get_database()
    query = {}

    if category:
        query["category"] = category
    if sector:
        query["sector"] = sector
    if severity_min or severity_max:
        query["severity"] = {}
        if severity_min:
            query["severity"]["$gte"] = severity_min
        if severity_max:
            query["severity"]["$lte"] = severity_max
    if start_date or end_date:
        query["timestamp"] = {}
        if start_date:
            query["timestamp"]["$gte"] = datetime.fromisoformat(start_date)
        if end_date:
            query["timestamp"]["$lte"] = datetime.fromisoformat(end_date)

    cursor = db.crimes.find(
        query,
        {"location.coordinates": 1, "severity": 1, "category": 1, "_id": 0},
    ).limit(10000)

    crimes = await cursor.to_list(length=10000)

    points = []
    for c in crimes:
        coords = c.get("location", {}).get("coordinates", [])
        if len(coords) >= 2:
            points.append({
                "lat": coords[1],
                "lng": coords[0],
                "intensity": c.get("severity", 3) / 5.0,
                "category": c.get("category", "other"),
            })

    return {"points": points, "count": len(points)}


@router.get("/sectors")
async def get_sectors():
    """Get list of all sectors with crime counts."""
    db = get_database()
    pipeline = [
        {"$group": {
            "_id": "$sector",
            "count": {"$sum": 1},
            "avg_severity": {"$avg": "$severity"},
        }},
        {"$sort": {"count": -1}},
    ]
    sectors = await db.crimes.aggregate(pipeline).to_list(length=50)
    return {"sectors": [
        {"name": s["_id"], "count": s["count"], "avg_severity": round(s["avg_severity"], 2)}
        for s in sectors if s["_id"]
    ]}


@router.get("/stats")
async def get_crime_stats():
    """Get dashboard overview statistics."""
    db = get_database()
    now = datetime.utcnow()

    total = await db.crimes.count_documents({})
    last_24h = await db.crimes.count_documents(
        {"timestamp": {"$gte": now - timedelta(hours=24)}}
    )
    last_7d = await db.crimes.count_documents(
        {"timestamp": {"$gte": now - timedelta(days=7)}}
    )
    prev_7d = await db.crimes.count_documents({
        "timestamp": {
            "$gte": now - timedelta(days=14),
            "$lt": now - timedelta(days=7),
        }
    })

    # Trend calculation
    if prev_7d > 0:
        trend_pct = ((last_7d - prev_7d) / prev_7d) * 100
    else:
        trend_pct = 0

    trend_dir = "up" if trend_pct > 5 else ("down" if trend_pct < -5 else "stable")

    # Top category
    cat_pipeline = [
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 1},
    ]
    top_cat = await db.crimes.aggregate(cat_pipeline).to_list(length=1)
    top_crime = top_cat[0]["_id"] if top_cat else "N/A"

    # Average severity
    sev_pipeline = [
        {"$group": {"_id": None, "avg": {"$avg": "$severity"}}},
    ]
    avg_sev = await db.crimes.aggregate(sev_pipeline).to_list(length=1)
    avg_severity = round(avg_sev[0]["avg"], 2) if avg_sev else 0

    # Active predictions
    active_preds = await db.predictions.count_documents(
        {"valid_until": {"$gte": now}}
    )
    high_risk = await db.predictions.count_documents(
        {"valid_until": {"$gte": now}, "risk_score": {"$gte": 0.7}}
    )

    return {
        "total_crimes": total,
        "crimes_last_24h": last_24h,
        "crimes_last_7d": last_7d,
        "avg_severity": avg_severity,
        "top_crime_type": top_crime,
        "trend_direction": trend_dir,
        "trend_percentage": round(trend_pct, 1),
        "active_predictions": active_preds,
        "high_risk_zones": high_risk,
    }
