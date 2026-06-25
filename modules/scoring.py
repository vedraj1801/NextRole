"""
modules/scoring.py
------------------
Calculates a resume score out of 100 based on five weighted factors:

1. Skill Match (35%)     — How many relevant skills were found
2. Skill Diversity (15%) — Balance between technical, soft, cert
3. Keyword Richness (20%) — Text quality: word count, vocab diversity, action verbs
4. Resume Quality (15%)  — Formatting: sections, contact info, bullets, dates
5. Completeness (15%)    — Contact info, education, experience mentions

Each sub-score is 0-100, then weighted to produce the final score.
"""

import re
from utils.text_cleaner import get_word_count, get_unique_words


def calculate_score(skills_dict, raw_text, cleaned_text):
    """
    Main scoring function.
    Returns overall score + breakdown + tips.

    Parameters:
        skills_dict: dict from skill_extractor
        raw_text: original extracted text from PDF
        cleaned_text: cleaned/normalized text
    """

    skill_match_score = _score_skill_match(skills_dict)
    skill_diversity_score = _score_skill_diversity(skills_dict)
    keyword_richness_score = _score_keyword_richness(cleaned_text)
    resume_quality_score = _score_resume_quality(raw_text)
    completeness_score = _score_completeness(raw_text)

    overall = (
        skill_match_score * 0.35 +
        skill_diversity_score * 0.15 +
        keyword_richness_score * 0.20 +
        resume_quality_score * 0.15 +
        completeness_score * 0.15
    )

    overall = round(min(max(overall, 0), 100))

    breakdown = {
        "skill_match": {
            "score": round(skill_match_score),
            "weight": "35%",
            "label": "Skill Match"
        },
        "skill_diversity": {
            "score": round(skill_diversity_score),
            "weight": "15%",
            "label": "Skill Diversity"
        },
        "keyword_richness": {
            "score": round(keyword_richness_score),
            "weight": "20%",
            "label": "Keyword Richness"
        },
        "resume_quality": {
            "score": round(resume_quality_score),
            "weight": "15%",
            "label": "Resume Quality"
        },
        "completeness": {
            "score": round(completeness_score),
            "weight": "15%",
            "label": "Completeness"
        },
    }

    return {
        "overall_score": overall,
        "grade": _get_grade(overall),
        "breakdown": breakdown,
        "color_class": _get_color_class(overall),
        "message": _get_score_message(overall),
        "tips": _generate_tips(skills_dict, overall, {
            "skill_match": skill_match_score,
            "skill_diversity": skill_diversity_score,
            "keyword_richness": keyword_richness_score,
            "resume_quality": resume_quality_score,
            "completeness": completeness_score,
        }),
    }


def _score_skill_match(skills_dict):
    """Score based on number of relevant skills found."""
    total = len(skills_dict["all_skills"])
    if total == 0:
        return 0
    elif total <= 3:
        return 25
    elif total <= 5:
        return 45
    elif total <= 8:
        return 65
    elif total <= 12:
        return 80
    elif total <= 16:
        return 90
    else:
        return min(95 + (total - 16), 100)


def _score_skill_diversity(skills_dict):
    """Score based on balance between technical, soft, and cert."""
    tech = len(skills_dict["technical"])
    soft = len(skills_dict["soft"])
    cert = len(skills_dict["certifications"])

    score = 0
    if tech >= 5:
        score += 45
    elif tech >= 3:
        score += 30
    elif tech >= 1:
        score += 15

    if soft >= 3:
        score += 35
    elif soft >= 1:
        score += 20

    if cert >= 2:
        score += 20
    elif cert >= 1:
        score += 10

    return min(score, 100)


def _score_keyword_richness(cleaned_text):
    """Score based on text content quality."""
    word_count = get_word_count(cleaned_text)
    unique_words = get_unique_words(cleaned_text)

    score = 0

    # Word count scoring (ideal: 300-800 words)
    if word_count >= 400:
        score += 35
    elif word_count >= 200:
        score += 25
    elif word_count >= 100:
        score += 15
    elif word_count >= 50:
        score += 8

    # Vocabulary diversity
    if word_count > 0:
        diversity_ratio = len(unique_words) / word_count
        if diversity_ratio >= 0.6:
            score += 30
        elif diversity_ratio >= 0.4:
            score += 20
        elif diversity_ratio >= 0.2:
            score += 10

    # Action verbs / power words
    power_words = [
        'developed', 'implemented', 'designed', 'managed', 'led',
        'created', 'built', 'optimized', 'improved', 'achieved',
        'delivered', 'architected', 'automated', 'deployed', 'launched',
        'analyzed', 'maintained', 'configured', 'debugged', 'tested',
        'engineered', 'spearheaded', 'pioneered', 'streamlined', 'resolved',
    ]
    text_lower = cleaned_text.lower()
    power_count = sum(1 for pw in power_words if pw in text_lower)

    if power_count >= 6:
        score += 35
    elif power_count >= 4:
        score += 25
    elif power_count >= 2:
        score += 15
    elif power_count >= 1:
        score += 8

    return min(score, 100)


