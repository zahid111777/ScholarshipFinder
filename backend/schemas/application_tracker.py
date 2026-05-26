from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class TrackerCreate(BaseModel):
    scholarship_id: int
    status: str = "interested"
    notes: Optional[str] = ""
    reminder_date: Optional[date] = None


class TrackerUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    applied_date: Optional[date] = None
    reminder_date: Optional[date] = None


class TrackerOut(BaseModel):
    id: int
    user_id: int
    scholarship_id: int
    status: str
    applied_date: Optional[date] = None
    notes: Optional[str] = ""
    reminder_date: Optional[date] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    scholarship_title: Optional[str] = None
    scholarship_provider: Optional[str] = None
    scholarship_deadline: Optional[date] = None

    model_config = {"from_attributes": True}
