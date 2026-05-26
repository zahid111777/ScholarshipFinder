import logging
from datetime import date, datetime, timezone
from typing import List
from sqlalchemy.orm import Session
from models.scholarship import Scholarship
from models.student_profile import StudentProfile
from models.match import Match
from services.groq_service import llm_provider

logger = logging.getLogger(__name__)


def normalize_gpa(gpa: float, from_scale: float, to_scale: float) -> float:
    """Normalize GPA from one scale to another."""
    if from_scale == to_scale:
        return gpa
    return (gpa / from_scale) * to_scale


def hard_filter(profile: StudentProfile, scholarship: Scholarship) -> tuple[bool, list]:
    """Stage 1: Rule-based hard filter. Returns (passes, disqualify_reasons)."""
    reasons = []

    # Check if scholarship is active
    if not scholarship.is_active:
        reasons.append("Scholarship is no longer active")
        return False, reasons

    # Check deadline
    if scholarship.deadline and scholarship.deadline < date.today():
        reasons.append("Scholarship deadline has passed")
        return False, reasons

    # Check nationality
    nationalities = scholarship.open_to_nationalities or []
    if nationalities and profile.nationality.lower() not in [n.lower() for n in nationalities]:
        reasons.append(f"Your nationality ({profile.nationality}) is not in the eligible list")
        return False, reasons

    # Check country of study
    if scholarship.country and scholarship.country.lower() != profile.country_of_study.lower():
        # Some scholarships are "International" — skip this check
        if scholarship.country.lower() not in ["international", "any", "worldwide", "global"]:
            reasons.append(f"Scholarship is for studying in {scholarship.country}, not {profile.country_of_study}")
            return False, reasons

    # Check degree level
    degree_levels = scholarship.degree_levels or []
    if degree_levels and profile.degree_level.lower() not in [d.lower() for d in degree_levels]:
        reasons.append(f"Scholarship is for {', '.join(degree_levels)} level, not {profile.degree_level}")
        return False, reasons

    # Check field of study
    fields = scholarship.field_of_study or []
    if fields:
        profile_field = profile.field_of_study.lower()
        if not any(f.lower() in profile_field or profile_field in f.lower() for f in fields):
            reasons.append(f"Your field ({profile.field_of_study}) doesn't match required fields")
            return False, reasons

    # Check female only
    if scholarship.female_only and not profile.is_female:
        reasons.append("This scholarship is for female applicants only")
        return False, reasons

    # Check GPA
    if scholarship.min_gpa is not None:
        scholarship_scale = scholarship.max_gpa_scale or 4.0
        normalized_gpa = normalize_gpa(profile.current_gpa, profile.gpa_scale, scholarship_scale)
        if normalized_gpa < scholarship.min_gpa:
            reasons.append(f"Your GPA ({normalized_gpa:.2f}/{scholarship_scale}) is below the minimum ({scholarship.min_gpa}/{scholarship_scale})")
            return False, reasons

    return True, reasons


