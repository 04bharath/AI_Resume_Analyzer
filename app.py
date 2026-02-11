import streamlit as st
import pandas as pd
import PyPDF2
import docx
import re
from typing import Dict, List, Tuple

# ==========================================
# CORE LOGIC (Parser & Matcher)
# ==========================================

class ResumeParser:
    """Extracts text and structured data from files."""
    
    @staticmethod
    def extract_text_from_file(uploaded_file) -> str:
        text = ""
        try:
            # Handle PDF
            if uploaded_file.name.endswith('.pdf'):
                pdf_reader = PyPDF2.PdfReader(uploaded_file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            # Handle DOCX
            elif uploaded_file.name.endswith('.docx'):
                doc = docx.Document(uploaded_file)
                for para in doc.paragraphs:
                    text += para.text + "\n"
            # Handle TXT
            else:
                text = uploaded_file.read().decode("utf-8")
        except Exception as e:
            st.error(f"Error reading file {uploaded_file.name}: {e}")
        return text

    @staticmethod
    def parse(text: str) -> Dict:
        # 1. Email Extraction
        email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
        email = email_match.group(0) if email_match else "Not Found"

        # 2. Phone Extraction (Simple)
        phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        phone = phone_match.group(0) if phone_match else "Not Found"

        # 3. Name Extraction (Heuristic: First line usually)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        name = lines[0] if lines else "Unknown"

        # 4. Skill Extraction
        # Expanded skill DB for demo purposes
        SKILL_DB = [
            "python", "java", "c++", "sql", "aws", "docker", "kubernetes", "react", 
            "angular", "django", "flask", "machine learning", "data analysis", 
            "communication", "project management", "git", "linux", "html", "css", 
            "javascript", "typescript", "node.js"
        ]
        found_skills = []
        text_lower = text.lower()
        for skill in SKILL_DB:
            if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
                found_skills.append(skill)

        # 5. Experience Extraction
        years_pattern = r'(\d+)\+?\s*years?'
        matches = re.findall(years_pattern, text_lower)
        years = max(map(int, matches)) if matches else 0

        return {
            "name": name,
            "email": email,
            "phone": phone,
            "skills": list(set(found_skills)),
            "years_experience": years,
            "raw_text": text
        }

class JobMatcher:
    def __init__(self, required_skills: List[str], min_exp: int):
        self.req_skills = set(s.lower().strip() for s in required_skills)
        self.min_exp = min_exp

    def calculate_score(self, candidate: Dict) -> Tuple[float, List[str]]:
        candidate_skills = set(candidate['skills'])
        candidate_exp = candidate['years_experience']

        # Skill Match (70%)
        if not self.req_skills:
            skill_score = 100
            missing = []
        else:
            matched = candidate_skills.intersection(self.req_skills)
            missing = list(self.req_skills - candidate_skills)
            skill_score = (len(matched) / len(self.req_skills)) * 100

        # Experience Match (30%)
        if candidate_exp >= self.min_exp:
            exp_score = 100
        else:
            exp_score = (candidate_exp / self.min_exp) * 100 if self.min_exp > 0 else 100

        final_score = (skill_score * 0.7) + (exp_score * 0.3)
        return round(final_score, 1), missing

# ==========================================
# STREAMLIT USER INTERFACE
# ==========================================

st.set_page_config(page_title="Resume AI Screener", layout="wide")

# --- Sidebar: Job Configuration ---
with st.sidebar:
    st.header("⚙️ Administer Configuration")
    st.write("Define the criteria for the role.")
    
    job_title = st.text_input("Job Title", "Senior Python Developer")
    min_exp = st.slider("Minimum Experience (Years)", 0, 15, 3)
    
    req_skills_input = st.text_area(
        "Required Skills (comma separated)", 
        "Python, SQL, AWS, Django, Docker"
    )
    req_skills = [s.strip() for s in req_skills_input.split(",") if s.strip()]
    
    st.divider()
    st.info(f"Targeting: **{len(req_skills)} skills**")

# --- Main Content ---
st.title("📄 AI Resume Analyzer")
st.markdown("Upload resumes to automatically parse, score, and rank candidates.")

# File Uploader
uploaded_files = st.file_uploader(
    "Upload Candidate Resumes (PDF, DOCX, TXT)", 
    type=["pdf", "docx", "txt"], 
    accept_multiple_files=True
)

if uploaded_files:
    st.divider()
    st.subheader("📊 Analysis Results")
    
    # Initialize objects
    matcher = JobMatcher(req_skills, min_exp)
    results = []

    progress_bar = st.progress(0)
    
    for i, file in enumerate(uploaded_files):
        # 1. Extract Text
        text = ResumeParser.extract_text_from_file(file)
        
        # 2. Parse Data
        candidate = ResumeParser.parse(text)
        
        # 3. Match & Score
        score, missing = matcher.calculate_score(candidate)
        
        # 4. Recommendation Logic
        rec = "Reject"
        color = "red"
        if score >= 85:
            rec = "Strong Hire"
            color = "green"
        elif score >= 60:
            rec = "Interview"
            color = "orange"
        
        results.append({
            "Name": candidate['name'],
            "Score": score,
            "Recommendation": rec,
            "Email": candidate['email'],
            "Experience": f"{candidate['years_experience']} Years",
            "Missing Skills": ", ".join(missing),
            "Matched Skills": ", ".join(candidate['skills']),
            "Raw": candidate
        })
        
        # Update progress
        progress_bar.progress((i + 1) / len(uploaded_files))

    # --- Display Results ---
    
    # Convert to DataFrame for sorting/filtering
    df = pd.DataFrame(results)
    
    # Sort by Score descending
    df = df.sort_values(by="Score", ascending=False)
    
    # Display Summary Table (Styled)
    st.dataframe(
        df[["Name", "Score", "Recommendation", "Experience", "Email", "Missing Skills"]],
        use_container_width=True,
        hide_index=True
    )

    # Detailed Breakdown
    st.subheader("🔍 Detailed Candidate Breakdown")
    
    for index, row in df.iterrows():
        with st.expander(f"{row['Name']} - Score: {row['Score']}% ({row['Recommendation']})"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Email:** {row['Email']}")
                st.markdown(f"**Experience:** {row['Experience']}")
                if row['Recommendation'] == "Strong Hire":
                    st.success(f"Recommendation: {row['Recommendation']}")
                elif row['Recommendation'] == "Interview":
                    st.warning(f"Recommendation: {row['Recommendation']}")
                else:
                    st.error(f"Recommendation: {row['Recommendation']}")

            with col2:
                st.markdown("**Matched Skills:**")
                st.info(row['Matched Skills'] if row['Matched Skills'] else "None")
                
                st.markdown("**Missing Critical Skills:**")
                if row['Missing Skills']:
                    st.error(row['Missing Skills'])
                else:
                    st.success("All skills matched!")

else:
    st.info("👋 Please upload files to begin screening.")