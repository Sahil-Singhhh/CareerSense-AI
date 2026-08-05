# ⚡ CareerSense AI — AI Resume Analyzer & Career Assistant

A complete, production-ready **CareerSense AI web application** engineered with **Python**, **Streamlit**, **SQLite**, **NLTK**, **Scikit-Learn**, and **Google Gemini AI**. 

> 🎓 **Capstone Project Acknowledgment**: This application was built as a college capstone project demonstrating real-world applications of Python skills, data processing, object-oriented programming (OOP), and database management learned through the **Infosys Springboard** Python training program.

---
#Deploy Link-https://careersense-ai-8lvy.onrender.com/

## 🌟 Key Features

- **📄 Multi-Format Resume Parsing**: Extracts Name, Email, Phone, LinkedIn/GitHub URLs, Skills, Education, Work Experience, Projects, and Certifications from `.pdf` and `.docx` files using `pdfplumber`, `PyMuPDF`, and `python-docx`.
- **📊 Multi-Factor ATS Scoring Engine**: Computes a detailed ATS Score (0–100) assessing contact details, skill density, experience impact action verbs, formatting hygiene, and TF-IDF job description keyword matching (`scikit-learn`).
- **🤖 Google Gemini AI Career Guidance**: Generates deep feedback on Strengths & Weaknesses, STAR method project bullet point rewrites, optimized professional summaries, and actionable 30-60-90 day career plans (includes smart offline fallback).
- **💡 Role & Skill Gap Recommendation System**: Predicts top target job role matches with confidence percentages across 10+ tech benchmarks, highlights missing critical vs. optional skills, and suggests 5 tailored portfolio projects.
- **🎓 Infosys Springboard & Certification Matrix**: Recommends domain-aligned certifications from **Infosys Springboard**, AWS, Google Cloud, Microsoft, Oracle, IBM, and NPTEL.
- **🔄 Side-by-Side Resume Comparison**: Compare two candidate resumes side-by-side to analyze ATS score deltas, technical skills, and experience metrics.
- **📈 Interactive Plotly & WordCloud Visualizations**: Styled with a modern **Glassmorphism Deep Dark Blue-Purple** theme featuring circular ATS score gauges, score breakdown bar charts, skill distribution donuts, and word clouds.
- **📥 PDF & Excel Report Exports**: Download detailed analysis reports in PDF format (built with `reportlab`) or Excel spreadsheets (via `pandas` & `openpyxl`).
- **🔐 User Authentication & Admin Panel**: Secure signup/login with password hashing (`hashlib`), role-based authorization (User vs. Admin), and admin analytics dashboard.

---

## 📁 Project Folder Structure

```
AI-Resume-Analyzer/
├── app.py                  # Main Streamlit web application & navigation interface
├── database.py             # SQLite database layer with OOP CRUD operations & analytics
├── auth.py                 # User authentication, password hashing & session state manager
├── resume_parser.py        # PDF/DOCX document text extraction & NLP parsing engine
├── ats.py                  # ATS scoring engine & TF-IDF job description keyword matcher
├── ai_review.py            # Google Gemini API integration with offline heuristic fallback
├── recommendation.py       # Job role predictor, skill gaps, projects & certification recommender
├── charts.py               # Plotly interactive graphs & Matplotlib WordCloud generator
├── utils.py                # File validation helpers & PDF/Excel report export engine
├── requirements.txt        # Pinned project dependencies
├── README.md               # Comprehensive project documentation & setup guide
├── assets/                 # Sample resumes (.txt & .pdf) for quick testing
├── database/               # Local SQLite database file storage (resume_analyzer.db)
├── uploads/                # Local storage for uploaded candidate resumes
├── reports/                # Storage directory for generated PDF & Excel exports
└── models/                 # Taxonomy dictionaries & NLP assets
```

---

## 🛠️ Technology Stack

- **Frontend UI:** Streamlit 1.30+
- **Backend & Logic:** Python 3.12+ (Object-Oriented Programming)
- **Database:** SQLite3
- **Artificial Intelligence:** Google Gemini API (`google-generativeai`)
- **Document Parsing:** `pdfplumber`, `PyMuPDF` (`fitz`), `python-docx`
- **NLP & Machine Learning:** `nltk`, `scikit-learn` (TF-IDF Vectorizer & Cosine Similarity)
- **Data & Visualizations:** `pandas`, `numpy`, `plotly`, `matplotlib`, `wordcloud`
- **Document Exports:** `reportlab`, `openpyxl`

---

## 🚀 Quick Start Guide

### 1. Clone or Download Repository
```bash
git clone https://github.com/your-username/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```

### 2. Set Up Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. (Optional) Generate Sample PDF Resumes for Testing
```bash
python assets/generate_sample_pdfs.py
```

### 5. Launch Streamlit Application
```bash
streamlit run app.py
```

---

## 🔑 Gemini API Key Setup

1. Obtain a free API key from [Google AI Studio](https://aistudio.google.com/).
2. You can configure your API key in **Streamlit Secrets** `.streamlit/secrets.toml`:
   ```toml
   GEMINI_API_KEY = "your_actual_gemini_api_key_here"
   ```
3. Alternatively, enter your key directly via the **🔑 Gemini API Settings** expander in the application sidebar.
4. *Note: If no API key is provided, the application automatically uses its built-in Offline Heuristic AI Engine so all features remain functional out-of-the-box!*

---

## ☁️ Deployment on Streamlit Cloud

1. Push your repository to GitHub.
2. Visit [share.streamlit.io](https://share.streamlit.io/) and select your repository.
3. Set the Main file path to `app.py`.
4. Under **Advanced Settings**, add your secret key:
   ```toml
   GEMINI_API_KEY = "your_actual_gemini_api_key_here"
   ```
5. Click **Deploy**!

---

## 🔮 Future Scope

- **Video Resume Analysis**: AI speech-to-text analysis for video introduction clips.
- **LinkedIn Profile Scraper Integration**: Synchronize resume feedback directly with candidate LinkedIn profiles.
- **Multilingual Support**: Parse and evaluate international resumes in French, Spanish, German, and Hindi.
- **Recruiter Candidate Search Portal**: Advanced multi-attribute search and filtering for enterprise recruiters.

---

## 📄 License & Acknowledgments

- **License**: MIT License
- **Author**: College Internship Capstone Project Developer
- **Special Thanks**: **Infosys Springboard** for providing structured learning paths in Python, Data Analytics, and Software Engineering.
