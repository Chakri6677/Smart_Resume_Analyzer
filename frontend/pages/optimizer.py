"""
AI Optimizer Page v4 — Smart Resume AI
Powered by Google Gemini AI for real resume enhancement.
5 tabs:
  1. 💡 Keyword Highlighter  — ML semantic highlighting
  2. ✍️  AI Resume Writer     — Gemini rewrites bullets & sections
  3. 💬 AI Chat Coach        — Conversational resume advisor (Gemini)
  4. 🌟 Industry Insights    — Role-specific tips + keyword bank
  5. 📈 Score Booster        — Live ranked improvements
"""

import streamlit as st
import re
import json
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))

from backend.ats_analyzer import ROLE_SKILLS, keyword_gap_analysis, extract_skills_ml
from data.skills_dataset import (
    POWER_VERBS_DATASET, WEAK_VERBS_DATASET,
    INDUSTRY_TIPS_DATASET, ROLE_PROFILES_DATASET,
)

# ─── Gemini AI helper ─────────────────────────────────────────────────────────
from backend.gemini_service import call_gemini, get_gemini_service


def _call_claude(system_prompt: str, user_message: str,
                 conversation_history: list = None, max_tokens: int = 1500) -> str:
    """
    Unified AI call — routes to Gemini.
    The function name is kept as _call_claude for minimal code change;
    it now transparently uses the Gemini service.
    """
    return call_gemini(
        system_prompt=system_prompt,
        user_message=user_message,
        conversation_history=conversation_history,
        max_tokens=max_tokens,
    )


# ─── System prompts ───────────────────────────────────────────────────────────
COACH_SYSTEM = """You are an expert resume coach and career advisor with 15+ years of experience 
helping candidates land jobs at top companies. You have deep knowledge of ATS systems, 
recruiter psychology, and industry-specific resume standards.

Your role is to:
- Give actionable, specific advice about the user's resume
- Rewrite weak bullet points into strong, quantified achievements
- Suggest missing keywords and skills for their target role
- Help with cover letters, LinkedIn summaries, and interview prep
- Be encouraging but honest about gaps

Always be concise, professional, and specific. Use bullet points for lists.
When rewriting bullets, use the format: [Strong verb] + [what/scope] + [result with metric]."""

REWRITER_SYSTEM = """You are an expert resume writer specializing in ATS-optimized, 
achievement-focused resumes. You transform weak resume content into powerful, 
quantified bullet points that pass ATS filters and impress recruiters.

Rules for rewriting:
1. Start every bullet with a strong past-tense action verb
2. Include at least one metric (%, $, time saved, team size, scale)
3. Follow: [Verb] + [what you built/did] + [measurable result]
4. Keep each bullet under 20 words
5. Remove filler phrases: "responsible for", "worked on", "helped with"
6. Match keywords from the job description when provided
7. Output ONLY the rewritten bullets, no explanation unless asked

Format output as a numbered list of rewritten bullets."""

COVER_LETTER_SYSTEM = """You are an expert cover letter writer who creates compelling, 
personalized cover letters that get callbacks. You write with energy, specificity, 
and relevance to the specific job and company.

Structure: Opening hook → 2-3 achievement paragraphs → Why this company → Call to action.
Keep it under 350 words. Use the candidate's actual experience and match the JD keywords."""


# ─── Helpers ──────────────────────────────────────────────────────────────────
def _highlight_weak_verbs(text: str) -> str:
    for verb in WEAK_VERBS_DATASET:
        pattern = re.compile(re.escape(verb), re.IGNORECASE)
        text = pattern.sub(
            f'<span style="background:rgba(244,63,94,0.35);padding:1px 4px;'
            f'border-radius:3px;"><strong>{verb}</strong></span>',
            text,
        )
    return text


