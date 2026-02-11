AI Resume Screening System
A Python-based tool that automates resume screening. It parses resumes (PDF, DOCX, TXT), matches candidates against job requirements using a weighted scoring algorithm, and provides a visual dashboard for recruiters.

🚀 Features
Resume Parsing: Automatically extracts Name, Email, Phone, Skills, and Experience years from resumes.

Format Support: Handles .pdf, .docx (Word), and .txt files.

Smart Matching: Calculates a match score (0-100%) based on:

70% Skill Match: Comparison against required technical skills.

30% Experience Match: Checks against minimum years of experience.

Interactive Dashboard: Built with Streamlit for easy file uploading and result visualization.

Detailed Reports: View breakdown of matched vs. missing skills for each candidate.

Exportable Results: (Optional) Download analysis as CSV.

🛠️ Tech Stack
Python 3.10+

Streamlit: For the web interface.

Pandas: For data handling and table display.

PyPDF2: For reading PDF files.

python-docx: For reading Word documents.

Regex (re): For pattern matching (emails, phone numbers).