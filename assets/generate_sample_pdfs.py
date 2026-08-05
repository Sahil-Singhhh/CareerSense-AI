"""
Utility script to generate sample PDF resumes in the assets directory for testing.
"""

import os

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False



def create_pdf_from_txt(txt_path: str, pdf_path: str):
    if not HAS_REPORTLAB:
        print(f"Skipping PDF generation for {txt_path}: 'reportlab' module not installed. Run 'pip install -r requirements.txt'")
        return

    if not os.path.exists(txt_path):
        print(f"File not found: {txt_path}")
        return


    with open(txt_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    doc = SimpleDocTemplate(pdf_path, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, leading=14, textColor=colors.HexColor('#1E293B'))
    header_style = ParagraphStyle('Header', parent=styles['Heading1'], fontSize=16, leading=20, textColor=colors.HexColor('#2563EB'))

    story = []
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            story.append(Spacer(1, 6))
        elif line_clean.isupper() and len(line_clean) < 40:
            story.append(Spacer(1, 8))
            story.append(Paragraph(f"<b>{line_clean}</b>", header_style))
            story.append(Spacer(1, 4))
        else:
            # Replace bullet characters
            line_html = line_clean.replace("•", "&bull;").replace("&", "&amp;")
            story.append(Paragraph(line_html, body_style))

    doc.build(story)
    print(f"Generated sample PDF: {pdf_path}")


if __name__ == "__main__":
    assets_dir = os.path.dirname(__file__)
    for filename in os.listdir(assets_dir):
        if filename.endswith(".txt"):
            txt_file = os.path.join(assets_dir, filename)
            pdf_file = os.path.join(assets_dir, filename.replace(".txt", ".pdf"))
            create_pdf_from_txt(txt_file, pdf_file)