def _score_resume_quality(raw_text):
    """Score based on structural quality of the resume."""
    if not raw_text:
        return 0

    score = 0
    text_lower = raw_text.lower()

    # Check for common resume sections
    section_keywords = [
        'experience', 'education', 'skills', 'project',
        'summary', 'objective', 'certification', 'contact',
        'work history', 'employment', 'achievements',
    ]
    sections_found = sum(1 for kw in section_keywords if kw in text_lower)

    if sections_found >= 5:
        score += 35
    elif sections_found >= 3:
        score += 25
    elif sections_found >= 1:
        score += 10

    # Bullet points
    if re.search(r'[•\-\*]\s', raw_text) or re.search(r'\n\s*[-•*]\s', raw_text):
        score += 20

    # Date patterns (experience indicators)
    if re.search(r'20\d{2}', raw_text):
        score += 15

    # Proper capitalization (not all-lowercase)
    if re.search(r'[A-Z][a-z]+', raw_text):
        score += 15

    # Line breaks (structured formatting)
    line_count = raw_text.count('\n')
    if line_count >= 10:
        score += 15
    elif line_count >= 5:
        score += 8

    return min(score, 100)


def _score_completeness(raw_text):
    """Score based on presence of essential resume sections."""
    if not raw_text:
        return 0

    score = 0
    text_lower = raw_text.lower()

    # Email
    if re.search(r'\S+@\S+\.\S+', raw_text):
        score += 25

    # Phone number
    if re.search(r'[\+]?[\d\-\(\)\s]{7,15}', raw_text):
        score += 20

    # Education mention
    if any(kw in text_lower for kw in ['education', 'university', 'college', 'bachelor', 'master', 'degree', 'b.tech', 'm.tech', 'b.sc', 'm.sc']):
        score += 25

    # Experience / work history
    if any(kw in text_lower for kw in ['experience', 'worked', 'employment', 'position', 'role', 'intern']):
        score += 20

    # LinkedIn or portfolio
    if any(kw in text_lower for kw in ['linkedin', 'github', 'portfolio', 'behance', 'dribbble']):
        score += 10

    return min(score, 100)


def _get_grade(score):
    """Convert numeric score to letter grade."""
    if score >= 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B+"
    elif score >= 60:
        return "B"
    elif score >= 50:
        return "C+"
    elif score >= 40:
        return "C"
    else:
        return "D"


def _get_color_class(score):
    """Return CSS color class for score display. Must match CSS selectors."""
    if score >= 80:
        return "score-excellent"
    elif score >= 60:
        return "score-good"
    elif score >= 40:
        return "score-fair"
    else:
        return "score-poor"


def _get_score_message(score):
    """Return encouraging message based on score range."""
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


def _generate_tips(skills_dict, overall_score, breakdown):
    """Generate personalized improvement tips based on analysis."""
    tips = []

    if breakdown["skill_match"] < 50:
        tips.append("Add more technical skills to improve job matching. Include tools, frameworks, and programming languages you use.")

    if breakdown["skill_diversity"] < 50:
        if len(skills_dict["soft"]) < 2:
            tips.append("Include soft skills like Communication, Leadership, or Problem Solving.")
        if len(skills_dict["technical"]) < 3:
            tips.append("Add more technical skills relevant to your target role.")
        if len(skills_dict["certifications"]) == 0:
            tips.append("Consider adding relevant certifications (AWS, Google Cloud, etc.) to boost credibility.")

    if breakdown["keyword_richness"] < 50:
        tips.append("Use strong action verbs: 'Developed', 'Implemented', 'Optimized', 'Led', 'Architected'.")
        tips.append("Aim for 300-800 words. Too short resumes score poorly on content depth.")

    if breakdown["resume_quality"] < 50:
        tips.append("Structure your resume with clear sections: Summary, Skills, Experience, Education, Projects.")
        tips.append("Use bullet points (•) to list achievements under each role.")

    if breakdown.get("completeness", 0) < 50:
        tips.append("Include contact information: email, phone, and LinkedIn/GitHub profile.")
        tips.append("Mention your education: degree, university, and graduation year.")

    if overall_score >= 80:
        tips.append("Excellent resume! Tailor it further for specific job applications by matching keywords from job descriptions.")

    return tips
