from pydantic import BaseModel
from typing import Optional


class TextAdRequest(BaseModel):
    prompt: str
    platform: str = "instagram"
    company_email: Optional[str] = None
    company_phone: Optional[str] = None


class AdResponse(BaseModel):
    headline: str
    description: str
    cta: str
    image_url: Optional[str] = None
    platform: str


class ResizeRequest(BaseModel):
    image_url: str
    platform: str


class ResizeResponse(BaseModel):
    image_url: str
    platform: str
    width: int
    height: int
