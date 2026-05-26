from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.user import User
from models.student_profile import StudentProfile
from models.scholarship import Scholarship
from models.personal_statement import PersonalStatement
from schemas.personal_statement import StatementGenerateRequest, StatementImproveRequest, PersonalStatementOut
from services.auth_service import get_current_user
from services.groq_service import llm_provider

router = APIRouter(prefix="/statements", tags=["Personal Statements"])


def _build_profile_summary(profile: StudentProfile) -> str:
    return (
        f"Name: {profile.user.full_name if profile.user else 'Student'}\n"
        f"Nationality: {profile.nationality}\n"
        f"Field of Study: {profile.field_of_study}\n"
        f"Degree Level: {profile.degree_level}\n"
        f"GPA: {profile.current_gpa}/{profile.gpa_scale}\n"
        f"Institution: {profile.institution_name}\n"
        f"Graduation Year: {profile.graduation_year}\n"
        f"Financial Need: {profile.financial_need_level}\n"
        f"First Generation Student: {profile.is_first_generation}\n"
        f"Extracurriculars: {profile.extracurriculars or 'None listed'}\n"
        f"Achievements: {profile.achievements or 'None listed'}"
    )


@router.post("/generate", response_model=PersonalStatementOut)
async def generate_statement(
    data: StatementGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile or not profile.profile_complete:
        raise HTTPException(status_code=400, detail="Complete your profile first")

    scholarship_info = ""
    if data.scholarship_id:
        scholarship = db.query(Scholarship).filter(Scholarship.id == data.scholarship_id).first()
        if scholarship:
            scholarship_info = (
                f"\nTarget Scholarship: {scholarship.title}\n"
                f"Provider: {scholarship.provider_name}\n"
                f"Description: {scholarship.description[:500] if scholarship.description else 'N/A'}\n"
                f"Requirements: {scholarship.requirements[:500] if scholarship.requirements else 'N/A'}"
            )

    profile_summary = _build_profile_summary(profile)

    system_prompt = (
        "You are an expert scholarship personal statement writer. Write compelling, authentic personal statements "
        "that help students stand out in scholarship applications. Return ONLY the personal statement text — "
        "no titles, no labels, no markdown formatting."
    )

    user_prompt = (
        f"Write a compelling 400-600 word personal statement for this student's scholarship application.\n\n"
        f"STUDENT PROFILE:\n{profile_summary}\n"
        f"{scholarship_info}\n"
        f"{'Additional context: ' + data.custom_prompt if data.custom_prompt else ''}\n\n"
        f"The statement must:\n"
        f"- Mention the student's field of study and academic achievements\n"
        f"- Reference financial background if relevant\n"
        f"- Discuss future goals and career aspirations\n"
        f"- Explain why they deserve this scholarship\n"
        f"- Use a formal, confident, and authentic tone\n"
        f"- Be 400-600 words\n\n"
        f"Return ONLY the personal statement text."
    )

    try:
        statement_text = await llm_provider.generate(system_prompt, user_prompt)
    except Exception:
        raise HTTPException(status_code=503, detail="AI writing service temporarily unavailable")

    # Get next version number
    latest = (
        db.query(PersonalStatement)
        .filter(PersonalStatement.user_id == current_user.id, PersonalStatement.scholarship_id == data.scholarship_id)
        .order_by(PersonalStatement.version.desc())
        .first()
    )
    version = (latest.version + 1) if latest else 1

    statement = PersonalStatement(
        user_id=current_user.id,
        scholarship_id=data.scholarship_id,
        prompt_used=data.custom_prompt or "Default generation prompt",
        generated_statement=statement_text.strip(),
        version=version,
    )
    db.add(statement)
    db.commit()
    db.refresh(statement)
    return statement


@router.post("/improve", response_model=PersonalStatementOut)
async def improve_statement(
    data: StatementImproveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    system_prompt = (
        "You are an expert editor specializing in scholarship personal statements. "
        "Improve the given statement for clarity, grammar, structure, and persuasiveness "
        "without changing the student's voice or core content. Return ONLY the improved text."
    )

    user_prompt = (
        f"Improve this personal statement:\n\n{data.existing_statement}\n\n"
        f"Keep the student's voice and core message intact. "
        f"Fix grammar, improve structure, enhance persuasiveness. "
        f"Return ONLY the improved statement text."
    )

    try:
        improved = await llm_provider.generate(system_prompt, user_prompt)
    except Exception:
        raise HTTPException(status_code=503, detail="AI writing service temporarily unavailable")

    latest = (
        db.query(PersonalStatement)
        .filter(PersonalStatement.user_id == current_user.id, PersonalStatement.scholarship_id == data.scholarship_id)
        .order_by(PersonalStatement.version.desc())
        .first()
    )
    version = (latest.version + 1) if latest else 1

    statement = PersonalStatement(
        user_id=current_user.id,
        scholarship_id=data.scholarship_id,
        prompt_used="Improvement of existing statement",
        generated_statement=improved.strip(),
        version=version,
    )
    db.add(statement)
    db.commit()
    db.refresh(statement)
    return statement


@router.get("", response_model=List[PersonalStatementOut])
def list_statements(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    statements = (
        db.query(PersonalStatement)
        .filter(PersonalStatement.user_id == current_user.id)
        .order_by(PersonalStatement.created_at.desc())
        .all()
    )
    return statements
