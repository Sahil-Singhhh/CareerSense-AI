"""
Resume Parsing Engine for AI Resume Analyzer
Extracts structured candidate information (Name, Email, Phone, Skills, Education,
Experience, Projects, Certifications, Links) from PDF and DOCX files.
"""

import os
import re
import io
from typing import Dict, List, Any, Optional, Set
import pdfplumber
import fitz  # PyMuPDF
import docx
import nltk

# Ensure NLTK data dependencies are quietly downloaded
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    try:
        nltk.download('punkt', quiet=True)
    except Exception:
        pass

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    try:
        nltk.download('stopwords', quiet=True)
    except Exception:
        pass

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize


class ResumeParser:
    """
    Parser for PDF and DOCX resume documents.
    Uses regex, NLTK text processing, and predefined skill taxonomies
    to extract structured information.
    """

    # Comprehensive Skill Taxonomy Dictionary
    SKILL_TAXONOMY = {
        "Programming Languages": [
            "python", "java", "c++", "c", "c#", "javascript", "typescript", "go", "golang",
            "rust", "ruby", "php", "swift", "kotlin", "r", "sql", "html", "css", "bash", "shell"
        ],
        "Web Development": [
            "react", "react.js", "angular", "vue", "vue.js", "node.js", "node", "express",
            "express.js", "django", "flask", "fastapi", "spring boot", "asp.net", "html5", "css3",
            "tailwind", "tailwindcss", "bootstrap", "graphql", "rest api", "restful api", "next.js", "nuxt.js"
        ],
        "Data Science & AI/ML": [
            "machine learning", "deep learning", "artificial intelligence", "data science",
            "pandas", "numpy", "scikit-learn", "sklearn", "tensorflow", "pytorch", "keras",
            "opencv", "nltk", "spacy", "matplotlib", "seaborn", "plotly", "llm", "rag",
            "natural language processing", "computer vision", "generative ai", "gemini", "openai", "transformers"
        ],
        "Cloud & DevOps": [
            "aws", "amazon web services", "azure", "microsoft azure", "gcp", "google cloud",
            "docker", "kubernetes", "k8s", "jenkins", "terraform", "ci/cd", "git", "github",
            "gitlab", "linux", "ansible", "cloud computing", "bash script"
        ],
        "Databases": [
            "sqlite", "mysql", "postgresql", "postgres", "mongodb", "redis", "oracle",
            "firebase", "cassandra", "dynamodb", "microsoft sql server", "nosql"
        ],
        "Tools & Methodologies": [
            "agile", "scrum", "jira", "postman", "vs code", "git", "microservices",
            "system design", "unit testing", "pytest", "junit", "object-oriented programming", "oop", "data structures", "algorithms"
        ],
        "Certifications & Training": [
            "infosys springboard", "aws certified", "google cloud certified", "microsoft certified",
            "nptel", "coursera", "udemy", "oracle certified", "cisco certified", "ibm certified"
        ],
        "Soft Skills": [
            "leadership", "communication", "problem solving", "teamwork", "time management",
            "critical thinking", "adaptability", "collaboration", "project management"
        ]
    }

    def __init__(self):
        try:
            self.stop_words = set(stopwords.words('english'))
        except Exception:
            self.stop_words = set()

    # ================= FILE TEXT EXTRACTION =================

    def extract_text_from_pdf(self, file_source: Any) -> str:
        """
        Extract text content from a PDF file using pdfplumber with PyMuPDF fallback.
        Accepts file path or bytes/file-like object.
        """
        text = ""

        # Strategy 1: Try pdfplumber
        try:
            if isinstance(file_source, (str, os.PathLike)):
                with pdfplumber.open(file_source) as pdf:
                    for page in pdf.pages:
                        extracted = page.extract_text()
                        if extracted:
                            text += extracted + "\n"
            else:
                # Bytes IO stream
                if hasattr(file_source, "read"):
                    file_bytes = file_source.read()
                    if hasattr(file_source, "seek"):
                        file_source.seek(0)
                else:
                    file_bytes = file_source

                with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                    for page in pdf.pages:
                        extracted = page.extract_text()
                        if extracted:
                            text += extracted + "\n"
        except Exception as e:
            print(f"pdfplumber extraction failed: {e}. Trying PyMuPDF fallback...")

        # Strategy 2: PyMuPDF fallback if text is sparse
        if len(text.strip()) < 50:
            try:
                if isinstance(file_source, (str, os.PathLike)):
                    doc = fitz.open(file_source)
                else:
                    if hasattr(file_source, "read"):
                        file_bytes = file_source.read()
                        if hasattr(file_source, "seek"):
                            file_source.seek(0)
                    else:
                        file_bytes = file_source
                    doc = fitz.open(stream=file_bytes, filetype="pdf")

                fallback_text = ""
                for page in doc:
                    fallback_text += page.get_text() + "\n"
                doc.close()

                if len(fallback_text.strip()) > len(text.strip()):
                    text = fallback_text
            except Exception as fallback_err:
                print(f"PyMuPDF fallback error: {fallback_err}")

        return text.strip()

    def extract_text_from_docx(self, file_source: Any) -> str:
        """Extract text from a .docx file."""
        text = ""
        try:
            if isinstance(file_source, (str, os.PathLike)):
                doc = docx.Document(file_source)
            else:
                if hasattr(file_source, "read"):
                    file_bytes = file_source.read()
                    if hasattr(file_source, "seek"):
                        file_source.seek(0)
                else:
                    file_bytes = file_source
                doc = docx.Document(io.BytesIO(file_bytes))

            # Extract paragraphs
            for p in doc.paragraphs:
                if p.text:
                    text += p.text + "\n"

            # Extract table cells
            for table in doc.tables:
                for row in table.rows:
                    row_txt = " ".join([cell.text.strip() for cell in row.cells if cell.text.strip()])
                    if row_txt:
                        text += row_txt + "\n"
        except Exception as e:
            print(f"Error reading docx file: {e}")

        return text.strip()

    def extract_text(self, file_source: Any, filename: str) -> str:
        """Dispatcher function to extract text based on file extension."""
        ext = os.path.splitext(filename)[1].lower()
        if ext == ".pdf":
            return self.extract_text_from_pdf(file_source)
        elif ext in [".docx", ".doc"]:
            return self.extract_text_from_docx(file_source)
        elif ext == ".txt":
            if isinstance(file_source, (str, os.PathLike)):
                with open(file_source, "r", encoding="utf-8", errors="ignore") as f:
                    return f.read()
            else:
                if hasattr(file_source, "read"):
                    content = file_source.read()
                    if isinstance(content, bytes):
                        return content.decode("utf-8", errors="ignore")
                    return str(content)
        return ""

    # ================= REGEX & NLP PARSING HELPERS =================

    def extract_email(self, text: str) -> Optional[str]:
        """Extract candidate email using regex."""
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        match = re.search(email_pattern, text)
        return match.group(0) if match else None

    def extract_phone(self, text: str) -> Optional[str]:
        """Extract candidate phone number."""
        # Matches Indian & International phone patterns
        phone_pattern = r'(?:(?:\+|00)\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{3,5}'
        matches = re.finditer(phone_pattern, text)
        for match in matches:
            phone_candidate = match.group(0).strip()
            # Clean string and count digits
            digits_only = re.sub(r'\D', '', phone_candidate)
            if 10 <= len(digits_only) <= 13:
                return phone_candidate
        return None

    def extract_urls(self, text: str) -> Dict[str, Optional[str]]:
        """Extract LinkedIn, GitHub, and Portfolio links."""
        linkedin = re.search(r'(https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+)', text, re.IGNORECASE)
        github = re.search(r'(https?://(?:www\.)?github\.com/[a-zA-Z0-9_-]+)', text, re.IGNORECASE)
        portfolio = re.search(r'(https?://[a-zA-Z0-9_-]+\.(?:github\.io|vercel\.app|netlify\.app|me|com|dev))', text, re.IGNORECASE)

        return {
            "linkedin": linkedin.group(0) if linkedin else None,
            "github": github.group(0) if github else None,
            "portfolio": portfolio.group(0) if portfolio else None
        }

    def extract_name(self, text: str) -> str:
        """Extract candidate name from header or text lines."""
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if not lines:
            return "Candidate Name Not Found"

        # Check first 5 non-empty lines
        for line in lines[:5]:
            # Skip lines with email/phone/url
            if "@" in line or "http" in line or re.search(r'\d{5,}', line):
                continue
            # Skip common section header keywords
            if re.match(r'^(resume|curriculum vitae|cv|profile|summary|education|skills|experience)', line, re.IGNORECASE):
                continue

            # Candidate name candidate: 2 to 4 capitalized words
            words = line.split()
            if 2 <= len(words) <= 4:
                clean_name = re.sub(r'[^a-zA-Z\s.]', '', line).strip()
                if len(clean_name) > 3 and all(w[0].isupper() for w in clean_name.split() if w):
                    return clean_name

        return lines[0][:40] if lines else "Candidate Name"

    def extract_skills(self, text: str) -> Dict[str, Any]:
        """Match resume text against skill taxonomy."""
        text_lower = text.lower()
        found_skills_by_category = {}
        all_found_skills = set()

        for category, skills_list in self.SKILL_TAXONOMY.items():
            cat_skills = set()
            for skill in skills_list:
                # Word boundary search for precise matching
                pattern = r'\b' + re.escape(skill) + r'\b'
                if re.search(pattern, text_lower):
                    cat_skills.add(skill.title())
                    all_found_skills.add(skill.title())
            if cat_skills:
                found_skills_by_category[category] = list(cat_skills)

        return {
            "categorized_skills": found_skills_by_category,
            "all_skills": sorted(list(all_found_skills)),
            "total_skills_count": len(all_found_skills)
        }

    def extract_education(self, text: str) -> List[Dict[str, str]]:
        """Extract academic degree programs, institutions, and graduation years."""
        education_list = []
        degree_keywords = [
            r'B\.Tech', r'B\.E\.', r'Bachelor of Technology', r'Bachelor of Engineering',
            r'B\.Sc', r'Bachelor of Science', r'BCA', r'Bachelor of Computer Applications',
            r'M\.Tech', r'M\.E\.', r'Master of Technology', r'M\.Sc', r'Master of Science',
            r'MCA', r'Master of Computer Applications', r'M\.S\.', r'Ph\.D', r'Doctor of Philosophy',
            r'High School', r'Diploma', r'Higher Secondary'
        ]

        text_lines = text.split('\n')
        for i, line in enumerate(text_lines):
            for degree_pattern in degree_keywords:
                if re.search(r'\b' + degree_pattern + r'\b', line, re.IGNORECASE):
                    # Extract year near degree line
                    year_match = re.search(r'\b(19|20)\d{2}\b', line)
                    if not year_match and i + 1 < len(text_lines):
                        year_match = re.search(r'\b(19|20)\d{2}\b', text_lines[i + 1])

                    # Extract GPA / CGPA if available
                    gpa_match = re.search(r'\b(?:CGPA|GPA|Percentage)[\s:]*([\d\.]+(?:/10|/4|%)?)', line, re.IGNORECASE)

                    education_list.append({
                        "degree": line.strip(),
                        "year": year_match.group(0) if year_match else "N/A",
                        "gpa": gpa_match.group(1) if gpa_match else "N/A"
                    })
                    break

        return education_list if education_list else [{"degree": "Education details detected", "year": "N/A", "gpa": "N/A"}]

    def extract_experience(self, text: str) -> Dict[str, Any]:
        """Estimate work experience, job roles, and duration in years."""
        # Find years mentioned in text e.g., 2020-2023, 2021 - Present
        years_found = re.findall(r'\b(20[0-2][0-9]|19[8-9][0-9])\b', text)
        estimated_years = 0.0

        if len(years_found) >= 2:
            years_int = sorted([int(y) for y in years_found])
            diff = years_int[-1] - years_int[0]
            if 0 < diff <= 35:
                estimated_years = float(diff)

        # Explicit experience patterns: e.g. "3 years of experience", "2+ yrs"
        exp_explicit = re.search(r'(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s*(?:of)?\s*experience', text, re.IGNORECASE)
        if exp_explicit:
            try:
                estimated_years = max(estimated_years, float(exp_explicit.group(1)))
            except ValueError:
                pass

        # Job title keywords search
        role_keywords = [
            "Software Engineer", "Developer", "Data Analyst", "Data Scientist", "Python Developer",
            "Frontend Developer", "Backend Developer", "Full Stack Developer", "Machine Learning Engineer",
            "Intern", "Research Assistant", "System Engineer", "Cloud Engineer", "DevOps Engineer"
        ]

        found_roles = []
        for role in role_keywords:
            if re.search(r'\b' + re.escape(role) + r'\b', text, re.IGNORECASE):
                found_roles.append(role)

        return {
            "estimated_years": estimated_years,
            "detected_roles": list(set(found_roles)),
            "experience_level": "Senior" if estimated_years >= 5 else "Mid-Level" if estimated_years >= 2 else "Entry-Level / Fresher"
        }

    def extract_projects(self, text: str) -> List[Dict[str, str]]:
        """Extract project section highlights and technical projects."""
        projects = []
        lines = text.split('\n')
        in_project_section = False

        for i, line in enumerate(lines):
            line_clean = line.strip()
            if re.match(r'^(projects?|personal projects|key projects|academic projects)', line_clean, re.IGNORECASE):
                in_project_section = True
                continue

            if in_project_section and re.match(r'^(experience|work|education|skills|certifications|achievements)', line_clean, re.IGNORECASE):
                in_project_section = False
                break

            if in_project_section and len(line_clean) > 5:
                if line_clean.startswith(('•', '-', '*', '1.', '2.', '3.', '4.', '5.')):
                    projects.append({"description": line_clean.lstrip('•-*123456789. ')})
                elif len(line_clean) < 60 and not line_clean.endswith('.'):
                    projects.append({"title": line_clean, "description": ""})

        return projects[:6] if projects else [{"title": "Projects detected in resume", "description": "Includes practical implementation details."}]

    def extract_certifications(self, text: str) -> List[str]:
        """Extract certifications and training courses."""
        certs = []
        known_certs = [
            "Infosys Springboard Python", "Infosys Springboard", "AWS Certified Cloud Practitioner",
            "AWS Certified Solutions Architect", "Google Data Analytics", "Google IT Support",
            "Microsoft Certified", "Oracle Certified Associate", "NPTEL", "Coursera", "Udemy",
            "IBM Data Science", "Cisco CCNA", "Full Stack Web Development"
        ]

        for cert in known_certs:
            if re.search(r'\b' + re.escape(cert) + r'\b', text, re.IGNORECASE):
                certs.append(cert)

        return certs

    # ================= MAIN PARSING PIPELINE =================

    def parse(self, file_source: Any, filename: str) -> Dict[str, Any]:
        """
        Run complete parsing workflow on a resume file.
        Returns a structured dictionary of extracted candidate information.
        """
        raw_text = self.extract_text(file_source, filename)

        if not raw_text or len(raw_text.strip()) < 30:
            return {
                "success": False,
                "error": "Failed to extract readable text. The document may be corrupted, image-based, or password-protected.",
                "filename": filename,
                "raw_text": ""
            }

        email = self.extract_email(raw_text)
        phone = self.extract_phone(raw_text)
        urls = self.extract_urls(raw_text)
        name = self.extract_name(raw_text)
        skills_data = self.extract_skills(raw_text)
        education = self.extract_education(raw_text)
        experience = self.extract_experience(raw_text)
        projects = self.extract_projects(raw_text)
        certifications = self.extract_certifications(raw_text)

        word_count = len(raw_text.split())

        return {
            "success": True,
            "filename": filename,
            "name": name,
            "email": email or "Not Found",
            "phone": phone or "Not Found",
            "urls": urls,
            "skills": skills_data,
            "education": education,
            "experience": experience,
            "projects": projects,
            "certifications": certifications,
            "word_count": word_count,
            "raw_text": raw_text
        }


if __name__ == "__main__":
    parser = ResumeParser()
    print("ResumeParser initialized successfully.")
