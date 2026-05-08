"""
Seed script to populate MongoDB with realistic synthetic crime data.
Generates ~2000 crime records across multiple sectors over the past 90 days
centered around Pune, Maharashtra, India.

Usage: python seed_data.py
"""

import asyncio
import random
import uuid
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient
from app.models.prediction_model import prediction_model

# ── Configuration ────────────────────────────────────────────────────
MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "crime_prediction"
NUM_RECORDS = 2000
DAYS_BACK = 90

# Center coordinate (Pune, Maharashtra, India)
CENTER_LNG = 73.8567
CENTER_LAT = 18.5204
SPREAD = 0.08  # ~8.8 km spread across Pune

# ── Data templates ───────────────────────────────────────────────────
SECTORS = [
    "Shivajinagar", "Kothrud", "Hinjewadi", "Deccan",
    "Hadapsar", "Viman Nagar", "Kharadi", "Wakad",
]

CATEGORIES = {
    "theft": {"weight": 0.25, "severity_range": (1, 4), "peak_hours": [12, 13, 14, 17, 18, 19]},
    "assault": {"weight": 0.15, "severity_range": (3, 5), "peak_hours": [21, 22, 23, 0, 1, 2]},
    "burglary": {"weight": 0.15, "severity_range": (2, 5), "peak_hours": [1, 2, 3, 4, 14, 15]},
    "vandalism": {"weight": 0.12, "severity_range": (1, 3), "peak_hours": [20, 21, 22, 23, 0]},
    "robbery": {"weight": 0.10, "severity_range": (3, 5), "peak_hours": [19, 20, 21, 22, 23]},
    "fraud": {"weight": 0.10, "severity_range": (1, 4), "peak_hours": [9, 10, 11, 14, 15, 16]},
    "drug_offense": {"weight": 0.08, "severity_range": (2, 4), "peak_hours": [18, 19, 20, 21, 22, 23]},
    "homicide": {"weight": 0.02, "severity_range": (5, 5), "peak_hours": [22, 23, 0, 1, 2, 3]},
    "other": {"weight": 0.03, "severity_range": (1, 3), "peak_hours": list(range(24))},
}

DESCRIPTIONS = {
    "theft": [
        "Mobile phone snatched near bus stand",
        "Pickpocketing reported on PMPML bus",
        "Two-wheeler stolen from parking area",
        "Laptop stolen from co-working space",
        "Chain snatching incident on road",
    ],
    "assault": [
        "Physical altercation near chowk",
        "Domestic dispute turned violent",
        "Assault reported outside restaurant",
        "Road rage incident on highway",
        "Group fight in residential area",
    ],
    "burglary": [
        "Residential flat break-in reported",
        "Shop burglary in market area",
        "Forced entry through main door",
        "Society flat burglarized during daytime",
        "Godown break-in reported",
    ],
    "vandalism": [
        "Public property damaged near chowk",
        "Vehicle windows smashed in parking",
        "Park bench destroyed in garden",
        "Property damage near school premises",
        "Street lights vandalized",
    ],
    "robbery": [
        "Armed robbery at kirana store",
        "Mugging reported near railway station",
        "Bank robbery attempted in branch",
        "ATM loot attempt reported",
        "Gold shop robbery reported",
    ],
    "fraud": [
        "Aadhaar-linked identity theft reported",
        "UPI fraud case registered",
        "Insurance fraud investigation opened",
        "Online scam victim filed complaint",
        "Cheque forgery case reported",
    ],
    "drug_offense": [
        "Drug possession arrest near college",
        "Narcotics seized in raid",
        "Suspicious drug activity reported",
        "Contraband substance found",
        "Drug peddling ring busted",
    ],
    "homicide": [
        "Homicide investigation opened",
        "Fatal assault reported",
    ],
    "other": [
        "Disorderly conduct reported",
        "Noise complaint filed by residents",
        "Trespassing incident in society",
    ],
}

# Create sector-specific hotspots (some sectors are more crime-prone)
SECTOR_HOTSPOTS = {
    "Shivajinagar":  {"offset_lng": -0.01, "offset_lat": 0.01, "weight": 1.5},  # Central, high activity
    "Kothrud":       {"offset_lng": -0.03, "offset_lat": 0.005, "weight": 0.8},
    "Hinjewadi":     {"offset_lng": -0.06, "offset_lat": 0.03, "weight": 1.2},  # IT hub
    "Deccan":        {"offset_lng": -0.015, "offset_lat": 0.005, "weight": 1.8}, # Commercial hub, high crime
    "Hadapsar":      {"offset_lng": 0.03, "offset_lat": -0.02, "weight": 1.3},
    "Viman Nagar":   {"offset_lng": 0.02, "offset_lat": 0.02, "weight": 1.0},
    "Kharadi":       {"offset_lng": 0.04, "offset_lat": 0.01, "weight": 0.7},
    "Wakad":         {"offset_lng": -0.05, "offset_lat": 0.035, "weight": 0.9},
}

