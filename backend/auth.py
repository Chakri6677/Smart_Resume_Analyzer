"""
Authentication helpers — Smart Resume AI
"""
import streamlit as st
import uuid


def init_session(db):
    """Bootstrap session defaults."""
    if "user_id" not in st.session_state:
        # Auto-create a guest user so the app works without login
        guest_email = f"guest_{uuid.uuid4().hex[:8]}@local"
        user = db.get_user_by_email(guest_email)
        if not user:
            user = db.create_user(email=guest_email, name="Guest User")
        st.session_state.user_id   = user["id"]
        st.session_state.user_name = user.get("name", "Guest")
        st.session_state.is_guest  = True

    if "resume_text"  not in st.session_state: st.session_state.resume_text  = ""
    if "resume_id"    not in st.session_state: st.session_state.resume_id    = None
    if "last_analysis" not in st.session_state: st.session_state.last_analysis = None
