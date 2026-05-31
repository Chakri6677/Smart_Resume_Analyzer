"""
Resume Analyzer Page v3 — Smart Resume AI
ML-based semantic matching, improved scoring, proper no-JD handling.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))

from backend.resume_parser import parse_resume
from backend.ats_analyzer import full_analysis, ROLE_SKILLS, extract_skills_ml
from data.skills_dataset import ROLE_PROFILES_DATASET


def _score_color(score: float) -> str:
    if score >= 75: return "#10b981"
    if score >= 50: return "#f59e0b"
    return "#f43f5e"


def _score_label(score: float) -> str:
    if score >= 80: return "Excellent"
    if score >= 65: return "Strong"
    if score >= 50: return "Fair"
    return "Needs Work"


def _gauge(value: float, title: str, color: str) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title, "font": {"size": 13, "color": "#94a3b8"}},
        number={"suffix": "%", "font": {"size": 26, "color": "#f1f5f9"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#475569"},
            "bar":  {"color": color, "thickness": 0.28},
            "bgcolor": "#161d2e",
            "borderwidth": 0,
            "steps": [
                {"range": [0,  50], "color": "rgba(244,63,94,0.08)"},
                {"range": [50, 75], "color": "rgba(245,158,11,0.08)"},
                {"range": [75,100], "color": "rgba(16,185,129,0.08)"},
            ],
        },
    ))
    fig.update_layout(
        height=210, margin=dict(l=20, r=20, t=45, b=10),
        paper_bgcolor="rgba(0,0,0,0)", font_color="#f1f5f9",
    )
    return fig


def render(db):
    st.markdown('<div class="section-header">🕵️ Resume Analyzer</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Upload your resume and get a full ML-powered ATS report. '
        'Job description is optional but improves accuracy.</div>',
        unsafe_allow_html=True,
    )

    # ── Input Area ────────────────────────────────────────────────────────────
    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.markdown("#### 📄 Upload Resume")
        uploaded = st.file_uploader(
            "Upload PDF or DOCX",
            type=["pdf", "docx", "doc", "txt"],
            help="Supports PDF, Word (.docx), and plain text files",
        )

        st.markdown("#### 🎯 Target Role")
        roles = list(ROLE_PROFILES_DATASET.keys())
        target_role = st.selectbox("Select your target role", roles)

    with col_right:
        st.markdown("#### 📋 Job Description")
        jd = st.text_area(
            "Paste the job description (optional but recommended)",
            height=210,
            placeholder="Copy and paste the full job description from LinkedIn, Indeed, etc.\n\nLeaving this blank will still give you an ATS quality score based on resume content alone.",
        )
        if not jd.strip():
            st.markdown(
                '<div class="alert alert-info" style="font-size:0.82rem">💡 Without a job description, '
                'the analyzer will score based on resume quality and role skill coverage only.</div>',
                unsafe_allow_html=True,
            )

    # ── Analyze Button ────────────────────────────────────────────────────────
    analyze_clicked = st.button("🚀 Analyze Resume", use_container_width=True, type="primary")

    if analyze_clicked:
        if not uploaded:
            st.markdown(
                '<div class="alert alert-error">⚠️ Please upload a resume file first.</div>',
                unsafe_allow_html=True,
            )
            return

        with st.spinner("🧠 Running ML analysis on your resume..."):
            file_bytes = uploaded.read()
            parsed = parse_resume(file_bytes, uploaded.name)

            resume_id = db.save_resume(
                st.session_state.user_id,
                uploaded.name,
                parsed["text"],
                parsed,
            )
            st.session_state.resume_id   = resume_id
            st.session_state.resume_text = parsed["text"]

            result = full_analysis(parsed, jd, target_role)

            analysis_id = db.save_analysis(
                resume_id,
                st.session_state.user_id,
                target_role,
                jd,
                result,
            )
            st.session_state.last_analysis = result

        st.success("✅ Analysis complete!")

        # Show JD notice if blank
        if not jd.strip():
            st.markdown(
                '<div class="alert alert-warning">📝 No job description provided — keyword score '
                'is estimated from resume content. Paste a JD for accurate keyword matching.</div>',
                unsafe_allow_html=True,
            )

    # ── Results ───────────────────────────────────────────────────────────────
    result = st.session_state.get("last_analysis")
    if not result:
        # Show placeholder state
        st.markdown("---")
        st.markdown("""
        <div style="text-align:center;padding:3rem;background:rgba(255,255,255,0.02);
             border-radius:16px;border:1px solid rgba(255,255,255,0.06)">
            <div style="font-size:3rem;margin-bottom:1rem">🕵️</div>
            <div style="font-size:1.1rem;font-weight:600;color:var(--text-primary)">
                Upload a resume to see your analysis
            </div>
            <div style="color:var(--text-secondary);margin-top:0.5rem;font-size:0.9rem">
                ML-based semantic matching · Dataset-driven skill scoring · ATS format check
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    st.markdown("---")
    st.markdown("### 📊 Analysis Results")

    # ── Score Gauges ──────────────────────────────────────────────────────────
    gauge_cols = st.columns(5)
    scores = [
        ("Overall Score",      result["overall_score"]),
        ("ATS Score",          result["ats_score"]),
        ("Keyword Match",      result["keyword_score"]),
        ("Skills Coverage",    result["skills_score"]),
        ("Experience",         result["experience_score"]),
    ]
    for i, (label, val) in enumerate(scores):
        with gauge_cols[i]:
            fig = _gauge(val, label, _score_color(val))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── Score interpretation ──────────────────────────────────────────────────
    overall = result["overall_score"]
    interp_color = _score_color(overall)
    interp_label = _score_label(overall)
    st.markdown(f"""
    <div style="text-align:center;background:rgba(255,255,255,0.03);border-radius:12px;
         padding:0.75rem;border:1px solid rgba(255,255,255,0.08);margin-bottom:1.5rem">
        <span style="font-size:1.3rem;font-weight:800;color:{interp_color}">{overall:.1f}% Overall</span>
        <span style="color:var(--text-secondary);margin-left:1rem">— {interp_label}</span>
        <span style="color:var(--text-secondary);font-size:0.82rem;margin-left:1rem">
            for {result.get('target_role','this role')}
        </span>
    </div>
    """, unsafe_allow_html=True)

    # Semantic boost badge
    kd = result.get("keyword_details", {})
    if kd.get("semantic_boost", 0) > 0:
        st.markdown(
            f'<div class="alert alert-success">🤖 Semantic ML boost applied: '
            f'+{kd["semantic_boost"]:.1f}% from related skill matching</div>',
            unsafe_allow_html=True,
        )

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🛡️ ATS Details", "🔑 Keywords", "📊 Skills Gap", "📅 Experience", "🧩 Feedback"
    ])

    with tab1:
        _render_ats(result["ats_details"])
    with tab2:
        _render_keywords(result["keyword_details"])
    with tab3:
        _render_skills(result["skills_details"])
    with tab4:
        _render_experience(result.get("experience_details", {}))
    with tab5:
        _render_feedback(result["feedback"])


