"""
Resume Parser — extract text from PDF / DOCX
"""

import io
import re
from typing import Dict, Any


# ─── PDF Extraction ──────────────────────────────────────────────────────────
def extract_pdf(file_bytes: bytes) -> str:
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        return f"[PDF extraction error: {e}]"


# ─── DOCX Extraction ─────────────────────────────────────────────────────────
def extract_docx(file_bytes: bytes) -> str:
    try:
        import docx
        doc = docx.Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also extract tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())
        return "\n".join(paragraphs)
    except Exception as e:
        return f"[DOCX extraction error: {e}]"


# ─── Smart Section Parser ────────────────────────────────────────────────────
SECTION_PATTERNS = {
    "contact":    r"(contact|email|phone|linkedin|github|address)",
    "summary":    r"(summary|objective|profile|about)",
    "experience": r"(experience|employment|work history|career|professional)",
    "education":  r"(education|academic|degree|university|college)",
    "skills":     r"(skills|technologies|competencies|tools|expertise)",
    "projects":   r"(projects|portfolio|work samples)",
    "certifications": r"(certifications?|licenses?|credentials?|awards?)",
    "languages":  r"(languages?|spoken|written)",
    "interests":  r"(interests?|hobbies|activities)",
}


def parse_sections(text: str) -> Dict[str, str]:
    """Split resume text into named sections."""
    lines = text.split("\n")
    sections: Dict[str, str] = {}
    current_section = "header"
    current_lines = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            current_lines.append("")
            continue
        matched = False
        for section, pattern in SECTION_PATTERNS.items():
            if re.search(pattern, stripped.lower()) and len(stripped) < 60:
                # Save previous section
                sections[current_section] = "\n".join(current_lines).strip()
                current_section = section
                current_lines = []
                matched = True
                break
        if not matched:
            current_lines.append(line)

    sections[current_section] = "\n".join(current_lines).strip()
    return sections


# ─── Contact Info Extraction ─────────────────────────────────────────────────
def extract_contact(text: str) -> Dict[str, str]:
    contact = {}

    email_match = re.search(r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}", text)
    if email_match:
        contact["email"] = email_match.group()

    phone_match = re.search(r"(\+?\d[\d\s\-().]{8,}\d)", text)
    if phone_match:
        contact["phone"] = phone_match.group().strip()

    linkedin_match = re.search(r"linkedin\.com/in/[\w-]+", text, re.I)
    if linkedin_match:
        contact["linkedin"] = linkedin_match.group()

    github_match = re.search(r"github\.com/[\w-]+", text, re.I)
    if github_match:
        contact["github"] = github_match.group()

    return contact


# ─── Skills Extraction ───────────────────────────────────────────────────────
TECH_SKILLS = [
    "python", "java", "javascript", "typescript", "react", "angular", "vue",
    "node.js", "express", "django", "flask", "fastapi", "spring", "sql",
    "mysql", "postgresql", "mongodb", "redis", "aws", "azure", "gcp",
    "docker", "kubernetes", "terraform", "git", "linux", "bash", "c++",
    "c#", ".net", "ruby", "rails", "php", "laravel", "go", "rust",
    "machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn",
    "pandas", "numpy", "spark", "hadoop", "tableau", "power bi", "excel",
    "figma", "photoshop", "html", "css", "rest api", "graphql", "microservices",
    "agile", "scrum", "ci/cd", "jenkins", "github actions",
]

SOFT_SKILLS = [
    "leadership", "communication", "teamwork", "problem solving", "analytical",
    "project management", "time management", "adaptability", "creativity",
    "critical thinking", "collaboration", "presentation", "mentoring",
]


def extract_skills(text: str) -> Dict[str, list]:
    text_lower = text.lower()
    found_tech = [s for s in TECH_SKILLS if s in text_lower]
    found_soft = [s for s in SOFT_SKILLS if s in text_lower]
    return {"technical": found_tech, "soft": found_soft}


# ─── Full Parse ──────────────────────────────────────────────────────────────
def parse_resume(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        text = extract_pdf(file_bytes)
    elif ext in ("docx", "doc"):
        text = extract_docx(file_bytes)
    else:
        text = file_bytes.decode("utf-8", errors="ignore")

    sections = parse_sections(text)
    contact  = extract_contact(text)
    skills   = extract_skills(text)

    # Word & character counts
    words = len(text.split())
    chars = len(text)

    return {
        "text":     text,
        "sections": sections,
        "contact":  contact,
        "skills":   skills,
        "stats":    {"words": words, "chars": chars, "sections": len(sections)},
        "filename": filename,
    }
import re

def _tokenize(text):

    if not text:
        return []

    text = text.lower()

    tokens = re.findall(r'\b[a-zA-Z]+\b', text)

    return tokens