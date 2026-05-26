from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from database import get_db
from models.user import User
from models.scholarship import Scholarship
from models.application_tracker import ApplicationTracker
from schemas.application_tracker import TrackerCreate, TrackerUpdate, TrackerOut
from services.auth_service import get_current_user

router = APIRouter(prefix="/tracker", tags=["Application Tracker"])

VALID_STATUSES = {"interested", "applied", "submitted", "awarded", "rejected"}


def _tracker_to_out(t: ApplicationTracker) -> dict:
    return {
        "id": t.id,
        "user_id": t.user_id,
        "scholarship_id": t.scholarship_id,
        "status": t.status,
        "applied_date": t.applied_date,
        "notes": t.notes or "",
        "reminder_date": t.reminder_date,
        "created_at": t.created_at,
        "updated_at": t.updated_at,
        "scholarship_title": t.scholarship.title if t.scholarship else None,
        "scholarship_provider": t.scholarship.provider_name if t.scholarship else None,
        "scholarship_deadline": t.scholarship.deadline if t.scholarship else None,
    }


@router.get("", response_model=List[TrackerOut])
def get_tracked(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(ApplicationTracker)
        .options(joinedload(ApplicationTracker.scholarship))
        .filter(ApplicationTracker.user_id == current_user.id)
        .order_by(ApplicationTracker.updated_at.desc())
        .all()
    )
    return [TrackerOut(**_tracker_to_out(t)) for t in items]


@router.post("", response_model=TrackerOut, status_code=status.HTTP_201_CREATED)
def add_to_tracker(
    data: TrackerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scholarship = db.query(Scholarship).filter(Scholarship.id == data.scholarship_id).first()
    if not scholarship:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    existing = (
        db.query(ApplicationTracker)
        .filter(ApplicationTracker.user_id == current_user.id, ApplicationTracker.scholarship_id == data.scholarship_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Already tracking this scholarship")

    if data.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}")

    tracker = ApplicationTracker(
        user_id=current_user.id,
        scholarship_id=data.scholarship_id,
        status=data.status,
        notes=data.notes or "",
        reminder_date=data.reminder_date,
    )
    db.add(tracker)
    db.commit()
    db.refresh(tracker)
    # Reload with scholarship
    tracker = (
        db.query(ApplicationTracker)
        .options(joinedload(ApplicationTracker.scholarship))
        .filter(ApplicationTracker.id == tracker.id)
        .first()
    )
    return TrackerOut(**_tracker_to_out(tracker))


@router.put("/{tracker_id}", response_model=TrackerOut)
def update_tracker(
    tracker_id: int,
    data: TrackerUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tracker = (
        db.query(ApplicationTracker)
        .options(joinedload(ApplicationTracker.scholarship))
        .filter(ApplicationTracker.id == tracker_id, ApplicationTracker.user_id == current_user.id)
        .first()
    )
    if not tracker:
        raise HTTPException(status_code=404, detail="Tracker entry not found")

    update_data = data.model_dump(exclude_unset=True)
    if "status" in update_data and update_data["status"] not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}")

    for key, value in update_data.items():
        setattr(tracker, key, value)

    db.commit()
    db.refresh(tracker)
    return TrackerOut(**_tracker_to_out(tracker))