# ─── Sub-renderers ────────────────────────────────────────────────────────────

def _render_ats(ats: dict):
    score = ats.get("ats_score", 0)
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("##### ✅ Passed Checks")
        for p in ats.get("passed", []):
            st.markdown(f'<div class="alert alert-success">✓ {p}</div>', unsafe_allow_html=True)
        if not ats.get("passed"):
            st.markdown('<div class="alert alert-info">Run analysis to see passed checks.</div>',
                        unsafe_allow_html=True)
    with col2:
        st.markdown("##### ⚠️ Issues Found")
        for issue in ats.get("issues", []):
            st.markdown(f'<div class="alert alert-warning">⚠️ {issue}</div>', unsafe_allow_html=True)
        if not ats.get("issues"):
            st.markdown('<div class="alert alert-success">🎉 No major ATS issues found!</div>',
                        unsafe_allow_html=True)


def _render_keywords(kw: dict):
    no_jd = kw.get("no_jd", False)
    if no_jd:
        st.markdown("""
        <div class="alert alert-warning">
        📝 No job description was provided — showing resume skill coverage only.
        Paste a JD in the Analyzer tab for accurate keyword matching.
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.03);border-radius:12px;padding:1rem;
         border:1px solid rgba(255,255,255,0.08);margin-bottom:1rem">
        <div style="display:flex;gap:2rem;justify-content:center;flex-wrap:wrap">
            <div style="text-align:center">
                <div style="font-size:2rem;font-weight:800;color:#00d4ff">{kw.get('keyword_score',0):.1f}%</div>
                <div style="font-size:0.78rem;color:var(--text-secondary)">Keyword Score</div>
            </div>
            <div style="text-align:center">
                <div style="font-size:2rem;font-weight:800;color:#10b981">{kw.get('found_count',0)}</div>
                <div style="font-size:0.78rem;color:var(--text-secondary)">Skills/Keywords Found</div>
            </div>
            <div style="text-align:center">
                <div style="font-size:2rem;font-weight:800;color:#f43f5e">{kw.get('missing_count',0)}</div>
                <div style="font-size:0.78rem;color:var(--text-secondary)">Keywords Missing</div>
            </div>
            <div style="text-align:center">
                <div style="font-size:2rem;font-weight:800;color:#f59e0b">{kw.get('tfidf_similarity',0):.1f}%</div>
                <div style="font-size:0.78rem;color:var(--text-secondary)">TF-IDF Similarity</div>
            </div>
            {"<div style='text-align:center'><div style='font-size:2rem;font-weight:800;color:#a78bfa'>" + str(kw.get('semantic_boost',0)) + "%</div><div style='font-size:0.78rem;color:var(--text-secondary)'>Semantic Boost</div></div>" if not no_jd else ""}
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("##### 🟢 Found in Resume")
        found = kw.get("found", [])
        if found:
            chips = "".join(f'<span class="kw-found">{k.rstrip("*")}</span>' for k in found)
            st.markdown(f'<div class="keyword-wrap">{chips}</div>', unsafe_allow_html=True)
        else:
            st.markdown("*No matching keywords detected*")

    with col2:
        st.markdown("##### 🔴 Missing — Add These")
        missing = kw.get("missing", [])
        if missing:
            chips = "".join(f'<span class="kw-missing">{k}</span>' for k in missing)
            st.markdown(f'<div class="keyword-wrap">{chips}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert alert-success">🎉 No significant keyword gaps!</div>',
                        unsafe_allow_html=True)


def _render_skills(skills: dict):
    st.markdown(f"**Target Role:** `{skills.get('target_role', '—')}`  |  "
                f"**Coverage:** `{skills.get('coverage', '—')}`  |  "
                f"**Score:** `{skills.get('skills_score', 0):.1f}%`")

    if skills.get("semantic_bonus", 0) > 0:
        st.markdown(
            f'<div class="alert alert-success">🤖 Semantic matching bonus: +{skills["semantic_bonus"]:.1f}% '
            f'(related skills counted)</div>',
            unsafe_allow_html=True,
        )

    # Skills bar chart
    all_skills = skills.get("role_skills", [])
    present    = set(skills.get("present", []))
    if all_skills:
        colors = ["#10b981" if s in present else "#f43f5e" for s in all_skills]
        fig = go.Figure(go.Bar(
            x=all_skills,
            y=[1] * len(all_skills),
            marker_color=colors,
            text=["✓" if s in present else "✗" for s in all_skills],
            textposition="inside",
        ))
        fig.update_layout(
            showlegend=False, height=220,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#f1f5f9",
            yaxis={"showticklabels": False, "showgrid": False},
            xaxis={"tickangle": -35, "gridcolor": "rgba(255,255,255,0.05)"},
            margin=dict(l=0, r=0, t=20, b=80),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # Tier breakdown
    tier_breakdown = skills.get("tier_breakdown", {})
    if tier_breakdown:
        t1, t2, t3 = st.columns(3)
        tier_info = [
            ("critical",  t1, "🔴 Critical Skills",  "#f43f5e"),
            ("important", t2, "🟠 Important Skills", "#f59e0b"),
            ("nice",      t3, "🟢 Nice to Have",     "#10b981"),
        ]
        for tier_key, col, label, color in tier_info:
            tier = tier_breakdown.get(tier_key, {})
            with col:
                score = tier.get("score", 0)
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.03);border-radius:8px;padding:0.75rem;
                     border-left:3px solid {color};margin-bottom:0.5rem">
                    <div style="font-size:0.8rem;font-weight:700">{label}</div>
                    <div style="font-size:1.5rem;font-weight:800;color:{color}">{score:.0f}%</div>
                </div>
                """, unsafe_allow_html=True)
                for s in tier.get("present", []):
                    st.markdown(f'<span class="badge badge-green">✓ {s}</span> ', unsafe_allow_html=True)
                for s in tier.get("missing", []):
                    st.markdown(f'<span class="badge badge-rose">✗ {s}</span> ', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("##### ✅ Skills You Have")
        for s in skills.get("present", []):
            st.markdown(f'<span class="badge badge-green">{s}</span>&nbsp;', unsafe_allow_html=True)
    with col2:
        st.markdown("##### ❌ Skills to Acquire")
        for item in skills.get("priority_missing", []):
            badge = "badge-rose" if item["priority"] == "critical" else "badge-amber"
            label = "🔥 CRITICAL" if item["priority"] == "critical" else ("⚠️ IMPORTANT" if item["priority"] == "important" else "NICE")
            st.markdown(
                f'<span class="badge {badge}">{item["skill"]}</span> '
                f'<small style="color:#64748b">{label}</small><br>',
                unsafe_allow_html=True,
            )


def _render_experience(exp: dict):
    if not exp:
        st.markdown('<div class="alert alert-info">No experience analysis available.</div>',
                    unsafe_allow_html=True)
        return

    detected = exp.get("years_detected", 0)
    min_r    = exp.get("min_required", 0)
    max_r    = exp.get("max_required", 5)
    status   = exp.get("exp_status", "unknown")
    score    = exp.get("experience_score", 0)

    status_map = {
        "match":         ("✅ Qualifies", "#10b981"),
        "below":         ("⚠️ Below requirement", "#f59e0b"),
        "overqualified": ("ℹ️ Overqualified", "#00d4ff"),
        "not_detected":  ("❓ Not detected — add explicit year ranges", "#f43f5e"),
    }
    status_label, status_color = status_map.get(status, (status, "#94a3b8"))

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div style="background:rgba(24,95,165,0.08);border-radius:12px;padding:1.5rem;
             border:1px solid rgba(24,95,165,0.2)">
            <div style="font-size:3rem;font-weight:900;color:#185FA5">{detected}y</div>
            <div style="color:var(--text-secondary);font-size:0.85rem">Experience Detected</div>
            <div style="margin-top:0.75rem">
                <div style="font-size:0.82rem;color:var(--text-secondary)">Role requires: {min_r}–{max_r} years</div>
                <div style="color:{status_color};font-size:0.88rem;margin-top:4px">{status_label}</div>
            </div>
            <div style="margin-top:0.75rem">
                <div style="font-size:0.78rem;color:var(--text-secondary);margin-bottom:4px">Experience Score</div>
                <div style="font-size:1.5rem;font-weight:800;color:{status_color}">{score}%</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        quant = exp.get("quantification", {})
        qrate = quant.get("quant_rate", 0)
        qcolor = "#10b981" if qrate >= 50 else "#f59e0b"
        st.markdown("**📊 Bullet Quantification:**")
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.04);border-radius:8px;padding:1rem;margin-bottom:0.75rem">
            <div style="display:flex;justify-content:space-between">
                <span style="font-size:0.85rem">Quantified: {quant.get('quantified',0)}/{quant.get('total_bullets',0)}</span>
                <span style="color:{qcolor};font-weight:700">{qrate:.0f}%</span>
            </div>
            <div style="background:rgba(255,255,255,0.08);border-radius:4px;height:8px;margin-top:8px">
                <div style="background:{qcolor};width:{qrate}%;height:100%;border-radius:4px"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        verbs = exp.get("action_verbs", {})
        if verbs.get("weak_phrases"):
            weak_str = ", ".join(f'"{w}"' for w in verbs["weak_phrases"][:3])
            st.markdown(f'<div class="alert alert-warning">⚠️ Weak phrases: {weak_str}</div>',
                        unsafe_allow_html=True)
        if verbs.get("strong_verbs"):
            chips = "".join(f'<span class="badge badge-green">{v}</span>&nbsp;'
                            for v in verbs["strong_verbs"][:8])
            st.markdown(f"**Strong verbs:** {chips}", unsafe_allow_html=True)