def _chat_bubble(role: str, content: str):
    """Render a chat message bubble."""
    if role == "user":
        st.markdown(f"""
        <div style="display:flex;justify-content:flex-end;margin-bottom:0.75rem">
            <div style="max-width:80%;background:rgba(0,212,255,0.12);border:1px solid rgba(0,212,255,0.25);
                 border-radius:16px 16px 4px 16px;padding:0.75rem 1rem;font-size:0.88rem;
                 color:var(--text-primary);line-height:1.5">
                {content}
            </div>
            <div style="margin-left:8px;font-size:1.4rem;align-self:flex-end">👤</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Convert markdown-style bold (**text**) to HTML for display
        html_content = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', content)
        html_content = html_content.replace('\n', '<br>')
        st.markdown(f"""
        <div style="display:flex;margin-bottom:0.75rem">
            <div style="margin-right:8px;font-size:1.4rem;align-self:flex-end">🧠</div>
            <div style="max-width:85%;background:rgba(124,58,237,0.12);border:1px solid rgba(124,58,237,0.25);
                 border-radius:16px 16px 16px 4px;padding:0.75rem 1rem;font-size:0.88rem;
                 color:var(--text-primary);line-height:1.6">
                {html_content}
            </div>
        </div>
        """, unsafe_allow_html=True)


def _score_booster_analysis(resume_text: str, jd_text: str, target_role: str):
    """Full working score booster with live AI-driven suggestions."""
    st.markdown("#### 📈 Score Booster Analysis")

    if not resume_text.strip():
        st.markdown('<div class="alert alert-warning">⚠️ Paste your resume text above to get personalized improvements.</div>',
                    unsafe_allow_html=True)
        return

    from backend.ats_analyzer import calculate_ats_score, skills_gap_breakdown, experience_analysis
    from backend.resume_parser import extract_contact, parse_sections

    parsed = {
        "text": resume_text,
        "contact": extract_contact(resume_text),
        "sections": parse_sections(resume_text),
    }

    ats    = calculate_ats_score(resume_text, parsed)
    skills = skills_gap_breakdown(resume_text, target_role)
    exp    = experience_analysis(resume_text, target_role)
    kw     = keyword_gap_analysis(resume_text, jd_text)

    current_score = round(
        ats.get("ats_score", 0) * 0.20 +
        kw.get("keyword_score", 0) * 0.30 +
        skills.get("skills_score", 0) * 0.30 +
        exp.get("experience_score", 0) * 0.12,
        1
    )
    potential = min(current_score + 15, 100)

    col_a, col_b = st.columns(2)
    with col_a:
        color = "#10b981" if current_score >= 70 else "#f59e0b" if current_score >= 50 else "#f43f5e"
        st.markdown(f"""
        <div style="text-align:center;background:rgba(255,255,255,0.04);border-radius:12px;
             padding:1.5rem;border:1px solid rgba(255,255,255,0.08)">
            <div style="font-size:0.82rem;color:var(--text-secondary)">Current Score</div>
            <div style="font-size:3.5rem;font-weight:900;color:{color}">{current_score}%</div>
        </div>
        """, unsafe_allow_html=True)
    with col_b:
        st.markdown(f"""
        <div style="text-align:center;background:rgba(16,185,129,0.08);border-radius:12px;
             padding:1.5rem;border:1px solid rgba(16,185,129,0.25)">
            <div style="font-size:0.82rem;color:var(--text-secondary)">Potential Score</div>
            <div style="font-size:3.5rem;font-weight:900;color:#10b981">{potential}%</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### 🏆 Ranked Improvements")

    improvements = []
    contact = parsed.get("contact", {})

    for item in skills.get("priority_missing", []):
        if item["priority"] == "critical":
            improvements.append({"pts": "+10–15", "icon": "🔴",
                "title": f"Add critical skill: **{item['skill']}**",
                "action": f"Add '{item['skill']}' to skills section or project bullet."})

    quant = exp.get("quantification", {})
    if quant.get("quant_rate", 100) < 50:
        miss = max(3 - quant.get("quantified", 0), 0)
        if miss > 0:
            improvements.append({"pts": "+8–12", "icon": "🟠",
                "title": f"Quantify **{miss} more** bullets with numbers",
                "action": "Add %, $, count, or ratio to achievement bullets."})

    if not contact.get("email"):
        improvements.append({"pts": "+10", "icon": "🔴", "title": "Add **email address** to header",
                              "action": "Include a professional email in the resume header."})
    if not contact.get("phone"):
        improvements.append({"pts": "+6", "icon": "🟠", "title": "Add **phone number** to header",
                              "action": "Add your phone number in the contact section."})
    if not contact.get("linkedin"):
        improvements.append({"pts": "+3", "icon": "🟡", "title": "Add **LinkedIn URL** to header",
                              "action": "Include linkedin.com/in/yourname in the header."})

    missing_kws = kw.get("missing", [])
    if missing_kws and jd_text.strip():
        improvements.append({"pts": "+6–10", "icon": "🟠",
            "title": f"Add **{len(missing_kws)} keywords** from job description",
            "action": f"Add: {', '.join(missing_kws[:6])}"})

    for item in skills.get("priority_missing", []):
        if item["priority"] == "important":
            improvements.append({"pts": "+4–8", "icon": "🟡",
                "title": f"Add important skill: **{item['skill']}**",
                "action": f"Mention '{item['skill']}' in project or experience bullets."})

    for issue in ats.get("issues", []):
        improvements.append({"pts": "+2–5", "icon": "🟡", "title": issue,
                              "action": "Fix ATS formatting for better parse accuracy."})

    weak_found = [w for w in WEAK_VERBS_DATASET if w in resume_text.lower()]
    if weak_found:
        improvements.append({"pts": "+3–5", "icon": "🟡",
            "title": f"Replace **{len(weak_found)} weak phrases**",
            "action": f"Replace: {', '.join(weak_found[:3])} → Led, Built, Optimized"})

    for imp in improvements[:10]:
        pts_color = "#f43f5e" if "🔴" in imp["icon"] else "#f59e0b" if "🟠" in imp["icon"] else "#10b981"
        st.markdown(f"""
        <div style="display:flex;gap:1rem;align-items:flex-start;background:rgba(255,255,255,0.03);
             border:1px solid rgba(255,255,255,0.08);border-radius:10px;
             padding:0.9rem 1.1rem;margin-bottom:0.6rem">
            <div style="font-size:1.5rem;flex-shrink:0">{imp['icon']}</div>
            <div style="flex:1">
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <div style="font-size:0.88rem;font-weight:600">{imp['title']}</div>
                    <span style="color:{pts_color};font-size:0.82rem;font-weight:700;
                          background:rgba(255,255,255,0.06);padding:2px 8px;border-radius:4px">
                        {imp['pts']} pts
                    </span>
                </div>
                <div style="font-size:0.8rem;color:var(--text-secondary);margin-top:4px">
                    📝 {imp['action']}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if not improvements:
        st.markdown('<div class="alert alert-success">🎉 No major issues found! Resume looks well-optimized.</div>',
                    unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### 📏 Resume Stats")
    wc = len(resume_text.split())
    status = "🟢 Optimal" if 150 <= wc <= 700 else ("🟡 Too Long" if wc > 700 else "🔴 Too Short")
    num_metrics = len(re.findall(r"\d+\s*(%|percent|x\b|times|\$|million)", resume_text, re.I))
    mc1, mc2, mc3 = st.columns(3)
    with mc1: st.metric("Word Count", f"{wc}", delta=status)
    with mc2: st.metric("Characters", f"{len(resume_text):,}")
    with mc3: st.metric("Metrics Found", num_metrics, delta="Good" if num_metrics >= 3 else "Add more")


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN RENDER
# ═══════════════════════════════════════════════════════════════════════════════

def render(db):
    st.markdown('<div class="section-header">🤖 AI Optimization Engine</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Powered by Google Gemini AI — get real rewritten bullets, '
        'cover letters, and a personal resume coach.</div>',
        unsafe_allow_html=True,
    )

    # ── Gemini API status banner ──────────────────────────────────────────────
    _gemini_svc = get_gemini_service()
    if _gemini_svc.is_ready:
        st.markdown(
            '<div class="alert alert-success">✅ <strong>Gemini AI connected</strong> — '
            'All AI features are active (gemini-2.0-flash).</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="alert alert-error">⚠️ <strong>Gemini AI not connected</strong> — '
            f'{_gemini_svc.error_message or "Unknown error."} '
            f'Add your key to the <code>.env</code> file and restart the app.</div>',
            unsafe_allow_html=True,
        )

    tabs = st.tabs([
        "💡 Keyword Highlighter",
        "✍️ AI Resume Writer",
        "💬 AI Chat Coach",
        "🌟 Industry Insights",
        "📈 Score Booster",
    ])

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1 — Keyword Highlighter (ML)
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[0]:
        st.markdown("#### Semantic Keyword Highlighter")
        st.markdown(
            '<div class="alert alert-info">ML-based matching — finds related terms and synonyms, not just exact keywords.</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        with c1:
            resume_kh = st.text_area("Paste your resume text", value=st.session_state.get("resume_text", ""),
                                     height=280, placeholder="Paste resume content here...", key="kh_resume")
        with c2:
            jd_kh = st.text_area("Paste job description", height=280,
                                  placeholder="Paste the job description here...", key="kh_jd")

        if st.button("🔍 Highlight Keywords", use_container_width=True, key="btn_kh"):
            if resume_kh and jd_kh:
                jd_skills = extract_skills_ml(jd_kh)
                jd_raw = set(re.findall(r"\b[a-zA-Z][a-zA-Z+#.\-]{2,}\b", jd_kh.lower()))
                highlighted = resume_kh
                for skill in sorted(jd_skills.keys(), key=len, reverse=True):
                    highlighted = re.compile(r"\b" + re.escape(skill) + r"\b", re.I).sub(
                        f'<mark style="background:rgba(16,185,129,0.4);color:#f1f5f9;padding:1px 4px;border-radius:3px;font-weight:600">{skill}</mark>',
                        highlighted)
                for word in sorted(jd_raw, key=len, reverse=True):
                    if len(word) > 4:
                        highlighted = re.compile(r"\b" + re.escape(word) + r"\b", re.I).sub(
                            f'<mark style="background:rgba(0,212,255,0.25);color:#f1f5f9;padding:1px 3px;border-radius:3px">{word}</mark>',
                            highlighted)
                st.markdown("""
                <div style="display:flex;gap:1rem;margin-bottom:0.75rem;flex-wrap:wrap;font-size:0.82rem">
                    <span><mark style="background:rgba(16,185,129,0.4);padding:1px 6px;border-radius:3px">Green</mark> = ML skill match</span>
                    <span><mark style="background:rgba(0,212,255,0.25);padding:1px 6px;border-radius:3px">Cyan</mark> = Keyword match</span>
                </div>""", unsafe_allow_html=True)
                st.markdown(f'<div style="background:#161d2e;padding:1.5rem;border-radius:12px;border:1px solid rgba(255,255,255,0.08);white-space:pre-wrap;font-size:0.88rem;line-height:1.7;color:#f1f5f9;max-height:400px;overflow-y:auto">{highlighted}</div>',
                            unsafe_allow_html=True)
                kw_r = keyword_gap_analysis(resume_kh, jd_kh)
                s1, s2, s3 = st.columns(3)
                with s1: st.metric("Keyword Score", f"{kw_r['keyword_score']:.1f}%")
                with s2: st.metric("Skills Found", kw_r["found_count"])
                with s3: st.metric("TF-IDF Similarity", f"{kw_r['tfidf_similarity']:.1f}%")
            else:
                st.warning("Paste both resume and job description to highlight.")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2 — AI Resume Writer (Claude)
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[1]:
        st.markdown("#### ✍️ AI-Powered Resume Writer")
        st.markdown(
            '<div class="alert alert-info">🤖 Claude AI rewrites your bullets, summary, and generates cover letters. '
            'Paste your content and choose what to improve.</div>',
            unsafe_allow_html=True,
        )

        writer_mode = st.radio(
            "What would you like to improve?",
            ["🔁 Rewrite Bullet Points", "📝 Rewrite Summary/Objective", "📧 Generate Cover Letter", "🧹 Full Resume Polish"],
            horizontal=True,
            key="writer_mode",
        )

        col_w1, col_w2 = st.columns([1, 1], gap="large")

        with col_w1:
            st.markdown("**📄 Your Content**")
            resume_w = st.text_area(
                "Paste resume section or full resume",
                height=260,
                placeholder="Paste bullets, summary, or full resume here...\n\n• Responsible for managing API\n• Worked on database optimization\n• Helped with sprint planning",
                key="writer_resume",
            )
            jd_w = st.text_area(
                "Job Description (optional but recommended)",
                height=100,
                placeholder="Paste the job description to match keywords...",
                key="writer_jd",
            )
            role_w = st.selectbox("Target Role", list(ROLE_PROFILES_DATASET.keys()), key="writer_role")

        with col_w2:
            st.markdown("**🤖 AI Output**")
            ai_output_placeholder = st.empty()

            if "writer_output" in st.session_state and st.session_state.writer_output:
                ai_output_placeholder.markdown(f"""
                <div style="background:#161d2e;border:1px solid rgba(124,58,237,0.3);border-radius:12px;
                     padding:1.25rem;min-height:260px;font-size:0.88rem;line-height:1.7;
                     color:#f1f5f9;white-space:pre-wrap;overflow-y:auto;max-height:360px">
                {st.session_state.writer_output}
                </div>
                """, unsafe_allow_html=True)
            else:
                ai_output_placeholder.markdown("""
                <div style="background:rgba(255,255,255,0.02);border:1px dashed rgba(255,255,255,0.12);
                     border-radius:12px;padding:1.25rem;min-height:260px;display:flex;
                     align-items:center;justify-content:center;color:var(--text-secondary);
                     font-size:0.88rem;text-align:center">
                    🤖 AI rewritten content will appear here
                </div>
                """, unsafe_allow_html=True)

        gen_col1, gen_col2 = st.columns([2, 1])
        with gen_col1:
            generate_clicked = st.button("🚀 Generate with Gemini AI", use_container_width=True,
                                         type="primary", key="btn_writer")
        with gen_col2:
            if st.session_state.get("writer_output"):
                if st.button("🗑️ Clear Output", use_container_width=True, key="btn_clear_writer"):
                    st.session_state.writer_output = ""
                    st.rerun()

        if generate_clicked:
            if not resume_w.strip():
                st.error("Please paste your resume content first.")
            else:
                mode_clean = writer_mode.split(" ", 1)[1]

                if "Rewrite Bullet Points" in writer_mode:
                    user_msg = f"""Please rewrite these resume bullet points for a {role_w} role.
{f'Job Description context: {jd_w[:800]}' if jd_w.strip() else ''}

Bullets to rewrite:
{resume_w}

Rewrite each bullet to be strong, quantified, and ATS-optimized."""

                elif "Rewrite Summary" in writer_mode:
                    user_msg = f"""Rewrite this professional summary/objective for a {role_w} role.
{f'Job Description: {jd_w[:800]}' if jd_w.strip() else ''}

Current summary:
{resume_w}

Write a compelling 3-4 sentence professional summary that highlights key strengths and matches the role."""

                elif "Cover Letter" in writer_mode:
                    user_msg = f"""Write a compelling cover letter for a {role_w} position.

My resume/background:
{resume_w}

{f'Job Description: {jd_w}' if jd_w.strip() else 'Write a general cover letter for this role.'}

Write a complete, tailored cover letter under 350 words."""

                else:  # Full Polish
                    user_msg = f"""Please do a full polish of this resume for a {role_w} role:
1. Rewrite all bullet points with strong verbs and metrics
2. Improve the professional summary
3. Suggest any missing sections or improvements
{f'Job Description: {jd_w[:600]}' if jd_w.strip() else ''}

Resume:
{resume_w}"""

                system = COVER_LETTER_SYSTEM if "Cover Letter" in writer_mode else REWRITER_SYSTEM

                with st.spinner(f"🤖 Gemini is {mode_clean.lower()}..."):
                    result = _call_claude(system, user_msg, max_tokens=2000)
                    st.session_state.writer_output = result
                    st.rerun()

        # Copy hint
        if st.session_state.get("writer_output"):
            st.markdown(
                '<div class="alert alert-success">✅ Content generated! Select all text in the box above to copy.</div>',
                unsafe_allow_html=True,
            )
            # Also show as plain text in expander for easy copy
            with st.expander("📋 Plain text (easier to copy)"):
                st.text(st.session_state.writer_output)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3 — AI Chat Coach (Claude conversational)
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[2]:
        st.markdown("#### 💬 AI Resume Coach — Chat with Claude")
        st.markdown(
            '<div class="alert alert-info">🧠 Ask anything about your resume, career, interview prep, or job search. '
            'Gemini remembers the conversation context.</div>',
            unsafe_allow_html=True,
        )

        # Initialize chat state
        if "coach_messages" not in st.session_state:
            st.session_state.coach_messages = []
        if "coach_resume_ctx" not in st.session_state:
            st.session_state.coach_resume_ctx = ""

        # Resume context input (collapsible)
        with st.expander("📄 Add Resume Context (optional — Claude reads it to give better advice)", expanded=not st.session_state.coach_resume_ctx):
            ctx_col1, ctx_col2 = st.columns([3, 1])
            with ctx_col1:
                resume_ctx = st.text_area(
                    "Paste your resume here so Gemini can give specific advice",
                    value=st.session_state.get("resume_text", ""),
                    height=120,
                    placeholder="Paste your resume text...",
                    key="coach_ctx_input",
                )
            with ctx_col2:
                role_ctx = st.selectbox("Target Role", list(ROLE_PROFILES_DATASET.keys()), key="coach_role")
                if st.button("💾 Set Context", use_container_width=True, key="btn_set_ctx"):
                    st.session_state.coach_resume_ctx = resume_ctx
                    st.session_state.coach_target_role = role_ctx
                    st.success("✅ Context saved! Gemini will use your resume in this chat.")

        # Quick prompts
        st.markdown("**💡 Quick Questions:**")
        qp_cols = st.columns(4)
        quick_prompts = [
            "What are the biggest weaknesses in my resume?",
            "Rewrite my weakest bullet point",
            "What skills am I missing for this role?",
            "Write me a 30-second elevator pitch",
        ]
        for i, (qp_col, prompt) in enumerate(zip(qp_cols, quick_prompts)):
            with qp_col:
                if st.button(prompt[:30] + "…" if len(prompt) > 30 else prompt,
                             key=f"qp_{i}", use_container_width=True):
                    st.session_state.coach_pending = prompt

        st.markdown("---")

        # Chat history display
        chat_container = st.container()
        with chat_container:
            if not st.session_state.coach_messages:
                st.markdown("""
                <div style="text-align:center;padding:2rem;color:var(--text-secondary);font-size:0.9rem">
                    <div style="font-size:2.5rem;margin-bottom:0.5rem">🧠</div>
                    <div>Hi! I'm your AI Resume Coach powered by Gemini.</div>
                    <div style="margin-top:0.25rem">Ask me anything about your resume, career, or job search.</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in st.session_state.coach_messages:
                    _chat_bubble(msg["role"], msg["content"])

        # Chat input
        chat_col1, chat_col2 = st.columns([5, 1])
        with chat_col1:
            user_input = st.text_input(
                "Message Gemini...",
                placeholder="Ask: 'How can I improve my experience section?' or 'Rewrite this bullet: ...'",
                key="coach_input",
                label_visibility="collapsed",
            )
        with chat_col2:
            send_clicked = st.button("Send ➤", use_container_width=True, type="primary", key="btn_send")

        # Handle quick prompt selection
        if "coach_pending" in st.session_state and st.session_state.coach_pending:
            pending = st.session_state.coach_pending
            st.session_state.coach_pending = None
            _process_chat_message(pending)
            st.rerun()

        # Handle send
        if (send_clicked or (user_input and user_input != st.session_state.get("last_coach_input", ""))) and user_input.strip():
            st.session_state.last_coach_input = user_input
            _process_chat_message(user_input)
            st.rerun()

        # Clear chat
        if st.session_state.coach_messages:
            if st.button("🗑️ Clear conversation", key="btn_clear_chat"):
                st.session_state.coach_messages = []
                st.rerun()

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 4 — Industry Insights
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[3]:
        st.markdown("#### Industry-Specific Resume Guidance")
        role_i = st.selectbox("Select your target role", list(INDUSTRY_TIPS_DATASET.keys()), key="ind_role")
        tips = INDUSTRY_TIPS_DATASET.get(role_i, [])
        for area, tip in tips:
            st.markdown(f"""
            <div style="display:flex;gap:0.75rem;align-items:flex-start;padding:0.75rem 0;
                 border-bottom:1px solid rgba(255,255,255,0.05)">
                <div style="font-size:1.3rem">🌟</div>
                <div><strong>{area}:</strong> {tip}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 🎯 Role-Specific Keyword Bank")
        role_kw = list(ROLE_SKILLS.get(role_i, []))
        if role_kw:
            chips = "".join(f'<span class="badge badge-cyan">{k}</span>&nbsp;' for k in role_kw)
            st.markdown(f'<div style="margin-top:0.5rem">{chips}</div>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 📚 Recommended Certifications")
        profile_i = ROLE_PROFILES_DATASET.get(role_i, {})
        certs_i = profile_i.get("preferred_certs", [])
        if certs_i:
            for c in certs_i:
                st.markdown(f"- 🏅 {c}")
        else:
            st.markdown("No specific certifications listed for this role.")

        # AI insight button
        st.markdown("---")
        if st.button(f"🤖 Get AI Career Tips for {role_i}", use_container_width=True, key="btn_ai_insight"):
            with st.spinner("Gemini is generating role-specific insights..."):
                prompt = f"""Give me 5 specific, actionable tips for getting a {role_i} job in 2025.
Focus on: resume keywords, certifications to prioritize, portfolio/project advice, and common interview topics.
Keep each tip to 2-3 sentences. Be specific and practical."""
                insight = _call_claude(COACH_SYSTEM, prompt, max_tokens=800)
                st.session_state.ai_insight_text = insight
                st.rerun()

        if st.session_state.get("ai_insight_text"):
            formatted = st.session_state.ai_insight_text.replace("\n", "<br>")
            formatted = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', formatted)
            st.markdown(f"""
            <div style="background:rgba(124,58,237,0.08);border:1px solid rgba(124,58,237,0.25);
                 border-radius:12px;padding:1.25rem;margin-top:0.75rem;font-size:0.88rem;
                 line-height:1.7;color:var(--text-primary)">
                🧠 <strong>Gemini's Career Tips for {role_i}</strong><br><br>
                {formatted}
            </div>
            """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 5 — Score Booster
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[4]:
        sb_c1, sb_c2 = st.columns(2)
        with sb_c1:
            resume_sb = st.text_area("Paste your resume text",
                                     value=st.session_state.get("resume_text", ""),
                                     height=200, placeholder="Paste resume here...", key="sb_resume")
        with sb_c2:
            jd_sb = st.text_area("Paste job description (optional)", height=200,
                                  placeholder="Paste job description...", key="sb_jd")

        roles_sb = list(ROLE_PROFILES_DATASET.keys())
        role_sb = st.selectbox("Target Role", roles_sb, key="sb_role")

        if st.button("🚀 Run Score Booster", use_container_width=True, type="primary", key="btn_sb"):
            _score_booster_analysis(resume_sb, jd_sb, role_sb)
        elif resume_sb.strip():
            _score_booster_analysis(resume_sb, jd_sb, role_sb)


# ─── Chat message processor (called outside render to avoid scope issues) ─────
def _process_chat_message(user_text: str):
    """Add user message, call Gemini, append assistant reply."""
    if not user_text.strip():
        return

    # Build system prompt with resume context if available
    ctx = st.session_state.get("coach_resume_ctx", "")
    role = st.session_state.get("coach_target_role", "Software Engineer")
    system = COACH_SYSTEM
    if ctx:
        system += f"\n\nThe user's resume:\n---\n{ctx[:3000]}\n---\nTarget role: {role}"

    # Convert stored messages to API format (keep last 10 for context window)
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.coach_messages[-10:]
    ]

    # Add user message to UI history
    st.session_state.coach_messages.append({"role": "user", "content": user_text})

    # Call Claude
    with st.spinner("🤖 Gemini is thinking..."):
        reply = _call_claude(system, user_text, conversation_history=history, max_tokens=1200)

    # Add assistant reply
    st.session_state.coach_messages.append({"role": "assistant", "content": reply})
