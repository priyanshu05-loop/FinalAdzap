from pydantic import BaseModel
from typing import Any, Optional


class TextAdRequest(BaseModel):
    prompt: str
    platform: str = "instagram"
    company_email: Optional[str] = None
    company_phone: Optional[str] = None
    company_address: Optional[str] = None
    company_website: Optional[str] = None


class AdResponse(BaseModel):
    headline: str
    description: str
    cta: str
    image_url: Optional[str] = None
    platform: str
    company_email: Optional[str] = None
    company_phone: Optional[str] = None
    company_address: Optional[str] = None
    company_website: Optional[str] = None
    generation_id: Optional[str] = None
    optimized_prompt: Optional[str] = None
    prompt_strategy: Optional[str] = None


class ResizeRequest(BaseModel):
    image_url: str
    platform: str


class ResizeResponse(BaseModel):
    image_url: str
    platform: str
    width: int
    height: int


class FeedbackRequest(BaseModel):
    generation_id: str
    rating: Optional[int] = None
    liked: Optional[bool] = None


class FeedbackResponse(BaseModel):
    generation_id: str
    reward: float
    status: str = "stored"


class OptimizePromptResponse(BaseModel):
    original_prompt: str
    optimized_prompt: str
    mode: str
    strategy: str
    decision: str
    keywords: list[str]
    ranked_variations: list[dict[str, Any]]
