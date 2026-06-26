import re
from datetime import datetime
from modules.resume_parser import parse_resume
from modules.skill_extractor import extract_skills, get_skill_count_by_category
from modules.job_matcher import match_jobs, get_missing_skills_for_top_jobs, match_jd
from modules.scoring import calculate_score
from utils.text_cleaner import clean_text, extract_contact_info, extract_sections
from utils.file_handler import save_file, validate_file, cleanup_file


def _extract_name(raw_text, contact_info):
    if not raw_text:
        return ""
    lines = [l.strip() for l in raw_text.split('\n') if l.strip()]
    if not lines:
        return ""
    skip = re.compile(
        r'^(resume|cv|curriculum|contact|summary|objective|profile|'
        r'skills|experience|education|projects|certifications|'
        r'professional|about|technical|work|employment|references)', re.IGNORECASE
    )
    for line in lines[:5]:
        if skip.match(line):
            continue
        if len(line) < 50 and not re.search(r'\d|@', line):
            return line.title()
    return ""


def _extract_education(raw_text):
    if not raw_text:
        return []
    education = []
    degree_patterns = [
        r'(?:bachelor|b\.?tech|b\.?e\.?|b\.?sc|b\.?com|b\.?ca)\s+(?:of\s+)?(?:in\s+)?[\w\s]+',
        r'(?:master|m\.?tech|m\.?e\.?|m\.?sc|m\.?com|m\.?ba|m\.?ca)\s+(?:of\s+)?(?:in\s+)?[\w\s]+',
        r'(?:ph\.?d|doctorate|doctoral)\s+(?:in\s+)?[\w\s]+',
    ]
    university_patterns = [
        r'(?:university|institute|college|school)\s+of\s+[\w\s]+',
        r'[\w\s]+\s+(?:university|institute|college)',
    ]
    for pattern in degree_patterns:
        for m in re.findall(pattern, raw_text, re.IGNORECASE):
            entry = m.strip()[:80]
            if entry not in education:
                education.append(entry.title())
    for pattern in university_patterns:
        for m in re.findall(pattern, raw_text, re.IGNORECASE):
            entry = m.strip()[:80]
            if entry.title() not in education:
                education.append(entry.title())
    return education[:5]


def _extract_experience_years(raw_text):
    if not raw_text:
        return 0
    covered_years = set()
    year_ranges = re.findall(r'20(\d{2})\s*[-–]\s*(?:20(\d{2})|present|current)', raw_text, re.IGNORECASE)
    for start, end in year_ranges:
        s = 2000 + int(start)
        e = 2000 + int(end) if end else datetime.now().year
        for y in range(s, e + 1):
            covered_years.add(y)
    # Add standalone years only if not already covered by a range
    if not covered_years:
        for y in re.findall(r'20(\d{2})', raw_text):
            covered_years.add(2000 + int(y))
    # clamp to reasonable range (no future years, no years before 2000)
    current = datetime.now().year
    covered_years = {y for y in covered_years if 2000 <= y <= current}
    return min(len(covered_years), 30) if covered_years else 0  # cap at 30


def _compute_text_stats(raw_text, cleaned_text):
    words = raw_text.split() if raw_text else []
    unique = set(w.lower() for w in words)
    return {
        "total_words": len(words),
        "unique_words": len(unique),
        "total_chars": len(raw_text) if raw_text else 0,
        "line_count": raw_text.count('\n') + 1 if raw_text else 0,
        "avg_word_length": round(sum(len(w) for w in words) / max(len(words), 1), 1),
    }


def analyze_resume(file, upload_folder, data_dir, jd_text=None):
    """
    Complete resume analysis pipeline.
    If jd_text is provided, also runs JD-based ATS scoring.
    """
    is_valid, error = validate_file(file)
    if not is_valid:
        return {"success": False, "error": error}

    saved_name, filepath = save_file(file, upload_folder)

    try:
        parse_result, parse_error = parse_resume(filepath)
        if parse_error:
            return {"success": False, "error": parse_error}

        raw_text = parse_result["text"]
        pdf_metadata = {
            "author": parse_result.get("author", ""),
            "page_count": parse_result.get("page_count", 0),
            "title": parse_result.get("title", ""),
        }

        cleaned_text = clean_text(raw_text)
        if not cleaned_text or len(cleaned_text) < 20:
            return {
                "success": False,
                "error": "Resume appears to have very little text content. "
                         "Please upload a text-based PDF (not a scanned image)."
            }

        skills = extract_skills(cleaned_text)
        if not skills["all_skills"]:
            return {
                "success": False,
                "error": "Could not extract any skills from your resume. "
                         "Make sure your resume mentions specific technical and soft skills."
            }

        contact_info = extract_contact_info(raw_text)
        name = _extract_name(raw_text, contact_info)
        education = _extract_education(raw_text)
        experience_years = _extract_experience_years(raw_text)
        text_stats = _compute_text_stats(raw_text, cleaned_text)
        sections = extract_sections(raw_text)

        job_matches = match_jobs(skills["all_skills"], data_dir, top_n=3, resume_text=raw_text)
        missing_skills = get_missing_skills_for_top_jobs(skills["all_skills"], data_dir)
        score_data = calculate_score(skills, raw_text, cleaned_text)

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

        # JD-based analysis
        if jd_text and jd_text.strip():
            jd_result = match_jd(skills["all_skills"], jd_text, raw_text)
            if jd_result:
                result["jd_analysis"] = jd_result

        return result

    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": "An unexpected error occurred during analysis. Please try again."
        }
    finally:
        cleanup_file(filepath)
