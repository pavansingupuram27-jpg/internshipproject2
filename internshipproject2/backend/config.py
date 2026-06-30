"""Application configuration and environment settings."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIR = BASE_DIR / "frontend"
UPLOAD_DIR = BACKEND_DIR / "uploads"
STATIC_DIR = BACKEND_DIR / "static"

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'resume_parser.db'}")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
MAX_CONTENT_LENGTH = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".docx"}
SKILL_DATA = [
    "Python",
    "Java",
    "C++",
    "SQL",
    "JavaScript",
    "HTML",
    "CSS",
    "React",
    "Angular",
    "Node.js",
    "Machine Learning",
    "Deep Learning",
    "TensorFlow",
    "PyTorch",
    "Flask",
    "FastAPI",
    "Django",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "Git",
    "Linux",
    "Power BI",
    "Excel",
    "MongoDB",
    "PostgreSQL",
    "MySQL",
]
