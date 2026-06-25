"""
modules/job_matcher.py
----------------------
Matches resume skills against job listings using TF-IDF
and cosine similarity from scikit-learn.

Improvements:
- Cached vectorizer and TF-IDF matrix (rebuilds only when jobs change)
- Improved scoring: 50% TF-IDF + 35% skill overlap + 15% experience level
- Experience level matching (junior/mid/senior)
- Skill frequency weighting (rare skills worth more)
"""

import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ============================================
# CACHE — avoids rebuilding on every request
# ============================================
_jobs_cache = None
_vectorizer_cache = None
_tfidf_matrix_cache = None
_skills_freq_cache = None


def load_jobs(data_dir):
    """
    Load jobs from data/jobs.json.
    Cached after first load. Returns (jobs_list, data_hash).
    """
    global _jobs_cache
    jobs_path = os.path.join(data_dir, 'jobs.json')

    # Compute file hash to detect changes
    file_mtime = os.path.getmtime(jobs_path) if os.path.exists(jobs_path) else 0

    if _jobs_cache is not None and getattr(load_jobs, '_mtime', None) == file_mtime:
        return _jobs_cache

    try:
        with open(jobs_path, 'r') as f:
            _jobs_cache = json.load(f)
        load_jobs._mtime = file_mtime

        # Invalidate vectorizer cache when jobs change
        global _vectorizer_cache, _tfidf_matrix_cache, _skills_freq_cache
        _vectorizer_cache = None
        _tfidf_matrix_cache = None
        _skills_freq_cache = None

        return _jobs_cache
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _compute_skill_frequencies(jobs):
    """
    Compute how often each skill appears across all jobs.
    Rare skills get higher weight in matching (IDF-like).
    """
    skill_count = {}
    total_jobs = len(jobs)
    for job in jobs:
        for skill in job.get('required_skills', []):
            s = skill.lower().strip()
            skill_count[s] = skill_count.get(s, 0) + 1

    # Rarity weight: 1/log(1 + total/count) — rare skills weigh more
    import math
    return {
        skill: 1.0 / math.log(1.0 + total_jobs / count)
        for skill, count in skill_count.items()
    }


def _build_tfidf_index(jobs, data_dir):
    """
    Build or retrieve cached TF-IDF vectorizer and matrix.
    Rebuilds only when jobs data has changed.
    """
    global _vectorizer_cache, _tfidf_matrix_cache, _skills_freq_cache

    if _vectorizer_cache is not None and _tfidf_matrix_cache is not None:
        return _vectorizer_cache, _tfidf_matrix_cache

    # Create corpus from jobs
    corpus = []
    for job in jobs:
        skills_text = ' '.join(job.get('required_skills', []))
        doc = f"{job['title']} {job['description']} {skills_text}"
        corpus.append(doc.lower())

    _vectorizer_cache = TfidfVectorizer(
        analyzer='word',
        ngram_range=(1, 2),
        stop_words='english',
        max_features=5000,
        sublinear_tf=True  # Apply log normalization to TF
    )

    _tfidf_matrix_cache = _vectorizer_cache.fit_transform(corpus)
    _skills_freq_cache = _compute_skill_frequencies(jobs)

    return _vectorizer_cache, _tfidf_matrix_cache


def _detect_experience_level(text):
    """
    Detect experience level from resume text.
    Returns: 'junior', 'mid', 'senior', or 'unknown'
    """
    text_lower = text.lower() if text else ""

    senior_signals = ['senior', 'lead', 'principal', 'staff', 'architect', 'director', 'head of']
    junior_signals = ['junior', 'entry level', 'fresher', 'intern', 'trainee', 'graduate', 'new grad']

    senior_count = sum(1 for s in senior_signals if s in text_lower)
    junior_count = sum(1 for s in junior_signals if s in text_lower)

    if senior_count > junior_count:
        return 'senior'
    elif junior_count > senior_count:
        return 'junior'
    return 'mid'


def match_jobs(resume_skills, data_dir, top_n=3, resume_text=""):
    """
    Match resume skills against job database.

    Scoring formula:
        50% TF-IDF cosine similarity (semantic match)
        35% Skill overlap ratio (exact skill match, weighted by rarity)
        15% Experience level compatibility

    Parameters:
        resume_skills: list of extracted skill strings
        data_dir: path to data directory
        top_n: number of results (default 3)
        resume_text: raw resume text for experience detection

    Returns:
        list of dicts with match details
    """
    jobs = load_jobs(data_dir)
    if not jobs:
        return []

    resume_doc = ' '.join(resume_skills).lower()
    if not resume_doc.strip():
        return []

    # Build/retrieve TF-IDF index
    vectorizer, tfidf_matrix = _build_tfidf_index(jobs, data_dir)
    skills_freq = _skills_freq_cache or {}

    # Compute TF-IDF similarity
    resume_vector = vectorizer.transform([resume_doc])
    similarities = cosine_similarity(resume_vector, tfidf_matrix).flatten()

    # Detect resume experience level
    resume_level = _detect_experience_level(resume_text)

    # Map job experience levels
    level_compat = {
        'junior': {'junior': 1.0, 'mid': 0.6, 'senior': 0.2},
        'mid':    {'junior': 0.7, 'mid': 1.0, 'senior': 0.7},
        'senior': {'junior': 0.3, 'mid': 0.7, 'senior': 1.0},
    }

    results = []
    resume_skills_lower = {s.lower() for s in resume_skills}

    for i, job in enumerate(jobs):
        tfidf_score = float(similarities[i])

        job_skills = {s.lower().strip() for s in job.get('required_skills', [])}
        matched = resume_skills_lower & job_skills
        missing = job_skills - resume_skills_lower

        # Weighted skill overlap (rare skills count more)
        if job_skills:
            weighted_overlap = sum(skills_freq.get(s, 1.0) for s in matched)
            max_possible = sum(skills_freq.get(s, 1.0) for s in job_skills)
            skill_ratio = weighted_overlap / max_possible if max_possible > 0 else 0
        else:
            skill_ratio = 0

        # Experience level compatibility
        job_level = job.get('experience_level', 'mid')
        level_score = level_compat.get(resume_level, {}).get(job_level, 0.5)

        # Combined score: 50% TF-IDF + 35% skill overlap + 15% experience
        combined = (0.50 * tfidf_score) + (0.35 * skill_ratio) + (0.15 * level_score)
        match_percent = round(min(combined * 100, 99))

        if match_percent < 10:
            continue

        results.append({
            "title": job["title"],
            "company": job["company"],
            "location": job["location"],
            "description": job["description"],
            "category": job.get("category", "General"),
            "experience_level": job.get("experience_level", "mid"),
            "salary_range": job.get("salary_range", "Not specified"),
            "match_percent": match_percent,
            "matched_skills": sorted(list(matched)),
            "missing_skills": sorted(list(missing)),
            "tfidf_score": round(tfidf_score * 100, 1),
            "skill_overlap": round(skill_ratio * 100, 1),
        })

    results.sort(key=lambda x: x["match_percent"], reverse=True)
    return results[:top_n]


def get_missing_skills_for_top_jobs(resume_skills, data_dir):
    """
    Aggregate all missing skills across top 5 job matches.
    Returns deduplicated list sorted by frequency (most common first).
    """
    matches = match_jobs(resume_skills, data_dir, top_n=5)
    missing_count = {}
    for match in matches:
        for skill in match["missing_skills"]:
            missing_count[skill] = missing_count.get(skill, 0) + 1

    # Sort by how many jobs require this skill
    return sorted(missing_count.keys(), key=lambda s: missing_count[s], reverse=True)
