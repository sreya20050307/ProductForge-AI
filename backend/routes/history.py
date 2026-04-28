from fastapi import APIRouter, Depends, HTTPException
from backend.auth import get_current_user
from backend.database import get_db
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
import json

router = APIRouter(prefix="/api/history", tags=["History"])

@router.get("/")
async def get_history(current_user: dict = Depends(get_current_user), db: AsyncIOMotorDatabase = Depends(get_db)):
    cursor = db.products.find({"user_id": current_user["id"]}).sort("created_at", -1)
    rows = await cursor.to_list(length=100)
    
    # Convert ObjectIds and extract required fields for the list view
    results = []
    for row in rows:
        results.append({
            "id": str(row["_id"]),
            "name": row["name"],
            "category": row["category"],
            "created_at": row["created_at"].isoformat()
        })
    return results

@router.get("/{product_id}")
async def get_history_detail(product_id: str, current_user: dict = Depends(get_current_user), db: AsyncIOMotorDatabase = Depends(get_db)):
    try:
        obj_id = ObjectId(product_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ID format")

    product = await db.products.find_one({"_id": obj_id, "user_id": current_user["id"]})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Format for the frontend script.js expectation
    # script.js expects a "content" array of {type, content}
    gc = product.get("generated_content", {})
    content_list = []
    for key, value in gc.items():
        # Ensure variations, bullets, etc are stringified if they were saved as objects
        content_str = json.dumps(value) if isinstance(value, (dict, list)) else str(value)
        content_list.append({"type": key, "content": content_str})

    result = {
        "id": str(product["_id"]),
        "name": product["name"],
        "category": product["category"],
        "content": content_list
    }
    return result

@router.delete("/{product_id}")
async def delete_history(product_id: str, current_user: dict = Depends(get_current_user), db: AsyncIOMotorDatabase = Depends(get_db)):
    try:
        obj_id = ObjectId(product_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ID format")

    await db.products.delete_one({"_id": obj_id, "user_id": current_user["id"]})
    return {"message": "Deleted successfully"}
