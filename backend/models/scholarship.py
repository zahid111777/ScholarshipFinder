from sqlalchemy import Column, Integer, String, Float, Boolean, Text, Date, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class Scholarship(Base):
    __tablename__ = "scholarships"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    provider_name = Column(String(300), nullable=False)
    country = Column(String(100), nullable=False)
    open_to_nationalities = Column(JSON, default=list)  # empty = all
    field_of_study = Column(JSON, default=list)  # empty = all
    degree_levels = Column(JSON, nullable=False)
    min_gpa = Column(Float, nullable=True)
    max_gpa_scale = Column(Float, default=4.0)
    financial_need_required = Column(Boolean, default=False)
    female_only = Column(Boolean, default=False)
    disability_preference = Column(Boolean, default=False)
    first_generation_preference = Column(Boolean, default=False)
    award_amount = Column(String(200), default="Varies")
    deadline = Column(Date, nullable=True)
    application_url = Column(String(500), default="")
    description = Column(Text, default="")
    requirements = Column(Text, default="")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    matches = relationship("Match", back_populates="scholarship", cascade="all, delete-orphan")
    statements = relationship("PersonalStatement", back_populates="scholarship")
    cover_letters = relationship("CoverLetter", back_populates="scholarship")
    tracked_applications = relationship("ApplicationTracker", back_populates="scholarship")
