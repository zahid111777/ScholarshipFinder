from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.scholarship import Scholarship
from schemas.scholarship import ScholarshipOut
from services.auth_service import get_current_user

router = APIRouter(prefix="/scholarships", tags=["Scholarships"])


@router.get("/{scholarship_id}", response_model=ScholarshipOut)
def get_scholarship(scholarship_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scholarship = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if not scholarship:
        raise HTTPException(status_code=404, detail="Scholarship not found")
    return scholarship
