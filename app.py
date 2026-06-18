"""
AI Resume Analyzer — Streamlit web app.
Compare a resume (PDF/DOCX) against a job description.
"""

import streamlit as st

from resume_analyzer.extractor import extract_text
from resume_analyzer.matcher import analyze

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-header { font-size: 2.2rem; font-weight: 700; margin-bottom: 0.2rem; }
    .sub-header { color: #6b7280; margin-bottom: 1.5rem; }
    .metric-card {
        background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
        padding: 1.2rem; border-radius: 12px; color: white; text-align: center;
    }
    .metric-value { font-size: 2.5rem; font-weight: 700; }
    .metric-label { font-size: 0.95rem; opacity: 0.9; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("About")
    st.markdown(
        """
        **AI Resume Analyzer** compares your resume to a job description using:

        - **PyPDF2** / python-docx — file parsing
        - **NLTK** & **spaCy** — text processing
        - **Scikit-learn** — TF-IDF similarity

        Upload PDF or DOCX, paste the JD, and get scores, gaps, and tips.
        """
    )
    st.divider()
    st.caption("Built for portfolio & technical interviews.")

st.markdown('<p class="main-header">📄 AI Resume Analyzer</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-header">Upload your resume and paste a job description to get an instant match analysis.</p>',
    unsafe_allow_html=True,
)

col_upload, col_jd = st.columns(2)

with col_upload:
    st.subheader("1. Upload resume")
    uploaded = st.file_uploader(
        "PDF or DOCX",
        type=["pdf", "docx"],
        help="Supported formats: PDF, DOCX",
    )

with col_jd:
    st.subheader("2. Job description")
    job_description = st.text_area(
        "Paste the full job posting",
        height=220,
        placeholder="Example: We are looking for a Python developer with experience in machine learning, SQL, and Agile...",
    )

analyze_clicked = st.button("Analyze resume", type="primary", use_container_width=True)

if analyze_clicked:
    if not uploaded:
        st.error("Please upload a resume file.")
    elif not job_description or not job_description.strip():
        st.error("Please enter a job description.")
    else:
        with st.spinner("Extracting text and analyzing match..."):
            try:
                file_bytes = uploaded.read()
                resume_text = extract_text(uploaded.name, file_bytes)
                result = analyze(resume_text, job_description.strip())
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()

        st.success("Analysis complete.")

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(
                f'<div class="metric-card"><div class="metric-value">{result.resume_score}</div>'
                f'<div class="metric-label">Resume score / 100</div></div>',
                unsafe_allow_html=True,
            )
        with m2:
            st.metric("Matching %", f"{result.matching_percentage}%")
        with m3:
            st.metric("Skill coverage", f"{result.skill_coverage}%")
        with m4:
            st.metric("Text similarity", f"{result.text_similarity}%")

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("✅ Matched skills")
            if result.matched_skills:
                st.write(", ".join(f"`{s}`" for s in result.matched_skills))
            else:
                st.info("No lexicon skills matched. Try aligning wording with the job description.")

        with right:
            st.subheader("❌ Missing skills")
            if result.missing_skills:
                for skill in result.missing_skills:
                    st.warning(f"**{skill}** — mentioned in JD, not detected in resume")
            else:
                st.success("No missing skills from the job description lexicon.")

        st.subheader("💡 Suggestions for improvement")
        for i, tip in enumerate(result.suggestions, 1):
            st.markdown(f"{i}. {tip}")

        with st.expander("Preview extracted resume text"):
            st.text(resume_text[:8000] + ("..." if len(resume_text) > 8000 else ""))

elif not analyze_clicked:
    st.info("Upload a resume, paste a job description, then click **Analyze resume**.")
