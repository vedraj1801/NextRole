import re
import json
import os
import math
import threading
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
_jobs_cache = None
_vectorizer_cache = None
_tfidf_matrix_cache = None
_skills_freq_cache = None
_cache_lock = threading.Lock()


def load_jobs(data_dir):
    global _jobs_cache, _vectorizer_cache, _tfidf_matrix_cache, _skills_freq_cache
    jobs_path = os.path.join(data_dir, 'jobs.json')
    file_mtime = os.path.getmtime(jobs_path) if os.path.exists(jobs_path) else 0

    with _cache_lock:
        if _jobs_cache is not None and getattr(load_jobs, '_mtime', None) == file_mtime:
            return _jobs_cache

        try:
            with open(jobs_path, 'r') as f:
                _jobs_cache = json.load(f)
            load_jobs._mtime = file_mtime
            _vectorizer_cache = None
            _tfidf_matrix_cache = None
            _skills_freq_cache = None
            return _jobs_cache
        except (FileNotFoundError, json.JSONDecodeError):
            return []


def _compute_skill_frequencies(jobs):
    skill_count = {}
    total = len(jobs)
    for job in jobs:
        for s in job.get('required_skills', []):
            skill_count[s.lower().strip()] = skill_count.get(s.lower().strip(), 0) + 1
    return {s: 1.0 / math.log(1.0 + total / c) for s, c in skill_count.items()}


def _build_tfidf_index(jobs):
    global _vectorizer_cache, _tfidf_matrix_cache, _skills_freq_cache
    with _cache_lock:
        if _vectorizer_cache is not None and _tfidf_matrix_cache is not None:
            return _vectorizer_cache, _tfidf_matrix_cache

        corpus = []
        for job in jobs:
            skills_text = ' '.join(job.get('required_skills', []))
            corpus.append(f"{job['title']} {job['description']} {skills_text}".lower())

        _vectorizer_cache = TfidfVectorizer(
            analyzer='word', ngram_range=(1, 2), stop_words='english',
            max_features=5000, sublinear_tf=True
        )
        _tfidf_matrix_cache = _vectorizer_cache.fit_transform(corpus)
        _skills_freq_cache = _compute_skill_frequencies(jobs)
        return _vectorizer_cache, _tfidf_matrix_cache


def _detect_experience_level(text):
    text_lower = text.lower() if text else ""
    senior_words = ['senior', 'lead', 'principal', 'staff', 'architect', 'director', 'head of']
    junior_words = ['junior', 'entry level', 'fresher', 'intern', 'trainee', 'graduate', 'new grad']
    # use word-boundary matching to avoid false positives (e.g. "senior" in "University of Pennsylvania")
    senior = sum(1 for s in senior_words if re.search(r'\b' + re.escape(s) + r'\b', text_lower))
    junior = sum(1 for s in junior_words if re.search(r'\b' + re.escape(s) + r'\b', text_lower))
    if senior > junior:
        return 'senior'
    elif junior > senior:
        return 'junior'
    return 'mid'


def match_jobs(resume_skills, data_dir, top_n=3, resume_text=""):
    jobs = load_jobs(data_dir)
    if not jobs:
        return []

    resume_doc = ' '.join(resume_skills).lower()
    if not resume_doc.strip():
        return []

    vectorizer, tfidf_matrix = _build_tfidf_index(jobs)
    skills_freq = _skills_freq_cache or {}

    resume_vector = vectorizer.transform([resume_doc])
    similarities = cosine_similarity(resume_vector, tfidf_matrix).flatten()
    resume_level = _detect_experience_level(resume_text)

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

        if job_skills:
            weighted = sum(skills_freq.get(s, 1.0) for s in matched)
            max_possible = sum(skills_freq.get(s, 1.0) for s in job_skills)
            skill_ratio = weighted / max_possible if max_possible > 0 else 0
        else:
            skill_ratio = 0

        job_level = job.get('experience_level', 'mid')
        level_score = level_compat.get(resume_level, {}).get(job_level, 0.5)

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
    matches = match_jobs(resume_skills, data_dir, top_n=5)
    missing_count = {}
    for match in matches:
        for skill in match["missing_skills"]:
            missing_count[skill] = missing_count.get(skill, 0) + 1
    return sorted(missing_count.keys(), key=lambda s: missing_count[s], reverse=True)


# ============================================
# JD-BASED MATCHING (new for SPA)
# ============================================

