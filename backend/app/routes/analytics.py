"""Analytics API — trends, distributions, and time-series data."""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Query
from app.database import get_database

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/trends")
async def get_crime_trends(
    days: int = Query(default=30, ge=1, le=365),
    category: Optional[str] = None,
    sector: Optional[str] = None,
):
    """Get daily crime count trend data."""
    db = get_database()
    now = datetime.utcnow()
    start = now - timedelta(days=days)

    match_stage = {"timestamp": {"$gte": start}}
    if category:
        match_stage["category"] = category
    if sector:
        match_stage["sector"] = sector

    pipeline = [
        {"$match": match_stage},
        {"$group": {
            "_id": {
                "year": {"$year": "$timestamp"},
                "month": {"$month": "$timestamp"},
                "day": {"$dayOfMonth": "$timestamp"},
            },
            "count": {"$sum": 1},
            "avg_severity": {"$avg": "$severity"},
        }},
        {"$sort": {"_id.year": 1, "_id.month": 1, "_id.day": 1}},
    ]

    results = await db.crimes.aggregate(pipeline).to_list(length=365)

    trend_data = []
    for r in results:
        date_str = f"{r['_id']['year']}-{r['_id']['month']:02d}-{r['_id']['day']:02d}"
        trend_data.append({
            "date": date_str,
            "count": r["count"],
            "avg_severity": round(r["avg_severity"], 2),
        })

    return {"trend_data": trend_data, "days": days}


@router.get("/categories")
async def get_category_distribution(
    days: int = Query(default=30, ge=1, le=365),
    sector: Optional[str] = None,
):
    """Get crime category distribution."""
    db = get_database()
    now = datetime.utcnow()
    start = now - timedelta(days=days)

    match_stage = {"timestamp": {"$gte": start}}
    if sector:
        match_stage["sector"] = sector

    pipeline = [
        {"$match": match_stage},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]

    results = await db.crimes.aggregate(pipeline).to_list(length=20)
    return {"categories": [
        {"category": r["_id"], "count": r["count"]} for r in results
    ]}


@router.get("/hourly")
async def get_hourly_distribution(
    days: int = Query(default=7, ge=1, le=365),
    category: Optional[str] = None,
    sector: Optional[str] = None,
):
    """Get crime distribution by hour of day."""
    db = get_database()
    now = datetime.utcnow()
    start = now - timedelta(days=days)

    match_stage = {"timestamp": {"$gte": start}}
    if category:
        match_stage["category"] = category
    if sector:
        match_stage["sector"] = sector

    pipeline = [
        {"$match": match_stage},
        {"$group": {"_id": "$hour_of_day", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]

    results = await db.crimes.aggregate(pipeline).to_list(length=24)

    # Fill in all 24 hours
    hourly_map = {r["_id"]: r["count"] for r in results}
    hourly = [{"hour": h, "count": hourly_map.get(h, 0)} for h in range(24)]

    return {"hourly": hourly}


@router.get("/severity")
async def get_severity_distribution(
    days: int = Query(default=30, ge=1, le=365),
):
    """Get crime distribution by severity level."""
    db = get_database()
    now = datetime.utcnow()
    start = now - timedelta(days=days)

    pipeline = [
        {"$match": {"timestamp": {"$gte": start}}},
        {"$group": {"_id": "$severity", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]

    results = await db.crimes.aggregate(pipeline).to_list(length=10)
    return {"severity": [
        {"level": r["_id"], "count": r["count"]} for r in results
    ]}


@router.get("/full")
async def get_full_analytics(
    days: int = Query(default=30, ge=1, le=365),
    sector: Optional[str] = None,
):
    """Get complete analytics data in one call (for dashboard)."""
    db = get_database()
    now = datetime.utcnow()
    start = now - timedelta(days=days)

    match_stage = {"timestamp": {"$gte": start}}
    if sector:
        match_stage["sector"] = sector

    # Total and recent counts
    total = await db.crimes.count_documents(match_stage)
    last_24h = await db.crimes.count_documents(
        {**match_stage, "timestamp": {"$gte": now - timedelta(hours=24)}}
    )

    # Category distribution
    cat_pipeline = [
        {"$match": match_stage},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    categories = await db.crimes.aggregate(cat_pipeline).to_list(length=20)

    # Hourly distribution
    hourly_pipeline = [
        {"$match": match_stage},
        {"$group": {"_id": "$hour_of_day", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
    hourly_raw = await db.crimes.aggregate(hourly_pipeline).to_list(length=24)
    hourly_map = {r["_id"]: r["count"] for r in hourly_raw}
    hourly = [{"hour": h, "count": hourly_map.get(h, 0)} for h in range(24)]

    # Daily trend
    trend_pipeline = [
        {"$match": match_stage},
        {"$group": {
            "_id": {
                "year": {"$year": "$timestamp"},
                "month": {"$month": "$timestamp"},
                "day": {"$dayOfMonth": "$timestamp"},
            },
            "count": {"$sum": 1},
        }},
        {"$sort": {"_id.year": 1, "_id.month": 1, "_id.day": 1}},
    ]
    trend_raw = await db.crimes.aggregate(trend_pipeline).to_list(length=365)
    trend_data = [
        {
            "date": f"{r['_id']['year']}-{r['_id']['month']:02d}-{r['_id']['day']:02d}",
            "count": r["count"],
        }
        for r in trend_raw
    ]

    # Sector stats
    sector_pipeline = [
        {"$match": match_stage},
        {"$group": {
            "_id": "$sector",
            "count": {"$sum": 1},
            "avg_severity": {"$avg": "$severity"},
        }},
        {"$sort": {"count": -1}},
    ]
    sector_stats = await db.crimes.aggregate(sector_pipeline).to_list(length=50)

    return {
        "total_crimes": total,
        "crimes_last_24h": last_24h,
        "category_distribution": [
            {"category": c["_id"], "count": c["count"]} for c in categories
        ],
        "hourly_distribution": hourly,
        "trend_data": trend_data,
        "sector_stats": [
            {
                "sector": s["_id"],
                "count": s["count"],
                "avg_severity": round(s["avg_severity"], 2),
            }
            for s in sector_stats if s["_id"]
        ],
    }