async def ai_score_batch(profile: StudentProfile, scholarships: List[Scholarship]) -> List[dict]:
    """Stage 2: Use LLM to score a batch of scholarships."""
    profile_summary = (
        f"Student: {profile.user.full_name if profile.user else 'Student'}\n"
        f"Nationality: {profile.nationality}\n"
        f"Country of Study: {profile.country_of_study}\n"
        f"Field of Study: {profile.field_of_study}\n"
        f"Degree Level: {profile.degree_level}\n"
        f"GPA: {profile.current_gpa}/{profile.gpa_scale}\n"
        f"Institution: {profile.institution_name}\n"
        f"Graduation Year: {profile.graduation_year}\n"
        f"Financial Need: {profile.financial_need_level}\n"
        f"Has Disability: {profile.has_disability}\n"
        f"Female: {profile.is_female}\n"
        f"First Generation: {profile.is_first_generation}\n"
        f"Extracurriculars: {profile.extracurriculars or 'None listed'}\n"
        f"Achievements: {profile.achievements or 'None listed'}"
    )

    scholarship_details = []
    for i, s in enumerate(scholarships):
        detail = (
            f"Scholarship {i+1} (ID: {s.id}):\n"
            f"  Title: {s.title}\n"
            f"  Provider: {s.provider_name}\n"
            f"  Country: {s.country}\n"
            f"  Fields: {', '.join(s.field_of_study) if s.field_of_study else 'All fields'}\n"
            f"  Degree Levels: {', '.join(s.degree_levels)}\n"
            f"  Min GPA: {s.min_gpa or 'None'}/{s.max_gpa_scale}\n"
            f"  Financial Need Required: {s.financial_need_required}\n"
            f"  Female Only: {s.female_only}\n"
            f"  Disability Preference: {s.disability_preference}\n"
            f"  First Gen Preference: {s.first_generation_preference}\n"
            f"  Award: {s.award_amount}\n"
            f"  Description: {s.description[:300] if s.description else 'N/A'}\n"
            f"  Requirements: {s.requirements[:300] if s.requirements else 'N/A'}"
        )
        scholarship_details.append(detail)

    system_prompt = (
        "You are a scholarship matching AI. You analyze student profiles against scholarship requirements "
        "and provide accurate eligibility scores. You MUST return ONLY valid JSON with no markdown, no preamble, "
        "and no explanation outside the JSON structure."
    )

    user_prompt = (
        f"STUDENT PROFILE:\n{profile_summary}\n\n"
        f"SCHOLARSHIPS:\n{''.join(scholarship_details)}\n\n"
        f"For each scholarship, evaluate the student's eligibility and return a JSON array with objects containing:\n"
        f"- scholarship_id (integer)\n"
        f"- score (float 0.0 to 1.0 — how likely the student qualifies)\n"
        f"- match_label (string: 'excellent' if score >= 0.8, 'good' if score >= 0.5, 'partial' if below)\n"
        f"- eligibility_reasons (array of 2-4 strings explaining why the student matches)\n"
        f"- disqualifying_reasons (array of 0-3 strings with concerns or weaknesses)\n"
        f"- recommendation (one sentence recommendation)\n\n"
        f"Return ONLY the JSON array. No markdown code fences. No preamble."
    )

    try:
        result = await llm_provider.generate_json(system_prompt, user_prompt)
        if isinstance(result, dict) and "results" in result:
            result = result["results"]
        if isinstance(result, dict):
            result = [result]
        if not isinstance(result, list):
            raise ValueError("Expected a list of results")
        return result
    except Exception as e:
        logger.error(f"AI scoring failed: {e}")
        # Fallback: assign default scores
        fallback = []
        for s in scholarships:
            fallback.append({
                "scholarship_id": s.id,
                "score": 0.5,
                "match_label": "partial",
                "eligibility_reasons": ["Passed basic eligibility filters"],
                "disqualifying_reasons": ["AI scoring unavailable — manual review recommended"],
                "recommendation": "Review this scholarship manually for detailed eligibility assessment.",
            })
        return fallback


async def run_matching_pipeline(db: Session, user_id: int, profile: StudentProfile) -> List[Match]:
    """Run the full matching pipeline: hard filter + AI scoring."""
    # Delete existing matches for this user
    db.query(Match).filter(Match.user_id == user_id).delete()
    db.commit()

    # Get all active scholarships
    all_scholarships = db.query(Scholarship).filter(Scholarship.is_active == True).all()

    # Stage 1: Hard filter
    passed_scholarships = []
    for scholarship in all_scholarships:
        passes, _ = hard_filter(profile, scholarship)
        if passes:
            passed_scholarships.append(scholarship)

    if not passed_scholarships:
        return []

    # Stage 2: AI scoring in batches of 10
    all_results = []
    batch_size = 10
    for i in range(0, len(passed_scholarships), batch_size):
        batch = passed_scholarships[i:i + batch_size]
        batch_results = await ai_score_batch(profile, batch)
        all_results.extend(batch_results)

    # Create match records
    matches = []
    scholarship_map = {s.id: s for s in passed_scholarships}
    for result in all_results:
        sid = result.get("scholarship_id")
        if sid not in scholarship_map:
            continue

        score = min(max(float(result.get("score", 0.5)), 0.0), 1.0)
        if score >= 0.8:
            label = "excellent"
        elif score >= 0.5:
            label = "good"
        else:
            label = "partial"

        match = Match(
            user_id=user_id,
            scholarship_id=sid,
            eligibility_score=score,
            match_label=result.get("match_label", label),
            eligibility_reasons=result.get("eligibility_reasons", []),
            disqualifying_reasons=result.get("disqualifying_reasons", []),
            is_saved=False,
        )
        db.add(match)
        matches.append(match)

    db.commit()
    for m in matches:
        db.refresh(m)

    matches.sort(key=lambda m: m.eligibility_score, reverse=True)
    return matches
