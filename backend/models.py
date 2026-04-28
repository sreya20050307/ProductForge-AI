from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class ProductInput(BaseModel):
    name: str = Field(..., example="X-100 Ultra Wireless Headphones")
    category: str = Field(..., example="Electronics")
    features: List[str] = Field(..., example=["Active Noise Cancelling", "40-hour battery life", "Bluetooth 5.2"])
    specs: Dict[str, str] = Field(default_factory=dict, example={"Weight": "250g", "Driver": "40mm Dynamic"})
    keywords: List[str] = Field(default_factory=list, example=["wireless", "noise cancelling", "premium sound"])
    tone: str = Field(default="formal", example="luxury")
    language: str = Field(default="English")

class GenerationResponse(BaseModel):
    product_id: int
    description: str
    bullets: List[str]
    usage_suggestions: List[str]
    variations: Dict[str, str]
    keywords_used: List[str]

class ProductHistoryItem(BaseModel):
    id: int
    name: str
    category: str
    created_at: str

class ContentDetail(BaseModel):
    id: int
    type: str
    content: str
    tone: str
    created_at: str

class RefineRequest(BaseModel):
    product_id: int
    original_content: str
    request: str
