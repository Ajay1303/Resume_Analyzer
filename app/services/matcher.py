"""
Matches a resume against a job description using:
  1. Semantic similarity via sentence-transformers embeddings
  2. Skill gap analysis (matched vs missing skills)
  3. LLM feedback via Groq Llama 3 (free)
"""
import os
import logging
from groq import Groq
from app.services.embeddings import compute_similarity
from app.services.extractor import KNOWN_SKILLS
from app.utils.config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)

FEEDBACK_PROMPT = """You are an expert career coach and ATS specialist.
Analyze the resume against the job description below and give specific, actionable advice.

Resume:
{resume}

Job Description:
{jd}

Provide a brief analysis (max 150 words) covering:
1. How well this resume fits the role
2. Top 3 specific improvements to make
3. Key skills to highlight or add

Be direct and practical. No fluff."""


def match_resume_to_jd(resume_text: str, job_description: str) -> dict:
    """
    Compare a resume to a job description and return match analysis.

    Args:
        resume_text     : Full resume text
        job_description : Job description text

    Returns:
        Dict with match_score, matched_skills, missing_skills,
        suggestions, and llm_feedback
    """
    # ── 1. Semantic similarity score ──────────────────────────────────────────
    raw_score = compute_similarity(resume_text, job_description)
    match_score = int(raw_score * 100)

    # ── 2. Skill gap analysis ─────────────────────────────────────────────────
    resume_lower = resume_text.lower()
    jd_lower = job_description.lower()

    # Skills mentioned in JD
    jd_skills = [s for s in KNOWN_SKILLS if s.lower() in jd_lower]

    # Skills in resume
    resume_skills = [s for s in KNOWN_SKILLS if s.lower() in resume_lower]

    matched_skills = [s for s in jd_skills if s in resume_skills]
    missing_skills = [s for s in jd_skills if s not in resume_skills]

    # ── 3. Rule-based suggestions ─────────────────────────────────────────────
    suggestions = []
    if missing_skills:
        suggestions.append(
            f"Add these missing skills to your resume: {', '.join(missing_skills[:5])}"
        )
    if match_score < 50:
        suggestions.append("Tailor your resume more closely to the job description keywords")
    if match_score >= 70:
        suggestions.append("Strong match! Focus on quantifying your achievements")
    suggestions.append("Mirror the exact terminology used in the job description")
    suggestions.append("Add a tailored professional summary specific to this role")

    # ── 4. LLM feedback via Groq ──────────────────────────────────────────────
    llm_feedback = _get_llm_feedback(resume_text, job_description)

    return {
        "match_score": match_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills[:10],  # Top 10 missing
        "suggestions": suggestions[:5],
        "llm_feedback": llm_feedback
    }


def _get_llm_feedback(resume_text: str, jd_text: str) -> str:
    """
    Call Groq Llama 3 to generate career coach feedback.
    Returns empty string if API key is missing or call fails.
    """
    if not GROQ_API_KEY:
        return "Add GROQ_API_KEY to .env for AI-powered feedback."

    try:
        client = Groq(api_key=GROQ_API_KEY)

        # Truncate to avoid token limits
        resume_snippet = resume_text[:1500]
        jd_snippet = jd_text[:1000]

        prompt = FEEDBACK_PROMPT.format(
            resume=resume_snippet,
            jd=jd_snippet
        )

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=300
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        logger.error(f"Groq LLM feedback failed: {e}")
        return "AI feedback temporarily unavailable."
