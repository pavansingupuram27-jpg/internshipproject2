from docx import Document
import requests

resume_path = "backend/sample_resume.docx"
document = Document()
document.add_paragraph("John Doe")
document.add_paragraph("Senior Software Engineer")
document.add_paragraph("Email: john.doe@example.com")
document.add_paragraph("Phone: +1 555 123 4567")
document.add_paragraph("Skills: Python, Flask, SQL, Docker")
document.add_paragraph("Education: B.Tech Computer Science")
document.add_paragraph("Experience: 3 years software development")
document.add_paragraph("Projects: Resume Parser")
document.save(resume_path)

with open(resume_path, "rb") as handle:
    response = requests.post(
        "http://127.0.0.1:5000/upload",
        files={
            "file": (
                "sample_resume.docx",
                handle,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        timeout=30,
    )

print(response.status_code)
print(response.text)
