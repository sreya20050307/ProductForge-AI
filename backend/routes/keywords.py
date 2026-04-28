from fastapi import APIRouter, Depends
from ..services.llm_service import llm_service
from ..prompts import keywords_prompt
import json

router = APIRouter()

@router.post("/suggest-keywords")
async def suggest_keywords(product_name: str, category: str, features: list):
    system_prompt = keywords_prompt.get_keywords_system_prompt()
    user_prompt = keywords_prompt.get_keywords_user_prompt(product_name, category, features)
    
    result_raw = await llm_service.generate_text(system_prompt, user_prompt, response_format="json")
    
    try:
        keywords = json.loads(result_raw)
        return keywords
    except:
        return {"keywords": ["premium", "quality", "new arrival"]}