# Common skills to look for in JD text — aligned with TECH_SKILLS
_SKILL_KEYWORDS = [
    # Programming Languages
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go',
    'rust', 'kotlin', 'swift', 'scala', 'php', 'r', 'matlab', 'perl',
    # Frontend
    'html', 'css', 'react', 'angular', 'vue.js', 'vue', 'svelte',
    'next.js', 'nextjs', 'tailwind css', 'sass', 'bootstrap',
    'jquery', 'redux', 'graphql', 'responsive design',
    # Backend
    'node.js', 'nodejs', 'express', 'django', 'flask', 'fastapi',
    'spring boot', 'rails', 'laravel', 'asp.net', 'rest api', 'restful api',
    'grpc',
    # Databases
    'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
    'cassandra', 'dynamodb', 'firebase', 'sqlite', 'oracle', 'mariadb',
    # Cloud & DevOps
    'aws', 'azure', 'google cloud', 'gcp', 'docker', 'kubernetes', 'k8s',
    'terraform', 'ansible', 'jenkins', 'ci/cd', 'git', 'github',
    'gitlab', 'bitbucket', 'linux', 'nginx', 'apache',
    # Data & AI
    'machine learning', 'deep learning', 'nlp', 'natural language processing',
    'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
    'matplotlib', 'tableau', 'data analysis', 'data science',
    'computer vision', 'opencv', 'hugging face',
    'statistics', 'mathematics',
    # Data Engineering
    'apache spark', 'hadoop', 'kafka', 'airflow', 'snowflake',
    'etl', 'data pipeline', 'data warehouse',
    # Mobile
    'react native', 'flutter', 'dart', 'android', 'ios',
    'mobile development', 'ui/ux',
    # Other Tools
    'jira', 'confluence', 'figma', 'photoshop', 'excel', 'powerpoint',
    'microsoft office', 'google sheets', 'notion', 'slack',
    'visual studio code', 'intellij', 'pycharm', 'postman',
    # Security
    'network security', 'penetration testing', 'firewall', 'siem',
    'cryptography', 'owasp', 'compliance', 'incident response',
    'vulnerability assessment', 'risk assessment',
    # Web3
    'solidity', 'web3.js', 'ethereum', 'blockchain', 'smart contracts',
    # Testing
    'selenium', 'pytest', 'jest', 'mocha', 'junit', 'cypress',
    'api testing', 'unit testing', 'integration testing',
    # Project Management
    'agile', 'scrum', 'kanban', 'waterfall', 'pmp',
    'product strategy', 'user research', 'wireframing',
    # Misc
    'microservices', 'rest', 'soap', 'api', 'socket.io', 'websocket',
    'bash', 'shell scripting', 'powershell', 'monitoring', 'prometheus',
    'grafana', 'splunk', 'devops', 'site reliability', 'sre',
    'technical documentation', 'system design', 'architecture',
]


