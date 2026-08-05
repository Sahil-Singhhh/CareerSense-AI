"""
ATS Scoring Engine for AI Resume Analyzer
Computes an ATS score (0-100), evaluates section completeness, action verbs,
formatting hygiene, and executes TF-IDF keyword matching against target job descriptions.
"""

import re
from typing import Dict, List, Any, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ATSScorer:
    """
    Evaluates parsed resume data and target Job Description (JD) to compute
    a comprehensive ATS Compatibility Score and breakdown analysis.
    """

    # Industry Action Verbs for Strong Impact Bullet Points
    ACTION_VERBS = [
        "achieved", "architected", "built", "created", "developed", "designed", "engineered",
        "implemented", "improved", "launched", "managed", "optimized", "orchestrated", "pioneered",
        "reduced", "resolved", "scaled", "spearheaded", "standardized", "transformed", "utilised", "utilized"
    ]

    # Required & Preferred Sections
    SECTION_KEYWORDS = ["education", "skills", "experience", "projects", "certifications", "summary"]

    def __init__(self):
        pass

    def calculate_jd_similarity(self, resume_text: str, job_description: str) -> Dict[str, Any]:
        """
        Calculate TF-IDF cosine similarity between resume text and target Job Description.
        Returns match percentage, matched keywords, and missing keywords.
        """
        if not job_description or len(job_description.strip()) < 10:
            return {
                "similarity_score": 0.0,
                "matched_keywords": [],
                "missing_keywords": []
            }

        try:
            # Use TF-IDF vectorizer with English stop words
            vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
            tfidf_matrix = vectorizer.fit_transform([resume_text.lower(), job_description.lower()])
            
            # Compute Cosine Similarity
            sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            similarity_pct = round(float(sim * 100), 2)

            # Keyword Extraction
            feature_names = vectorizer.get_feature_names_out()
            jd_matrix = tfidf_matrix[1].toarray()[0]
            res_matrix = tfidf_matrix[0].toarray()[0]

            matched = []
            missing = []

            for idx, feature in enumerate(feature_names):
                if jd_matrix[idx] > 0.05:  # Important keyword in JD
                    if res_matrix[idx] > 0:
                        matched.append(feature)
                    else:
                        missing.append(feature)

            # Sort keywords by frequency/importance
            matched = sorted(list(set(matched)))[:15]
            missing = sorted(list(set(missing)))[:15]

            return {
                "similarity_score": min(similarity_pct * 1.5, 100.0),  # Scaled for standard ATS metrics
                "matched_keywords": matched,
                "missing_keywords": missing
            }
        except Exception as e:
            print(f"Error calculating JD similarity: {e}")
            return {
                "similarity_score": 50.0,
                "matched_keywords": [],
                "missing_keywords": []
            }

    def score_resume(self, parsed_data: Dict[str, Any], job_description: str = "") -> Dict[str, Any]:
        """
        Compute total ATS Score (0-100) and section breakdown.
        
        Scoring Rubric:
        - Contact Info: 10 pts
        - Skills & Density: 25 pts
        - Experience & Action Verbs: 20 pts
        - Education: 15 pts
        - Projects: 10 pts
        - Certifications: 10 pts
        - Structure & Formatting: 10 pts
        """
        raw_text = parsed_data.get("raw_text", "")
        raw_text_lower = raw_text.lower()
        word_count = parsed_data.get("word_count", 0)

        # 1. Contact Information Score (Max 10)
        contact_score = 0.0
        if parsed_data.get("email") and parsed_data.get("email") != "Not Found":
            contact_score += 4.0
        if parsed_data.get("phone") and parsed_data.get("phone") != "Not Found":
            contact_score += 3.0
        urls = parsed_data.get("urls", {})
        if urls.get("linkedin") or urls.get("github") or urls.get("portfolio"):
            contact_score += 3.0

        # 2. Skills Score (Max 25)
        skills_info = parsed_data.get("skills", {})
        total_skills = skills_info.get("total_skills_count", 0)
        categories_count = len(skills_info.get("categorized_skills", {}))
        
        # Skill count points (Up to 15)
        skill_count_score = min(total_skills * 1.5, 15.0)
        # Category diversity points (Up to 10)
        skill_diversity_score = min(categories_count * 2.5, 10.0)
        skills_score = skill_count_score + skill_diversity_score

        # 3. Experience & Impact Action Verbs Score (Max 20)
        exp_info = parsed_data.get("experience", {})
        years = exp_info.get("estimated_years", 0.0)
        # Experience presence: up to 10 points
        exp_presence_score = 10.0 if years >= 1 else 7.0 if len(exp_info.get("detected_roles", [])) > 0 else 4.0

        # Action Verbs check: up to 10 points
        found_action_verbs = [verb for verb in self.ACTION_VERBS if re.search(r'\b' + verb + r'\b', raw_text_lower)]
        action_verb_score = min(len(found_action_verbs) * 2.0, 10.0)
        experience_score = exp_presence_score + action_verb_score

        # 4. Education Score (Max 15)
        edu_list = parsed_data.get("education", [])
        edu_score = 15.0 if len(edu_list) >= 1 and edu_list[0].get("degree") != "Education details detected" else 8.0

        # 5. Projects Score (Max 10)
        projects_list = parsed_data.get("projects", [])
        projects_score = min(len(projects_list) * 5.0, 10.0)

        # 6. Certifications Score (Max 10)
        cert_list = parsed_data.get("certifications", [])
        cert_score = min(len(cert_list) * 5.0, 10.0)

        # 7. Structure & Formatting Score (Max 10)
        format_score = 0.0
        formatting_suggestions = []

        # Length check (ideal word count 300 - 900 words)
        if 300 <= word_count <= 1000:
            format_score += 4.0
        elif word_count < 300:
            format_score += 2.0
            formatting_suggestions.append("Resume is too short (< 300 words). Add more details regarding your projects, skills, and impact.")
        else:
            format_score += 2.0
            formatting_suggestions.append("Resume is slightly lengthy (> 1000 words). Keep it concise (1-2 pages maximum).")

        # Section headings presence check
        found_sections = [sec for sec in self.SECTION_KEYWORDS if sec in raw_text_lower]
        format_score += min(len(found_sections) * 1.0, 6.0)
        if len(found_sections) < 4:
            formatting_suggestions.append("Ensure standard section headers (Education, Skills, Experience, Projects, Certifications) are clearly labeled.")

        # Calculate Total ATS Score
        base_ats_score = contact_score + skills_score + experience_score + edu_score + projects_score + cert_score + format_score
        
        # If Job Description is provided, calculate similarity and blend
        jd_analysis = self.calculate_jd_similarity(raw_text, job_description)
        if job_description and len(job_description.strip()) > 10:
            final_ats_score = round((base_ats_score * 0.6) + (jd_analysis["similarity_score"] * 0.4), 1)
        else:
            final_ats_score = round(base_ats_score, 1)

        # Rating Grade Assignment
        if final_ats_score >= 85:
            grade = "Excellent ATS Optimization"
            color = "#10B981"  # Emerald Green
        elif final_ats_score >= 70:
            grade = "Good ATS Score"
            color = "#3B82F6"  # Blue
        elif final_ats_score >= 50:
            grade = "Needs Improvement"
            color = "#F59E0B"  # Amber
        else:
            grade = "Poor ATS Compatibility"
            color = "#EF4444"  # Red

        return {
            "total_score": final_ats_score,
            "grade": grade,
            "grade_color": color,
            "section_breakdown": {
                "Contact Info": round(contact_score, 1),
                "Skills & Density": round(skills_score, 1),
                "Experience & Verbs": round(experience_score, 1),
                "Education": round(edu_score, 1),
                "Projects": round(projects_score, 1),
                "Certifications": round(cert_score, 1),
                "Structure & Formatting": round(format_score, 1)
            },
            "action_verbs_found": found_action_verbs,
            "jd_similarity": jd_analysis["similarity_score"],
            "matched_keywords": jd_analysis["matched_keywords"],
            "missing_keywords": jd_analysis["missing_keywords"],
            "formatting_suggestions": formatting_suggestions
        }


if __name__ == "__main__":
    scorer = ATSScorer()
    print("ATSScorer initialized successfully.")
