"""
modules/job_matcher.py
----------------------
Matches resume skills against job listings using TF-IDF
and cosine similarity from scikit-learn.

Approach:
1. Combine job description + required skills into a document
2. Create TF-IDF vectorizer on all job documents
3. Transform resume skills into the same vector space
4. Compute cosine similarity
5. Return top 3 jobs with match percentage and missing skills
"""

import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Cache for jobs data and vectorizer
_jobs_cache = None
_vectorizer_cache = None
_tfidf_matrix_cache = None


def load_jobs(data_dir):
    """
    Load jobs from data/jobs.json.
    Cached after first load for performance.
    """
    global _jobs_cache
    if _jobs_cache is not None:
        return _jobs_cache

    jobs_path = os.path.join(data_dir, 'jobs.json')
    try:
        with open(jobs_path, 'r') as f:
            _jobs_cache = json.load(f)
        return _jobs_cache
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def build_job_corpus(jobs):
    """
    Create a text corpus from job listings.
    Each job becomes a single document combining title + description + skills.
    This enables TF-IDF comparison with resume text.
    """
    corpus = []
    for job in jobs:
        # Combine all job info into one document
        skills_text = ' '.join(job.get('required_skills', []))
        doc = f"{job['title']} {job['description']} {skills_text}"
        corpus.append(doc.lower())
    return corpus


def match_jobs(resume_skills, data_dir, top_n=3):
    """
    Match resume skills against job database using TF-IDF + cosine similarity.

    Parameters:
        resume_skills: list of extracted skill strings
        data_dir: path to data directory containing jobs.json
        top_n: number of top matches to return (default 3)

    Returns:
        list of dicts with: title, company, location, match_percent,
                           matched_skills, missing_skills, description
    """
    jobs = load_jobs(data_dir)
    if not jobs:
        return []

    # Create corpus from jobs
    job_corpus = build_job_corpus(jobs)

    # Create resume document from extracted skills
    resume_doc = ' '.join(resume_skills).lower()

    if not resume_doc.strip():
        return []

    # Build TF-IDF matrix
    # Using character n-grams for better matching of short terms
    vectorizer = TfidfVectorizer(
        analyzer='word',
        ngram_range=(1, 2),  # Unigrams and bigrams
        stop_words='english',
        max_features=5000
    )

    # Fit on job corpus + resume document
    all_docs = job_corpus + [resume_doc]
    tfidf_matrix = vectorizer.fit_transform(all_docs)

    # Compute cosine similarity between resume and each job
    resume_vector = tfidf_matrix[-1]  # Last document is the resume
    job_vectors = tfidf_matrix[:-1]   # All other documents are jobs

    similarities = cosine_similarity(resume_vector, job_vectors).flatten()

    # Create results with match details
    results = []
    resume_skills_lower = {s.lower() for s in resume_skills}

    for i, job in enumerate(jobs):
        match_score = float(similarities[i])

        # Calculate skill-based match for more accurate percentage
        job_skills = {s.lower() for s in job.get('required_skills', [])}

        # Skills that overlap between resume and job requirements
        matched = resume_skills_lower & job_skills
        # Skills required by job but missing from resume
        missing = job_skills - resume_skills_lower

        # Combined score: 60% TF-IDF similarity + 40% skill overlap ratio
        skill_overlap_ratio = len(matched) / len(job_skills) if job_skills else 0
        combined_score = (0.6 * match_score) + (0.4 * skill_overlap_ratio)

        # Convert to percentage (0-100)
        match_percent = round(min(combined_score * 100, 99))

        # Skip jobs with very low match
        if match_percent < 15:
            continue

        results.append({
            "title": job["title"],
            "company": job["company"],
            "location": job["location"],
            "description": job["description"],
            "category": job.get("category", "General"),
            "match_percent": match_percent,
            "matched_skills": sorted(list(matched)),
            "missing_skills": sorted(list(missing)),
        })

    # Sort by match percentage (descending) and return top N
    results.sort(key=lambda x: x["match_percent"], reverse=True)
    return results[:top_n]


def get_missing_skills_for_top_jobs(resume_skills, data_dir):
    """
    Aggregate all missing skills across top job matches.
    Useful for the skill gap analysis section.
    """
    matches = match_jobs(resume_skills, data_dir, top_n=5)
    all_missing = set()
    for match in matches:
        all_missing.update(match["missing_skills"])
    return sorted(list(all_missing))
