import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.models.prediction_model import prediction_model
from datetime import datetime

async def add_6_zones():
    client = AsyncIOMotorClient('mongodb://localhost:27017')
    db = client['crime_prediction']
    await db.predictions.drop()
    predictions = prediction_model._synthetic_predictions(73.8567, 18.5204, 0.05, 0.01, 24)
    # Take top 6
    top_6 = predictions[:6]
    for p in top_6:
        p["created_at"] = datetime.utcnow()
        if isinstance(p["valid_from"], str):
            p["valid_from"] = datetime.fromisoformat(p["valid_from"].replace("Z", "+00:00"))
        if isinstance(p["valid_until"], str):
            p["valid_until"] = datetime.fromisoformat(p["valid_until"].replace("Z", "+00:00"))
    await db.predictions.insert_many(top_6)
    print("Inserted 6 risk zones")
    client.close()

if __name__ == '__main__':
    asyncio.run(add_6_zones())
