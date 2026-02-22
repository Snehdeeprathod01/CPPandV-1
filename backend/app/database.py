"""MongoDB connection and collection management with Motor async driver."""

from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client: AsyncIOMotorClient = None
db = None


async def connect_to_mongo():
    """Initialize MongoDB connection and create indexes."""
    global client, db
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]

    # Create 2dsphere indexes for geospatial queries
    await db.crimes.create_index([("location", "2dsphere")])
    await db.crimes.create_index([("sector", 1), ("category", 1), ("timestamp", -1)])
    await db.crimes.create_index([("timestamp", -1)])

    await db.predictions.create_index([("center", "2dsphere")])
    await db.predictions.create_index([("boundary", "2dsphere")])
    await db.predictions.create_index([("valid_until", 1)])
    await db.predictions.create_index([("grid_id", 1)])

    await db.chat_logs.create_index([("timestamp", -1)])

    print("[OK] Connected to MongoDB and indexes created")


async def close_mongo_connection():
    """Close MongoDB connection."""
    global client
    if client:
        client.close()
        print("[CLOSE] MongoDB connection closed")


def get_database():
    """Return the database instance."""
    return db
