
import fitz
import streamlit as st
from google import genai
from dotenv import load_dotenv
import os

# Load API Key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

# Website Title
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Match Assistant")
st.caption(
    "Analyze your resume, identify missing skills, "
    "and get AI-powered career suggestions."
)
st.divider()

# Upload Resume
uploaded_file = st.file_uploader(
    "Upload your Resume",
    type=["pdf"]
)

if uploaded_file is None:
    st.info("Please upload your resume in PDF format to continue.")
    st.stop()

# Read PDF
pdf = fitz.open(
    stream=uploaded_file.read(),
    filetype="pdf"
)

text = ""

# Extract text from all pages
for page in pdf:
    text += page.get_text()

pdf.close()

# Validate Resume Text
if not text.strip():
    st.error(
        "No readable text found. Please upload a text-based PDF."
    )
    st.stop()

# Available Skills
skills = [
    "Java", "Python", "SQL", "HTML", "CSS",
    "JavaScript", "Machine Learning", "Deep Learning",
    "React", "C++", "C", "MongoDB", "MySQL",
    "Streamlit", "Flask", "Django", "Git", "GitHub",
    "Docker", "AWS", "Data Structures",
    "Communication", "Problem Solving"
]

# Detect Skills in Resume
matched_skills = []

for skill in skills:
    if skill.lower() in text.lower():
        matched_skills.append(skill)

# Show Detected Skills
st.subheader("Matching Resume Skills")
st.write("Detected Skills in Resume:")

st.markdown(
    ", ".join(matched_skills)
    if matched_skills
    else "No matching skills found."
)

# Show Resume Text
with st.expander("View Extracted Resume Text"):
    st.text_area(
        "Resume Content",
        value=text,
        height=300
    )

# Job Description Input
st.subheader("Enter Job Description")

job_description = st.text_area(
    "Paste the job description here"
)

# Validate Job Description
if not job_description.strip():
    st.info(
        "Please enter a job description to analyze your resume."
    )
    st.stop()

# Required Skills
required_skills = []

for skill in skills:
    if skill.lower() in job_description.lower():
        required_skills.append(skill)

# Missing Skills
missing_skills = []

for skill in required_skills:
    if skill not in matched_skills:
        missing_skills.append(skill)

# Display Results
st.subheader("Job Required Skills")
st.write(required_skills)

st.subheader("Missing Skills")

if missing_skills:
    st.markdown(
        " ".join([f":red[{skill}]" for skill in missing_skills])
    )
else:
    st.success("No missing skills found!")

# Match Percentage
matching_count = len(required_skills) - len(missing_skills)

if len(required_skills) > 0:
    match_percentage = (
        matching_count / len(required_skills)
    ) * 100
else:
    match_percentage = 0

# Resume Analysis Dashboard
st.subheader("Resume Analysis Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Match Percentage",
        f"{match_percentage:.2f}%"
    )

with col2:
    st.metric(
        "Matching Skills",
        matching_count
    )

with col3:
    st.metric(
        "Missing Skills",
        len(missing_skills)
    )

# AI Resume Analysis
if st.button("Analyze Resume"):

    prompt = f"""
    Analyze the following resume and job description.

    Resume:
    {text}

    Job Description:
    {job_description}

    Provide:
    1. Match Summary
    2. Resume Strengths
    3. Areas for Improvement
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        st.subheader("AI Analysis")
        st.write(response.text)

    except Exception as e:
        st.error(f"Gemini Error: {e}")

# AI Suggestions
if st.button("Generate AI Suggestions"):

    prompt = f"""
    You are a professional resume analyzer.

    Resume:
    {text}

    Job Description:
    {job_description}

    Missing Skills:
    {missing_skills}

    Match Percentage:
    {match_percentage:.2f}%

    Please provide:

    1. Resume improvement suggestions
    2. Skills to learn
    3. Suggestions to improve job suitability
    4. Recommendations for a fresher

    Keep your response simple and practical.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        st.subheader("AI Resume Improvement Suggestions")
        st.write(response.text)

    except Exception as e:
        st.error(f"Gemini Error: {e}")
