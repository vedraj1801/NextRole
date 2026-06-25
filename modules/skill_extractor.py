"""
modules/skill_extractor.py
--------------------------
Uses spaCy NLP with PhraseMatcher to extract technical skills,
soft skills, and certifications from resume text.

Approach:
1. Load spaCy model (en_core_web_sm)
2. Define comprehensive skill dictionaries
3. Use PhraseMatcher for multi-word skill detection
4. Use token matching for single-word skills
5. Categorize skills into tech, soft, and certification
"""

import spacy
from spacy.matcher import PhraseMatcher

# Load spaCy model once for performance
# Using en_core_web_sm for lightweight offline operation
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# ============================================
# SKILL DICTIONARIES — comprehensive lists
# ============================================

TECH_SKILLS = [
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "go",
    "rust", "kotlin", "swift", "scala", "php", "r", "matlab", "perl",
    # Frontend
    "html", "css", "react", "angular", "vue.js", "vue", "svelte",
    "next.js", "nextjs", "tailwind css", "sass", "bootstrap",
    "jquery", "redux", "graphql", "responsive design",
    # Backend
    "node.js", "nodejs", "express", "django", "flask", "fastapi",
    "spring boot", "rails", "laravel", "asp.net", "rest api", "restful api",
    "graphql", "grpc",
    # Databases
    "sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "firebase", "sqlite", "oracle", "mariadb",
    # Cloud & DevOps
    "aws", "azure", "google cloud", "gcp", "docker", "kubernetes", "k8s",
    "terraform", "ansible", "jenkins", "ci/cd", "git", "github",
    "gitlab", "bitbucket", "linux", "nginx", "apache",
    # Data & AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
    "matplotlib", "tableau", "data analysis", "data science",
    "computer vision", "opencv", "hugging face",
    # Data Engineering
    "apache spark", "hadoop", "kafka", "airflow", "snowflake",
    "etl", "data pipeline", "data warehouse",
    # Mobile
    "react native", "flutter", "dart", "swift", "kotlin", "android", "ios",
    "firebase",
    # Other Tools
    "jira", "confluence", "figma", "photoshop", "excel", "powerpoint",
    "word", "microsoft office", "google sheets", "notion", "slack",
    "visual studio code", "intellij", "pycharm", "postman",
    # Security
    "network security", "penetration testing", "firewall", "siem",
    "cryptography", "owasp", "compliance", "incident response",
    "vulnerability assessment", "risk assessment",
    # Web3
    "solidity", "web3.js", "ethereum", "blockchain", "smart contracts",
    "rust",
    # Testing
    "selenium", "pytest", "jest", "mocha", "junit", "cypress",
    "api testing", "unit testing", "integration testing",
    # Project Management
    "agile", "scrum", "kanban", "waterfall", "pmp",
    # Misc
    "microservices", "rest", "soap", "api", "socket.io", "websocket",
    "bash", "shell scripting", "powershell", "monitoring", "prometheus",
    "grafana", "splunk", "devops", "site reliability", "sre",
    "technical documentation", "system design", "architecture",
]

SOFT_SKILLS = [
    "communication", "leadership", "teamwork", "team player",
    "problem solving", "problem-solving", "analytical",
    "time management", "organization", "organizational",
    "critical thinking", "creativity", "creative",
    "adaptability", "flexibility", "detail-oriented",
    "attention to detail", "multitasking", "collaboration",
    "interpersonal", "presentation", "negotiation",
    "mentoring", "coaching", "decision making",
    "work ethic", "self-motivated", "proactive",
    "emotional intelligence", "conflict resolution",
    "public speaking", "writing", "research",
]

CERTIFICATIONS = [
    "aws certified", "aws solutions architect", "aws developer",
    "aws sysops", "google cloud certified", "gcp certified",
    "azure certified", "microsoft certified",
    "certified kubernetes administrator", "cka",
    "certified information systems", "cissp", "comptia",
    "certified scrum master", "csm", "psm",
    "certified data scientist", "tensorflow developer",
    "oracle certified", "cisco ccna", "ccnp",
    "itil certified", "six sigma", "pmp certified",
    "certified ethical hacker", "ceh",
    "hashicorp terraform", "hashicorp vault",
]

# ============================================
# PHRASE MATCHER SETUP for multi-word skills
# ============================================
phrase_matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

