"""
modules/skill_extractor.py
--------------------------
Uses spaCy NLP with PhraseMatcher to extract technical skills,
soft skills, and certifications from resume text.

Performance: All skill patterns are pre-computed once at module load.
PhraseMatcher handles multi-word skills; token matching handles single words.
Lemmatization ensures matches like "developing" -> "develop" are caught.
"""

import re
import spacy
from spacy.matcher import PhraseMatcher

# Load spaCy model once for performance
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    try:
        from spacy.cli import download
        download("en_core_web_sm")
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        raise RuntimeError(
            "Failed to load spaCy model 'en_core_web_sm'. "
            "Install it with: python -m spacy download en_core_web_sm"
        )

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
    "grpc",
    # Databases
    "sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "firebase", "sqlite", "oracle", "mariadb",
    # Cloud & DevOps
    "aws", "azure", "google cloud", "gcp", "docker", "kubernetes", "k8s",
    "terraform", "ansible", "jenkins", "ci/cd", "git", "github",
    "gitlab", "bitbucket", "linux", "nginx", "apache",
    "networking",
    # Data & AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
    "matplotlib", "tableau", "data analysis", "data science",
    "computer vision", "opencv", "hugging face",
    "statistics", "mathematics",
    # Data Engineering
    "apache spark", "hadoop", "kafka", "airflow", "snowflake",
    "etl", "data pipeline", "data warehouse",
    # Mobile
    "react native", "flutter", "dart", "swift", "kotlin", "android", "ios",
    "mobile development", "ui/ux",
    # Other Tools
    "jira", "confluence", "figma", "photoshop", "excel", "powerpoint",
    "microsoft office", "google sheets", "notion", "slack",
    "visual studio code", "intellij", "pycharm", "postman",
    # Security
    "network security", "penetration testing", "firewall", "siem",
    "cryptography", "owasp", "compliance", "incident response",
    "vulnerability assessment", "risk assessment",
    # Web3
    "solidity", "web3.js", "ethereum", "blockchain", "smart contracts",
    # Testing
    "selenium", "pytest", "jest", "mocha", "junit", "cypress",
    "api testing", "unit testing", "integration testing",
    # Project Management
    "agile", "scrum", "kanban", "waterfall", "pmp",
    "product strategy", "user research", "wireframing",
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
# PRE-COMPUTED LOOKUPS (performance optimization)
# ============================================

# Single-word skills as a set for O(1) lookup
_TECH_SINGLE = frozenset(s for s in TECH_SKILLS if len(s.split()) == 1)
_SOFT_SINGLE = frozenset(s for s in SOFT_SKILLS if len(s.split()) == 1)

# Pre-compute lemma mappings for single-word skills
_TECH_LEMMA_MAP = {}
_SOFT_LEMMA_MAP = {}
for skill in _TECH_SINGLE:
    doc = nlp(skill)
    if doc:
        _TECH_LEMMA_MAP[doc[0].lemma_.lower()] = skill
        _TECH_LEMMA_MAP[skill.lower()] = skill

for skill in _SOFT_SINGLE:
    doc = nlp(skill)
    if doc:
        _SOFT_LEMMA_MAP[doc[0].lemma_.lower()] = skill
        _SOFT_LEMMA_MAP[skill.lower()] = skill

# Pre-computed canonical lookup for O(1) skill resolution
_CANONICAL_MAP = {}
for skill in TECH_SKILLS + SOFT_SKILLS + CERTIFICATIONS:
    _CANONICAL_MAP[skill.lower()] = skill

# ============================================
# PHRASE MATCHER — multi-word skills (pre-built)
# ============================================
phrase_matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

def _build_patterns(skills):
    """Convert multi-word skill strings into spaCy phrase patterns."""
    patterns = []
    for skill in skills:
        if len(skill.split()) > 1:
            tokens = nlp(skill)
            patterns.append(tokens)
    return patterns

phrase_matcher.add("TECH_SKILLS", _build_patterns(TECH_SKILLS))
phrase_matcher.add("SOFT_SKILLS", _build_patterns(SOFT_SKILLS))
phrase_matcher.add("CERTIFICATIONS", _build_patterns(CERTIFICATIONS))


def extract_skills(text):
    """
    Main skill extraction function.

    Steps:
    1. PhraseMatcher for multi-word skills (spaCy)
    2. Lemma-based set matching for single-word skills
    3. Substring matching for soft skills in context
    4. Deduplication

    Returns:
        dict: technical, soft, certifications, all_skills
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
        span_text = doc[start:end].text.lower().strip()
        label = nlp.vocab.strings[match_id]

        if label == "TECH_SKILLS":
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

    # ---- Step 2: Lemma-based single-word matching (O(1) lookups) ----
    doc_lemmas = set()
    for token in doc:
        if not token.is_stop and not token.is_punct:
            doc_lemmas.add(token.lemma_.lower())
            doc_lemmas.add(token.text.lower())

    for lemma, skill in _TECH_LEMMA_MAP.items():
        if lemma in doc_lemmas:
            found_tech.add(skill)

    for lemma, skill in _SOFT_LEMMA_MAP.items():
        if lemma in doc_lemmas:
            found_soft.add(skill)

    # ---- Step 3: Word-boundary matching for soft skills in context ----
    full_lower = text.lower()
    for skill in SOFT_SKILLS:
        if re.search(r'\b' + re.escape(skill) + r'\b', full_lower):
            found_soft.add(skill)

    # ---- Step 4: Deduplicate and return ----
    cleaned_tech = _deduplicate_skills(found_tech)

    return {
        "technical": sorted(cleaned_tech),
        "soft": sorted(found_soft),
        "certifications": sorted(found_certs),
        "all_skills": sorted(cleaned_tech | found_soft | found_certs)
    }


def _find_canonical(text, skill_list=None):
    """Find the canonical form of a skill. Returns None if not found."""
    text_lower = text.lower().strip()
    # O(1) direct lookup first
    if text_lower in _CANONICAL_MAP:
        return _CANONICAL_MAP[text_lower]
    # Fallback: substring matching for partial matches
    for skill in skill_list or (TECH_SKILLS + SOFT_SKILLS + CERTIFICATIONS):
        if text_lower in skill.lower() or skill.lower() in text_lower:
            return skill
    return None


def _deduplicate_skills(skills):
    """Remove near-duplicate skills, keeping the more descriptive form."""
    result = set()
    for skill in sorted(skills, key=len):
        if not any(skill != existing and skill in existing for existing in result):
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
