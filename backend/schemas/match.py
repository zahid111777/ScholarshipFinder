from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class MatchOut(BaseModel):
    id: int
    user_id: int
    scholarship_id: int
    eligibility_score: float
    match_label: str
    eligibility_reasons: List[str]
    disqualifying_reasons: List[str]
    is_saved: bool
    matched_at: Optional[datetime] = None
    scholarship_title: Optional[str] = None
    scholarship_provider: Optional[str] = None
    scholarship_country: Optional[str] = None
    scholarship_deadline: Optional[str] = None
    scholarship_award: Optional[str] = None

    model_config = {"from_attributes": True}


class MatchSaveToggle(BaseModel):
    is_saved: bool
