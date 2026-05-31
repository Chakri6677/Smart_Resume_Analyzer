"""
Home Page — Smart Resume AI
"""

import streamlit as st


def render(db):
    st.markdown("""
    <div class="hero-wrap">
        <div class="hero-title">
            Next-Level Resume<br><span class="gradient">Intelligence</span>
        </div>
        <div class="hero-sub">
            ATS optimization, keyword gap analysis, skills mapping, and
            AI-powered resume building — all in one sleek platform.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # CTA Buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("🕵️ Analyze Resume", use_container_width=True):
            st.session_state.current_page = "analyzer"
            st.rerun()
    with col2:
        if st.button("🎨 Build Resume", use_container_width=True):
            st.session_state.current_page = "builder"
            st.rerun()
    with col3:
        if st.button("📊 Dashboard", use_container_width=True):
            st.session_state.current_page = "dashboard"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Feature Cards
    st.markdown("""
    <div class="feature-grid">
        <div class="feature-card">
            <div class="feature-icon">🛡️</div>
            <div class="feature-title">ATS Compatibility Score</div>
            <div class="feature-desc">
                Instantly score your resume against ATS systems with
                real-time formatting and keyword checks.
            </div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🔑</div>
            <div class="feature-title">Keyword Gap Analysis</div>
            <div class="feature-desc">
                Compare your resume to any job description and surface
                the exact keywords you're missing.
            </div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Skills Gap Breakdown</div>
            <div class="feature-desc">
                Map your current skills to role-specific requirements
                and discover exactly what to learn next.
            </div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🎨</div>
            <div class="feature-title">AI Resume Builder</div>
            <div class="feature-desc">
                Build a stunning, ATS-optimized resume from scratch
                with 4 professional templates.
            </div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🤖</div>
            <div class="feature-title">AI Optimization Engine</div>
            <div class="feature-desc">
                Get industry-specific content suggestions and action
                verb upgrades powered by NLP.
            </div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">📥</div>
            <div class="feature-title">PDF Export</div>
            <div class="feature-desc">
                Download your resume as a polished, ATS-safe PDF
                ready to submit to any role.
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Stats bar
    st.markdown("<br>", unsafe_allow_html=True)
    stats = db.get_user_stats(st.session_state.user_id)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Resumes Uploaded",  stats["resumes"])
    with col2:
        st.metric("Analyses Run",      stats["analyses"])
    with col3:
        st.metric("Avg ATS Score",     f"{stats['avg_score']}%")
    with col4:
        st.metric("Best Overall Score", f"{stats['best_score']}%")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="alert alert-info">
        💡 <strong>Getting Started:</strong>
        Upload your resume in the <strong>Analyzer</strong> tab, paste a job description,
        select your target role, and get a full AI-powered report in seconds.
    </div>
    """, unsafe_allow_html=True)
