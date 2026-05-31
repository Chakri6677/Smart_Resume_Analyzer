"""
Resume PDF Generator — Smart Resume AI
Generates styled PDFs from built resume data
"""

import io
from typing import Dict, Any

try:
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm, mm
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    HRFlowable, Table, TableStyle)
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False


# ── Color palettes per template ───────────────────────────────────────────────
PALETTES = {
    "modern":       {"primary": "#00d4ff", "secondary": "#7c3aed", "dark": "#0a0e1a",  "text": "#1e293b"},
    "minimal":      {"primary": "#1e293b", "secondary": "#64748b", "dark": "#0f172a",  "text": "#334155"},
    "professional": {"primary": "#1d4ed8", "secondary": "#2563eb", "dark": "#1e3a5f",  "text": "#1e293b"},
    "creative":     {"primary": "#f43f5e", "secondary": "#f59e0b", "dark": "#18181b",  "text": "#27272a"},
}


def _hex_to_color(hex_str: str):
    hex_str = hex_str.lstrip("#")
    r, g, b = int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)
    return colors.Color(r/255, g/255, b/255)


def generate_pdf(resume_data: Dict, template: str = "modern") -> bytes:
    """Generate a PDF resume and return as bytes."""

    if not REPORTLAB_OK:
        # Fallback: plain text
        text = _to_plain_text(resume_data)
        return text.encode("utf-8")

    palette = PALETTES.get(template, PALETTES["modern"])
    primary   = _hex_to_color(palette["primary"])
    dark      = _hex_to_color(palette["dark"])
    text_col  = _hex_to_color(palette["text"])

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=1.8*cm, rightMargin=1.8*cm,
        topMargin=1.5*cm, bottomMargin=1.5*cm,
    )

    styles = getSampleStyleSheet()
    story  = []

    # ── Name & Contact ────────────────────────────────────────────────────────
    name_style = ParagraphStyle("Name", fontSize=22, fontName="Helvetica-Bold",
                                textColor=dark, spaceAfter=2, alignment=TA_CENTER)
    sub_style  = ParagraphStyle("Sub",  fontSize=9,  fontName="Helvetica",
                                textColor=colors.HexColor("#64748b"), alignment=TA_CENTER, spaceAfter=8)
    story.append(Paragraph(resume_data.get("name", "Your Name"), name_style))

    contact_parts = []
    for key in ("email", "phone", "linkedin", "location"):
        if resume_data.get(key):
            contact_parts.append(resume_data[key])
    story.append(Paragraph("  ·  ".join(contact_parts), sub_style))
    story.append(HRFlowable(width="100%", thickness=2, color=primary, spaceAfter=10))

    # ── Helper: section header ────────────────────────────────────────────────
    sec_style = ParagraphStyle("Section", fontSize=11, fontName="Helvetica-Bold",
                               textColor=primary, spaceAfter=4, spaceBefore=10)
    body_style = ParagraphStyle("Body", fontSize=9, fontName="Helvetica",
                                textColor=text_col, spaceAfter=3, leading=14)
    bold_style = ParagraphStyle("Bold", fontSize=9.5, fontName="Helvetica-Bold",
                                textColor=text_col, spaceAfter=1)

    def section(title: str):
        story.append(Paragraph(title.upper(), sec_style))
        story.append(HRFlowable(width="100%", thickness=0.5,
                                color=colors.HexColor("#e2e8f0"), spaceAfter=4))

    # ── Summary ───────────────────────────────────────────────────────────────
    if resume_data.get("summary"):
        section("Professional Summary")
        story.append(Paragraph(resume_data["summary"], body_style))

    # ── Experience ────────────────────────────────────────────────────────────
    if resume_data.get("experience"):
        section("Experience")
        for exp in resume_data["experience"]:
            story.append(Paragraph(f"{exp.get('title','')} — {exp.get('company','')}", bold_style))
            story.append(Paragraph(f"{exp.get('dates','')}  |  {exp.get('location','')}", sub_style))
            for bullet in exp.get("bullets", []):
                story.append(Paragraph(f"• {bullet}", body_style))
            story.append(Spacer(1, 4))

    # ── Education ─────────────────────────────────────────────────────────────
    if resume_data.get("education"):
        section("Education")
        for edu in resume_data["education"]:
            story.append(Paragraph(f"{edu.get('degree','')} — {edu.get('institution','')}", bold_style))
            story.append(Paragraph(f"{edu.get('dates','')}  |  GPA: {edu.get('gpa','')}", sub_style))
            story.append(Spacer(1, 4))

    # ── Skills ────────────────────────────────────────────────────────────────
    if resume_data.get("skills"):
        section("Skills")
        skills_text = "  ·  ".join(resume_data["skills"])
        story.append(Paragraph(skills_text, body_style))

    # ── Projects ─────────────────────────────────────────────────────────────
    if resume_data.get("projects"):
        section("Projects")
        for proj in resume_data["projects"]:
            story.append(Paragraph(proj.get("name", ""), bold_style))
            story.append(Paragraph(proj.get("description", ""), body_style))
            if proj.get("tech"):
                story.append(Paragraph(f"Tech: {', '.join(proj['tech'])}", sub_style))
            story.append(Spacer(1, 4))

    # ── Certifications ────────────────────────────────────────────────────────
    if resume_data.get("certifications"):
        section("Certifications")
        for cert in resume_data["certifications"]:
            story.append(Paragraph(f"• {cert}", body_style))

    doc.build(story)
    return buf.getvalue()


def _to_plain_text(data: Dict) -> str:
    """Minimal text fallback when reportlab isn't available."""
    lines = [data.get("name", "Resume"), "=" * 40]
    for key in ("email", "phone", "linkedin"):
        if data.get(key):
            lines.append(data[key])
    lines.append("")
    if data.get("summary"):
        lines += ["SUMMARY", data["summary"], ""]
    if data.get("skills"):
        lines += ["SKILLS", ", ".join(data["skills"]), ""]
    return "\n".join(lines)