# Build phrase patterns from skill lists
def _build_patterns(skills):
    """Convert skill strings into spaCy phrase patterns."""
    patterns = []
    for skill in skills:
        # Only add multi-word skills to phrase matcher
        if len(skill.split()) > 1:
            tokens = nlp(skill)
            patterns.append(tokens)
    return patterns

# Add multi-word patterns to matcher
phrase_matcher.add("TECH_SKILLS", _build_patterns(TECH_SKILLS))
phrase_matcher.add("SOFT_SKILLS", _build_patterns(SOFT_SKILLS))
phrase_matcher.add("CERTIFICATIONS", _build_patterns(CERTIFICATIONS))


def extract_skills(text):
    """
    Main skill extraction function.
    Uses spaCy NLP + PhraseMatcher to find skills in resume text.

    Returns:
        dict with keys: technical, soft, certifications, all_skills
    """
    if not text or not text.strip():
        return {
            "technical": [],
            "soft": [],
            "certifications": [],
            "all_skills": []
        }

    doc = nlp(text.lower())

    found_tech = set()
    found_soft = set()
    found_certs = set()

    # ---- Step 1: Phrase Matching (multi-word skills) ----
    matches = phrase_matcher(doc)
    for match_id, start, end in matches:
        span = doc[start:end]
        span_text = span.text.lower().strip()
        label = nlp.vocab.strings[match_id]

        if label == "TECH_SKILLS":
            # Find the canonical form from our list
            canonical = _find_canonical(span_text, TECH_SKILLS)
            if canonical:
                found_tech.add(canonical)
        elif label == "SOFT_SKILLS":
            canonical = _find_canonical(span_text, SOFT_SKILLS)
            if canonical:
                found_soft.add(canonical)
        elif label == "CERTIFICATIONS":
            canonical = _find_canonical(span_text, CERTIFICATIONS)
            if canonical:
                found_certs.add(canonical)

    # ---- Step 2: Single Token Matching ----
    token_texts = {token.lemma_.lower() for token in doc if not token.is_stop and not token.is_punct}

    for skill in TECH_SKILLS:
        if len(skill.split()) == 1:  # Single-word skill
            # Use lemmatization for better matching
            skill_lemma = nlp(skill)[0].lemma_.lower()
            if skill_lemma in token_texts or skill.lower() in token_texts:
                found_tech.add(skill)

    for skill in SOFT_SKILLS:
        if len(skill.split()) == 1:
            skill_lemma = nlp(skill)[0].lemma_.lower()
            if skill_lemma in token_texts or skill.lower() in token_texts:
                found_soft.add(skill)

    # ---- Step 3: Context window matching for single words near each other ----
    # This helps catch soft skills mentioned in sentences
    full_lower = text.lower()
    for skill in SOFT_SKILLS:
        if skill in full_lower:
            found_soft.add(skill)

    # ---- Step 4: Deduplicate and categorize ----
    # Clean up technical skills - remove near-duplicates
    cleaned_tech = _deduplicate_skills(found_tech)

    all_skills = sorted(cleaned_tech | found_soft | found_certs)

    return {
        "technical": sorted(cleaned_tech),
        "soft": sorted(found_soft),
        "certifications": sorted(found_certs),
        "all_skills": all_skills
    }


def _find_canonical(text, skill_list):
    """Find the canonical form of a skill from our dictionary."""
    text_lower = text.lower().strip()
    for skill in skill_list:
        if text_lower == skill.lower():
            return skill
        # Partial match for compound skills
        if text_lower in skill.lower() or skill.lower() in text_lower:
            return skill
    return text_lower


def _deduplicate_skills(skills):
    """Remove near-duplicate skills, keeping the more descriptive form."""
    result = set()
    skills_list = sorted(skills, key=len)

    for skill in skills_list:
        is_dup = False
        for existing in result:
            # Skip if this skill is a substring of an existing one
            if skill != existing and skill in existing:
                is_dup = True
                break
        if not is_dup:
            result.add(skill)

    return result


def get_skill_count_by_category(skills_dict):
    """Return count of skills in each category."""
    return {
        "technical": len(skills_dict["technical"]),
        "soft": len(skills_dict["soft"]),
        "certifications": len(skills_dict["certifications"]),
        "total": len(skills_dict["all_skills"])
    }
