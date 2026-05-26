from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.student_profile import StudentProfile
from schemas.student_profile import StudentProfileCreate, StudentProfileUpdate, StudentProfileOut
from services.auth_service import get_current_user

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("", response_model=StudentProfileOut)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found. Please create your profile first.")
    return profile


@router.post("", response_model=StudentProfileOut, status_code=status.HTTP_201_CREATED)
def create_profile(data: StudentProfileCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Profile already exists. Use PUT to update.")

    profile = StudentProfile(
        user_id=current_user.id,
        **data.model_dump(),
        profile_complete=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.put("", response_model=StudentProfileOut)
def update_profile(data: StudentProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found. Create your profile first.")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    profile.profile_complete = True
    db.commit()
    db.refresh(profile)
    return profile
