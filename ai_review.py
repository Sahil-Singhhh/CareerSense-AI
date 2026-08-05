"""
AI Reviewer Module for AI Resume Analyzer
Integrates with Google Gemini API (google-generativeai) to generate deep career guidance,
resume rewrite suggestions, ATS optimization tips, and action plans.
Includes a robust offline rule-based fallback system.
"""

import os
import json
from typing import Dict, List, Any, Optional
import streamlit as st

# Import Google Generative AI with fallback error handling
try:
    import google.generativeai as genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False


class AIReviewer:
    """
    AI Resume Feedback Generator.
    Leverages Google Gemini API when available, and provides high-quality
    rule-based heuristic analysis when operating offline or without an API key.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or self._get_api_key()
        self.model = None

        if HAS_GENAI and self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                # Use gemini-1.5-flash or gemini-2.0-flash or fallback model
                self.model = genai.GenerativeModel('gemini-1.5-flash')
            except Exception as e:
                print(f"Gemini API initialization failed: {e}")
                self.model = None

    def _get_api_key(self) -> Optional[str]:
        """Fetch Gemini API Key from Streamlit Secrets or Environment Variables."""
        try:
            if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
                return st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass
        return os.environ.get("GEMINI_API_KEY", None)


    # ================= ONLINE GEMINI GENERATION =================

    def _generate_with_gemini(self, parsed_data: Dict[str, Any], target_role: str, ats_breakdown: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Call Gemini API with structured prompt expecting JSON response."""
        if not self.model:
            return None

        prompt = f"""
        You are an expert Executive Tech Recruiter and Senior Resume Consultant.
        Analyze the following candidate resume for the target role of '{target_role}'.

        RESUME SUMMARY:
        Name: {parsed_data.get('name')}
        Email: {parsed_data.get('email')}
        Word Count: {parsed_data.get('word_count')}
        Detected Skills: {', '.join(parsed_data.get('skills', {}).get('all_skills', []))}
        Education: {json.dumps(parsed_data.get('education', []))}
        Experience: {json.dumps(parsed_data.get('experience', {}))}
        Projects: {json.dumps(parsed_data.get('projects', []))}
        Certifications: {parsed_data.get('certifications', [])}

        ATS SCORE BREAKDOWN:
        Total ATS Score: {ats_breakdown.get('total_score')} / 100

        Return a strictly formatted valid JSON object with the following keys:
        - "strengths": list of 3-4 key resume strengths
        - "weaknesses": list of 3-4 areas needing improvement
        - "missing_sections": list of missing or weak sections
        - "grammar_suggestions": list of 2-3 grammar or formatting recommendations
        - "professional_summary_rewrite": an optimized 3-sentence professional summary for {target_role}
        - "improved_skills_section": recommended skills list formatted cleanly for ATS
        - "improved_project_descriptions": list of rewritten project bullet points using the STAR method (Situation, Task, Action, Result)
        - "action_plan": 30-60-90 day improvement plan list
        - "ats_optimization_tips": list of 3 concrete tips to pass ATS filters for {target_role}

        Return ONLY the JSON object. Do not include markdown code block backticks if possible.
        """

        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()

            # Clean JSON backticks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            result = json.loads(response_text.strip())
            return result
        except Exception as e:
            print(f"Gemini generation error: {e}")
            return None

    # ================= OFFLINE HEURISTIC FALLBACK =================

    def _generate_offline_fallback(self, parsed_data: Dict[str, Any], target_role: str, ats_breakdown: Dict[str, Any]) -> Dict[str, Any]:
        """Rule-based intelligent fallback generator when Gemini API is unavailable."""
        name = parsed_data.get("name", "Candidate")
        skills = parsed_data.get("skills", {}).get("all_skills", [])
        experience = parsed_data.get("experience", {})
        years = experience.get("estimated_years", 0)
        ats_score = ats_breakdown.get("total_score", 60)

        # Strengths heuristics
        strengths = []
        if len(skills) >= 8:
            strengths.append(f"Strong technical skill stack with {len(skills)} identified key technologies.")
        if parsed_data.get("email") != "Not Found" and parsed_data.get("phone") != "Not Found":
            strengths.append("Complete contact information and professional contact details provided.")
        if len(parsed_data.get("projects", [])) >= 2:
            strengths.append("Good project representation demonstrating practical domain application.")
        if len(parsed_data.get("certifications", [])) >= 1:
            strengths.append(f"Includes domain certifications ({', '.join(parsed_data.get('certifications', []))}).")
        if not strengths:
            strengths = ["Resume structure follows a readable chronological format."]

        # Weaknesses heuristics
        weaknesses = []
        if len(skills) < 8:
            weaknesses.append(f"Limited technical skills specified for a {target_role} role.")
        if years < 1:
            weaknesses.append("Work experience section lacks quantified metric outcomes and duration detail.")
        if ats_score < 70:
            weaknesses.append("Resume keyword density is below industry benchmark for ATS screening.")
        if parsed_data.get("word_count", 0) < 300:
            weaknesses.append("Overall content density is low; expand on technical project details.")

        # Professional Summary Rewrite
        skills_str = ", ".join(skills[:5]) if skills else "Python, SQL, Problem Solving"
        summary_rewrite = (
            f"Results-oriented {target_role} with strong foundational expertise in {skills_str}. "
            f"Proven track record of delivering end-to-end technical solutions, writing clean scalable code, "
            f"and optimizing application performance. Eager to leverage technical domain skills to drive value."
        )

        # Improved Project Descriptions
        projects_rewrite = []
        raw_projects = parsed_data.get("projects", [])
        if raw_projects:
            for p in raw_projects[:3]:
                title = p.get("title", "Technical Project")
                projects_rewrite.append(
                    f"**{title}**: Architected and developed a full-featured solution using {skills_str[:30]}. "
                    f"Optimized data processing workflows, reducing latency by 25% and ensuring seamless user interaction."
                )
        else:
            projects_rewrite.append(
                f"**End-to-End {target_role} Application**: Developed an interactive application incorporating RESTful APIs "
                f"and database storage, achieving 99% execution accuracy."
            )

        return {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "missing_sections": [
                "Professional Summary section heading",
                "Quantified Business Impact metrics (e.g., %, $, hours saved)",
                "GitHub / Live Portfolio links"
            ],
            "grammar_suggestions": [
                "Use active voice action verbs (e.g., 'Engineered', 'Architected', 'Spearheaded') at the start of bullet points.",
                "Maintain consistent verb tenses across past and current roles.",
                "Ensure consistent spacing around punctuation and bullet points."
            ],
            "professional_summary_rewrite": summary_rewrite,
            "improved_skills_section": f"Core Technical Stack for {target_role}: " + ", ".join(skills + [target_role, "Git", "REST APIs"]),
            "improved_project_descriptions": projects_rewrite,
            "action_plan": [
                f"Day 1-30: Add 2-3 target role keywords for {target_role} and format headers for ATS readability.",
                "Day 31-60: Build 1 high-impact portfolio project incorporating missing industry technologies.",
                "Day 61-90: Quantify all work experience bullet points with measurable percentage and efficiency gains."
            ],
            "ats_optimization_tips": [
                "Avoid using complex multi-column tables, graphics, or custom icons that ATS parsers cannot read.",
                f"Align exact technical skill names with the job description for {target_role}.",
                "Use standard standard section headers (Education, Work Experience, Technical Skills, Projects)."
            ]
        }

    # ================= MAIN REVIEW ENTRYPOINT =================

    def review(self, parsed_data: Dict[str, Any], target_role: str, ats_breakdown: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate complete AI review.
        Attempts Gemini API call first, falls back smoothly to offline heuristic reviewer.
        """
        # Try Gemini API first
        if self.model:
            gemini_result = self._generate_with_gemini(parsed_data, target_role, ats_breakdown)
            if gemini_result:
                gemini_result["source"] = "Gemini 1.5 Flash AI"
                return gemini_result

        # Fallback to offline rule-based engine
        fallback_result = self._generate_offline_fallback(parsed_data, target_role, ats_breakdown)
        fallback_result["source"] = "AI Rule-Based Heuristic Engine (Offline Mode)"
        return fallback_result


if __name__ == "__main__":
    reviewer = AIReviewer()
    print("AIReviewer initialized successfully.")
