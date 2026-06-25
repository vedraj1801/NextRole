"""
services/resume_service.py
--------------------------
Orchestrates the full resume analysis pipeline:
Upload -> Parse -> Clean -> Extract Skills -> Match Jobs -> Score

Improvements:
- Returns structured data: name, email, phone, education, experience
- Adds text statistics to results
- Passes raw_text to job_matcher for experience level detection
"""

import os
import re
from modules.resume_parser import parse_resume
from modules.skill_extractor import extract_skills, get_skill_count_by_category
from modules.job_matcher import match_jobs, get_missing_skills_for_top_jobs
from modules.scoring import calculate_score
from utils.text_cleaner import clean_text, extract_contact_info, extract_sections
from utils.file_handler import save_file, validate_file, cleanup_file


def _extract_name(raw_text, contact_info):
    """
    Extract candidate name from first few lines of resume.
    Typically the name is the first non-empty line.
    """
    if not raw_text:
        return ""

    lines = [l.strip() for l in raw_text.split('\n') if l.strip()]
    if not lines:
        return ""

    # Skip lines that look like headers/sections
    skip_patterns = re.compile(
        r'^(resume|cv|curriculum|contact|summary|objective|profile|'
        r'skills|experience|education|projects|certifications)',
        re.IGNORECASE
    )

    for line in lines[:5]:
        if skip_patterns.match(line):
            continue
        # Name is likely short, no digits, no @ symbol
        if len(line) < 50 and not re.search(r'\d|@', line):
            return line.title()

    return ""


def _extract_education(raw_text):
    """
    Extract education details from resume text.
    Returns list of education entries.
    """
    if not raw_text:
        return []

    education = []
    text_lower = raw_text.lower()

    degree_patterns = [
        r'(?:bachelor|b\.?tech|b\.?e\.?|b\.?sc|b\.?com|b\.?ca)\s+(?:of\s+)?(?:in\s+)?[\w\s]+',
        r'(?:master|m\.?tech|m\.?e\.?|m\.?sc|m\.?com|m\.?ba|m\.?ca)\s+(?:of\s+)?(?:in\s+)?[\w\s]+',
        r'(?:ph\.?d|doctorate|doctoral)\s+(?:in\s+)?[\w\s]+',
        r'(?:diploma|certificate)\s+(?:in\s+)?[\w\s]+',
    ]

    university_patterns = [
        r'(?:university|institute|college|school)\s+of\s+[\w\s]+',
        r'[\w\s]+\s+(?:university|institute|college)',
    ]

    for pattern in degree_patterns:
        matches = re.findall(pattern, raw_text, re.IGNORECASE)
        for m in matches:
            entry = m.strip()[:80]  # Cap length
            if entry not in education:
                education.append(entry.title())

    for pattern in university_patterns:
        matches = re.findall(pattern, raw_text, re.IGNORECASE)
        for m in matches:
            entry = m.strip()[:80]
            if entry.title() not in education:
                education.append(entry.title())

    # Look for year ranges
    year_matches = re.findall(r'20\d{2}\s*[-–]\s*(?:20\d{2}|present|current)', raw_text, re.IGNORECASE)

    return education[:5]  # Max 5 entries


def _extract_experience_years(raw_text):
    """
    Estimate years of experience from resume text.
    Looks for year ranges and calculates total span.
    """
    if not raw_text:
        return 0

    year_ranges = re.findall(r'20(\d{2})\s*[-–]\s*(?:20(\d{2})|present|current)', raw_text, re.IGNORECASE)

    if not year_ranges:
        # Single year mentions
        years = [int(y) for y in re.findall(r'20(\d{2})', raw_text)]
        if years:
            return max(years) - min(years) + 1
        return 0

    total_years = 0
    for start, end in year_ranges:
        s = 2000 + int(start)
        e = 2000 + int(end) if end else 2026
        total_years += e - s + 1

    return min(total_years, 30)  # Cap at 30


def _compute_text_stats(raw_text, cleaned_text):
    """Compute basic text statistics."""
    words = raw_text.split() if raw_text else []
    unique_words = set(w.lower() for w in words)

    return {
        "total_words": len(words),
        "unique_words": len(unique_words),
        "total_chars": len(raw_text) if raw_text else 0,
        "line_count": raw_text.count('\n') + 1 if raw_text else 0,
        "avg_word_length": round(sum(len(w) for w in words) / max(len(words), 1), 1),
    }


def analyze_resume(file, upload_folder, data_dir):
    """
    Complete resume analysis pipeline.

    Returns:
        dict with success status, results data, or error message
    """

    is_valid, error = validate_file(file)
    if not is_valid:
        return {"success": False, "error": error}

    saved_name, filepath = save_file(file, upload_folder)

    try:
        # Parse PDF
        parse_result, parse_error = parse_resume(filepath)
        if parse_error:
            return {"success": False, "error": parse_error}

        raw_text = parse_result["text"]
        pdf_metadata = {
            "author": parse_result.get("author", ""),
            "page_count": parse_result.get("page_count", 0),
            "title": parse_result.get("title", ""),
        }

        # Clean text
        cleaned_text = clean_text(raw_text)

        if not cleaned_text or len(cleaned_text) < 20:
            return {
                "success": False,
                "error": "Resume appears to have very little text content. "
                         "Please upload a text-based PDF (not a scanned image)."
            }

        # Extract skills
        skills = extract_skills(cleaned_text)

        if not skills["all_skills"]:
            return {
                "success": False,
                "error": "Could not extract any skills from your resume. "
                         "Make sure your resume mentions specific technical and soft skills."
            }

        # Extract structured data
        contact_info = extract_contact_info(raw_text)
        name = _extract_name(raw_text, contact_info)
        education = _extract_education(raw_text)
        experience_years = _extract_experience_years(raw_text)
        text_stats = _compute_text_stats(raw_text, cleaned_text)
        sections = extract_sections(raw_text)

        # Match jobs (pass raw_text for experience level detection)
        job_matches = match_jobs(skills["all_skills"], data_dir, top_n=3, resume_text=raw_text)

        # Get missing skills
        missing_skills = get_missing_skills_for_top_jobs(skills["all_skills"], data_dir)

        # Calculate score
        score_data = calculate_score(skills, raw_text, cleaned_text)

        # Build complete result
        result = {
            "success": True,
            "filename": file.filename,
            "candidate": {
                "name": name,
                "email": contact_info.get("email", ""),
                "phone": contact_info.get("phone", ""),
                "linkedin": contact_info.get("linkedin", ""),
                "github": contact_info.get("github", ""),
            },
            "education": education,
            "experience_years": experience_years,
            "text_stats": text_stats,
            "pdf_metadata": pdf_metadata,
            "resume_sections": list(sections.keys()),
            "score": score_data,
            "skills": {
                "technical": skills["technical"],
                "soft": skills["soft"],
                "certifications": skills["certifications"],
                "counts": get_skill_count_by_category(skills),
            },
            "job_matches": job_matches,
            "missing_skills": missing_skills[:10],
        }

        return result

    except Exception as e:
        return {
            "success": False,
            "error": f"An unexpected error occurred during analysis: {str(e)}"
        }
    finally:
        cleanup_file(filepath)
