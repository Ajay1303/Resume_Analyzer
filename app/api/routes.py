"""
API routes:
  POST /upload  — Upload resume file → parse, extract, analyze
  POST /match   — Match resume text vs job description
"""
import os
import uuid
import logging
from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, File
from app.models.schemas import ResumeAnalysisResponse, MatchRequest, MatchResponse
from app.services.parser import parse_resume
from app.services.extractor import extract_info
from app.services.analyzer import analyze_resume
from app.services.matcher import match_resume_to_jd
from app.utils.config import UPLOAD_DIR, MAX_FILE_SIZE_MB, ALLOWED_EXTENSIONS

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/upload", response_model=ResumeAnalysisResponse, tags=["Resume"])
async def upload_resume(file: UploadFile = File(...)):
    """
    Upload a PDF or DOCX resume.
    Returns parsed information + quality analysis score.
    """
    # ── Validate file extension ───────────────────────────────────────────────
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Only PDF and DOCX are allowed."
        )

    # ── Validate file size ────────────────────────────────────────────────────
    content = await file.read()
    size_mb = len(content) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File too large ({size_mb:.1f}MB). Maximum allowed is {MAX_FILE_SIZE_MB}MB."
        )

    # ── Save file temporarily ─────────────────────────────────────────────────
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    try:
        with open(file_path, "wb") as f:
            f.write(content)

        # ── Parse → Extract → Analyze ─────────────────────────────────────────
        text = parse_resume(file_path)
        extracted = extract_info(text)
        analysis = analyze_resume(text, extracted)

        return ResumeAnalysisResponse(
            name=extracted["name"],
            email=extracted["email"],
            phone=extracted["phone"],
            skills=extracted["skills"],
            education=extracted["education"],
            experience=extracted["experience"],
            score=analysis["score"],
            ats_score=analysis["ats_score"],
            word_count=analysis["word_count"],
            strengths=analysis["strengths"],
            weaknesses=analysis["weaknesses"],
            suggestions=analysis["suggestions"]
        )

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Upload error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
    finally:
        # Clean up temp file
        if os.path.exists(file_path):
            os.remove(file_path)


@router.post("/match", response_model=MatchResponse, tags=["Matching"])
def match_resume(request: MatchRequest):
    """
    Compare resume text against a job description.
    Returns semantic match score, skill gaps, and AI feedback.
    """
    if not request.resume_text.strip():
        raise HTTPException(status_code=400, detail="Resume text cannot be empty.")
    if not request.job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    try:
        result = match_resume_to_jd(request.resume_text, request.job_description)
        return MatchResponse(**result)
    except Exception as e:
        logger.error(f"Match error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
