from sqlalchemy import Column, Integer, Float, String, Boolean, JSON, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    scholarship_id = Column(Integer, ForeignKey("scholarships.id"), nullable=False)
    eligibility_score = Column(Float, default=0.0)
    match_label = Column(String(20), default="partial")  # excellent, good, partial
    eligibility_reasons = Column(JSON, default=list)
    disqualifying_reasons = Column(JSON, default=list)
    is_saved = Column(Boolean, default=False)
    matched_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="matches")
    scholarship = relationship("Scholarship", back_populates="matches")
