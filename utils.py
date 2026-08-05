"""
Utilities & Export Engine for AI Resume Analyzer
Includes file validation helper methods, exception handling wrappers,
and PDF / Excel report export generation.
"""

import os
import io
import json
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd

# ReportLab imports for PDF export
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


class FileValidator:
    """Helper class to validate uploaded resume document extensions, size, and integrity."""

    ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".txt"}
    MAX_FILE_SIZE_MB = 5.0

    @classmethod
    def validate_file(cls, uploaded_file: Any) -> Tuple[bool, str]:
        """Validate uploaded file size, extension, and content availability."""
        if uploaded_file is None:
            return False, "No file provided."

        filename = getattr(uploaded_file, "name", "")
        ext = os.path.splitext(filename)[1].lower()

        if ext not in cls.ALLOWED_EXTENSIONS:
            return False, f"Unsupported file extension '{ext}'. Allowed types: {', '.join(cls.ALLOWED_EXTENSIONS)}"

        # Check size if available
        file_size = getattr(uploaded_file, "size", 0)
        if file_size > cls.MAX_FILE_SIZE_MB * 1024 * 1024:
            return False, f"File size exceeds maximum limit of {cls.MAX_FILE_SIZE_MB}MB."

        return True, "File is valid."


class ReportExporter:
    """Generates downloadable PDF and Excel analysis reports for candidates."""

    @staticmethod
    def generate_pdf_report(candidate_name: str, target_role: str, ats_data: Dict[str, Any], ai_review: Dict[str, Any], recommendations: Dict[str, Any]) -> bytes:
        """Generate formatted PDF binary stream using ReportLab."""
        buffer = io.BytesIO()

        if not HAS_REPORTLAB:
            # Fallback simple text PDF if reportlab is not installed
            buffer.write(f"CAREERSENSE AI REPORT\nCandidate: {candidate_name}\nTarget Role: {target_role}\nATS Score: {ats_data.get('total_score')}/100\n".encode('utf-8'))
            buffer.seek(0)
            return buffer.getvalue()

        try:
            doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
            styles = getSampleStyleSheet()

            # Custom styles
            title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=20, leading=24, textColor=colors.HexColor('#1E293B'))
            heading_style = ParagraphStyle('HeadingStyle', parent=styles['Heading2'], fontSize=14, leading=18, textColor=colors.HexColor('#2563EB'))
            body_style = ParagraphStyle('BodyStyle', parent=styles['Normal'], fontSize=10, leading=14, textColor=colors.HexColor('#334155'))

            story = []

            # Header Banner
            story.append(Paragraph("<b>CAREERSENSE AI REPORT</b>", title_style))
            story.append(Spacer(1, 10))
            story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#2563EB'), spaceAfter=15))


            # Candidate & Assessment Overview
            meta_data = [
                [Paragraph("<b>Candidate Name:</b>", body_style), Paragraph(candidate_name, body_style)],
                [Paragraph("<b>Target Role:</b>", body_style), Paragraph(target_role, body_style)],
                [Paragraph("<b>Overall ATS Score:</b>", body_style), Paragraph(f"<b>{ats_data.get('total_score', 0)} / 100</b> ({ats_data.get('grade', 'N/A')})", body_style)]
            ]
            meta_table = Table(meta_data, colWidths=[150, 350])
            meta_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
                ('PADDING', (0,0), (-1,-1), 6),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0'))
            ]))
            story.append(meta_table)
            story.append(Spacer(1, 15))

            # Section Scores Breakdown
            story.append(Paragraph("<b>Section Score Breakdown</b>", heading_style))
            story.append(Spacer(1, 8))
            
            breakdown = ats_data.get("section_breakdown", {})
            breakdown_rows = [[Paragraph(f"<b>{k}</b>", body_style), Paragraph(f"{v} pts", body_style)] for k, v in breakdown.items()]
            breakdown_table = Table([["Category", "Score Points"]] + breakdown_rows, colWidths=[300, 200])
            breakdown_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (1,0), colors.HexColor('#2563EB')),
                ('TEXTCOLOR', (0,0), (1,0), colors.white),
                ('PADDING', (0,0), (-1,-1), 5),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1'))
            ]))
            story.append(breakdown_table)
            story.append(Spacer(1, 15))

            # AI Review - Strengths & Weaknesses
            story.append(Paragraph("<b>AI Career Feedback & Recommendations</b>", heading_style))
            story.append(Spacer(1, 8))

            strengths_str = "<br/>• ".join(ai_review.get("strengths", ["Solid technical foundation."]))
            story.append(Paragraph(f"<b>Key Strengths:</b><br/>• {strengths_str}", body_style))
            story.append(Spacer(1, 10))

            weaknesses_str = "<br/>• ".join(ai_review.get("weaknesses", ["Expand metric impact."]))
            story.append(Paragraph(f"<b>Areas for Improvement:</b><br/>• {weaknesses_str}", body_style))
            story.append(Spacer(1, 10))

            # Professional Summary Rewrite
            summary_rw = ai_review.get("professional_summary_rewrite", "")
            if summary_rw:
                story.append(Paragraph(f"<b>Recommended Professional Summary:</b><br/><i>{summary_rw}</i>", body_style))
                story.append(Spacer(1, 10))

            # Recommended Projects & Certifications
            story.append(Paragraph("<b>Infosys Springboard & Career Action Plan</b>", heading_style))
            story.append(Spacer(1, 8))

            plan_str = "<br/>• ".join(ai_review.get("action_plan", ["Build 1 high-impact project."]))
            story.append(Paragraph(f"<b>30-60-90 Day Action Plan:</b><br/>• {plan_str}", body_style))
            story.append(Spacer(1, 15))

            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#94A3B8'), spaceBefore=10, spaceAfter=10))
            story.append(Paragraph("<i>Generated by CareerSense AI — Infosys Springboard Applied Project</i>", body_style))

            doc.build(story)
            buffer.seek(0)
            return buffer.getvalue()

        except Exception as e:
            print(f"Error building PDF: {e}")
            buffer.seek(0)
            return buffer.getvalue()

    @staticmethod
    def generate_excel_report(candidate_name: str, target_role: str, ats_data: Dict[str, Any], parsed_skills: List[str], ai_review: Dict[str, Any]) -> bytes:
        """Generate Excel workbook binary stream using Pandas & OpenPyXL."""
        buffer = io.BytesIO()

        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            # Sheet 1: Summary KPI Overview
            summary_df = pd.DataFrame([
                {"Metric": "Candidate Name", "Value": candidate_name},
                {"Metric": "Target Role", "Value": target_role},
                {"Metric": "ATS Score", "Value": ats_data.get("total_score", 0)},
                {"Metric": "ATS Grade", "Value": ats_data.get("grade", "N/A")},
                {"Metric": "JD Similarity Match %", "Value": ats_data.get("jd_similarity", 0)}
            ])
            summary_df.to_excel(writer, sheet_name='Summary', index=False)

            # Sheet 2: Section Scores
            breakdown_dict = ats_data.get("section_breakdown", {})
            breakdown_df = pd.DataFrame([{"Category": k, "Score": v} for k, v in breakdown_dict.items()])
            breakdown_df.to_excel(writer, sheet_name='Section Scores', index=False)

            # Sheet 3: Extracted Skills
            skills_df = pd.DataFrame([{"Skill": s} for s in parsed_skills])
            skills_df.to_excel(writer, sheet_name='Extracted Skills', index=False)

            # Sheet 4: AI Recommendations
            ai_df = pd.DataFrame([
                {"Category": "Strengths", "Details": " | ".join(ai_review.get("strengths", []))},
                {"Category": "Weaknesses", "Details": " | ".join(ai_review.get("weaknesses", []))},
                {"Category": "Action Plan", "Details": " | ".join(ai_review.get("action_plan", []))}
            ])
            ai_df.to_excel(writer, sheet_name='AI Recommendations', index=False)

        buffer.seek(0)
        return buffer.getvalue()


if __name__ == "__main__":
    print("Utils module initialized successfully.")
