from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.user import User
from models.student_profile import StudentProfile
from models.scholarship import Scholarship
from models.cover_letter import CoverLetter
from schemas.cover_letter import CoverLetterGenerateRequest, CoverLetterOut
from services.auth_service import get_current_user
from services.groq_service import llm_provider

router = APIRouter(prefix="/cover-letters", tags=["Cover Letters"])


@router.post("/generate", response_model=CoverLetterOut)
async def generate_cover_letter(
    data: CoverLetterGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile or not profile.profile_complete:
        raise HTTPException(status_code=400, detail="Complete your profile first")

    scholarship = db.query(Scholarship).filter(Scholarship.id == data.scholarship_id).first()
    if not scholarship:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    profile_summary = (
        f"Name: {profile.user.full_name if profile.user else 'Student'}\n"
        f"Nationality: {profile.nationality}\n"
        f"Field of Study: {profile.field_of_study}\n"
        f"Degree Level: {profile.degree_level}\n"
        f"GPA: {profile.current_gpa}/{profile.gpa_scale}\n"
        f"Institution: {profile.institution_name}\n"
        f"Graduation Year: {profile.graduation_year}\n"
        f"Financial Need: {profile.financial_need_level}\n"
        f"Extracurriculars: {profile.extracurriculars or 'None listed'}\n"
        f"Achievements: {profile.achievements or 'None listed'}"
    )

    system_prompt = (
        "You are an expert cover letter writer for scholarship applications. "
        "Write formal, compelling cover letters. Return ONLY the cover letter text — "
        "no titles, no labels, no markdown formatting."
    )

    user_prompt = (
        f"Write a 250-350 word formal cover letter for this scholarship application.\n\n"
        f"STUDENT PROFILE:\n{profile_summary}\n\n"
        f"SCHOLARSHIP:\n"
        f"Title: {scholarship.title}\n"
        f"Provider: {scholarship.provider_name}\n"
        f"Description: {scholarship.description[:500] if scholarship.description else 'N/A'}\n"
        f"Requirements: {scholarship.requirements[:500] if scholarship.requirements else 'N/A'}\n\n"
        f"The cover letter must:\n"
        f"- Be addressed to the scholarship committee\n"
        f"- Reference the scholarship name and provider\n"
        f"- Highlight 2-3 most relevant eligibility strengths\n"
        f"- Close with a clear call to action\n"
        f"- Be 250-350 words\n\n"
        f"Return ONLY the cover letter text."
    )

    try:
        letter_text = await llm_provider.generate(system_prompt, user_prompt)
    except Exception:
        raise HTTPException(status_code=503, detail="AI writing service temporarily unavailable")

    latest = (
        db.query(CoverLetter)
        .filter(CoverLetter.user_id == current_user.id, CoverLetter.scholarship_id == data.scholarship_id)
        .order_by(CoverLetter.version.desc())
        .first()
    )
    version = (latest.version + 1) if latest else 1

    letter = CoverLetter(
        user_id=current_user.id,
        scholarship_id=data.scholarship_id,
        generated_letter=letter_text.strip(),
        version=version,
    )
    db.add(letter)
    db.commit()
    db.refresh(letter)
    return letter


@router.get("", response_model=List[CoverLetterOut])
def list_cover_letters(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    letters = (
        db.query(CoverLetter)
        .filter(CoverLetter.user_id == current_user.id)
        .order_by(CoverLetter.created_at.desc())
        .all()
    )
    return letters
