from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class StudentProfileCreate(BaseModel):
    nationality: str = Field(..., min_length=2, max_length=100)
    country_of_study: str = Field(..., min_length=2, max_length=100)
    field_of_study: str = Field(..., min_length=2, max_length=200)
    degree_level: str = Field(..., pattern=r"^(bachelor|master|phd)$")
    current_gpa: float = Field(..., ge=0.0, le=5.0)
    gpa_scale: float = Field(default=4.0, ge=1.0, le=5.0)
    institution_name: str = Field(..., min_length=2, max_length=300)
    graduation_year: int = Field(..., ge=2000, le=2040)
    financial_need_level: str = Field(default="medium", pattern=r"^(low|medium|high)$")
    has_disability: bool = False
    is_female: bool = False
    is_first_generation: bool = False
    extracurriculars: Optional[str] = ""
    achievements: Optional[str] = ""


class StudentProfileUpdate(BaseModel):
    nationality: Optional[str] = None
    country_of_study: Optional[str] = None
    field_of_study: Optional[str] = None
    degree_level: Optional[str] = None
    current_gpa: Optional[float] = None
    gpa_scale: Optional[float] = None
    institution_name: Optional[str] = None
    graduation_year: Optional[int] = None
    financial_need_level: Optional[str] = None
    has_disability: Optional[bool] = None
    is_female: Optional[bool] = None
    is_first_generation: Optional[bool] = None
    extracurriculars: Optional[str] = None
    achievements: Optional[str] = None


class StudentProfileOut(BaseModel):
    id: int
    user_id: int
    nationality: str
    country_of_study: str
    field_of_study: str
    degree_level: str
    current_gpa: float
    gpa_scale: float
    institution_name: str
    graduation_year: int
    financial_need_level: str
    has_disability: bool
    is_female: bool
    is_first_generation: bool
    extracurriculars: Optional[str] = ""
    achievements: Optional[str] = ""
    profile_complete: bool
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
