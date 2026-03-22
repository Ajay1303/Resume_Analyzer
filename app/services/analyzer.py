"""
Analyzes resume quality and generates a detailed score breakdown,
strengths, weaknesses, and actionable suggestions.

Score breakdown (100 pts total):
  - Contact completeness : 15 pts
  - Skills coverage      : 25 pts
  - Resume length        : 15 pts
  - Section coverage     : 20 pts
  - Action verbs         : 15 pts
  - Quantified impact    : 10 pts
"""
import re
import logging

logger = logging.getLogger(__name__)

# Sections expected in a strong resume
EXPECTED_SECTIONS = [
    "experience", "education", "skills", "projects",
    "summary", "objective", "certifications",
    "achievements", "internship", "publications"
]

# Strong action verbs
ACTION_VERBS = [
    "developed", "built", "designed", "implemented", "led",
    "managed", "created", "improved", "optimized", "delivered",
    "architected", "engineered", "launched", "achieved", "increased",
    "reduced", "automated", "deployed", "integrated", "collaborated",
    "mentored", "analyzed", "resolved", "maintained", "established",
    "streamlined", "migrated", "refactored", "scaled", "secured"
]

# ATS-friendly section headers
ATS_SECTIONS = [
    "work experience", "professional experience", "education",
    "skills", "technical skills", "certifications", "projects",
    "summary", "objective", "achievements"
]

# Patterns that indicate quantified achievements
QUANTIFIED_PATTERNS = [
    r'\d+\s*%',           # percentages
    r'\$\s*\d+',          # dollar amounts
    r'\d+\s*(users|clients|customers|employees|team members)',
    r'(increased|reduced|improved|decreased|grew|saved)\s.*\d+',
    r'\d+\+?\s*(projects|applications|systems|features)',
    r'(x\d+|\d+x)\s*(faster|improvement|growth)',
]


