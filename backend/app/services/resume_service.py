"""PDF validation and text extraction via PyMuPDF (fitz)."""

import re
from pathlib import Path
from typing import Any
from uuid import uuid4

import pymupdf  # PyMuPDF
from fastapi import HTTPException, UploadFile, status

from app.config import UPLOAD_DIR, settings

KNOWN_SKILLS = [
    "Python", "Java", "C++", "C", "JavaScript", "TypeScript", "HTML", "HTML5", "CSS", "CSS3",
    "React", "Next.js", "Vue", "Angular", "Tailwind CSS", "Bootstrap", "Node.js", "Express",
    "FastAPI", "Django", "Flask", "Spring Boot", "REST API", "GraphQL",
    "SQL", "SQLite", "MySQL", "PostgreSQL", "MongoDB", "Redis", "Firebase",
    "Git", "GitHub", "Docker", "Kubernetes", "AWS", "GCP", "Azure", "Linux", "Bash",
    "Terraform", "CI/CD", "GitHub Actions", "Nginx",
    "Pandas", "NumPy", "Scikit-Learn", "PyTorch", "TensorFlow", "Keras", "OpenCV",
    "NLP", "Machine Learning", "Deep Learning", "RAG", "LangChain", "Gemini",
    "Power BI", "Tableau", "Excel", "Matplotlib", "Seaborn", "Statistics", "DAX",
    "Figma", "Wireframing", "Prototyping", "UI/UX", "Accessibility", "Design Systems",
    "Arduino", "ESP32", "STM32", "FreeRTOS", "Embedded C", "UART", "SPI", "I2C", "MQTT", "KiCad",
    "Wireshark", "Nmap", "Burp Suite", "OWASP", "SIEM", "Kali Linux", "Cryptography",
    "Data Structures", "Algorithms", "OOP", "Unit Testing", "Pytest", "JUnit", "Postman", "JWT",
]

SECTION_PATTERNS = {
    "Contact / Header": r"(email|@|linkedin|github|phone|\+?\d{10})",
    "Summary / Objective": r"\b(summary|objective|about me|profile)\b",
    "Education": r"\b(education|b\.?tech|b\.?e|b\.?sc|m\.?tech|m\.?sc|college|university|cgpa|gpa)\b",
    "Skills": r"\b(skills|technical skills|technologies|tools|languages)\b",
    "Projects": r"\b(projects|academic projects|personal projects|capstone)\b",
    "Experience / Internships": r"\b(experience|internship|intern|work history|employment)\b",
    "Certifications / Achievements": r"\b(certification|certificates|achievements|awards|hackathons|publications)\b",
}


async def save_and_extract_pdf(upload: UploadFile, user_id: int) -> dict[str, Any]:
    filename = (upload.filename or "").strip()
    if not filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please select a PDF file to upload.")

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files (.pdf) are supported for resume analysis.",
        )

    content = await upload.read()
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded PDF file is empty.")

    if len(content) > settings.MAX_RESUME_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the {settings.MAX_RESUME_SIZE_MB} MB upload limit.",
        )

    # Validate PDF magic header bytes (%PDF-)
    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file content. Please upload a valid PDF resume.",
        )

    user_dir = UPLOAD_DIR / f"user_{user_id}"
    user_dir.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", Path(filename).name)[:100]
    stored_path = user_dir / f"{uuid4().hex}_{safe_name}"
    stored_path.write_bytes(content)

    try:
        doc = pymupdf.open(stream=content, filetype="pdf")
        page_count = len(doc)
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text("text"))
        doc.close()
    except Exception:
        if stored_path.exists():
            stored_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not read text from this PDF. It may be corrupted or password-protected.",
        )

    extracted_text = "\n".join(text_parts).strip()
    if len(extracted_text) < 25:
        if stored_path.exists():
            stored_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No selectable text found in this PDF. Please upload a text-based PDF (not a scanned image).",
        )

    return {
        "filename": Path(filename).name[:200],
        "stored_path": str(stored_path),
        "file_size": len(content),
        "page_count": page_count,
        "extracted_text": extracted_text[:30000],
    }


def extract_skills_from_text(text: str) -> list[str]:
    lower = f" {text.lower()} "
    found: list[str] = []
    seen: set[str] = set()
    for skill in KNOWN_SKILLS:
        s_low = skill.lower()
        if s_low in ("c", "r"):
            pattern = rf"(?<![a-z0-9+#]){re.escape(s_low)}(?![a-z0-9+#])"
            matched = bool(re.search(pattern, lower))
        else:
            pattern = rf"(?<![a-z0-9]){re.escape(s_low)}(?![a-z0-9])"
            matched = bool(re.search(pattern, lower))
        if matched and s_low not in seen:
            seen.add(s_low)
            found.append(skill)
    return found


def detect_resume_sections(text: str) -> tuple[list[str], list[str]]:
    present = []
    missing = []
    lower = text.lower()
    for section, pattern in SECTION_PATTERNS.items():
        if re.search(pattern, lower, flags=re.IGNORECASE):
            present.append(section)
        else:
            missing.append(section)
    return present, missing


def extract_education_snippet(text: str) -> list[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    edu_keywords = ("university", "college", "institute", "b.tech", "b.e", "b.sc", "m.tech", "m.sc", "cgpa", "gpa", "bachelor", "master")
    snippets = []
    for line in lines:
        if any(kw in line.lower() for kw in edu_keywords):
            snippets.append(line[:180])
        if len(snippets) >= 4:
            break
    return snippets


def extract_project_hints(text: str) -> list[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    in_projects = False
    hints = []
    for line in lines:
        low = line.lower()
        if any(h in low for h in ("projects", "academic projects", "personal projects")) and len(line) < 40:
            in_projects = True
            continue
        if in_projects:
            if any(end in low for end in ("education", "experience", "skills", "certifications", "achievements")) and len(line) < 35:
                break
            if len(line) > 12:
                hints.append(line[:180])
            if len(hints) >= 5:
                break
    return hints
