"""Resume parsing workflow using spaCy, PDF parsing, and document parsing."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import docx
import pdfplumber
import spacy

from utils import (
    build_summary,
    extract_address,
    extract_email,
    extract_links,
    extract_name,
    extract_phone,
    extract_section,
    extract_skills,
    normalize_text,
    serialize_list,
)

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = spacy.blank("en")


def extract_text_from_pdf(path: str | Path) -> str:
    """Extract text from a PDF resume page by page."""
    text_parts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text() or ""
            text_parts.append(extracted)
    return "\n".join(text_parts)


def extract_text_from_docx(path: str | Path) -> str:
    """Extract paragraphs from a DOCX resume."""
    document = docx.Document(path)
    paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
    return "\n".join(paragraphs)


def extract_text(path: str | Path, extension: str) -> str:
    """Dispatch to the appropriate parser based on file type."""
    if extension == ".pdf":
        return extract_text_from_pdf(path)
    if extension == ".docx":
        return extract_text_from_docx(path)
    raise ValueError("Unsupported file type")


def infer_education(text: str) -> list[str]:
    """Use regex heuristics to identify education mentions."""
    education_patterns = [
        r"\b(B\.Tech|BTech|Bachelor|Master|MBA|M\.Tech|MTech|MCA|B\.E|BE|Diploma|High School|School|University|College|PhD|Ph\.D)\b",
    ]
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    matches: list[str] = []
    for line in lines:
        if any(re.search(pattern, line, re.IGNORECASE) for pattern in education_patterns):
            matches.append(line)
    return matches[:8]


def infer_experience(text: str) -> list[str]:
    """Extract experience-like lines from the resume."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    matches: list[str] = []
    for line in lines:
        if re.search(r"\b(experience|developer|engineer|analyst|intern|manager|lead|consultant|specialist|assistant|coordinator)\b", line, re.IGNORECASE):
            matches.append(line)
    return matches[:8]


def infer_projects(text: str) -> list[str]:
    """Collect project-related lines from the resume."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    matches = [line for line in lines if re.search(r"\b(project|portfolio|application|system|website)\b", line, re.IGNORECASE)]
    return matches[:8]


def infer_languages(text: str) -> list[str]:
    """Infer languages from common language names and known vocabulary."""
    languages = ["English", "Hindi", "French", "Spanish", "German", "Arabic", "Tamil", "Telugu"]
    found = [lang for lang in languages if re.search(rf"\b{re.escape(lang.lower())}\b", text.lower())]
    return found


def infer_certifications(text: str) -> list[str]:
    """Collect certification-like lines from the resume."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    matches = [line for line in lines if re.search(r"\b(certification|certificate|aws|azure|oracle|google|microsoft|scrum|pmp)\b", line, re.IGNORECASE)]
    return matches[:8]


def parse_resume(path: str | Path, filename: str) -> dict[str, Any]:
    """Parse a resume file and return structured candidate data."""
    extension = Path(filename).suffix.lower()
    raw_text = extract_text(path, extension)
    normalized = normalize_text(raw_text)

    doc = nlp(normalized)
    entities = [ent.text.strip() for ent in doc.ents if ent.label_ in {"PERSON", "ORG", "DATE", "GPE", "LOC"}]

    email = extract_email(normalized)
    phone = extract_phone(normalized)
    linkedin, github = extract_links(normalized)
    name = extract_name(normalized) or (entities[0] if entities else "")
    address = extract_address(normalized)
    skills = extract_skills(normalized)
    education = infer_education(normalized)
    experience = infer_experience(normalized)
    projects = infer_projects(normalized)
    languages = infer_languages(normalized)
    certifications = infer_certifications(normalized)
    summary = build_summary(normalized)

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "address": address,
        "linkedin": linkedin,
        "github": github,
        "education": serialize_list(education),
        "experience": serialize_list(experience),
        "skills": serialize_list(skills),
        "certifications": serialize_list(certifications),
        "languages": serialize_list(languages),
        "projects": serialize_list(projects),
        "resume_file": str(path.name),
        "summary": summary,
        "entities": entities,
    }
