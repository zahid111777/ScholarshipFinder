from datetime import date, timedelta
from typing import List
from sqlalchemy.orm import Session
from models.scholarship import Scholarship
from models.match import Match


def get_upcoming_deadlines(db: Session, user_id: int, days: int = 30) -> List[dict]:
    """Get scholarships with deadlines in the next N days that the user has matched or saved."""
    cutoff = date.today() + timedelta(days=days)
    today = date.today()

    # Get user's matched scholarship IDs
    user_matches = db.query(Match).filter(Match.user_id == user_id).all()
    matched_ids = {m.scholarship_id for m in user_matches}

    # Get scholarships with upcoming deadlines
    scholarships = (
        db.query(Scholarship)
        .filter(
            Scholarship.is_active == True,
            Scholarship.deadline != None,
            Scholarship.deadline >= today,
            Scholarship.deadline <= cutoff,
        )
        .order_by(Scholarship.deadline.asc())
        .all()
    )

    results = []
    for s in scholarships:
        days_left = (s.deadline - today).days
        results.append({
            "scholarship_id": s.id,
            "title": s.title,
            "provider_name": s.provider_name,
            "deadline": s.deadline.isoformat(),
            "days_left": days_left,
            "is_urgent": days_left <= 7,
            "is_matched": s.id in matched_ids,
            "award_amount": s.award_amount,
        })

    return results
