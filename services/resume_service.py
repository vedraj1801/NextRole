"""
services/resume_service.py
--------------------------
Orchestrates the full resume analysis pipeline:
Upload -> Parse -> Clean -> Extract Skills -> Match Jobs -> Score

This is the main service that the Flask app calls.
"""

import os
from modules.resume_parser import parse_resume
from modules.skill_extractor import extract_skills, get_skill_count_by_category
from modules.job_matcher import match_jobs, get_missing_skills_for_top_jobs
from modules.scoring import calculate_score
from utils.text_cleaner import clean_text
from utils.file_handler import save_file, validate_file, cleanup_file


def analyze_resume(file, upload_folder, data_dir):
    """
    Complete resume analysis pipeline.

    Parameters:
        file: uploaded file object from Flask
        upload_folder: path to save uploaded files
        data_dir: path to data directory (contains jobs.json)

    Returns:
        dict with success status, results data, or error message
    """

    # Step 1: Validate file
    is_valid, error = validate_file(file)
    if not is_valid:
        return {"success": False, "error": error}

    # Step 2: Save file
    saved_name, filepath = save_file(file, upload_folder)

    try:
        # Step 3: Parse PDF and extract raw text
        raw_text, parse_error = parse_resume(filepath)
        if parse_error:
            return {"success": False, "error": parse_error}

        # Step 4: Clean and normalize text
        cleaned_text = clean_text(raw_text)

        if not cleaned_text or len(cleaned_text) < 20:
            return {
                "success": False,
                "error": "Resume appears to have very little text content. "
                         "Please upload a text-based PDF (not a scanned image)."
            }

        # Step 5: Extract skills using NLP
        skills = extract_skills(cleaned_text)

        if not skills["all_skills"]:
            return {
                "success": False,
                "error": "Could not extract any skills from your resume. "
                         "Make sure your resume mentions specific technical and soft skills."
            }

        # Step 6: Match against job database
        job_matches = match_jobs(skills["all_skills"], data_dir, top_n=3)

        # Step 7: Get missing skills across top jobs
        missing_skills = get_missing_skills_for_top_jobs(skills["all_skills"], data_dir)

        # Step 8: Calculate resume score
        score_data = calculate_score(skills, raw_text, cleaned_text)

        # Step 9: Build complete result
        result = {
            "success": True,
            "filename": file.filename,
            "score": score_data,
            "skills": {
                "technical": skills["technical"],
                "soft": skills["soft"],
                "certifications": skills["certifications"],
                "counts": get_skill_count_by_category(skills),
            },
            "job_matches": job_matches,
            "missing_skills": missing_skills[:10],  # Top 10 missing
        }

        return result

    except Exception as e:
        return {
            "success": False,
            "error": f"An unexpected error occurred during analysis: {str(e)}"
        }
    finally:
        # Always clean up uploaded file after processing
        cleanup_file(filepath)