def analyze_resume(text: str, extracted: dict) -> dict:
    """
    Generate a quality score and actionable feedback for a resume.

    Args:
        text      : Full cleaned resume text
        extracted : Structured data from extractor.py

    Returns:
        Dict with score, ats_score, word_count, strengths, weaknesses, suggestions
    """
    text_lower = text.lower()
    words = text.split()
    word_count = len(words)
    skills = extracted.get("skills", [])

    scores = {}

    # ── 1. Contact completeness (15 pts) ──────────────────────────────────────
    contact = 0
    if extracted.get("name", "Not found") != "Not found":       contact += 5
    if extracted.get("email", "Not found") != "Not found":      contact += 5
    if extracted.get("phone", "Not found") != "Not found":      contact += 5
    scores["contact"] = contact

    # ── 2. Skills coverage (25 pts) ───────────────────────────────────────────
    # Bonus for having a dedicated skills section
    has_skills_section = "skills" in text_lower or "technical skills" in text_lower
    skill_pts = min(20, len(skills) * 2)
    if has_skills_section:
        skill_pts = min(25, skill_pts + 5)
    scores["skills"] = skill_pts

    # ── 3. Resume length (15 pts) ─────────────────────────────────────────────
    if 350 <= word_count <= 750:
        scores["length"] = 15       # Ideal
    elif 250 <= word_count < 350 or 750 < word_count <= 1000:
        scores["length"] = 10       # Acceptable
    elif 150 <= word_count < 250 or 1000 < word_count <= 1400:
        scores["length"] = 6        # Too short or slightly long
    else:
        scores["length"] = 2        # Way too short or way too long

    # ── 4. Section coverage (20 pts) ──────────────────────────────────────────
    found_sections = sum(1 for s in EXPECTED_SECTIONS if s in text_lower)
    scores["sections"] = min(20, found_sections * 4)

    # ── 5. Action verbs (15 pts) ──────────────────────────────────────────────
    action_count = sum(1 for v in ACTION_VERBS if v in text_lower)
    scores["action_verbs"] = min(15, action_count * 2)

    # ── 6. Quantified impact (10 pts) ─────────────────────────────────────────
    quant_count = sum(
        1 for p in QUANTIFIED_PATTERNS
        if re.search(p, text_lower)
    )
    scores["quantified"] = min(10, quant_count * 3)

    total_score = min(100, sum(scores.values()))

    # ── ATS Score ─────────────────────────────────────────────────────────────
    ats_score = _compute_ats_score(text, text_lower, skills, found_sections)

    # ── Strengths ─────────────────────────────────────────────────────────────
    strengths = []
    if scores["contact"] == 15:
        strengths.append("Complete contact information (name, email, phone)")
    if len(skills) >= 10:
        strengths.append(f"Excellent skills coverage ({len(skills)} skills detected)")
    elif len(skills) >= 6:
        strengths.append(f"Good range of skills ({len(skills)} skills detected)")
    if 350 <= word_count <= 750:
        strengths.append(f"Ideal resume length ({word_count} words — concise and detailed)")
    if found_sections >= 5:
        strengths.append("Well-structured resume with all key sections present")
    if action_count >= 6:
        strengths.append(f"Strong use of action verbs ({action_count} found)")
    if quant_count >= 2:
        strengths.append("Good use of quantified achievements with numbers")
    if ats_score >= 70:
        strengths.append("ATS-friendly formatting detected")

    # ── Weaknesses ────────────────────────────────────────────────────────────
    weaknesses = []
    if extracted.get("name", "Not found") == "Not found":
        weaknesses.append("Name not detected — ensure it's at the top of your resume")
    if extracted.get("email", "Not found") == "Not found":
        weaknesses.append("Email address missing — critical for recruiter contact")
    if extracted.get("phone", "Not found") == "Not found":
        weaknesses.append("Phone number missing — add it near the top")
    if len(skills) < 5:
        weaknesses.append(f"Very few skills detected ({len(skills)}) — expand your skills section")
    elif len(skills) < 8:
        weaknesses.append(f"Skills section could be stronger — only {len(skills)} skills detected")
    if word_count < 200:
        weaknesses.append(f"Resume is too short ({word_count} words) — add more detail to experience")
    elif word_count > 1200:
        weaknesses.append(f"Resume is too long ({word_count} words) — aim for 1 page (350-750 words)")
    if found_sections < 3:
        weaknesses.append("Missing key sections — add Experience, Education, and Skills sections")
    if action_count < 3:
        weaknesses.append("Weak use of action verbs — start bullets with strong verbs")
    if quant_count == 0:
        weaknesses.append("No quantified achievements — add numbers to show impact")
    if ats_score < 50:
        weaknesses.append("Low ATS score — use standard section headers and more keywords")

    # ── Suggestions ───────────────────────────────────────────────────────────
    suggestions = []
    if quant_count < 3:
        suggestions.append(
            "Quantify achievements with numbers (e.g. 'Reduced load time by 40%', 'Led team of 5')"
        )
    if action_count < 5:
        suggestions.append(
            "Start every bullet point with an action verb (Built, Designed, Led, Optimized, Delivered)"
        )
    if len(skills) < 12:
        suggestions.append(
            "Expand your skills section — list all relevant technologies, tools, and frameworks"
        )
    if "projects" not in text_lower:
        suggestions.append(
            "Add a Projects section with GitHub links — crucial for tech roles"
        )
    if "summary" not in text_lower and "objective" not in text_lower:
        suggestions.append(
            "Add a 2-3 line professional summary at the top tailored to your target role"
        )
    if "certifications" not in text_lower:
        suggestions.append(
            "Add relevant certifications (AWS, Google, HuggingFace, Coursera, etc.)"
        )
    if "linkedin" not in text_lower:
        suggestions.append("Add your LinkedIn profile URL to your contact section")
    if "github" not in text_lower:
        suggestions.append("Add your GitHub profile URL — essential for developer roles")
    suggestions.append(
        "Tailor your resume for each application by mirroring the job description keywords"
    )

    return {
        "score": total_score,
        "ats_score": ats_score,
        "word_count": word_count,
        "score_breakdown": scores,
        "strengths":   strengths[:6] if strengths else ["Resume has basic structure in place"],
        "weaknesses":  weaknesses[:6] if weaknesses else ["No major structural issues detected"],
        "suggestions": suggestions[:7]
    }


def _compute_ats_score(text: str, text_lower: str,
                        skills: list, sections_found: int) -> int:
    """
    Compute ATS (Applicant Tracking System) compatibility score.

    ATS systems favour:
    - Standard section headers
    - Keyword density
    - Plain text (no tables/graphics)
    - Contact info present
    - Consistent formatting
    """
    score = 0

    # 1. Standard section headers (30 pts)
    ats_headers_found = sum(1 for h in ATS_SECTIONS if h in text_lower)
    score += min(30, ats_headers_found * 5)

    # 2. Keyword / skills density (35 pts)
    score += min(35, len(skills) * 3)

    # 3. Contact info present (20 pts)
    if re.search(r'[\w\.\+\-]+@[\w\.\-]+\.[a-zA-Z]{2,}', text):
        score += 10
    if re.search(r'\b\d{10}\b|\+\d{1,3}[\s\-]\d+', text):
        score += 10

    # 4. File is plain-text parseable — reward longer, structured text (15 pts)
    word_count = len(text.split())
    if word_count >= 300:
        score += 10
    if sections_found >= 4:
        score += 5

    return min(100, score)
