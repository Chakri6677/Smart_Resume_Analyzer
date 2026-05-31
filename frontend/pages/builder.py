"""
Resume Builder Page v3 — Smart Resume AI
Generates beautiful HTML-based resume previews + PDF download.
No Word documents — uses proper template rendering.
"""

import streamlit as st
import sys, os, io, re
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))

from data.skills_dataset import POWER_VERBS_DATASET, ROLE_PROFILES_DATASET

TEMPLATES = {
    "modern": {
        "emoji": "💎",
        "desc": "Cyan & violet gradients. Bold, tech-forward.",
        "preview_color": "#00d4ff",
        "header_bg": "linear-gradient(135deg, #0a0e1a 0%, #1a1040 100%)",
        "accent": "#00d4ff",
        "text": "#1e293b",
    },
    "minimal": {
        "emoji": "⬜",
        "desc": "Clean whitespace. Content first. Timeless.",
        "preview_color": "#334155",
        "header_bg": "linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)",
        "accent": "#1e293b",
        "text": "#334155",
    },
    "professional": {
        "emoji": "🏛️",
        "desc": "Navy blue accents. Trusted, corporate-ready.",
        "preview_color": "#1d4ed8",
        "header_bg": "linear-gradient(135deg, #1e3a5f 0%, #1d4ed8 100%)",
        "accent": "#1d4ed8",
        "text": "#1e293b",
    },
    "creative": {
        "emoji": "🎨",
        "desc": "Rose & amber palette. For designers & creatives.",
        "preview_color": "#f43f5e",
        "header_bg": "linear-gradient(135deg, #18181b 0%, #7f1d1d 100%)",
        "accent": "#f43f5e",
        "text": "#27272a",
    },
}

SKILL_SUGGESTIONS = {
    "tech":       ["Python","JavaScript","React","Node.js","SQL","Docker","AWS","Git","TypeScript","REST APIs"],
    "data":       ["Python","R","SQL","Pandas","NumPy","Tableau","Power BI","Machine Learning","Statistics","Spark"],
    "design":     ["Figma","Adobe XD","Photoshop","Illustrator","Sketch","User Research","Prototyping","CSS"],
    "management": ["Agile","Scrum","Jira","Risk Management","Stakeholder Communication","Budgeting","OKRs"],
}


