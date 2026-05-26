from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class StatementGenerateRequest(BaseModel):
    scholarship_id: Optional[int] = None
    custom_prompt: Optional[str] = ""


class StatementImproveRequest(BaseModel):
    existing_statement: str
    scholarship_id: Optional[int] = None


class PersonalStatementOut(BaseModel):
    id: int
    user_id: int
    scholarship_id: Optional[int] = None
    prompt_used: str
    generated_statement: str
    version: int
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
