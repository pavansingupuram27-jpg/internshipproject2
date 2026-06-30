"""Utility helpers for validation, file handling, and text normalization."""

from __future__ import annotations

import json
import re
import uuid
from pathlib import Path
from typing import Any

from werkzeug.utils import secure_filename

from config import ALLOWED_EXTENSIONS, MAX_CONTENT_LENGTH, SKILL_DATA, UPLOAD_DIR


def validate_file(file_storage: Any) -> str:
    """Validate uploaded file size and extension."""
    if file_storage is None or file_storage.filename == "":
        raise ValueError("No file selected")

    if file_storage.content_length and file_storage.content_length > MAX_CONTENT_LENGTH:
        raise ValueError("File size exceeds the 16MB limit")

    extension = Path(file_storage.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type. Upload a PDF or DOCX file")

    return extension


def save_upload(file_storage: Any) -> Path:
    """Persist the uploaded file with a secure unique name."""
    extension = Path(file_storage.filename).suffix.lower()
    safe_name = secure_filename(Path(file_storage.filename).stem) or "resume"
    unique_name = f"{safe_name}_{uuid.uuid4().hex[:8]}{extension}"
    destination = UPLOAD_DIR / unique_name
    file_storage.save(destination)
    return destination


def normalize_text(text: str) -> str:
    """Clean and normalize resume text for parsing."""
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def serialize_list(items: list[str] | None) -> str:
    """Convert a list of strings to a semicolon-separated database value."""
    if not items:
        return ""
    return ";".join([item.strip() for item in items if item and item.strip()])


def deserialize_list(value: str | None) -> list[str]:
    """Convert database text back to a Python list."""
    if not value:
        return []
    if isinstance(value, list):
        return value
    return [item.strip() for item in str(value).split(";") if item and item.strip()]


def extract_skills(text: str) -> list[str]:
    """Match skill keywords from a predefined dataset."""
    found: list[str] = []
    lower_text = text.lower()
    for skill in SKILL_DATA:
        if re.search(rf"\b{re.escape(skill.lower())}\b", lower_text):
            found.append(skill)
    return found


def extract_email(text: str) -> str:
    """Extract an email address from text."""
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    """Extract a phone number from text."""
    match = re.search(r"(?:\+?\d[\d -]{8,}\d)", text)
    return match.group(0).strip() if match else ""


def extract_links(text: str) -> tuple[str, str]:
    """Extract LinkedIn and GitHub profile URLs."""
    linkedin_match = re.search(r"https?://(?:www\.)?linkedin\.com/in/[^\s]+", text, re.IGNORECASE)
    github_match = re.search(r"https?://(?:www\.)?github\.com/[^\s]+", text, re.IGNORECASE)
    return (
        linkedin_match.group(0) if linkedin_match else "",
        github_match.group(0) if github_match else "",
    )


def extract_name(text: str) -> str:
    """Fallback name extraction from the first non-empty line."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:8]:
        if re.search(r"\b[A-Z][a-z]+\s+[A-Z][a-z]+\b", line):
            return line
    return ""


def extract_address(text: str) -> str:
    """Try to locate an address-like line."""
    for line in text.splitlines():
        if re.search(r"\b(street|road|lane|avenue|city|state|country|zip|postal)\b", line, re.IGNORECASE):
            return line.strip()
    return ""


def extract_section(text: str, heading: str) -> list[str]:
    """Extract section content between headings such as Education, Experience, Projects."""
    pattern = re.compile(rf"{re.escape(heading)}\s*:?\s*(.*?)(?=\n[A-Z][A-Za-z &/]+:|\Z)", re.IGNORECASE | re.S)
    match = pattern.search(text)
    if not match:
        return []
    lines = [line.strip() for line in match.group(1).splitlines() if line.strip()]
    return lines[:10]


def build_summary(text: str, max_sentences: int = 3) -> str:
    """Create a compact summary from the first sentences of the resume."""
    sentences = re.split(r"(?<=[.!?])\s+", text[:2000])
    return " ".join(sentences[:max_sentences]).strip()


def candidate_to_payload(candidate: Any) -> dict[str, Any]:
    """Convert a candidate ORM record into a JSON-safe payload."""
    return {
        "id": candidate.id,
        "name": candidate.name,
        "email": candidate.email,
        "phone": candidate.phone,
        "address": candidate.address,
        "linkedin": candidate.linkedin,
        "github": candidate.github,
        "education": deserialize_list(candidate.education),
        "experience": deserialize_list(candidate.experience),
        "skills": deserialize_list(candidate.skills),
        "certifications": deserialize_list(candidate.certifications),
        "languages": deserialize_list(candidate.languages),
        "projects": deserialize_list(candidate.projects),
        "resume_file": candidate.resume_file,
        "summary": candidate.summary,
        "created_at": candidate.created_at.isoformat() if candidate.created_at else None,
    }