def _build_html_resume(data: dict, template: str) -> str:
    """Build a complete HTML resume string from form data + template."""
    t = TEMPLATES.get(template, TEMPLATES["modern"])
    accent = t["accent"]
    text_col = t["text"]
    header_bg = t["header_bg"]

    name = data.get("name", "Your Name")
    title = data.get("title", "")
    email = data.get("email", "")
    phone = data.get("phone", "")
    linkedin = data.get("linkedin", "")
    location = data.get("location", "")
    summary = data.get("summary", "")

    # Contact line
    contact_parts = [p for p in [email, phone, linkedin, location] if p]
    contact_line = "  ·  ".join(contact_parts)

    # Experience HTML
    exp_html = ""
    for exp in data.get("experience", []):
        if not exp.get("title") and not exp.get("company"):
            continue
        bullets = "".join(f"<li>{b}</li>" for b in exp.get("bullets", []) if b)
        exp_html += f"""
        <div class="entry">
            <div class="entry-header">
                <div>
                    <span class="entry-title">{exp.get('title','')}</span>
                    <span class="entry-company"> — {exp.get('company','')}</span>
                </div>
                <div class="entry-meta">{exp.get('dates','')}  |  {exp.get('location','')}</div>
            </div>
            <ul class="bullets">{bullets}</ul>
        </div>"""

    # Education HTML
    edu_html = ""
    for edu in data.get("education", []):
        if not edu.get("degree"):
            continue
        gpa = f" · GPA: {edu['gpa']}" if edu.get("gpa") else ""
        edu_html += f"""
        <div class="entry">
            <div class="entry-header">
                <div>
                    <span class="entry-title">{edu.get('degree','')}</span>
                    <span class="entry-company"> — {edu.get('institution','')}</span>
                </div>
                <div class="entry-meta">{edu.get('dates','')}{gpa}</div>
            </div>
        </div>"""

    # Skills HTML
    skills = data.get("skills", [])
    skills_html = "".join(f'<span class="skill-tag">{s}</span>' for s in skills if s)

    # Projects HTML
    proj_html = ""
    for proj in data.get("projects", []):
        if not proj.get("name"):
            continue
        link_html = f' · <a href="{proj["link"]}" style="color:{accent}">{proj["link"]}</a>' if proj.get("link") else ""
        tech_tags = "".join(f'<span class="skill-tag">{t}</span>' for t in proj.get("tech", []))
        proj_html += f"""
        <div class="entry">
            <div class="entry-header">
                <span class="entry-title">{proj['name']}</span>{link_html}
            </div>
            <p style="margin:4px 0 6px;color:{text_col};">{proj.get('description','')}</p>
            <div>{tech_tags}</div>
        </div>"""

    # Certs HTML
    certs = data.get("certifications", [])
    cert_html = "".join(f"<li>{c}</li>" for c in certs if c)

    # Template-specific header style
    if template == "minimal":
        header_style = f"background:{header_bg};padding:2.5rem 2.5rem 1.5rem;border-bottom:3px solid {accent};"
        name_color = accent
        contact_color = "#64748b"
        title_color = "#475569"
    elif template == "professional":
        header_style = f"background:{header_bg};padding:2.5rem;color:white;"
        name_color = "white"
        contact_color = "rgba(255,255,255,0.8)"
        title_color = "rgba(255,255,255,0.9)"
    elif template == "creative":
        header_style = f"background:{header_bg};padding:2.5rem;color:white;"
        name_color = accent
        contact_color = "rgba(255,255,255,0.75)"
        title_color = "white"
    else:  # modern
        header_style = f"background:{header_bg};padding:2.5rem;color:white;"
        name_color = accent
        contact_color = "rgba(255,255,255,0.7)"
        title_color = "rgba(255,255,255,0.9)"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} — Resume</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f1f5f9; }}
  .page {{
    max-width: 850px; margin: 0 auto; background: white;
    box-shadow: 0 4px 32px rgba(0,0,0,0.15);
  }}
  .header {{ {header_style} }}
  .name {{ font-size: 2.2rem; font-weight: 800; color: {name_color}; letter-spacing: -0.5px; }}
  .job-title {{ font-size: 1.05rem; margin-top: 4px; color: {title_color}; font-weight: 500; }}
  .contact {{ font-size: 0.82rem; margin-top: 12px; color: {contact_color}; }}
  .body {{ padding: 2rem 2.5rem; }}
  .section {{ margin-bottom: 1.8rem; }}
  .section-title {{
    font-size: 0.7rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase;
    color: {accent}; padding-bottom: 6px; border-bottom: 2px solid {accent};
    margin-bottom: 1rem;
  }}
  .summary {{ font-size: 0.9rem; line-height: 1.7; color: {text_col}; }}
  .entry {{ margin-bottom: 1.1rem; }}
  .entry-header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 4px; flex-wrap: wrap; }}
  .entry-title {{ font-weight: 700; font-size: 0.92rem; color: {text_col}; }}
  .entry-company {{ font-size: 0.88rem; color: {accent}; }}
  .entry-meta {{ font-size: 0.78rem; color: #64748b; white-space: nowrap; }}
  .bullets {{ list-style: disc; padding-left: 1.2rem; }}
  .bullets li {{ font-size: 0.86rem; line-height: 1.6; color: {text_col}; margin-bottom: 3px; }}
  .skill-tag {{
    display: inline-block; background: rgba(0,0,0,0.06); color: {text_col};
    border: 1px solid rgba(0,0,0,0.1); border-radius: 4px;
    padding: 2px 10px; font-size: 0.8rem; margin: 3px 3px 3px 0;
  }}
  @media print {{
    body {{ background: white; }}
    .page {{ box-shadow: none; }}
  }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="name">{name}</div>
    <div class="job-title">{title}</div>
    <div class="contact">{contact_line}</div>
  </div>
  <div class="body">
    {"<div class='section'><div class='section-title'>Professional Summary</div><div class='summary'>" + summary + "</div></div>" if summary else ""}
    {"<div class='section'><div class='section-title'>Experience</div>" + exp_html + "</div>" if exp_html else ""}
    {"<div class='section'><div class='section-title'>Education</div>" + edu_html + "</div>" if edu_html else ""}
    {"<div class='section'><div class='section-title'>Skills</div><div>" + skills_html + "</div></div>" if skills_html else ""}
    {"<div class='section'><div class='section-title'>Projects</div>" + proj_html + "</div>" if proj_html else ""}
    {"<div class='section'><div class='section-title'>Certifications</div><ul class='bullets'>" + cert_html + "</ul></div>" if cert_html else ""}
  </div>
</div>
</body>
</html>"""
    return html


def _html_to_pdf(html: str) -> bytes:
    """Convert HTML to PDF using reportlab as fallback, or return HTML bytes."""
    # Try weasyprint first (best HTML→PDF)
    try:
        from weasyprint import HTML as WeasyprintHTML
        pdf_bytes = WeasyprintHTML(string=html).write_pdf()
        return pdf_bytes
    except Exception:
        pass

    # Try pdfkit
    try:
        import pdfkit
        pdf_bytes = pdfkit.from_string(html, False)
        return pdf_bytes
    except Exception:
        pass

    # Fallback: return HTML as bytes (user can print-to-PDF from browser)
    return html.encode("utf-8")


def render(db):
    st.markdown('<div class="section-header">🎨 Resume Builder</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Build a stunning, ATS-optimized resume with live preview — export as PDF or HTML.</div>',
                unsafe_allow_html=True)

    # ── Template Selection ────────────────────────────────────────────────────
    st.markdown("### 1️⃣ Choose Your Template")
    if "selected_template" not in st.session_state:
        st.session_state.selected_template = "modern"

    cols = st.columns(4)
    for i, (tpl, info) in enumerate(TEMPLATES.items()):
        with cols[i]:
            is_active = st.session_state.selected_template == tpl
            border = f"3px solid {info['preview_color']}" if is_active else "1px solid rgba(255,255,255,0.1)"
            st.markdown(f"""
            <div style="border:{border};border-radius:12px;padding:1rem;text-align:center;
                 background:rgba(255,255,255,0.03);cursor:pointer;transition:all .2s">
                <div style="height:80px;border-radius:8px;background:{info['header_bg']};
                     display:flex;align-items:center;justify-content:center;
                     font-size:2rem;margin-bottom:0.6rem">{info['emoji']}</div>
                <strong style="color:var(--text-primary)">{tpl.capitalize()}</strong><br>
                <small style="color:var(--text-secondary)">{info['desc']}</small>
                {"<br><span style='font-size:0.7rem;color:" + info['preview_color'] + ";margin-top:4px;display:block'>✓ Selected</span>" if is_active else ""}
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"{'✓ ' if is_active else ''}Select {tpl.capitalize()}", key=f"tpl_{tpl}", use_container_width=True):
                st.session_state.selected_template = tpl
                st.rerun()

    st.markdown("---")
    st.markdown("### 2️⃣ Fill Your Details")

    # ── Personal Info ─────────────────────────────────────────────────────────
    with st.expander("👤 Personal Information", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            name     = st.text_input("Full Name *",   placeholder="Alex Johnson", key="rb_name")
            email    = st.text_input("Email *",        placeholder="alex@example.com", key="rb_email")
            location = st.text_input("Location",       placeholder="San Francisco, CA", key="rb_location")
        with col2:
            title    = st.text_input("Job Title *",    placeholder="Senior Software Engineer", key="rb_title")
            phone    = st.text_input("Phone",          placeholder="+1 (555) 000-0000", key="rb_phone")
            linkedin = st.text_input("LinkedIn",       placeholder="linkedin.com/in/alexjohnson", key="rb_linkedin")

        summary = st.text_area("Professional Summary *",
                               placeholder="A results-driven engineer with 5+ years building scalable systems...",
                               height=100, key="rb_summary")

    # ── Experience ────────────────────────────────────────────────────────────
    with st.expander("💼 Work Experience", expanded=True):
        if "exp_count" not in st.session_state:
            st.session_state.exp_count = 1

        experiences = []
        for i in range(st.session_state.exp_count):
            st.markdown(f"**Experience {i+1}**")
            c1, c2 = st.columns(2)
            with c1:
                job_title = st.text_input("Job Title", key=f"exp_title_{i}", placeholder="Software Engineer")
                company   = st.text_input("Company",   key=f"exp_company_{i}", placeholder="Google")
            with c2:
                dates   = st.text_input("Dates",       key=f"exp_dates_{i}", placeholder="Jan 2021 – Present")
                exp_loc = st.text_input("Location",    key=f"exp_loc_{i}", placeholder="Remote / NYC")

            bullets_raw = st.text_area(
                "Achievements (one per line — start with action verb, include metrics)",
                key=f"exp_bullets_{i}",
                placeholder="• Architected microservices that reduced latency by 40%\n• Led team of 6 engineers to ship v3.0 on schedule\n• Automated CI/CD pipeline saving 8 hours/week",
                height=110,
            )
            experiences.append({
                "title":   job_title,
                "company": company,
                "dates":   dates,
                "location": exp_loc,
                "bullets": [b.strip().lstrip("•- ") for b in bullets_raw.split("\n") if b.strip()],
            })
            st.markdown("---")

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("➕ Add Experience"):
                st.session_state.exp_count += 1
                st.rerun()
        with col_b:
            if st.session_state.exp_count > 1 and st.button("➖ Remove Last"):
                st.session_state.exp_count -= 1
                st.rerun()

    # ── Education ─────────────────────────────────────────────────────────────
    with st.expander("🎓 Education"):
        if "edu_count" not in st.session_state:
            st.session_state.edu_count = 1
        education = []
        for i in range(st.session_state.edu_count):
            c1, c2 = st.columns(2)
            with c1:
                degree      = st.text_input("Degree",      key=f"edu_deg_{i}", placeholder="B.S. Computer Science")
                institution = st.text_input("Institution",  key=f"edu_inst_{i}", placeholder="MIT")
            with c2:
                edu_dates = st.text_input("Dates",         key=f"edu_date_{i}", placeholder="Sep 2015 – May 2019")
                gpa       = st.text_input("GPA (optional)",key=f"edu_gpa_{i}", placeholder="3.85/4.0")
            education.append({"degree": degree, "institution": institution, "dates": edu_dates, "gpa": gpa})
        if st.button("➕ Add Education"):
            st.session_state.edu_count += 1
            st.rerun()

    # ── Skills ────────────────────────────────────────────────────────────────
    with st.expander("🛠️ Skills"):
        st.markdown("**Quick-add skill sets:**")
        scols = st.columns(4)
        for i, (cat, skill_list) in enumerate(SKILL_SUGGESTIONS.items()):
            with scols[i]:
                if st.button(f"+ {cat.capitalize()} Skills", key=f"skill_cat_{cat}"):
                    current = st.session_state.get("rb_skills_input", "")
                    new_skills = ", ".join(skill_list)
                    st.session_state.rb_skills_input = f"{current}, {new_skills}".strip(", ")

        skills_raw = st.text_area(
            "Skills (comma-separated)",
            key="rb_skills_input",
            placeholder="Python, React, Docker, AWS, PostgreSQL, Machine Learning",
            height=80,
        )
        skills_list = [s.strip() for s in skills_raw.split(",") if s.strip()]

    # ── Projects ──────────────────────────────────────────────────────────────
    with st.expander("🚀 Projects (Optional)"):
        if "proj_count" not in st.session_state:
            st.session_state.proj_count = 1
        projects = []
        for i in range(st.session_state.proj_count):
            c1, c2 = st.columns(2)
            with c1:
                proj_name = st.text_input("Project Name", key=f"proj_name_{i}", placeholder="Smart Resume AI")
            with c2:
                proj_link = st.text_input("Link (optional)", key=f"proj_link_{i}", placeholder="github.com/...")
            proj_desc = st.text_input("Description", key=f"proj_desc_{i}",
                                      placeholder="AI-powered resume analyzer built with Python & Streamlit")
            proj_tech = st.text_input("Tech Stack", key=f"proj_tech_{i}",
                                      placeholder="Python, Streamlit, NLP, MongoDB")
            projects.append({
                "name": proj_name, "description": proj_desc, "link": proj_link,
                "tech": [t.strip() for t in proj_tech.split(",") if t.strip()],
            })
        if st.button("➕ Add Project"):
            st.session_state.proj_count += 1
            st.rerun()

    # ── Certifications ────────────────────────────────────────────────────────
    with st.expander("🏅 Certifications (Optional)"):
        certs_raw = st.text_area(
            "Certifications (one per line)",
            placeholder="AWS Certified Solutions Architect – Associate\nGoogle Professional Data Engineer",
            height=80, key="rb_certs",
        )
        certifications = [c.strip() for c in certs_raw.split("\n") if c.strip()]

    st.markdown("---")
    st.markdown("### 3️⃣ Generate & Preview")

    col1, col2 = st.columns([2, 1])

    with col1:
        if st.button("🎨 Build & Preview Resume", use_container_width=True, type="primary"):
            if not name or not email:
                st.error("⚠️ Name and email are required.")
                return

            resume_data = {
                "name": name, "email": email, "phone": phone,
                "linkedin": linkedin, "location": location,
                "title": title, "summary": summary,
                "experience": experiences, "education": education,
                "skills": skills_list, "projects": projects,
                "certifications": certifications,
            }

            with st.spinner("Building your resume..."):
                template = st.session_state.selected_template
                html_content = _build_html_resume(resume_data, template)
                pdf_bytes = _html_to_pdf(html_content)

                db.save_built_resume(
                    st.session_state.user_id,
                    f"{name} - {title}",
                    template,
                    resume_data,
                )
                st.session_state.built_html  = html_content
                st.session_state.built_pdf   = pdf_bytes
                st.session_state.built_name  = name
                st.session_state.is_html_pdf = html_content.encode("utf-8") == pdf_bytes

            st.success("✅ Resume built! Preview and download below.")

    with col2:
        if st.session_state.get("built_pdf"):
            fname = st.session_state.get("built_name", "resume").replace(" ", "_")
            is_html = st.session_state.get("is_html_pdf", False)
            ext = "html" if is_html else "pdf"
            mime = "text/html" if is_html else "application/pdf"
            label = f"📥 Download {ext.upper()}"

            st.download_button(
                label=label,
                data=st.session_state.built_pdf,
                file_name=f"{fname}_resume.{ext}",
                mime=mime,
                use_container_width=True,
            )
            if is_html:
                st.info("💡 Open the HTML file in your browser and use File → Print → Save as PDF for best results.")

    # ── Live Preview ──────────────────────────────────────────────────────────
    if st.session_state.get("built_html"):
        st.markdown("---")
        st.markdown("### 📄 Resume Preview")
        st.markdown(
            f'<div style="border:1px solid rgba(255,255,255,0.1);border-radius:12px;overflow:hidden;">'
            f'{st.session_state.built_html}'
            f'</div>',
            unsafe_allow_html=True,
        )

    # ATS Tips
    st.markdown("""
    <div class="card card-accent-cyan" style="margin-top:1.5rem">
        <strong>🛡️ ATS Optimization Tips</strong>
        <div class="tip-item"><div class="tip-icon">✓</div><div class="tip-text">
            <strong>Use standard section headers</strong> — Experience, Education, Skills, Summary
        </div></div>
        <div class="tip-item"><div class="tip-icon">✓</div><div class="tip-text">
            <strong>Avoid tables, columns, or text boxes</strong> — ATS often can't parse them
        </div></div>
        <div class="tip-item"><div class="tip-icon">✓</div><div class="tip-text">
            <strong>Include exact keywords</strong> from the job description you're applying to
        </div></div>
        <div class="tip-item"><div class="tip-icon">✓</div><div class="tip-text">
            <strong>Quantify achievements</strong> — numbers beat vague descriptions every time
        </div></div>
    </div>
    """, unsafe_allow_html=True)
