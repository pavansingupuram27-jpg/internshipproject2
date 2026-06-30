# Automated Resume Parser

## Overview
This project is a production-ready internship-grade resume parser that accepts PDF and DOCX resumes, extracts structured candidate information, stores it in a database, and exposes both a REST API and a simple HR dashboard.

## Features
- Resume upload for PDF and DOCX files
- NLP-based extraction using spaCy
- Regex extraction for email, phone, LinkedIn, and GitHub
- Skill matching against a predefined dataset
- Candidate search and detail views
- PostgreSQL-ready SQLAlchemy configuration with SQLite fallback for local testing
- CSV export and resume download

## Folder Structure
- backend/ contains the Flask API, parser logic, database layer, uploads, and static assets
- frontend/ contains the dashboard pages and JavaScript

## Installation
1. Create and activate a Python 3.11 virtual environment.
2. Install dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```
3. Optionally download the spaCy English model:
   ```bash
   python -m spacy download en_core_web_sm
   ```

## Database Setup
Set the DATABASE_URL environment variable for PostgreSQL if desired:
```bash
export DATABASE_URL="postgresql://user:password@localhost:5432/resume_parser"
```
If no variable is provided, the app falls back to a local SQLite database.

## Run the Application
```bash
python backend/app.py
```
Then open http://localhost:5000/.

## API Documentation
- POST /upload
- GET /candidates
- GET /candidate/<id>
- DELETE /candidate/<id>
- GET /search
- GET /stats
- GET /export/csv

## Screenshots Placeholder
- Add screenshots of the home dashboard, upload flow, and candidate results page here.

## Future Improvements
- Better NLP extraction accuracy
- Bulk upload support
- Resume scoring and duplicate detection enhancements
- Authentication and role-based access
