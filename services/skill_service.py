"""
services/skill_service.py
-------------------------
Business logic for skill-related operations.
Provides helper functions for skill categorization and display.
"""

from modules.skill_extractor import TECH_SKILLS, SOFT_SKILLS, CERTIFICATIONS


def categorize_skills(skills_list):
    """
    Categorize a flat list of skills into tech/soft/cert.
    Useful for frontend display.
    """
    tech = []
    soft = []
    cert = []

    for skill in skills_list:
        skill_lower = skill.lower()
        if any(cert_kw in skill_lower for cert_kw in CERTIFICATIONS):
            cert.append(skill)
        elif any(tech_kw in skill_lower for tech_kw in TECH_SKILLS):
            tech.append(skill)
        elif any(soft_kw in skill_lower for soft_kw in SOFT_SKILLS):
            soft.append(skill)
        else:
            tech.append(skill)  # Default to technical

    return {
        "technical": tech,
        "soft": soft,
        "certifications": cert
    }


def get_skill_tag_type(skill):
    """
    Determine the CSS tag type for a skill.
    Returns 'tech', 'soft', or 'cert'.
    """
    skill_lower = skill.lower()
    if any(cert_kw in skill_lower for cert_kw in CERTIFICATIONS):
        return "cert"
    if any(soft_kw in skill_lower for soft_kw in SOFT_SKILLS):
        return "soft"
    return "tech"
