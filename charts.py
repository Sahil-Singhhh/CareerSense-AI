"""
Charts & Visualizations Module for AI Resume Analyzer
Generates interactive Plotly gauge charts, radar breakdown graphs, skill distribution donuts,
keyword match bar charts, and Matplotlib WordCloud visualizations.
"""

import io
from typing import Dict, List, Any, Optional
import plotly.graph_objects as go
import plotly.express as px
import matplotlib.pyplot as plt
from wordcloud import WordCloud


class ChartGenerator:
    """
    Renders high-quality Plotly figures and Matplotlib images
    styled with modern dark blue-purple glassmorphism aesthetics.
    """

    DARK_BG = "rgba(15, 23, 42, 0.0)"
    TEXT_COLOR = "#F8FAFC"
    COLOR_PRIMARY = "#3B82F6"   # Electric Blue
    COLOR_SECONDARY = "#8B5CF6" # Vivid Purple
    COLOR_SUCCESS = "#10B981"   # Emerald
    COLOR_WARNING = "#F59E0B"   # Amber
    COLOR_DANGER = "#EF4444"    # Crimson

    @staticmethod
    def create_ats_gauge(score: float, grade_color: str = "#3B82F6") -> go.Figure:
        """Render circular ATS score gauge indicator."""
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "<b>ATS Score</b>", 'font': {'size': 20, 'color': ChartGenerator.TEXT_COLOR}},
            number={'suffix': "/100", 'font': {'size': 32, 'color': grade_color, 'family': 'sans-serif'}},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#64748B"},
                'bar': {'color': grade_color, 'thickness': 0.3},
                'bgcolor': "rgba(30, 41, 59, 0.5)",
                'borderwidth': 1,
                'bordercolor': "#334155",
                'steps': [
                    {'range': [0, 50], 'color': 'rgba(239, 68, 68, 0.2)'},
                    {'range': [50, 75], 'color': 'rgba(245, 158, 11, 0.2)'},
                    {'range': [75, 100], 'color': 'rgba(16, 185, 129, 0.2)'}
                ],
            }
        ))

        fig.update_layout(
            paper_bgcolor=ChartGenerator.DARK_BG,
            font={'color': ChartGenerator.TEXT_COLOR},
            height=280,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        return fig

    @staticmethod
    def create_score_breakdown_chart(breakdown_dict: Dict[str, float]) -> go.Figure:
        """Render horizontal bar chart for category scores."""
        categories = list(breakdown_dict.keys())
        scores = list(breakdown_dict.values())

        fig = go.Figure(go.Bar(
            x=scores,
            y=categories,
            orientation='h',
            marker=dict(
                color=scores,
                colorscale=[[0, '#EF4444'], [0.5, '#F59E0B'], [1.0, '#10B981']],
                line=dict(color='#334155', width=1)
            ),
            text=[f"{s} pts" for s in scores],
            textposition='auto',
        ))

        fig.update_layout(
            title="<b>Section Completeness Score Breakdown</b>",
            paper_bgcolor=ChartGenerator.DARK_BG,
            plot_bgcolor=ChartGenerator.DARK_BG,
            font={'color': ChartGenerator.TEXT_COLOR},
            xaxis=dict(range=[0, 30], gridcolor='#334155', title="Points"),
            yaxis=dict(autorange="reversed"),
            height=320,
            margin=dict(l=20, r=20, t=50, b=30)
        )
        return fig

    @staticmethod
    def create_skill_distribution_chart(categorized_skills: Dict[str, List[str]]) -> go.Figure:
        """Render donut chart of skill counts across technical categories."""
        labels = []
        counts = []

        for cat, list_s in categorized_skills.items():
            if list_s:
                labels.append(cat)
                counts.append(len(list_s))

        if not labels:
            labels = ["Technical Skills"]
            counts = [1]

        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=counts,
            hole=.5,
            marker=dict(colors=['#3B82F6', '#8B5CF6', '#10B981', '#F59E0B', '#EC4899', '#06B6D4']),
            hoverinfo='label+percent+value',
            textinfo='label+value'
        )])

        fig.update_layout(
            title="<b>Skill Distribution by Category</b>",
            paper_bgcolor=ChartGenerator.DARK_BG,
            font={'color': ChartGenerator.TEXT_COLOR},
            legend=dict(orientation="h", y=-0.1),
            height=320,
            margin=dict(l=20, r=20, t=50, b=40)
        )
        return fig

    @staticmethod
    def create_job_roles_confidence_chart(predictions: List[Dict[str, Any]]) -> go.Figure:
        """Render horizontal bar chart for predicted job roles confidence %."""
        top_preds = predictions[:6]
        roles = [p["role"] for p in top_preds]
        confidences = [p["confidence"] for p in top_preds]

        fig = go.Figure(go.Bar(
            x=confidences,
            y=roles,
            orientation='h',
            marker=dict(
                color=confidences,
                colorscale='Viridis',
                line=dict(color='#334155', width=1)
            ),
            text=[f"{c}%" for c in confidences],
            textposition='inside',
        ))

        fig.update_layout(
            title="<b>Predicted Job Role Match Confidence (%)</b>",
            paper_bgcolor=ChartGenerator.DARK_BG,
            plot_bgcolor=ChartGenerator.DARK_BG,
            font={'color': ChartGenerator.TEXT_COLOR},
            xaxis=dict(range=[0, 105], gridcolor='#334155', title="Match %"),
            yaxis=dict(autorange="reversed"),
            height=300,
            margin=dict(l=20, r=20, t=50, b=30)
        )
        return fig

    @staticmethod
    def create_keyword_match_radar(matched: List[str], missing: List[str]) -> go.Figure:
        """Render comparison bar chart between matched and missing keywords."""
        categories = ['Matched Job Keywords', 'Missing Critical Keywords']
        counts = [len(matched), len(missing)]

        fig = go.Figure([go.Bar(
            x=categories,
            y=counts,
            marker_color=['#10B981', '#EF4444'],
            text=counts,
            textposition='auto'
        )])

        fig.update_layout(
            title="<b>Job Description Keyword Alignment</b>",
            paper_bgcolor=ChartGenerator.DARK_BG,
            plot_bgcolor=ChartGenerator.DARK_BG,
            font={'color': ChartGenerator.TEXT_COLOR},
            yaxis=dict(gridcolor='#334155', title="Keyword Count"),
            height=280,
            margin=dict(l=20, r=20, t=50, b=30)
        )
        return fig

    @staticmethod
    def create_wordcloud_image(raw_text: str) -> Optional[plt.Figure]:
        """Generate Matplotlib figure containing WordCloud of resume terms."""
        if not raw_text or len(raw_text.strip()) < 20:
            return None

        try:
            wordcloud = WordCloud(
                width=800,
                height=400,
                background_color='#0F172A',
                colormap='Blues',
                max_words=80,
                contour_color='#334155',
                contour_width=1
            ).generate(raw_text)

            fig, ax = plt.subplots(figsize=(10, 5), facecolor='#0F172A')
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            plt.tight_layout(pad=0)
            return fig
        except Exception as e:
            print(f"Error generating WordCloud: {e}")
            return None


if __name__ == "__main__":
    cg = ChartGenerator()
    print("ChartGenerator initialized successfully.")
