"""
Dashboard Page v3 — Smart Resume AI
Full working analytics: stats, radar, suggestions, history, experience, necessities.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))


def _score_color(s):
    if s >= 75: return "#10b981"
    if s >= 50: return "#f59e0b"
    return "#f43f5e"

def _score_bg(s):
    if s >= 75: return "rgba(16,185,129,0.12)"
    if s >= 50: return "rgba(245,158,11,0.12)"
    return "rgba(244,63,94,0.12)"

def _score_label(s):
    if s >= 80: return "🟢 Excellent"
    if s >= 65: return "🟢 Strong match"
    if s >= 50: return "🟡 Needs improvement"
    return "🔴 Significant gaps"

def _status_icon(s):
    if s == "pass": return "✅"
    if s == "warn": return "⚠️"
    return "❌"


def render(db):
    st.markdown('<div class="section-header">📊 Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Deep ATS intelligence — skills, experience, requirements, and actionable suggestions.</div>',
                unsafe_allow_html=True)

    uid = st.session_state.get("user_id")
    if not uid:
        st.warning("Please log in to view your dashboard.")
        return

    stats    = db.get_user_stats(uid)
    analyses = db.get_user_analyses(uid, limit=20)

    # ── KPIs ──────────────────────────────────────────────────────────────────
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1: st.metric("Analyses Run",      stats.get("analyses", 0))
    with col2: st.metric("Avg Overall Score", f"{stats.get('avg_score', 0):.1f}%")
    with col3: st.metric("Best Score",        f"{stats.get('best_score', 0):.1f}%")
    with col4: st.metric("Resumes Uploaded",  stats.get("resumes", 0))
    with col5:
        avg = stats.get("avg_score", 0)
        trend = "📈 Strong" if avg >= 65 else ("📊 Moderate" if avg >= 45 else "📉 Needs Work")
        st.metric("Performance", trend)

    st.markdown("---")

    # ── No data state ─────────────────────────────────────────────────────────
    if not analyses:
        st.markdown("""
        <div style="text-align:center;padding:3rem;background:rgba(255,255,255,0.03);
             border-radius:16px;border:1px solid rgba(255,255,255,0.08)">
            <div style="font-size:3rem;margin-bottom:1rem">📭</div>
            <div style="font-size:1.2rem;font-weight:700;color:var(--text-primary)">No analyses yet</div>
            <div style="color:var(--text-secondary);margin-top:.5rem">
                Go to the <strong>Analyzer</strong> tab, upload your resume and paste a job description to get started.
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # ── Pull result from session or latest DB entry ───────────────────────────
    result = st.session_state.get("last_analysis", {})
    latest = analyses[0]

    # If session result doesn't match latest, try to load from DB
    if not result:
        aid = latest.get("id")
        if aid:
            full = db.get_analysis(aid)
            if full and full.get("result"):
                result = full["result"]

    # ── Latest Analysis Header ────────────────────────────────────────────────
    st.markdown(f"### 🔍 Latest: `{latest.get('job_title', 'Analysis')}`")

    # 5-pillar cards
    pillars = [
        ("🛡️ ATS Format",       latest.get("ats_score", 0)),
        ("🔑 Keyword Match",    latest.get("keyword_score", 0)),
        ("🧩 Skills Coverage",  latest.get("skills_score", 0)),
        ("📅 Experience",       result.get("experience_score", latest.get("overall_score", 0))),
        ("✅ Necessities",      result.get("necessities_score", 0)),
    ]
    pcols = st.columns(5)
    for i, (label, val) in enumerate(pillars):
        with pcols[i]:
            st.markdown(f"""
            <div style="background:{_score_bg(val)};border:1px solid rgba(255,255,255,0.08);
                 border-radius:12px;padding:1rem;text-align:center">
                <div style="font-size:0.78rem;color:var(--text-secondary);margin-bottom:4px">{label}</div>
                <div style="font-size:2rem;font-weight:700;color:{_score_color(val)}">{val:.0f}%</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Radar + Suggestions ──────────────────────────────────────────────────
    col_radar, col_sugg = st.columns([1, 2], gap="large")

    with col_radar:
        st.markdown("#### 📡 Score Radar")
        labels = ["ATS Format", "Keywords", "Skills", "Experience", "Necessities"]
        values = [
            latest.get("ats_score", 0),
            latest.get("keyword_score", 0),
            latest.get("skills_score", 0),
            result.get("experience_score", 0),
            result.get("necessities_score", 0),
        ]
        fig = go.Figure(go.Scatterpolar(
            r=values + [values[0]],
            theta=labels + [labels[0]],
            fill="toself",
            fillcolor="rgba(24,95,165,0.15)",
            line=dict(color="#185FA5", width=2.5),
            marker=dict(size=8, color="#185FA5"),
        ))
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100],
                                gridcolor="rgba(128,128,128,0.15)",
                                tickfont=dict(size=9, color="#94a3b8")),
                angularaxis=dict(gridcolor="rgba(128,128,128,0.15)",
                                 tickfont=dict(size=10)),
                bgcolor="rgba(0,0,0,0)",
            ),
            paper_bgcolor="rgba(0,0,0,0)", font_color="#f1f5f9",
            height=300, margin=dict(l=50, r=50, t=20, b=20),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        overall = latest.get("overall_score", 0)
        st.markdown(f"""
        <div style="text-align:center;padding:1rem;background:rgba(24,95,165,0.08);
             border-radius:12px;border:1px solid rgba(24,95,165,0.2)">
            <div style="font-size:0.8rem;color:var(--text-secondary);margin-bottom:4px">Overall ATS Score</div>
            <div style="font-size:3rem;font-weight:800;color:{_score_color(overall)}">{overall:.0f}%</div>
            <div style="font-size:0.78rem;color:var(--text-secondary)">{_score_label(overall)}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_sugg:
        st.markdown("#### 🎯 Suggestions to Improve")
        suggestions = result.get("suggestions", result.get("feedback", {}))

        if not suggestions:
            st.markdown('<div class="alert alert-info">Run an analysis to get personalized suggestions.</div>',
                        unsafe_allow_html=True)
        else:
            n_crit = len(suggestions.get("critical", []))
            n_high = len(suggestions.get("high", []))
            n_quick = len(suggestions.get("quick_wins", []))

            sugg_tab1, sugg_tab2, sugg_tab3 = st.tabs([
                f"❌ Critical ({n_crit})",
                f"⚠️ High Impact ({n_high})",
                f"💡 Quick Wins ({n_quick})",
            ])

            def render_sugg_list(items, border_color, bg_color):
                if not items:
                    st.markdown('<div class="alert alert-success">No issues in this category — great work!</div>',
                                unsafe_allow_html=True)
                    return
                for item in items:
                    impact = item.get("impact", "")
                    area = item.get("area", "")
                    example = item.get("example", "")
                    st.markdown(f"""
                    <div style="background:{bg_color};border-left:3px solid {border_color};
                         border-radius:0 10px 10px 0;padding:0.85rem 1rem;margin-bottom:0.6rem">
                        <div style="display:flex;justify-content:space-between;align-items:flex-start">
                            <strong style="font-size:0.88rem;color:var(--text-primary)">
                                {"[" + area + "] " if area else ""}{item.get("title","")}
                            </strong>
                            <span style="font-size:0.75rem;background:rgba(255,255,255,0.1);
                                  padding:2px 8px;border-radius:4px;color:var(--text-secondary);
                                  white-space:nowrap;margin-left:8px">{impact}</span>
                        </div>
                        <div style="font-size:0.82rem;color:var(--text-secondary);margin:4px 0 6px">
                            {item.get("desc","")}
                        </div>
                        {f'<div style="font-size:0.78rem;font-family:monospace;background:rgba(0,0,0,0.15);padding:4px 8px;border-radius:4px;color:#94a3b8">📝 {example}</div>' if example else ""}
                    </div>
                    """, unsafe_allow_html=True)

            with sugg_tab1:
                render_sugg_list(suggestions.get("critical", []), "#f43f5e", "rgba(244,63,94,0.06)")
            with sugg_tab2:
                render_sugg_list(suggestions.get("high", []), "#f59e0b", "rgba(245,158,11,0.06)")
            with sugg_tab3:
                render_sugg_list(suggestions.get("quick_wins", []), "#10b981", "rgba(16,185,129,0.06)")

    st.markdown("---")

    # ── Experience + Necessities ──────────────────────────────────────────────
    col_exp, col_nec = st.columns([1, 1], gap="large")

    with col_exp:
        st.markdown("#### 📅 Experience Analysis")
        exp = result.get("experience_details", {})
        if exp:
            detected = exp.get("years_detected", 0)
            min_r    = exp.get("min_required", 2)
            max_r    = exp.get("max_required", 8)
            status   = exp.get("exp_status", "unknown")
            status_color = "#10b981" if status == "match" else "#f59e0b"
            status_label = {
                "match": "✅ Qualifies",
                "below": "⚠️ Below requirement",
                "overqualified": "ℹ️ Overqualified",
                "not_detected": "❓ Not detected",
            }.get(status, status)

            st.markdown(f"""
            <div style="background:rgba(24,95,165,0.08);border-radius:12px;padding:1.2rem;
                 border:1px solid rgba(24,95,165,0.2);margin-bottom:1rem">
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <div>
                        <div style="font-size:2.5rem;font-weight:800;color:#185FA5">{detected}y</div>
                        <div style="color:var(--text-secondary);font-size:0.85rem">Experience detected</div>
                    </div>
                    <div style="text-align:right">
                        <div style="font-size:0.82rem;color:var(--text-secondary)">Role requires</div>
                        <div style="font-size:1.1rem;font-weight:600">{min_r}–{max_r} years</div>
                        <div style="margin-top:4px;font-size:0.78rem;padding:2px 10px;border-radius:4px;
                             background:rgba(255,255,255,0.08);color:{status_color}">{status_label}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            quant = exp.get("quantification", {})
            st.markdown("**Bullet quantification:**")
            qrate = quant.get("quant_rate", 0)
            qcolor = "#10b981" if qrate >= 50 else "#f59e0b"
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.04);border-radius:8px;padding:8px 12px;margin-bottom:0.75rem">
                <div style="display:flex;justify-content:space-between;margin-bottom:4px">
                    <span style="font-size:0.82rem;color:var(--text-secondary)">Quantified bullets</span>
                    <span style="font-size:0.82rem;color:{qcolor}">{quant.get('quantified',0)}/{quant.get('total_bullets',0)}</span>
                </div>
                <div style="background:rgba(255,255,255,0.08);border-radius:4px;height:6px">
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
                st.markdown(f"**Strong verbs found:** {chips}", unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert alert-info">Run an analysis to see experience breakdown.</div>',
                        unsafe_allow_html=True)

    with col_nec:
        st.markdown("#### ✅ Role Requirements Checklist")
        nec = result.get("necessities_details", {})
        if nec:
            passed_n = nec.get("passed", 0)
            total_n  = nec.get("total", len(nec.get("requirements", [])))
            pct = round(passed_n / max(total_n, 1) * 100)
            bar_color = "#10b981" if pct >= 66 else "#f59e0b"
            st.markdown(f"""
            <div style="background:rgba(24,95,165,0.08);border-radius:10px;padding:0.75rem 1rem;
                 margin-bottom:1rem;border:1px solid rgba(24,95,165,0.2)">
                <strong>{passed_n}/{total_n} requirements met</strong>
                <div style="background:rgba(255,255,255,0.08);border-radius:4px;height:6px;margin-top:8px">
                    <div style="background:{bar_color};width:{pct}%;height:100%;border-radius:4px"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            for req in nec.get("requirements", []):
                icon = _status_icon(req.get("status", "fail"))
                conf = req.get("confidence", 0)
                conf_color = "#10b981" if conf >= 80 else "#f59e0b" if conf >= 40 else "#f43f5e"
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;padding:7px 4px;
                     border-bottom:1px solid rgba(255,255,255,0.05);font-size:0.85rem">
                    <span>{icon} {req.get('requirement','')}</span>
                    <span style="color:{conf_color};font-size:0.78rem">{conf}%</span>
                </div>
                """, unsafe_allow_html=True)

            # Degree + certs
            deg = nec.get("degree", {})
            cert = nec.get("certifications", {})
            st.markdown("<br>", unsafe_allow_html=True)
            col_a, col_b = st.columns(2)
            with col_a:
                d_icon = "✅" if deg.get("has_degree") else "❌"
                dtype = deg.get("degree_type", "Not found").title()
                st.markdown(f"**Degree:** {d_icon} {dtype}")
            with col_b:
                c_icon = "✅" if cert.get("has_certifications") else "❌"
                n_certs = len(cert.get("matched_preferred", []))
                st.markdown(f"**Certs:** {c_icon} {n_certs} matched")

            # Show matched certs
            matched_c = cert.get("matched_preferred", [])
            if matched_c:
                chips = "".join(f'<span class="badge badge-green">{c}</span>&nbsp;' for c in matched_c)
                st.markdown(f"**Matched certifications:** {chips}", unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert alert-info">Run an analysis to see requirements checklist.</div>',
                        unsafe_allow_html=True)

    st.markdown("---")

    # ── Skills Gap Visual ─────────────────────────────────────────────────────
    skills_d = result.get("skills_details", {})
    if skills_d and skills_d.get("role_skills"):
        st.markdown("#### 🧩 Skills Coverage Map")
        all_skills = skills_d.get("role_skills", [])
        present    = set(skills_d.get("present", []))
        colors_list = ["#10b981" if s in present else "#f43f5e" for s in all_skills]
        labels_list = [f"✓ {s}" if s in present else f"✗ {s}" for s in all_skills]

        fig = go.Figure(go.Bar(
            x=all_skills,
            y=[1] * len(all_skills),
            marker_color=colors_list,
            text=["✓" if s in present else "✗" for s in all_skills],
            textposition="inside",
            hovertext=labels_list,
        ))
        fig.update_layout(
            showlegend=False, height=200,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#f1f5f9",
            yaxis={"showticklabels": False, "showgrid": False},
            xaxis={"tickangle": -30, "gridcolor": "rgba(255,255,255,0.05)"},
            margin=dict(l=0, r=0, t=10, b=80),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── Score Trend ───────────────────────────────────────────────────────────
    if len(analyses) > 1:
        st.markdown("---")
        st.markdown("#### 📈 Score Trend")
        labels   = [f"{a.get('job_title','?')[:15]} ({a.get('created_at','')[:10]})" for a in reversed(analyses)]
        overall  = [a.get("overall_score", 0) for a in reversed(analyses)]
        ats_s    = [a.get("ats_score", 0) for a in reversed(analyses)]
        kw_s     = [a.get("keyword_score", 0) for a in reversed(analyses)]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=labels, y=overall, name="Overall",
                                 mode="lines+markers", line=dict(color="#185FA5", width=2.5),
                                 marker=dict(size=8)))
        fig.add_trace(go.Scatter(x=labels, y=ats_s, name="ATS Format",
                                 mode="lines+markers", line=dict(color="#10b981", width=1.8, dash="dot"),
                                 marker=dict(size=5)))
        fig.add_trace(go.Scatter(x=labels, y=kw_s, name="Keywords",
                                 mode="lines+markers", line=dict(color="#f59e0b", width=1.8, dash="dot"),
                                 marker=dict(size=5)))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#f1f5f9", height=280,
            legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.1),
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)", tickangle=-25),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)", range=[0, 105]),
            margin=dict(l=0, r=0, t=40, b=60),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── History Table ─────────────────────────────────────────────────────────
    st.markdown("#### 📋 Analysis History")
    if not analyses:
        st.markdown('<div class="alert alert-info">No analyses yet. Start by analyzing a resume.</div>',
                    unsafe_allow_html=True)
    for a in analyses:
        overall_a = a.get("overall_score", 0)
        date      = str(a.get("created_at", ""))[:10]
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.08);
             border-radius:12px;margin-bottom:0.6rem;display:flex;
             justify-content:space-between;align-items:center;padding:0.9rem 1.25rem">
            <div>
                <strong style="font-size:0.9rem">{a.get('job_title','Unknown Role')}</strong>
                <div style="color:var(--text-secondary);font-size:0.78rem;margin-top:2px">{date}</div>
            </div>
            <div style="display:flex;gap:1.2rem;align-items:center">
                <div style="text-align:center">
                    <div style="font-size:0.7rem;color:var(--text-secondary)">ATS</div>
                    <strong style="color:#10b981;font-size:0.88rem">{a.get('ats_score',0):.0f}%</strong>
                </div>
                <div style="text-align:center">
                    <div style="font-size:0.7rem;color:var(--text-secondary)">Keywords</div>
                    <strong style="color:#f59e0b;font-size:0.88rem">{a.get('keyword_score',0):.0f}%</strong>
                </div>
                <div style="text-align:center">
                    <div style="font-size:0.7rem;color:var(--text-secondary)">Skills</div>
                    <strong style="color:#185FA5;font-size:0.88rem">{a.get('skills_score',0):.0f}%</strong>
                </div>
                <div style="background:{_score_color(overall_a)};color:#fff;border-radius:8px;
                     padding:0.3rem 0.9rem;font-weight:700;font-size:0.95rem">
                    {overall_a:.0f}%
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
