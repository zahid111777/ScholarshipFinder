from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CoverLetterGenerateRequest(BaseModel):
    scholarship_id: int


class CoverLetterOut(BaseModel):
    id: int
    user_id: int
    scholarship_id: int
    generated_letter: str
    version: int
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
