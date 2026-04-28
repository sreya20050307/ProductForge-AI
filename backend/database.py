from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "productforge_db")

client = AsyncIOMotorClient(MONGODB_URL)
db = client[DATABASE_NAME]

async def init_db():
    # Create indexes
    await db.users.create_index("email", unique=True)
    print("Database initialized with indexes.")

async def get_db():
    return db
