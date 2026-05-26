from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


class ScholarshipCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=500)
    provider_name: str = Field(..., min_length=2, max_length=300)
    country: str = Field(..., min_length=2, max_length=100)
    open_to_nationalities: List[str] = []
    field_of_study: List[str] = []
    degree_levels: List[str]
    min_gpa: Optional[float] = None
    max_gpa_scale: float = 4.0
    financial_need_required: bool = False
    female_only: bool = False
    disability_preference: bool = False
    first_generation_preference: bool = False
    award_amount: str = "Varies"
    deadline: Optional[date] = None
    application_url: str = ""
    description: str = ""
    requirements: str = ""
    is_active: bool = True


class ScholarshipUpdate(BaseModel):
    title: Optional[str] = None
    provider_name: Optional[str] = None
    country: Optional[str] = None
    open_to_nationalities: Optional[List[str]] = None
    field_of_study: Optional[List[str]] = None
    degree_levels: Optional[List[str]] = None
    min_gpa: Optional[float] = None
    max_gpa_scale: Optional[float] = None
    financial_need_required: Optional[bool] = None
    female_only: Optional[bool] = None
    disability_preference: Optional[bool] = None
    first_generation_preference: Optional[bool] = None
    award_amount: Optional[str] = None
    deadline: Optional[date] = None
    application_url: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    is_active: Optional[bool] = None


class ScholarshipOut(BaseModel):
    id: int
    title: str
    provider_name: str
    country: str
    open_to_nationalities: List[str]
    field_of_study: List[str]
    degree_levels: List[str]
    min_gpa: Optional[float] = None
    max_gpa_scale: float
    financial_need_required: bool
    female_only: bool
    disability_preference: bool
    first_generation_preference: bool
    award_amount: str
    deadline: Optional[date] = None
    application_url: str
    description: str
    requirements: str
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
