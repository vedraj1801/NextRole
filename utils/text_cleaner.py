import re


def clean_text(text):
    """
    Full cleaning pipeline for resume text.
    1. Convert to lowercase
    2. Remove noise (URLs, emails, phone numbers)
    3. Normalize whitespace
    """
    if not text:
        return ""

    text = text.lower()
    text = remove_noise(text)
    text = normalize_whitespace(text)
    return text.strip()


def remove_noise(text):
    """
    Remove unwanted content while preserving useful characters.
    Keeps: letters, numbers, dots, hyphens, slashes, hash, plus, ampersand.
    """
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    text = re.sub(r'\S+@\S+\.\S+', ' ', text)
    text = re.sub(r'[\+]?\d[\d\-\(\)\s]{6,14}\d', ' ', text)
    text = re.sub(r'[^a-z0-9\.\-\+/&#]', ' ', text)
    return text


def normalize_whitespace(text):
    """Collapse multiple spaces/tabs/newlines into single spaces."""
    return re.sub(r'\s+', ' ', text)


def extract_sections(text):
    """
    Split resume into sections based on common headers.
    Returns dict of section_name -> section_text.
    """
    if not text:
        return {}

    section_patterns = {
        'skills': r'(?:skills?|technical skills?|technologies?|competencies?|proficiencies?)',
        'experience': r'(?:experience|work experience|employment|work history|professional experience)',
        'education': r'(?:education|academic|qualification|degree)',
        'projects': r'(?:projects?|personal projects?|key projects?)',
        'certifications': r'(?:certifications?|certificates?|licenses?|credentials?)',
        'summary': r'(?:summary|objective|profile|about me)',
        'achievements': r'(?:achievements?|accomplishments?|awards?)',
        'volunteer': r'(?:volunteer|community service|extracurricular)',
        'languages': r'(?:languages?|foreign languages?)',
        'interests': r'(?:interests?|hobbies|activities)',
    }

    lines = text.split('\n')
    sections = {}
    current_section = 'general'
    sections[current_section] = []

    for line in lines:
        line_lower = line.lower().strip()
        matched = False
        for section_name, pattern in section_patterns.items():
            if re.search(pattern, line_lower) and len(line.strip()) < 60:
                current_section = section_name
                sections[current_section] = []
                matched = True
                break
        if not matched:
            sections[current_section].append(line)

    for key in sections:
        sections[key] = ' '.join(sections[key]).strip()

    return sections


def extract_contact_info(raw_text):
    """
    Extract contact information from raw resume text.
    Returns dict with email, phone, linkedin, github.
    """
    if not raw_text:
        return {}

    info = {}

    # Email
    email_match = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', raw_text)
    if email_match:
        info['email'] = email_match.group(0)

    # Phone
    phone_match = re.search(r'[\+]?[\d\-\(\)\s]{7,15}', raw_text)
    if phone_match:
        phone = phone_match.group(0).strip()
        if len(re.sub(r'\D', '', phone)) >= 7:
            info['phone'] = phone

    # LinkedIn
    linkedin_match = re.search(r'linkedin\.com/in/[\w-]+', raw_text, re.IGNORECASE)
    if linkedin_match:
        info['linkedin'] = linkedin_match.group(0)

    # GitHub
    github_match = re.search(r'github\.com/[\w-]+', raw_text, re.IGNORECASE)
    if github_match:
        info['github'] = github_match.group(0)

    return info


def get_word_count(text):
    """Count words in cleaned text."""
    if not text:
        return 0
    return len(text.split())


def get_unique_words(text):
    """Return set of unique meaningful words (length > 1 to include AI, ML, Go)."""
    if not text:
        return set()
    return {w for w in text.split() if len(w) > 1}
