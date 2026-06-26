import re
import math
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

    # TODO: maybe adjust weights later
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
    """Score based on number of relevant skills found (continuous curve)."""
    total = len(skills_dict["all_skills"])
    if total == 0:
        return 0
    return min(round(100 * (1 - math.exp(-total / 6))), 100)


def _score_skill_diversity(skills_dict):
    """Score based on balance between technical, soft, and cert."""
    tech = len(skills_dict["technical"])
    soft = len(skills_dict["soft"])
    cert = len(skills_dict["certifications"])

    tech_score = min(45, round(45 * (1 - math.exp(-tech / 4))))
    soft_score = min(35, round(35 * (1 - math.exp(-soft / 2.5))))
    cert_score = min(20, round(20 * (1 - math.exp(-cert / 1.5))))

    return min(tech_score + soft_score + cert_score, 100)


def _score_keyword_richness(cleaned_text):
    """Score based on text content quality (continuous)."""
    word_count = get_word_count(cleaned_text)
    unique_words = get_unique_words(cleaned_text)

    score = 0

    # Word count scoring — smooth curve peaking around 500 words
    if word_count > 0:
        wc_score = 35 * (1 - math.exp(-word_count / 300))
        score += min(round(wc_score), 35)

    # Vocabulary diversity
    if word_count > 0:
        diversity_ratio = len(unique_words) / word_count
        div_score = 30 * min(diversity_ratio / 0.6, 1.0)
        score += min(round(div_score), 30)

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

    pw_score = 35 * (1 - math.exp(-power_count / 4))
    score += min(round(pw_score), 35)

    return min(score, 100)


def _score_resume_quality(raw_text):
    """Score based on structural quality of the resume (continuous)."""
    if not raw_text:
        return 0

    score = 0
    text_lower = raw_text.lower()

    # Check for common resume sections
    section_keywords = [
        'experience', 'education', 'skills', 'project',
        'summary', 'objective', 'certification', 'contact',
        'work history', 'employment', 'achievements', 'volunteer',
        'languages', 'interests', 'awards', 'references',
    ]
    sections_found = sum(1 for kw in section_keywords if kw in text_lower)
    sec_score = 35 * (1 - math.exp(-sections_found / 3))
    score += min(round(sec_score), 35)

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
    line_score = 15 * (1 - math.exp(-line_count / 8))
    score += min(round(line_score), 15)

    return min(score, 100)


def _score_completeness(raw_text):
    """Score based on presence of essential resume sections (continuous)."""
    if not raw_text:
        return 0

    score = 0
    text_lower = raw_text.lower()

    # Email
    if re.search(r'\S+@\S+\.\S+', raw_text):
        score += 25

    # Phone number (stricter: must have 7+ digits, allow common separators)
    digits_only = re.sub(r'[^\d]', '', raw_text)
    if re.search(r'[\+]?\d[\d\-\(\)\s]{7,15}\d', raw_text) and len(digits_only) >= 7:
        score += 20

    # Education mention
    if any(kw in text_lower for kw in ['education', 'university', 'college', 'bachelor', 'master', 'degree', 'b.tech', 'm.tech', 'b.sc', 'm.sc']):
        score += 25

    # Experience / work history
    if any(kw in text_lower for kw in ['experience', 'worked', 'employment', 'position', 'role', 'intern', 'project']):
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
