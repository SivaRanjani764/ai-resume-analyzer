"""
AI Resume Analyzer (Trending + Recruiter Friendly)
--------------------------------------------------
Features:
1. Upload Resume (PDF/DOCX/TXT)
2. Extract Text
3. ATS Score
4. Skill Detection
5. Missing Skills Analysis
6. Trending Skills Match
7. Resume Section Detection
8. Recruiter Friendly Suggestions
9. Streamlit UI

Run:
pip install streamlit pdfplumber python-docx pandas scikit-learn nltk

Start:
streamlit run app.py
"""

import streamlit as st
import pdfplumber
from docx import Document
import re
import pandas as pd
from collections import Counter

# ------------------------------
# PAGE CONFIG
# ------------------------------
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Analyzer")
st.subheader("Trending + Recruiter Friendly Resume Checker")

# ------------------------------
# TRENDING TECH SKILLS DATABASE
# ------------------------------
TRENDING_SKILLS = {
    "Python", "SQL", "Java", "C#", "Power BI",
    "SAP", "SAP TM", "Power Automate",
    "Machine Learning", "AI", "AWS",
    "Azure", "Docker", "Kubernetes",
    "FastAPI", "Django", "Flask",
    "Git", "GitHub", "REST API",
    "Excel", "Pandas", "NumPy",
    "Automation", "Selenium",
    "React", "Node.js"
}

REQUIRED_SECTIONS = [
    "summary",
    "skills",
    "experience",
    "education",
    "projects"
]

# ------------------------------
# FILE TEXT EXTRACTION
# ------------------------------
def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text

def extract_text_from_docx(file):
    doc = Document(file)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_text(uploaded_file):
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)

    elif file_name.endswith(".docx"):
        return extract_text_from_docx(uploaded_file)

    elif file_name.endswith(".txt"):
        return str(uploaded_file.read(), "utf-8")

    else:
        return ""

# ------------------------------
# SKILL EXTRACTION
# ------------------------------
def extract_skills(text):
    found_skills = []

    for skill in TRENDING_SKILLS:
        pattern = r'\b' + re.escape(skill) + r'\b'

        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return sorted(found_skills)

# ------------------------------
# SECTION CHECK
# ------------------------------
def check_sections(text):
    text = text.lower()

    found_sections = []

    for section in REQUIRED_SECTIONS:
        if section in text:
            found_sections.append(section)

    return found_sections

# ------------------------------
# ATS SCORE
# ------------------------------
def calculate_ats_score(skills, sections):
    score = 0

    # Skills score
    skill_score = min(len(skills) * 4, 60)

    # Section score
    section_score = len(sections) * 8

    score = skill_score + section_score

    if score > 100:
        score = 100

    return score

# ------------------------------
# RECRUITER SUGGESTIONS
# ------------------------------
def recruiter_suggestions(score, missing_skills, missing_sections):
    suggestions = []

    if score < 60:
        suggestions.append("Resume needs major improvements for ATS.")

    if score >= 60 and score < 80:
        suggestions.append("Resume is good but can be improved.")

    if score >= 80:
        suggestions.append("Resume looks recruiter friendly.")

    if missing_skills:
        suggestions.append(
            f"Add trending skills like: {', '.join(missing_skills[:5])}"
        )

    if missing_sections:
        suggestions.append(
            f"Include sections: {', '.join(missing_sections)}"
        )

    suggestions.append(
        "Use strong action words like Developed, Automated, Designed, Implemented."
    )

    suggestions.append(
        "Keep resume length within 1-2 pages."
    )

    return suggestions

# ------------------------------
# UI
# ------------------------------
uploaded_file = st.file_uploader(
    "Upload Resume",
    type=["pdf", "docx", "txt"]
)

if uploaded_file:

    text = extract_text(uploaded_file)

    if text:

        st.success("Resume Uploaded Successfully ✅")

        # Extract skills
        found_skills = extract_skills(text)

        # Missing skills
        missing_skills = list(TRENDING_SKILLS - set(found_skills))

        # Sections
        found_sections = check_sections(text)

        missing_sections = list(
            set(REQUIRED_SECTIONS) - set(found_sections)
        )

        # ATS Score
        ats_score = calculate_ats_score(
            found_skills,
            found_sections
        )

        # --------------------------
        # SCORE DISPLAY
        # --------------------------
        st.header("📊 ATS Score")

        st.progress(ats_score / 100)

        st.metric(
            label="ATS Score",
            value=f"{ats_score}/100"
        )

        # --------------------------
        # SKILLS
        # --------------------------
        st.header("🛠 Skills Found")

        if found_skills:
            st.write(found_skills)
        else:
            st.warning("No major skills detected.")

        # --------------------------
        # MISSING SKILLS
        # --------------------------
        st.header("📈 Trending Skills Missing")

        if missing_skills:
            st.write(missing_skills[:10])

        # --------------------------
        # SECTIONS
        # --------------------------
        st.header("📂 Resume Sections")

        st.write("✅ Found Sections:", found_sections)

        if missing_sections:
            st.write("❌ Missing Sections:", missing_sections)

        # --------------------------
        # SUGGESTIONS
        # --------------------------
        st.header("💡 Recruiter Suggestions")

        suggestions = recruiter_suggestions(
            ats_score,
            missing_skills,
            missing_sections
        )

        for s in suggestions:
            st.write("✔", s)

        # --------------------------
        # WORD ANALYSIS
        # --------------------------
        st.header("📌 Most Used Words")

        words = re.findall(r'\w+', text.lower())

        stop_words = {
            "the", "and", "is", "in", "to",
            "of", "for", "a", "with", "on"
        }

        filtered_words = [
            w for w in words
            if w not in stop_words and len(w) > 3
        ]

        common_words = Counter(filtered_words).most_common(10)

        df = pd.DataFrame(
            common_words,
            columns=["Word", "Count"]
        )

        st.dataframe(df, use_container_width=True)

        # --------------------------
        # RAW TEXT
        # --------------------------
        with st.expander("📄 Extracted Resume Text"):
            st.text(text[:5000])

    else:
        st.error("Could not extract text from file.")