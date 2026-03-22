"""
Pydantic models for API request and response validation.
"""
from pydantic import BaseModel
from typing import Optional


class ResumeAnalysisResponse(BaseModel):
    """Response from POST /upload"""
    name: str
    email: str
    phone: str
    skills: list[str]
    education: list[str]
    experience: list[str]
    score: int                  # 0-100 overall resume quality score
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]
    word_count: int
    ats_score: int              # ATS compatibility score 0-100


class MatchRequest(BaseModel):
    """Request body for POST /match"""
    resume_text: str
    job_description: str


class MatchResponse(BaseModel):
    """Response from POST /match"""
    match_score: int            # 0-100 semantic similarity score
    matched_skills: list[str]
    missing_skills: list[str]
    suggestions: list[str]
    llm_feedback: Optional[str] = None