def _render_feedback(feedback: dict):
    if not feedback:
        st.markdown(
            '<div class="alert alert-success">🌟 No major issues found. Your resume looks great!</div>',
            unsafe_allow_html=True,
        )
        return

    type_map = {
        "warning": ("⚠️", "alert-warning"),
        "tip":     ("💡", "alert-info"),
        "error":   ("❌", "alert-error"),
        "success": ("✅", "alert-success"),
    }

    sections = [
        ("critical",   "🚨 Critical Issues"),
        ("high",       "⚠️ High Priority Improvements"),
        ("quick_wins", "💡 Quick Wins"),
    ]

    for key, heading in sections:
        items = feedback.get(key, [])
        if not items:
            continue
        st.markdown(f"### {heading}")
        for item in items:
            icon, cls = type_map.get(item.get("type", "tip"), ("💡", "alert-info"))
            area = item.get("area", "")
            example = item.get("example", "")
            st.markdown(f"""
            <div class="alert {cls}">
                {icon} <strong>{"[" + area + "] " if area else ""}{item.get('title','Suggestion')}</strong>
                <br><br>
                {item.get('desc','')}
                {"<br><div style='font-size:0.8rem;font-family:monospace;margin-top:6px;background:rgba(0,0,0,0.15);padding:4px 8px;border-radius:4px'>📝 " + example + "</div>" if example else ""}
                <br><small style="opacity:0.8">📈 Impact: <strong>{item.get('impact','')}</strong></small>
            </div>
            """, unsafe_allow_html=True)
