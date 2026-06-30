"""Flask application for the Automated Resume Parser."""

from __future__ import annotations

import csv
import io
import os
from pathlib import Path

from flask import Flask, abort, jsonify, request, send_file, send_from_directory
from flask_cors import CORS
from sqlalchemy import or_

from config import BACKEND_DIR, FRONTEND_DIR, UPLOAD_DIR
from database import SessionLocal, init_db
from models import Candidate
from parser import parse_resume
from utils import candidate_to_payload, save_upload, validate_file

init_db()

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
CORS(app)


@app.get("/health")
def health() -> tuple[dict, int]:
    """Simple health check endpoint."""
    return jsonify({"status": "ok"}), 200


@app.post("/upload")
def upload_resume():
    """Upload a resume, parse it, and store candidate details."""
    try:
        file_storage = request.files.get("file")
        extension = validate_file(file_storage)
        destination = save_upload(file_storage)

        parsed_data = parse_resume(destination, file_storage.filename)

        db = SessionLocal()
        try:
            existing = db.query(Candidate).filter(Candidate.email == parsed_data.get("email")).first() if parsed_data.get("email") else None
            if existing:
                return jsonify({"status": "duplicate", "candidate": existing.name, "id": existing.id}), 200

            candidate = Candidate(
                name=parsed_data.get("name") or "Unknown Candidate",
                email=parsed_data.get("email") or "",
                phone=parsed_data.get("phone") or "",
                address=parsed_data.get("address") or "",
                linkedin=parsed_data.get("linkedin") or "",
                github=parsed_data.get("github") or "",
                education=parsed_data.get("education") or "",
                experience=parsed_data.get("experience") or "",
                skills=parsed_data.get("skills") or "",
                certifications=parsed_data.get("certifications") or "",
                languages=parsed_data.get("languages") or "",
                projects=parsed_data.get("projects") or "",
                resume_file=parsed_data.get("resume_file") or destination.name,
                summary=parsed_data.get("summary") or "",
            )
            db.add(candidate)
            db.commit()
            db.refresh(candidate)
            return jsonify({"status": "success", "candidate": candidate.name, "id": candidate.id}), 201
        finally:
            db.close()
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    except Exception as exc:  # pragma: no cover - safety net
        return jsonify({"status": "error", "message": f"Parsing failed: {exc}"}), 500


@app.get("/candidates")
def list_candidates():
    """Return all stored candidates."""
    db = SessionLocal()
    try:
        candidates = db.query(Candidate).order_by(Candidate.created_at.desc()).all()
        return jsonify([candidate_to_payload(candidate) for candidate in candidates]), 200
    finally:
        db.close()


@app.get("/candidate/<int:candidate_id>")
def get_candidate(candidate_id: int):
    """Return one candidate record and its details."""
    db = SessionLocal()
    try:
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            return jsonify({"status": "error", "message": "Candidate not found"}), 404
        return jsonify(candidate_to_payload(candidate)), 200
    finally:
        db.close()


@app.delete("/candidate/<int:candidate_id>")
def delete_candidate(candidate_id: int):
    """Delete a candidate from the database and remove the uploaded file."""
    db = SessionLocal()
    try:
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            return jsonify({"status": "error", "message": "Candidate not found"}), 404

        file_path = UPLOAD_DIR / str(candidate.resume_file)
        if file_path.exists():
            file_path.unlink(missing_ok=True)

        db.delete(candidate)
        db.commit()
        return jsonify({"status": "success", "message": "Candidate deleted"}), 200
    finally:
        db.close()


