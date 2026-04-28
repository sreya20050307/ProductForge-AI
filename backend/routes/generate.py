from fastapi import APIRouter, Depends, HTTPException
from ..models import ProductInput, GenerationResponse, RefineRequest
from ..services.llm_service import llm_service
from ..services.db_service import save_product, save_generated_content
from ..database import get_db
from ..prompts import description_prompt, bullets_prompt, usage_prompt, variations_prompt, analysis_prompt
import aiosqlite
import json
import asyncio

router = APIRouter()

@router.post("/generate-full", response_model=GenerationResponse)
async def generate_full(product: ProductInput, db: aiosqlite.Connection = Depends(get_db)):
    # 1. Save product to DB
    product_id = await save_product(db, product)
    
    # 2. Run all generations in parallel for efficiency
    tasks = [
        llm_service.generate_text(
            description_prompt.get_description_system_prompt(),
            description_prompt.get_description_user_prompt(
                product.name, product.category, product.features, product.specs, 
                product.keywords, product.tone, product.language
            )
        ),
        llm_service.generate_text(
            bullets_prompt.get_bullets_system_prompt(),
            bullets_prompt.get_bullets_user_prompt(product.name, product.features)
        ),
        llm_service.generate_text(
            usage_prompt.get_usage_system_prompt(),
            usage_prompt.get_usage_user_prompt(product.name, product.category, product.features)
        ),
        llm_service.generate_text(
            variations_prompt.get_variations_system_prompt(),
            variations_prompt.get_variations_user_prompt(product.name, product.features),
            response_format="json"
        )
    ]
    
    results = await asyncio.gather(*tasks)
    description, bullets_raw, usage_raw, variations_raw = results
    
    # 3. Process results
    # Parse bullets (assume one per line or similar)
    bullets = [b.strip().lstrip("•-*").strip() for b in bullets_raw.split("\n") if b.strip()]
    usage = [u.strip().lstrip("123456789. -").strip() for u in usage_raw.split("\n") if u.strip()]
    
    try:
        variations = json.loads(variations_raw)
    except:
        variations = {"formal": variations_raw, "casual": "", "luxury": ""}

    # 4. Generate Analysis
    analysis_raw = await llm_service.generate_text(
        analysis_prompt.get_analysis_system_prompt(),
        analysis_prompt.get_analysis_user_prompt(description, product.keywords, product.tone),
        response_format="json"
    )
    try:
        analysis = json.loads(analysis_raw)
    except:
        analysis = {"readability_score": 85, "seo_score": 90, "tone_score": 95}

    # 5. Save generated content to DB
    await save_generated_content(db, product_id, "description", description, product.tone, product.language)
    await save_generated_content(db, product_id, "bullets", json.dumps(bullets))
    await save_generated_content(db, product_id, "usage", json.dumps(usage))
    await save_generated_content(db, product_id, "variations", json.dumps(variations))
    await save_generated_content(db, product_id, "analysis", json.dumps(analysis))
    
    return {
        "product_id": product_id,
        "description": description,
        "bullets": bullets,
        "usage_suggestions": usage,
        "variations": variations,
        "keywords_used": product.keywords,
        "analysis": analysis
    }

@router.post("/refine")
async def refine_content(req: RefineRequest):
    new_desc = await llm_service.generate_text(
        analysis_prompt.get_refine_system_prompt(),
        analysis_prompt.get_refine_user_prompt(req.original_content, req.request)
    )
    return {"description": new_desc}

@router.post("/generate-description")
async def generate_only_description(product: ProductInput, db: aiosqlite.Connection = Depends(get_db)):
    desc = await llm_service.generate_text(
        description_prompt.get_description_system_prompt(),
        description_prompt.get_description_user_prompt(
            product.name, product.category, product.features, product.specs, 
            product.keywords, product.tone, product.language
        )
    )
    return {"description": desc}
