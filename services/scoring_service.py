"""
services/scoring_service.py
---------------------------
Business logic for score display and formatting.
"""


def get_score_color(score):
    """Return a color class based on score range. Must match CSS selectors."""
    if score >= 80:
        return "score-excellent"
    elif score >= 60:
        return "score-good"
    elif score >= 40:
        return "score-fair"
    else:
        return "score-poor"


def get_score_message(score):
    """Return an encouraging message based on score."""
    if score >= 90:
        return "Outstanding! Your resume is highly optimized."
    elif score >= 80:
        return "Excellent! Your resume is well-crafted."
    elif score >= 70:
        return "Great job! A few tweaks could make it even better."
    elif score >= 60:
        return "Good foundation. Some improvements recommended."
    elif score >= 50:
        return "Decent resume, but room for improvement."
    elif score >= 40:
        return "Needs work. Check the tips below to improve."
    else:
        return "Significant improvements needed. Start with the tips below."


def format_score_for_display(score_data):
    """
    Add display-ready fields to score data.
    """
    overall = score_data["overall_score"]
    return {
        **score_data,
        "color_class": get_score_color(overall),
        "message": get_score_message(overall),
    }
