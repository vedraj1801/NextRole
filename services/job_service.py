"""
services/job_service.py
-----------------------
Business logic for job matching operations.
Provides helpers for formatting job match results.
"""


def format_match_percentage(percent):
    """Format match percentage for display."""
    if percent >= 90:
        return f"{percent}%", "excellent"
    elif percent >= 75:
        return f"{percent}%", "great"
    elif percent >= 50:
        return f"{percent}%", "good"
    else:
        return f"{percent}%", "fair"


def get_match_level(percent):
    """Get a human-readable match level."""
    if percent >= 90:
        return "Excellent Match"
    elif percent >= 75:
        return "Strong Match"
    elif percent >= 50:
        return "Good Match"
    elif percent >= 30:
        return "Partial Match"
    else:
        return "Low Match"


def format_jobs_for_display(job_matches):
    """
    Format job matches for template rendering.
    Adds display-friendly fields.
    """
    formatted = []
    for job in job_matches:
        percent_str, level_class = format_match_percentage(job["match_percent"])
        formatted.append({
            **job,
            "percent_display": percent_str,
            "match_level": get_match_level(job["match_percent"]),
            "level_class": level_class,
        })
    return formatted