ADDRESSES = [
    "MG Road", "FC Road", "JM Road", "Laxmi Road",
    "Tilak Road", "Karve Road", "Senapati Bapat Road", "Baner Road",
    "Sinhagad Road", "Nagar Road", "Solapur Highway", "Pune-Mumbai Expressway",
    "Law College Road", "Paud Road", "Aundh Road",
]


def generate_crime_record(index: int) -> dict:
    """Generate a single realistic crime record."""
    now = datetime.utcnow()

    # Weighted category selection
    cats = list(CATEGORIES.keys())
    weights = [CATEGORIES[c]["weight"] for c in cats]
    category = random.choices(cats, weights=weights, k=1)[0]
    cat_info = CATEGORIES[category]

    # Weighted sector selection (some sectors have more crime)
    sector_names = list(SECTOR_HOTSPOTS.keys())
    sector_weights = [SECTOR_HOTSPOTS[s]["weight"] for s in sector_names]
    sector = random.choices(sector_names, weights=sector_weights, k=1)[0]
    hotspot = SECTOR_HOTSPOTS[sector]

    # Time: bias towards peak hours for this crime type
    days_ago = random.randint(0, DAYS_BACK)
    if random.random() < 0.7:
        hour = random.choice(cat_info["peak_hours"])
    else:
        hour = random.randint(0, 23)
    minute = random.randint(0, 59)

    timestamp = now - timedelta(
        days=days_ago, hours=random.randint(0, 23) - hour, minutes=minute
    )
    timestamp = timestamp.replace(hour=hour, minute=minute)

    # Location: clustered around sector hotspot
    lng = CENTER_LNG + hotspot["offset_lng"] + random.gauss(0, 0.008)
    lat = CENTER_LAT + hotspot["offset_lat"] + random.gauss(0, 0.008)

    # Severity
    sev_min, sev_max = cat_info["severity_range"]
    severity = random.randint(sev_min, sev_max)

    return {
        "crime_id": str(uuid.uuid4()),
        "category": category,
        "description": random.choice(DESCRIPTIONS.get(category, ["Incident reported"])),
        "location": {
            "type": "Point",
            "coordinates": [round(lng, 6), round(lat, 6)],
        },
        "address": f"{random.choice(ADDRESSES)}, {sector}",
        "sector": sector,
        "timestamp": timestamp,
        "hour_of_day": hour,
        "day_of_week": timestamp.weekday(),
        "severity": severity,
        "status": random.choices(
            ["reported", "investigating", "resolved"],
            weights=[0.3, 0.3, 0.4], k=1
        )[0],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


async def seed():
    """Seed the database with synthetic crime data."""
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]

    # Clear existing data
    await db.crimes.drop()
    await db.predictions.drop()
    await db.chat_logs.drop()
    print("[CLEAR] Cleared existing collections")

    # Create indexes
    await db.crimes.create_index([("location", "2dsphere")])
    await db.crimes.create_index([("sector", 1), ("category", 1), ("timestamp", -1)])
    await db.crimes.create_index([("timestamp", -1)])
    await db.predictions.create_index([("center", "2dsphere")])
    await db.predictions.create_index([("boundary", "2dsphere")])
    print("[INDEX] Created indexes")

    # Generate records
    print(f"[GENERATE] Generating {NUM_RECORDS} crime records...")
    records = [generate_crime_record(i) for i in range(NUM_RECORDS)]

    # Batch insert
    batch_size = 500
    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        await db.crimes.insert_many(batch)
        print(f"   Inserted {min(i + batch_size, len(records))}/{NUM_RECORDS}")

    # Print summary
    total = await db.crimes.count_documents({})
    print(f"\n[SUCCESS] Seeded {total} crime records")

    # Category breakdown
    pipeline = [
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    cats = await db.crimes.aggregate(pipeline).to_list(length=20)
    print("\n[STATS] Category Distribution:")
    for c in cats:
        print(f"   {c['_id']:15s}: {c['count']}")

    # Sector breakdown
    sector_pipeline = [
        {"$group": {"_id": "$sector", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    sectors = await db.crimes.aggregate(sector_pipeline).to_list(length=20)
    print("\n[STATS] Sector Distribution:")
    for s in sectors:
        print(f"   {s['_id']:15s}: {s['count']}")

    print("\n[GENERATE] Generating 6 synthetic risk zones...")
    predictions = prediction_model._synthetic_predictions(CENTER_LNG, CENTER_LAT, SPREAD, 0.01, 24)
    top_6 = predictions[:6]
    for p in top_6:
        p["created_at"] = datetime.utcnow()
        if isinstance(p["valid_from"], str):
            p["valid_from"] = datetime.fromisoformat(p["valid_from"].replace("Z", "+00:00"))
        if isinstance(p["valid_until"], str):
            p["valid_until"] = datetime.fromisoformat(p["valid_until"].replace("Z", "+00:00"))
    if top_6:
        await db.predictions.insert_many(top_6)
    print(f"[SUCCESS] Seeded {len(top_6)} risk zones")

    client.close()
    print("\n[DONE] Seed complete!")


if __name__ == "__main__":
    asyncio.run(seed())