@app.get("/search")
def search_candidates():
    """Search candidates by name, skills, education, experience, or other fields."""
    query = request.args.get("q", "").strip().lower()
    skill = request.args.get("skill", "").strip().lower()
    education = request.args.get("education", "").strip().lower()
    experience = request.args.get("experience", "").strip().lower()
    name = request.args.get("name", "").strip().lower()
    email = request.args.get("email", "").strip().lower()
    phone = request.args.get("phone", "").strip().lower()
    projects = request.args.get("projects", "").strip().lower()
    languages = request.args.get("languages", "").strip().lower()
    certifications = request.args.get("certifications", "").strip().lower()

    db = SessionLocal()
    try:
        candidates = db.query(Candidate).all()
        results = []
        for candidate in candidates:
            payload = candidate_to_payload(candidate)
            haystack = " ".join(
                [
                    payload.get("name", ""),
                    payload.get("email", ""),
                    payload.get("phone", ""),
                    " ".join(payload.get("skills", [])),
                    " ".join(payload.get("education", [])),
                    " ".join(payload.get("experience", [])),
                    " ".join(payload.get("projects", [])),
                    " ".join(payload.get("languages", [])),
                    " ".join(payload.get("certifications", [])),
                ]
            ).lower()

            if query and query not in haystack:
                continue
            if skill and skill not in " ".join(payload.get("skills", [])).lower():
                continue
            if education and education not in " ".join(payload.get("education", [])).lower():
                continue
            if experience and experience not in " ".join(payload.get("experience", [])).lower():
                continue
            if name and name not in payload.get("name", "").lower():
                continue
            if email and email not in payload.get("email", "").lower():
                continue
            if phone and phone not in payload.get("phone", "").lower():
                continue
            if projects and projects not in " ".join(payload.get("projects", [])).lower():
                continue
            if languages and languages not in " ".join(payload.get("languages", [])).lower():
                continue
            if certifications and certifications not in " ".join(payload.get("certifications", [])).lower():
                continue
            results.append(payload)
        return jsonify(results), 200
    finally:
        db.close()


@app.get("/stats")
def statistics():
    """Return simple dashboard metrics."""
    db = SessionLocal()
    try:
        candidates = db.query(Candidate).all()
        skills = set()
        for candidate in candidates:
            skills.update(candidate_to_payload(candidate).get("skills", []))
        return jsonify({
            "total_candidates": len(candidates),
            "skills_count": len(skills),
            "recent_uploads": min(5, len(candidates)),
        }), 200
    finally:
        db.close()


@app.get("/export/csv")
def export_csv():
    """Export all candidates as a CSV file."""
    db = SessionLocal()
    try:
        candidates = db.query(Candidate).all()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["id", "name", "email", "phone", "skills", "education", "experience"])
        for candidate in candidates:
            payload = candidate_to_payload(candidate)
            writer.writerow([
                payload["id"],
                payload["name"],
                payload["email"],
                payload["phone"],
                "; ".join(payload.get("skills", [])),
                "; ".join(payload.get("education", [])),
                "; ".join(payload.get("experience", [])),
            ])
        output.seek(0)
        return send_file(io.BytesIO(output.getvalue().encode("utf-8")), mimetype="text/csv", as_attachment=True, download_name="candidates.csv")
    finally:
        db.close()


@app.get("/download/<int:candidate_id>")
def download_resume(candidate_id: int):
    """Download the uploaded resume file for a candidate."""
    db = SessionLocal()
    try:
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate or not candidate.resume_file:
            return jsonify({"status": "error", "message": "Resume not found"}), 404
        file_path = UPLOAD_DIR / candidate.resume_file
        if not file_path.exists():
            return jsonify({"status": "error", "message": "Resume file is missing"}), 404
        return send_file(file_path, as_attachment=True, download_name=candidate.resume_file)
    finally:
        db.close()


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path: str):
    """Serve the frontend HTML pages and static files."""
    if path in {"", "index.html"}:
        return send_from_directory(FRONTEND_DIR, "index.html")
    if path in {"upload.html", "results.html"}:
        return send_from_directory(FRONTEND_DIR, path)
    if path.endswith((".html", ".css", ".js", ".png", ".jpg", ".svg")):
        return send_from_directory(FRONTEND_DIR, path)
    abort(404)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
