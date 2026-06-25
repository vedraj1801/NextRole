"""
modules/scoring.py
------------------
Calculates a resume score out of 100 based on four weighted factors:

1. Skill Match (40%)    — How many relevant skills were found
2. Skill Diversity (20%) — Balance between technical and soft skills
3. Keyword Richness (20%) — Text quality: word count, unique words
4. Resume Quality (20%)  — Formatting indicators: sections, structure

Each sub-score is 0-100, then weighted to produce the final score.
"""

from utils.text_cleaner import get_word_count, get_unique_words


def calculate_score(skills_dict, raw_text, cleaned_text):
    """
    Main scoring function.
    Returns overall score + breakdown of each component.

    Parameters:
        skills_dict: dict from skill_extractor with technical, soft, cert lists
        raw_text: original extracted text from PDF
        cleaned_text: cleaned/normalized text

    Returns:
        dict with overall_score, breakdown, grade, and tips
    """

    # Calculate each component
    skill_match_score = _score_skill_match(skills_dict)
    skill_diversity_score = _score_skill_diversity(skills_dict)
    keyword_richness_score = _score_keyword_richness(cleaned_text)
    resume_quality_score = _score_resume_quality(raw_text, cleaned_text)

    # Weighted combination
    overall = (
        skill_match_score * 0.40 +
        skill_diversity_score * 0.20 +
        keyword_richness_score * 0.20 +
        resume_quality_score * 0.20
    )

    overall = round(min(max(overall, 0), 100))

    # Assign grade
    grade = _get_grade(overall)

    # Generate improvement tips
    tips = _generate_tips(skills_dict, overall, {
        "skill_match": skill_match_score,
        "skill_diversity": skill_diversity_score,
        "keyword_richness": keyword_richness_score,
        "resume_quality": resume_quality_score,
    })

    return {
        "overall_score": overall,
        "grade": grade,
        "breakdown": {
            "skill_match": {
                "score": round(skill_match_score),
                "weight": "40%",
                "label": "Skill Match"
            },
            "skill_diversity": {
                "score": round(skill_diversity_score),
                "weight": "20%",
                "label": "Skill Diversity"
            },
            "keyword_richness": {
                "score": round(keyword_richness_score),
                "weight": "20%",
                "label": "Keyword Richness"
            },
            "resume_quality": {
                "score": round(resume_quality_score),
                "weight": "20%",
                "label": "Resume Quality"
            }
        },
        "tips": tips
    }


def _score_skill_match(skills_dict):
    """
    Score based on number of relevant skills found.
    More skills = higher score, with diminishing returns.
    """
    total = len(skills_dict["all_skills"])

    # Scale: 0 skills = 0, 5 skills = 50, 10+ skills = 85-100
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
    """
    Score based on balance between technical and soft skills.
    A good resume has both technical and soft skills.
    """
    tech_count = len(skills_dict["technical"])
    soft_count = len(skills_dict["soft"])
    cert_count = len(skills_dict["certifications"])

    score = 0

    # Having technical skills is essential
    if tech_count >= 5:
        score += 45
    elif tech_count >= 3:
        score += 30
    elif tech_count >= 1:
        score += 15

    # Soft skills add value
    if soft_count >= 3:
        score += 35
    elif soft_count >= 1:
        score += 20

    # Certifications are a bonus
    if cert_count >= 2:
        score += 20
    elif cert_count >= 1:
        score += 10

    return min(score, 100)


def _score_keyword_richness(cleaned_text):
    """
    Score based on text content quality.
    Measures word count and vocabulary diversity.
    """
    word_count = get_word_count(cleaned_text)
    unique_words = get_unique_words(cleaned_text)

    score = 0

    # Word count scoring (ideal: 300-800 words for a resume)
    if word_count >= 400:
        score += 40
    elif word_count >= 200:
        score += 30
    elif word_count >= 100:
        score += 20
    elif word_count >= 50:
        score += 10

    # Vocabulary diversity (unique/total ratio)
    if word_count > 0:
        diversity_ratio = len(unique_words) / word_count
        if diversity_ratio >= 0.6:
            score += 30
        elif diversity_ratio >= 0.4:
            score += 20
        elif diversity_ratio >= 0.2:
            score += 10

    # Presence of action verbs and power words
    power_words = [
        'developed', 'implemented', 'designed', 'managed', 'led',
        'created', 'built', 'optimized', 'improved', 'achieved',
        'delivered', 'architected', 'automated', 'deployed', 'launched',
        'analyzed', 'maintained', 'configured', 'debugged', 'tested'
    ]
    text_lower = cleaned_text.lower()
    power_word_count = sum(1 for pw in power_words if pw in text_lower)

    if power_word_count >= 5:
        score += 30
    elif power_word_count >= 3:
        score += 20
    elif power_word_count >= 1:
        score += 10

    return min(score, 100)


def _score_resume_quality(raw_text, cleaned_text):
    """
    Score based on structural quality of the resume.
    Checks for section headers, formatting patterns, etc.
    """
    if not raw_text:
        return 0

    score = 0
    text_lower = raw_text.lower()

    # Check for common resume sections
    sections_found = 0
    section_keywords = [
        'experience', 'education', 'skills', 'project',
        'summary', 'objective', 'certification', 'contact'
    ]
    for keyword in section_keywords:
        if keyword in text_lower:
            sections_found += 1

    if sections_found >= 5:
        score += 40
    elif sections_found >= 3:
        score += 25
    elif sections_found >= 1:
        score += 10

    # Check for email (contact info)
    import re
    if re.search(r'\S+@\S+\.\S+', raw_text):
        score += 15

    # Check for phone number pattern
    if re.search(r'[\+]?[\d\-\(\)\s]{7,15}', raw_text):
        score += 15

    # Check for bullet points or list formatting
    if re.search(r'[•\-\*]\s', raw_text) or re.search(r'\n\s*[-•*]\s', raw_text):
        score += 15

    # Check for dates (experience indicators)
    if re.search(r'20\d{2}', raw_text):
        score += 15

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


def _generate_tips(skills_dict, overall_score, breakdown):
    """Generate personalized improvement tips based on analysis."""
    tips = []

    if breakdown["skill_match"] < 50:
        tips.append("Add more technical skills to your resume to improve matching with job requirements.")

    if breakdown["skill_diversity"] < 50:
        if len(skills_dict["soft"]) < 2:
            tips.append("Include soft skills like Communication, Leadership, or Problem Solving.")
        if len(skills_dict["technical"]) < 3:
            tips.append("Add more technical skills relevant to your target role.")

    if breakdown["keyword_richness"] < 50:
        tips.append("Use more action verbs and power words (e.g., 'Developed', 'Implemented', 'Optimized').")
        tips.append("Ensure your resume has adequate content — aim for 300-800 words.")

    if breakdown["resume_quality"] < 50:
        tips.append("Structure your resume with clear sections: Skills, Experience, Education, Projects.")
        tips.append("Include contact information (email, phone) at the top.")

    if len(skills_dict["certifications"]) == 0:
        tips.append("Consider adding relevant certifications to boost your profile.")

    if overall_score >= 80:
        tips.append("Great resume! Consider tailoring it further for specific job applications.")

    return tips
