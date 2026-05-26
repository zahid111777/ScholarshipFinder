from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from database import get_db
from models.user import User
from models.scholarship import Scholarship
from models.match import Match
from models.student_profile import StudentProfile
from models.personal_statement import PersonalStatement
from models.cover_letter import CoverLetter
from models.application_tracker import ApplicationTracker
from schemas.user import UserOut
from schemas.scholarship import ScholarshipCreate, ScholarshipUpdate, ScholarshipOut
from services.auth_service import get_current_user
from services.tavily_service import tavily_verifier
from middleware.role_guard import admin_required

router = APIRouter(prefix="/admin", tags=["Admin"])


def get_admin_user(current_user: User = Depends(get_current_user)):
    return admin_required(current_user)


@router.get("/scholarships", response_model=List[ScholarshipOut])
def list_all_scholarships(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    scholarships = db.query(Scholarship).order_by(Scholarship.created_at.desc()).all()
    return scholarships


@router.post("/scholarships", response_model=ScholarshipOut, status_code=status.HTTP_201_CREATED)
def create_scholarship(data: ScholarshipCreate, admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    scholarship = Scholarship(**data.model_dump())
    db.add(scholarship)
    db.commit()
    db.refresh(scholarship)
    return scholarship


@router.put("/scholarships/{scholarship_id}", response_model=ScholarshipOut)
def update_scholarship(scholarship_id: int, data: ScholarshipUpdate, admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    scholarship = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if not scholarship:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(scholarship, key, value)

    db.commit()
    db.refresh(scholarship)
    return scholarship


@router.delete("/scholarships/{scholarship_id}")
def delete_scholarship(scholarship_id: int, admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    scholarship = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if not scholarship:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    # Soft delete — set is_active to False
    scholarship.is_active = False
    db.commit()
    return {"detail": "Scholarship deactivated"}


@router.get("/users", response_model=List[UserOut])
def list_users(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return users


@router.get("/stats")
def get_stats(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar()
    total_students = db.query(func.count(User.id)).filter(User.role == "student").scalar()
    total_profiles = db.query(func.count(StudentProfile.id)).scalar()
    complete_profiles = db.query(func.count(StudentProfile.id)).filter(StudentProfile.profile_complete == True).scalar()
    total_scholarships = db.query(func.count(Scholarship.id)).scalar()
    active_scholarships = db.query(func.count(Scholarship.id)).filter(Scholarship.is_active == True).scalar()
    total_matches = db.query(func.count(Match.id)).scalar()
    saved_matches = db.query(func.count(Match.id)).filter(Match.is_saved == True).scalar()
    total_statements = db.query(func.count(PersonalStatement.id)).scalar()
    total_cover_letters = db.query(func.count(CoverLetter.id)).scalar()
    total_tracked = db.query(func.count(ApplicationTracker.id)).scalar()

    return {
        "total_users": total_users,
        "total_students": total_students,
        "total_profiles": complete_profiles,
        "total_scholarships": total_scholarships,
        "active_scholarships": active_scholarships,
        "total_matches": total_matches,
        "saved_matches": saved_matches,
        "total_statements": total_statements,
        "total_cover_letters": total_cover_letters,
        "total_tracked_applications": total_tracked,
    }


@router.post("/scholarships/{scholarship_id}/verify")
def verify_scholarship(scholarship_id: int, admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    """Verify a single scholarship against live web data using Tavily search + LLM."""
    scholarship = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if not scholarship:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    data = {
        "id": scholarship.id,
        "title": scholarship.title,
        "provider_name": scholarship.provider_name,
        "country": scholarship.country,
        "degree_levels": scholarship.degree_levels,
        "award_amount": scholarship.award_amount,
        "deadline": str(scholarship.deadline) if scholarship.deadline else None,
        "application_url": scholarship.application_url,
        "description": scholarship.description,
        "requirements": scholarship.requirements,
        "min_gpa": scholarship.min_gpa,
        "financial_need_required": scholarship.financial_need_required,
        "female_only": scholarship.female_only,
    }

    report = tavily_verifier.verify_scholarship(data)
    return report


@router.post("/scholarships/verify-all")
def verify_all_scholarships(
    limit: Optional[int] = 5,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Verify multiple scholarships. Default limit=5 to avoid rate limits."""
    scholarships = db.query(Scholarship).filter(Scholarship.is_active == True).limit(limit).all()

    batch = []
    for s in scholarships:
        batch.append({
            "id": s.id,
            "title": s.title,
            "provider_name": s.provider_name,
            "country": s.country,
            "degree_levels": s.degree_levels,
            "award_amount": s.award_amount,
            "deadline": str(s.deadline) if s.deadline else None,
            "application_url": s.application_url,
            "description": s.description,
            "requirements": s.requirements,
            "min_gpa": s.min_gpa,
            "financial_need_required": s.financial_need_required,
            "female_only": s.female_only,
        })

    results = tavily_verifier.verify_batch(batch)
    return {"verified_count": len(results), "results": results}
