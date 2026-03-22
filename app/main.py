"""
Entry point for the AI Resume Analyzer FastAPI application.
"""
import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.utils.config import UPLOAD_DIR
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="AI Resume Analyzer & Matcher",
    description="Upload resumes, analyze quality, and match against job descriptions using NLP + Groq Llama 3.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(router, prefix="/api")


@app.get("/", tags=["Health"])
def root():
    return {"status": "running", "message": "AI Resume Analyzer is live!", "docs": "/docs"}