def match_jd(resume_skills, jd_text, resume_text=""):
    """
    Match resume skills against a free-text job description.

    Returns:
        ats_score: int 0-100
        breakdown: dict with sub-scores
        matched_skills: list of skills found in both resume and JD
        missing_skills: list of skills in JD but not in resume
        strengths: list of strength strings
        weaknesses: list of weakness strings
        tips: list of improvement tips
    """
    if not jd_text or not jd_text.strip():
        return None

    jd_lower = jd_text.lower()
    resume_skills_lower = {s.lower() for s in resume_skills}

    # Extract skills mentioned in JD using word-boundary matching
    jd_skills = set()
    for skill in _SKILL_KEYWORDS:
        if re.search(r'\b' + re.escape(skill) + r'\b', jd_lower):
            jd_skills.add(skill)

    # Also extract multi-word skills from resume via word-boundary matching
    for skill in resume_skills_lower:
        if re.search(r'\b' + re.escape(skill) + r'\b', jd_lower):
            jd_skills.add(skill)

    # Match
    matched = resume_skills_lower & jd_skills
    missing = jd_skills - resume_skills_lower

    # --- ATS Score Breakdown (total = 100) ---
    # Skills Match: 50 points
    # Experience: 20 points
    # Education: 15 points
    # Projects: 10 points
    # Formatting: 5 points

    # Skills score (50 pts)
    if jd_skills:
        skill_ratio = len(matched) / len(jd_skills)
    else:
        skill_ratio = 0.5  # If no JD skills detected, neutral score
    skills_score = round(skill_ratio * 50)

    # Experience score (20 pts)
    resume_level = _detect_experience_level(resume_text)
    jd_level = _detect_experience_level(jd_text)
    level_compat = {'junior': {'junior': 1.0, 'mid': 0.5, 'senior': 0.2},
                    'mid': {'junior': 0.7, 'mid': 1.0, 'senior': 0.6},
                    'senior': {'junior': 0.3, 'mid': 0.7, 'senior': 1.0}}
    exp_ratio = level_compat.get(resume_level, {}).get(jd_level, 0.5)
    experience_score = round(exp_ratio * 20)

    # Education score (15 pts)
    edu_keywords = ['education', 'university', 'college', 'bachelor', 'master', 'degree',
                    'b.tech', 'm.tech', 'b.sc', 'm.sc', 'phd', 'mba']
    edu_matches = sum(1 for kw in edu_keywords if kw in (resume_text.lower() if resume_text else ""))
    if edu_matches >= 3:
        education_score = 15
    elif edu_matches >= 2:
        education_score = 12
    elif edu_matches >= 1:
        education_score = 8
    else:
        education_score = 3

    # Projects score (10 pts)
    proj_keywords = ['project', 'built', 'developed', 'created', 'deployed', 'launched', 'portfolio']
    proj_count = sum(1 for kw in proj_keywords if kw in (resume_text.lower() if resume_text else ""))
    projects_score = min(10, proj_count * 3)

    # Formatting score (5 pts)
    format_score = 2
    if resume_text and len(resume_text) > 200:
        format_score += 1
    if resume_text and resume_text.count('\n') >= 5:
        format_score += 1
    if resume_text and re.search(r'[•\-\*]\s', resume_text):
        format_score += 1
    format_score = min(5, format_score)

    ats_score = skills_score + experience_score + education_score + projects_score + format_score
    ats_score = min(100, max(0, ats_score))

    breakdown = {
        "skills_match": {"score": skills_score, "max": 50, "label": "Skills Match"},
        "experience": {"score": experience_score, "max": 20, "label": "Experience"},
        "education": {"score": education_score, "max": 15, "label": "Education"},
        "projects": {"score": projects_score, "max": 10, "label": "Projects"},
        "formatting": {"score": format_score, "max": 5, "label": "Formatting"},
    }

    # Strengths
    strengths = []
    if skills_score >= 35:
        strengths.append("Strong technical skills alignment with job requirements")
    elif skills_score >= 20:
        strengths.append("Good technical skill coverage")

    if experience_score >= 15:
        strengths.append("Experience level matches job requirements")

    if education_score >= 10:
        strengths.append("Education background is relevant")

    if projects_score >= 6:
        strengths.append("Strong project portfolio demonstrated")

    if len(matched) >= 5:
        strengths.append(f"Matches {len(matched)} required skills from job description")

    if not strengths:
        strengths.append("Resume contains some relevant content")

    # Weaknesses
    weaknesses = []
    if skills_score < 25:
        weaknesses.append("Missing several key technical skills from job description")

    if missing:
        top_missing = sorted(list(missing))[:5]
        weaknesses.append(f"Missing skills: {', '.join(top_missing)}")

    if experience_score < 10:
        weaknesses.append("Experience level may not align with job requirements")

    if edu_matches == 0:
        weaknesses.append("No education information found in resume")

    if projects_score < 4:
        weaknesses.append("Limited project experience demonstrated")

    if len(resume_text or "") < 500:
        weaknesses.append("Resume content is too brief — add more detail")

    # Tips
    tips = []
    if missing:
        top_missing = sorted(list(missing))[:3]
        tips.append(f"Add these skills to your resume: {', '.join(top_missing)}")

    if skills_score < 30:
        tips.append("Tailor your resume by adding keywords from the job description")

    if projects_score < 5:
        tips.append("Include measurable project outcomes: 'Built X that reduced Y by Z%'")

    if edu_matches == 0:
        tips.append("Add your education: degree, university, and graduation year")

    power_words = ['developed', 'implemented', 'designed', 'managed', 'led', 'optimized', 'architected']
    has_power = any(pw in (resume_text.lower() if resume_text else "") for pw in power_words)
    if not has_power:
        tips.append("Use action verbs: Developed, Implemented, Designed, Managed, Led, Optimized")

    tips.append("Quantify achievements: 'Improved performance by 40%' instead of 'Improved performance'")

    return {
        "ats_score": ats_score,
        "breakdown": breakdown,
        "matched_skills": sorted(list(matched)),
        "missing_skills": sorted(list(missing)),
        "jd_skills_detected": sorted(list(jd_skills)),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "tips": tips,
    }
