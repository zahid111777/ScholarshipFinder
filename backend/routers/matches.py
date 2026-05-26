from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from database import get_db
from models.user import User
from models.student_profile import StudentProfile
from models.match import Match
from schemas.match import MatchOut
from services.auth_service import get_current_user
from services.matching_service import run_matching_pipeline

router = APIRouter(prefix="/matches", tags=["Matches"])


def _match_to_out(match: Match) -> dict:
    data = {
        "id": match.id,
        "user_id": match.user_id,
        "scholarship_id": match.scholarship_id,
        "eligibility_score": match.eligibility_score,
        "match_label": match.match_label,
        "eligibility_reasons": match.eligibility_reasons or [],
        "disqualifying_reasons": match.disqualifying_reasons or [],
        "is_saved": match.is_saved,
        "matched_at": match.matched_at,
        "scholarship_title": match.scholarship.title if match.scholarship else None,
        "scholarship_provider": match.scholarship.provider_name if match.scholarship else None,
        "scholarship_country": match.scholarship.country if match.scholarship else None,
        "scholarship_deadline": match.scholarship.deadline.isoformat() if match.scholarship and match.scholarship.deadline else None,
        "scholarship_award": match.scholarship.award_amount if match.scholarship else None,
    }
    return data


@router.post("/run", response_model=List[MatchOut])
async def run_matches(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile or not profile.profile_complete:
        raise HTTPException(status_code=400, detail="Complete your profile before running matches")

    matches = await run_matching_pipeline(db, current_user.id, profile)
    return [MatchOut(**_match_to_out(m)) for m in matches]


@router.get("", response_model=List[MatchOut])
def get_matches(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    matches = (
        db.query(Match)
        .options(joinedload(Match.scholarship))
        .filter(Match.user_id == current_user.id)
        .order_by(Match.eligibility_score.desc())
        .all()
    )
    return [MatchOut(**_match_to_out(m)) for m in matches]


@router.get("/saved", response_model=List[MatchOut])
def get_saved_matches(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    matches = (
        db.query(Match)
        .options(joinedload(Match.scholarship))
        .filter(Match.user_id == current_user.id, Match.is_saved == True)
        .order_by(Match.eligibility_score.desc())
        .all()
    )
    return [MatchOut(**_match_to_out(m)) for m in matches]


@router.put("/{match_id}/save", response_model=MatchOut)
def toggle_save(match_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    match = (
        db.query(Match)
        .options(joinedload(Match.scholarship))
        .filter(Match.id == match_id, Match.user_id == current_user.id)
        .first()
    )
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    match.is_saved = not match.is_saved
    db.commit()
    db.refresh(match)
    return MatchOut(**_match_to_out(match))
