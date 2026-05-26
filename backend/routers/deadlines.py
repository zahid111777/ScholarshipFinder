from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from services.auth_service import get_current_user
from services.deadline_service import get_upcoming_deadlines

router = APIRouter(prefix="/deadlines", tags=["Deadlines"])


@router.get("/upcoming")
def upcoming_deadlines(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    deadlines = get_upcoming_deadlines(db, current_user.id, days=30)
    return deadlines
