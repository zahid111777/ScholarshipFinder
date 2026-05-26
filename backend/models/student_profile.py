from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    nationality = Column(String(100), nullable=False)
    country_of_study = Column(String(100), nullable=False)
    field_of_study = Column(String(200), nullable=False)
    degree_level = Column(String(20), nullable=False)  # bachelor, master, phd
    current_gpa = Column(Float, nullable=False)
    gpa_scale = Column(Float, nullable=False, default=4.0)  # 4.0 or 5.0
    institution_name = Column(String(300), nullable=False)
    graduation_year = Column(Integer, nullable=False)
    financial_need_level = Column(String(20), nullable=False, default="medium")  # low, medium, high
    has_disability = Column(Boolean, default=False)
    is_female = Column(Boolean, default=False)
    is_first_generation = Column(Boolean, default=False)
    extracurriculars = Column(Text, default="")
    achievements = Column(Text, default="")
    profile_complete = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="profile")
