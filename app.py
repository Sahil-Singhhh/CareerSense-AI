"""
CareerSense AI — Main Streamlit Application
A complete production-ready web application built as an application of Python skills learned via Infosys Springboard.
Integrates SQLite storage, NLTK/scikit-learn NLP parsing, ATS scoring, Gemini AI feedback, Plotly charts, and Report exports.
"""

import os
import io
import json
import streamlit as st
import pandas as pd

# Import local custom application modules
from database import Database
from auth import AuthManager
from resume_parser import ResumeParser
from ats import ATSScorer
from ai_review import AIReviewer
from recommendation import Recommender
from charts import ChartGenerator
from utils import FileValidator, ReportExporter

# ================= PAGE CONFIGURATION =================
st.set_page_config(
    page_title="CareerSense AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State & Database
AuthManager.init_session_state()
db = Database()
auth = AuthManager(db)
parser = ResumeParser()
ats_scorer = ATSScorer()
recommender = Recommender()

# Ensure uploads and reports directories exist
os.makedirs("uploads", exist_ok=True)
os.makedirs("reports", exist_ok=True)


# ================= GLASSMORPHISM DARK BLUE-PURPLE THEME CSS =================
st.markdown("""
<style>
    /* Global Base Styling */
    .stApp {
        background: linear-gradient(135deg, #0F172A 0%, #1E1B4B 50%, #0F172A 100%);
        color: #F8FAFC;
        font-family: 'Inter', sans-serif;
    }

    /* Glassmorphism Card Container */
    .glass-card {
        background: rgba(30, 41, 59, 0.65);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }

    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(139, 92, 246, 0.15) 100%);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 14px;
        padding: 18px;
        text-align: center;
        transition: transform 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-3px);
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #60A5FA, #A78BFA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #94A3B8;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Badges */
    .badge-skill {
        display: inline-block;
        background: rgba(99, 102, 241, 0.2);
        color: #C7D2FE;
        border: 1px solid rgba(99, 102, 241, 0.4);
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.82rem;
        margin: 3px;
        font-weight: 500;
    }
    .badge-missing {
        display: inline-block;
        background: rgba(239, 68, 68, 0.2);
        color: #FCA5A5;
        border: 1px solid rgba(239, 68, 68, 0.4);
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.82rem;
        margin: 3px;
    }
    .badge-springboard {
        display: inline-block;
        background: linear-gradient(90deg, #0284C7, #2563EB);
        color: #FFFFFF;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        box-shadow: 0 2px 10px rgba(37, 99, 235, 0.4);
    }

    /* Streamlit UI Overrides */
    div.stButton > button {
        background: linear-gradient(90deg, #2563EB 0%, #7C3AED 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 10px 24px;
        font-weight: 600;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.4);
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        background: linear-gradient(90deg, #1D4ED8 0%, #6D28D9 100%);
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.6);
        transform: translateY(-1px);
    }

    /* Header Accent */
    .header-accent {
        background: linear-gradient(90deg, #60A5FA, #C084FC);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
</style>
""", unsafe_allow_html=True)


# ================= SIDEBAR NAVIGATION & AUTH =================
st.sidebar.markdown("""
<div style="text-align: center; padding: 10px 0;">
    <h2 style="margin: 0; color: #60A5FA; font-weight: 800;">⚡ CareerSense AI</h2>
    <p style="color: #94A3B8; font-size: 0.85rem; margin-top: 4px;">Infosys Springboard Project</p>
</div>
<hr style="border-color: rgba(255,255,255,0.1); margin-bottom: 20px;"/>
""", unsafe_allow_html=True)

# User Session Banner in Sidebar
if st.session_state["logged_in"]:
    st.sidebar.markdown(f"""
    <div style="background: rgba(30, 41, 59, 0.8); border: 1px solid rgba(99,102,241,0.3); padding: 12px; border-radius: 10px; margin-bottom: 15px;">
        <span style="color: #94A3B8; font-size: 0.8rem;">Logged in as:</span><br/>
        <strong style="color: #F8FAFC; font-size: 1.05rem;">👤 {st.session_state['username']}</strong>
        <span style="background: #3B82F6; color: white; padding: 2px 6px; border-radius: 4px; font-size: 0.7rem; float: right;">{st.session_state['role'].upper()}</span>
    </div>
    """, unsafe_allow_html=True)
    if st.sidebar.button("Logout"):
        AuthManager.logout()
        st.rerun()

# Navigation Selector
menu_options = ["🏠 Dashboard", "📄 Resume Analyzer", "🔄 Resume Comparison", "ℹ️ About & Project Specs"]
if st.session_state["logged_in"] and st.session_state["role"] == "admin":
    menu_options.insert(3, "👑 Admin Panel")

choice = st.sidebar.radio("Navigation Menu", menu_options)

# API Key Manual Override Setting in Sidebar
with st.sidebar.expander("🔑 Gemini API Settings"):
    custom_gemini_key = st.text_input("Enter Custom Gemini Key", type="password", help="Overrides st.secrets or ENV")
    if custom_gemini_key.strip():
        st.session_state["custom_gemini_key"] = custom_gemini_key.strip()
        st.success("API key stored for session.")


# ================= AUTHENTICATION MODAL IF NOT LOGGED IN =================
if not st.session_state["logged_in"] and choice not in ["🏠 Dashboard", "ℹ️ About & Project Specs"]:
    st.warning("🔒 Please log in or create an account to access the Resume Analyzer tools.")
    
    tab_login, tab_signup, tab_forgot = st.tabs(["🔑 Login", "📝 Sign Up", "❓ Forgot Password"])

    with tab_login:
        st.markdown("### User Login")
        login_id = st.text_input("Username or Email", key="login_id")
        login_pwd = st.text_input("Password", type="password", key="login_pwd")
        if st.button("Log In", key="btn_login"):
            success, msg, user_obj = auth.login(login_id, login_pwd)
            if success:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    with tab_signup:
        st.markdown("### Create New Account")
        reg_user = st.text_input("Choose Username", key="reg_user")
        reg_email = st.text_input("Email Address", key="reg_email")
        reg_pwd = st.text_input("Choose Password", type="password", key="reg_pwd")
        reg_confirm = st.text_input("Confirm Password", type="password", key="reg_confirm")
        if st.button("Register Account", key="btn_reg"):
            success, msg = auth.signup(reg_user, reg_email, reg_pwd, reg_confirm)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    with tab_forgot:
        st.markdown("### Password Recovery")
        reset_email = st.text_input("Registered Email Address", key="reset_email")
        new_pwd = st.text_input("New Password", type="password", key="reset_new_pwd")
        confirm_new_pwd = st.text_input("Confirm New Password", type="password", key="reset_confirm_pwd")
        if st.button("Reset Password", key="btn_reset"):
            success, msg = auth.reset_password(reset_email, new_pwd, confirm_new_pwd)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    st.stop()


# ================= PAGE 1: DASHBOARD =================
if choice == "🏠 Dashboard":
    st.markdown("<h1 class='header-accent'>🚀 CareerSense AI Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #94A3B8;'>Overview of system metrics, resume uploads, and candidate performance analytics.</p>", unsafe_allow_html=True)

    # Fetch stats from SQLite Database
    stats = db.get_admin_stats()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value'>{stats['total_uploads']}</div>
            <div class='metric-label'>Total Resumes Uploaded</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value'>{stats['avg_ats_score']}</div>
            <div class='metric-label'>Average ATS Score</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value'>{stats['total_users']}</div>
            <div class='metric-label'>Registered Candidates</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value'>10+</div>
            <div class='metric-label'>Tech Role Benchmarks</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    # Dashboard Quick Features Info
    st.markdown("""
    <div class='glass-card'>
        <h3>🌟 Features & Capstone Highlights</h3>
        <ul>
            <li><b>Automated Resume Parsing:</b> Extracts skills, contact info, education, work experience, and certifications from PDF & DOCX formats using pdfplumber, PyMuPDF, and NLTK.</li>
            <li><b>ATS Scoring Engine:</b> Evaluates resume formatting, word density, action verbs, and keyword alignment using TF-IDF scikit-learn cosine similarity.</li>
            <li><b>Google Gemini AI Guidance:</b> Provides deep strengths/weaknesses breakdown, STAR method project rewrites, professional summary optimization, and 30-60-90 day career plans.</li>
            <li><b>Role & Project Recommendation System:</b> Identifies missing skill gaps, predicts target job roles with confidence %, and suggests 5 personalized projects and Infosys Springboard certification paths.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


# ================= PAGE 2: RESUME ANALYZER =================
elif choice == "📄 Resume Analyzer":
    st.markdown("<h1 class='header-accent'>📄 Resume Parsing & ATS Optimization Engine</h1>", unsafe_allow_html=True)
    st.markdown("Upload your resume (PDF or DOCX) to receive real-time ATS scoring, Gemini AI feedback, and skill gap recommendations.")

    # Target Role Selection & Job Description Input
    col_role, col_jd = st.columns([1, 1])

    with col_role:
        target_role = st.selectbox(
            "Select Target Job Role Benchmark:",
            list(Recommender.ROLE_PROFILES.keys()),
            index=0
        )
        st.info(f"📋 **Role Description:** {Recommender.ROLE_PROFILES[target_role]['description']}")

    with col_jd:
        job_description = st.text_area(
            "Paste Target Job Description (Optional for keyword matching):",
            placeholder="Paste job requirements, responsibilities, and skill criteria here...",
            height=120
        )

    # File Upload Widget
    uploaded_file = st.file_uploader(
        "Upload Resume (PDF, DOCX, TXT):",
        type=["pdf", "docx", "txt"],
        help="Maximum file size 5MB"
    )

    if uploaded_file is not None:
        valid, msg = FileValidator.validate_file(uploaded_file)
        if not valid:
            st.error(msg)
        else:
            if st.button("⚡ Run Full AI Analysis", use_container_width=True):
                with st.spinner("Parsing resume text, calculating ATS metrics, and querying Gemini AI..."):
                    try:
                        # 1. Parse File
                        parsed_data = parser.parse(uploaded_file, uploaded_file.name)

                        if not parsed_data.get("success"):
                            st.error(parsed_data.get("error"))
                        else:
                            # 2. Save Upload File Local Copy
                            saved_path = os.path.join("uploads", uploaded_file.name)
                            with open(saved_path, "wb") as f:
                                f.write(uploaded_file.getbuffer())

                            # Save to database
                            user_id = st.session_state.get("user_id", 1)
                            resume_db_id = db.save_resume(
                                user_id=user_id,
                                filename=uploaded_file.name,
                                file_path=saved_path,
                                file_type=os.path.splitext(uploaded_file.name)[1],
                                file_size=uploaded_file.size,
                                parsed_data=parsed_data
                            )

                            # 3. Calculate ATS Score
                            ats_result = ats_scorer.score_resume(parsed_data, job_description)

                            # 4. Generate AI Review
                            api_key = st.session_state.get("custom_gemini_key")
                            ai_reviewer = AIReviewer(api_key=api_key)
                            ai_review_result = ai_reviewer.review(parsed_data, target_role, ats_result)

                            # 5. Recommendation Engine
                            user_skills = parsed_data.get("skills", {}).get("all_skills", [])
                            role_predictions = recommender.predict_job_roles(user_skills)
                            missing_skills = recommender.get_missing_skills(user_skills, target_role)
                            project_recs = recommender.get_project_recommendations(target_role)
                            cert_recs = recommender.get_certification_recommendations(target_role)

                            recommendations_payload = {
                                "predictions": role_predictions,
                                "missing_skills": missing_skills,
                                "project_recs": project_recs,
                                "cert_recs": cert_recs
                            }

                            # Save Analysis to DB
                            if resume_db_id:
                                db.save_analysis(
                                    resume_id=resume_db_id,
                                    user_id=user_id,
                                    target_role=target_role,
                                    ats_score=ats_result["total_score"],
                                    breakdown=ats_result,
                                    ai_review=ai_review_result,
                                    recommendations=recommendations_payload
                                )

                            st.session_state["current_analysis"] = {
                                "parsed": parsed_data,
                                "ats": ats_result,
                                "ai": ai_review_result,
                                "recs": recommendations_payload,
                                "target_role": target_role
                            }

                            st.success("Analysis complete!")

                    except Exception as e:
                        st.error(f"An error occurred during analysis: {e}")
                        import traceback
                        st.code(traceback.format_exc())

    # ================= DISPLAY ANALYSIS RESULTS =================
    if "current_analysis" in st.session_state:
        analysis = st.session_state["current_analysis"]
        parsed = analysis["parsed"]
        ats = analysis["ats"]
        ai = analysis["ai"]
        recs = analysis["recs"]
        role_target = analysis["target_role"]

        st.markdown("---")

        # Candidate Header Summary
        st.markdown(f"""
        <div class='glass-card'>
            <h2>👤 Candidate Profile: <span style='color: #60A5FA;'>{parsed.get('name')}</span></h2>
            <p>📧 <b>Email:</b> {parsed.get('email')} | 📱 <b>Phone:</b> {parsed.get('phone')} | 📝 <b>Word Count:</b> {parsed.get('word_count')} words</p>
        </div>
        """, unsafe_allow_html=True)

        # Tabbed Results Layout
        tab_ats, tab_ai, tab_recs, tab_parsed, tab_export = st.tabs([
            "📊 ATS Score & Charts",
            "🤖 AI Feedback & Review",
            "💡 Skill Gaps & Projects",
            "🔍 Extracted Raw Resume Data",
            "📥 Export Reports"
        ])

        # TAB 1: ATS SCORE & CHARTS
        with tab_ats:
            col_gauge, col_bar = st.columns([1, 1])

            with col_gauge:
                st.plotly_chart(ChartGenerator.create_ats_gauge(ats["total_score"], ats["grade_color"]), use_container_width=True)
                g_color = ats.get("grade_color", "#3B82F6")
                g_text = ats.get("grade", "N/A")
                st.markdown(f"<div style='text-align: center; font-weight: 700; color: {g_color}; font-size: 1.2rem;'>Grade: {g_text}</div>", unsafe_allow_html=True)

            with col_bar:
                st.plotly_chart(ChartGenerator.create_score_breakdown_chart(ats["section_breakdown"]), use_container_width=True)

            st.markdown("<br/>", unsafe_allow_html=True)
            col_skill_donut, col_jd_bar = st.columns([1, 1])

            with col_skill_donut:
                st.plotly_chart(ChartGenerator.create_skill_distribution_chart(parsed.get("skills", {}).get("categorized_skills", {})), use_container_width=True)

            with col_jd_bar:
                st.plotly_chart(ChartGenerator.create_keyword_match_radar(ats.get("matched_keywords", []), ats.get("missing_keywords", [])), use_container_width=True)

            # Matplotlib WordCloud
            st.markdown("### ☁️ Resume Word Cloud")
            wc_fig = ChartGenerator.create_wordcloud_image(parsed.get("raw_text", ""))
            if wc_fig:
                st.pyplot(wc_fig)

        # TAB 2: AI FEEDBACK & REVIEW
        with tab_ai:
            st.markdown(f"### 🤖 Gemini AI Guidance (Source: `{ai.get('source', 'AI Engine')}`)")

            col_str, col_weak = st.columns(2)
            with col_str:
                st.markdown("<div class='glass-card'><h4>✅ Core Strengths</h4>", unsafe_allow_html=True)
                for item in ai.get("strengths", []):
                    st.markdown(f"- {item}")
                st.markdown("</div>", unsafe_allow_html=True)

            with col_weak:
                st.markdown("<div class='glass-card'><h4>⚠️ Areas for Improvement</h4>", unsafe_allow_html=True)
                for item in ai.get("weaknesses", []):
                    st.markdown(f"- {item}")
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("### ✨ Optimized Professional Summary")
            st.info(ai.get("professional_summary_rewrite", "N/A"))

            st.markdown("### ✍️ STAR Method Project Bullet Points Rewrite")
            for bullet in ai.get("improved_project_descriptions", []):
                st.markdown(f"- {bullet}")

            st.markdown("### 📅 30-60-90 Day Career Action Plan")
            for plan_step in ai.get("action_plan", []):
                st.markdown(f"- 📌 {plan_step}")

        # TAB 3: RECOMMENDATIONS & SKILL GAPS
        with tab_recs:
            st.markdown(f"### 🎯 Skill Gap Analysis for `{role_target}`")

            col_m_crit, col_m_opt = st.columns(2)
            with col_m_crit:
                st.markdown("#### 🚨 Missing Critical Skills")
                missing_crit = recs["missing_skills"]["missing_critical"]
                if missing_crit:
                    for s in missing_crit:
                        st.markdown(f"<span class='badge-missing'>❌ {s}</span>", unsafe_allow_html=True)
                else:
                    st.success("You possess all critical skills for this role!")

            with col_m_opt:
                st.markdown("#### 💡 Recommended Optional Skills")
                missing_opt = recs["missing_skills"]["missing_optional"]
                for s in missing_opt:
                    st.markdown(f"<span class='badge-skill'>➕ {s}</span>", unsafe_allow_html=True)

            st.markdown("<br/>", unsafe_allow_html=True)

            # Predicted Job Roles Confidence Chart
            st.plotly_chart(ChartGenerator.create_job_roles_confidence_chart(recs["predictions"]), use_container_width=True)

            # 5 Personalized Recommended Projects
            st.markdown("### 🚀 5 Tailored Portfolio Projects to Build")
            for proj in recs["project_recs"]:
                with st.expander(f"📌 {proj['title']} ({proj['difficulty']})"):
                    st.markdown(f"**Description:** {proj['description']}")
                    st.markdown(f"**Required Tech Stack:** {', '.join(proj['technologies'])}")
                    st.markdown(f"**Key Learning Outcomes:** {proj['outcomes']}")
                    st.markdown(f"**GitHub Implementation Idea:** `{proj['github_idea']}`")

            # Certifications (Highlighting Infosys Springboard)
            st.markdown("### 🎓 Recommended Certifications & Infosys Springboard Courses")
            for cert in recs["cert_recs"]:
                st.markdown(f"- <span class='badge-springboard'>🏆 {cert['provider']}</span> **{cert['title']}** ({cert['level']})", unsafe_allow_html=True)

        # TAB 4: RAW PARSED DATA
        with tab_parsed:
            st.json(parsed)

        # TAB 5: REPORT EXPORTS
        with tab_export:
            st.markdown("### 📥 Export Comprehensive Analysis Reports")
            st.markdown("Download your analysis as a formatted PDF report or an Excel workbook.")

            col_pdf, col_excel = st.columns(2)

            with col_pdf:
                pdf_bytes = ReportExporter.generate_pdf_report(
                    candidate_name=parsed.get("name", "Candidate"),
                    target_role=role_target,
                    ats_data=ats,
                    ai_review=ai,
                    recommendations=recs
                )
                st.download_button(
                    label="📄 Download PDF Analysis Report",
                    data=pdf_bytes,
                    file_name=f"Resume_Analysis_{parsed.get('name', 'Candidate').replace(' ', '_')}.pdf",
                    mime="application/pdf"
                )

            with col_excel:
                excel_bytes = ReportExporter.generate_excel_report(
                    candidate_name=parsed.get("name", "Candidate"),
                    target_role=role_target,
                    ats_data=ats,
                    parsed_skills=parsed.get("skills", {}).get("all_skills", []),
                    ai_review=ai
                )
                st.download_button(
                    label="📊 Download Excel Workbook (.xlsx)",
                    data=excel_bytes,
                    file_name=f"Resume_Metrics_{parsed.get('name', 'Candidate').replace(' ', '_')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )


# ================= PAGE 3: RESUME COMPARISON TOOL =================
elif choice == "🔄 Resume Comparison":
    st.markdown("<h1 class='header-accent'>🔄 Side-by-Side Resume Comparison</h1>", unsafe_allow_html=True)
    st.markdown("Upload two resumes to compare ATS compliance scores, technical skills, and candidate qualifications.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📄 Resume 1")
        file1 = st.file_uploader("Upload First Resume:", type=["pdf", "docx", "txt"], key="res1")

    with col2:
        st.markdown("### 📄 Resume 2")
        file2 = st.file_uploader("Upload Second Resume:", type=["pdf", "docx", "txt"], key="res2")

    target_role_comp = st.selectbox("Target Benchmark Role for Comparison:", list(Recommender.ROLE_PROFILES.keys()))

    if file1 and file2:
        if st.button("⚡ Compare Resumes Side-by-Side", use_container_width=True):
            with st.spinner("Parsing both resumes and computing comparison metrics..."):
                p1 = parser.parse(file1, file1.name)
                p2 = parser.parse(file2, file2.name)

                ats1 = ats_scorer.score_resume(p1)
                ats2 = ats_scorer.score_resume(p2)

                st.markdown("---")
                st.markdown("## 📊 Comparison Summary")

                comp_col1, comp_col2 = st.columns(2)

                with comp_col1:
                    st.markdown(f"""
                    <div class='glass-card'>
                        <h3>Candidate 1: {p1.get('name')}</h3>
                        <h2 style='color: #60A5FA;'>ATS Score: {ats1['total_score']} / 100</h2>
                        <p><b>Grade:</b> {ats1['grade']}</p>
                        <p><b>Detected Skills:</b> {ats1.get('total_skills_count', len(p1.get('skills', {}).get('all_skills', [])))} skills</p>
                    </div>
                    """, unsafe_allow_html=True)

                with comp_col2:
                    st.markdown(f"""
                    <div class='glass-card'>
                        <h3>Candidate 2: {p2.get('name')}</h3>
                        <h2 style='color: #C084FC;'>ATS Score: {ats2['total_score']} / 100</h2>
                        <p><b>Grade:</b> {ats2['grade']}</p>
                        <p><b>Detected Skills:</b> {ats2.get('total_skills_count', len(p2.get('skills', {}).get('all_skills', [])))} skills</p>
                    </div>
                    """, unsafe_allow_html=True)

                # Comparison Table
                diff = round(ats1['total_score'] - ats2['total_score'], 1)
                st.info(f"💡 **ATS Score Delta:** Candidate 1 is leading by **{diff} points**." if diff > 0 else f"💡 **ATS Score Delta:** Candidate 2 is leading by **{abs(diff)} points**.")


# ================= PAGE 4: ADMIN PANEL =================
elif choice == "👑 Admin Panel":
    st.markdown("<h1 class='header-accent'>👑 Admin Management & Analytics</h1>", unsafe_allow_html=True)

    admin_stats = db.get_admin_stats()
    all_users = db.get_all_users()
    all_resumes = db.get_all_resumes()

    st.markdown("### System KPI Overview")
    col_u, col_r, col_a = st.columns(3)
    with col_u:
        st.metric("Total System Users", admin_stats["total_users"])
    with col_r:
        st.metric("Total Resumes Analyzed", admin_stats["total_uploads"])
    with col_a:
        st.metric("System-wide Average ATS Score", f"{admin_stats['avg_ats_score']} / 100")

    st.markdown("---")
    st.markdown("### 👤 Registered Users")
    if all_users:
        st.dataframe(pd.DataFrame(all_users), use_container_width=True)

    st.markdown("### 📄 Resume Upload Logs")
    if all_resumes:
        st.dataframe(pd.DataFrame(all_resumes), use_container_width=True)


# ================= PAGE 5: ABOUT & SPECS =================
elif choice == "ℹ️ About & Project Specs":
    st.markdown("<h1 class='header-accent'>ℹ️ About CareerSense AI</h1>", unsafe_allow_html=True)

    st.markdown("""<div class='glass-card'>
<h3>🎓 Capstone Project Overview</h3>
<p>This application was engineered as a college capstone internship project applying Python skills mastered via <b>Infosys Springboard</b>.</p>
<h4>🛠️ Technology Stack:</h4>
<ul>
<li><b>Frontend UI:</b> Streamlit 1.30+ (Glassmorphism Deep Dark Palette)</li>
<li><b>Backend & Storage:</b> Python 3.12, SQLite3 OOP Manager</li>
<li><b>NLP & Text Processing:</b> NLTK, Regex, Scikit-Learn TF-IDF Vectorizer</li>
<li><b>Document Parsing:</b> pdfplumber, PyMuPDF (fitz), python-docx</li>
<li><b>Artificial Intelligence:</b> Google Gemini API (google-generativeai) with Heuristic Fallback</li>
<li><b>Data Visualization:</b> Plotly Express & Graph Objects, Matplotlib, WordCloud</li>
<li><b>Document Export:</b> ReportLab PDF Generator & Pandas / OpenPyXL Excel Exporter</li>
</ul>
</div>""", unsafe_allow_html=True)


