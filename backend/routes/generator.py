from fastapi import APIRouter, Depends, HTTPException
from backend.auth import get_current_user
from backend.services import openai_service
from backend.database import get_db
from backend.models import ProductInput, GenerationResponse
from motor.motor_asyncio import AsyncIOMotorDatabase
import json
from datetime import datetime
import asyncio

router = APIRouter(prefix="/api/generate", tags=["Generator"])

@router.post("/full", response_model=GenerationResponse)
async def generate_all(product: ProductInput, current_user: dict = Depends(get_current_user), db: AsyncIOMotorDatabase = Depends(get_db)):
    try:
        # 1. Generate core content
        description = await openai_service.generate_seo_description(
            product.name, product.category, product.features, product.keywords
        )
        
        # Now run the rest in parallel
        results = await asyncio.gather(
            openai_service.generate_feature_bullets(product.name, product.features),
            openai_service.generate_usage_suggestions(product.name, product.category),
            openai_service.generate_tone_variations(description),
            openai_service.perform_analysis(description)
        )
        
        bullets, usage, variations, analysis = results

        # 2. Save to MongoDB
        product_doc = {
            "user_id": current_user["id"],
            "name": product.name,
            "category": product.category,
            "features": product.features,
            "specs": product.specs,
            "keywords": product.keywords,
            "tone": product.tone,
            "created_at": datetime.utcnow(),
            "generated_content": {
                "description": description,
                "bullets": bullets,
                "usage": usage,
                "variations": variations,
                "analysis": analysis
            }
        }
        
        result = await db.products.insert_one(product_doc)
        product_id_str = str(result.inserted_id)

        return {
            "product_id": 0, # Placeholder for legacy script compatibility or update script
            "description": description,
            "bullets": bullets,
            "usage_suggestions": usage,
            "variations": variations,
            "keywords_used": product.keywords,
            "analysis": analysis,
            "mongo_id": product_id_str
        }
    except Exception as e:
        print(f"Generation Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/refine")
async def refine_content(req: dict, current_user: dict = Depends(get_current_user)):
    # Simple refinement
    prompt = f"Original: {req['original_content']}\nRequest: {req['request']}\nRewrite the content based on the request."
    new_content = await openai_service.smart_generate(prompt)
    return {"description": new_content}
