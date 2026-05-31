"""
Smart Resume AI v3 — Main Application Entry Point
ML-powered ATS analysis with semantic matching and dataset-driven scoring.
"""

import streamlit as st
import sys
import os
from dotenv import load_dotenv
load_dotenv()  # Load .env (GEMINI_API_KEY etc.) at startup

sys.path.append(os.path.dirname(__file__))

from frontend.pages import home, analyzer, builder, optimizer, dashboard
from database.db_manager import DatabaseManager
from backend.auth import init_session

# ─── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Resume AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com/smart-resume-ai",
        "About": "Smart Resume AI v3 — ML-Powered Resume Intelligence"
    }
)

# ─── Load Global CSS ──────────────────────────────────────────────────────────
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        # Inline minimal dark theme fallback
        st.markdown("""
        <style>
        :root {
            --bg-primary: #0a0e1a;
            --bg-secondary: #111827;
            --bg-card: #161d2e;
            --accent-cyan: #00d4ff;
            --accent-violet: #7c3aed;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --border-color: rgba(255,255,255,0.08);
            --success: #10b981;
            --warning: #f59e0b;
            --error: #f43f5e;
        }
        .stApp { background: var(--bg-primary); color: var(--text-primary); }
        .section-header {
            font-size: 1.6rem; font-weight: 800;
            background: linear-gradient(135deg, #00d4ff, #7c3aed);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
            margin-bottom: 0.25rem;
        }
        .section-sub { color: var(--text-secondary); margin-bottom: 1.5rem; font-size: 0.95rem; }
        .card {
            background: var(--bg-card); border: 1px solid var(--border-color);
            border-radius: 14px; padding: 1.25rem; margin-bottom: 1rem;
        }
        .metric-card {
            background: var(--bg-card); border: 1px solid var(--border-color);
            border-radius: 12px; padding: 1rem; text-align: center;
        }
        .metric-value { font-size: 2.2rem; font-weight: 800; color: var(--accent-cyan); }
        .metric-label { color: var(--text-secondary); font-size: 0.82rem; }
        .alert {
            border-radius: 8px; padding: 0.7rem 1rem; margin-bottom: 0.5rem; font-size: 0.88rem;
        }
        .alert-success { background: rgba(16,185,129,0.12); border-left: 3px solid #10b981; }
        .alert-warning { background: rgba(245,158,11,0.12); border-left: 3px solid #f59e0b; }
        .alert-error   { background: rgba(244,63,94,0.12);  border-left: 3px solid #f43f5e; }
        .alert-info    { background: rgba(0,212,255,0.08);  border-left: 3px solid #00d4ff; }
        .badge {
            display: inline-block; border-radius: 4px;
            padding: 2px 8px; font-size: 0.78rem; margin: 2px;
        }
        .badge-green  { background: rgba(16,185,129,0.2);  color: #10b981; }
        .badge-amber  { background: rgba(245,158,11,0.2);  color: #f59e0b; }
        .badge-rose   { background: rgba(244,63,94,0.2);   color: #f43f5e; }
        .badge-cyan   { background: rgba(0,212,255,0.15);  color: #00d4ff; }
        .badge-violet { background: rgba(124,58,237,0.2);  color: #a78bfa; }
        .keyword-wrap { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 0.5rem; }
        .kw-found   { background: rgba(16,185,129,0.15); color: #10b981; padding: 2px 8px; border-radius: 4px; font-size: 0.8rem; }
        .kw-missing { background: rgba(244,63,94,0.15);  color: #f43f5e; padding: 2px 8px; border-radius: 4px; font-size: 0.8rem; }
        .tip-item { display: flex; gap: 0.75rem; align-items: flex-start; padding: 0.5rem 0; }
        .tip-icon { font-size: 1.1rem; flex-shrink: 0; margin-top: 2px; }
        .tip-text { font-size: 0.88rem; color: var(--text-primary); line-height: 1.5; }
        .sidebar-brand {
            display: flex; align-items: center; gap: 0.6rem;
            font-size: 1.1rem; font-weight: 700; color: var(--text-primary);
            padding: 0.5rem 0;
        }
        .brand-icon { font-size: 1.5rem; }
        .sidebar-footer { color: var(--text-secondary); font-size: 0.75rem; text-align: center; }
        div[data-testid="stButton"] > button {
            border-radius: 8px; font-weight: 600; transition: all 0.2s;
        }
        .template-card { text-align: center; padding: 0.75rem; border-radius: 10px; }
        .template-preview {
            height: 80px; border-radius: 8px; display: flex;
            align-items: center; justify-content: center; font-size: 2rem; margin-bottom: 0.5rem;
        }
        </style>
        """, unsafe_allow_html=True)

load_css()

# ─── Initialize DB & Session ──────────────────────────────────────────────────
@st.cache_resource
def get_db():
    return DatabaseManager()

db = get_db()
init_session(db)

# ─── Sidebar Navigation ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <span class="brand-icon">🧠</span>
        <span class="brand-text">Smart Resume AI</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    pages = {
        "🏠 Home":             "home",
        "🕵️ Resume Analyzer":  "analyzer",
        "🎨 Resume Builder":   "builder",
        "🤖 AI Optimizer":     "optimizer",
        "📊 Dashboard":        "dashboard",
    }

    if "current_page" not in st.session_state:
        st.session_state.current_page = "home"

    for label, key in pages.items():
        is_active = st.session_state.current_page == key
        if st.button(
            f"{'▶ ' if is_active else ''}{label}",
            key=f"nav_{key}",
            use_container_width=True,
        ):
            st.session_state.current_page = key
            st.rerun()

    st.markdown("---")
    st.markdown("""
    <div class="sidebar-footer">
        <p>v3.0.0 · Smart Resume AI</p>
        <p>ML-Powered · Dataset-Driven</p>
    </div>
    """, unsafe_allow_html=True)

# ─── Page Router ─────────────────────────────────────────────────────────────
page = st.session_state.current_page

if page == "home":
    home.render(db)
elif page == "analyzer":
    analyzer.render(db)
elif page == "builder":
    builder.render(db)
elif page == "optimizer":
    optimizer.render(db)
elif page == "dashboard":
    dashboard.render(db)
