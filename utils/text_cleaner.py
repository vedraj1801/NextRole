"""
utils/text_cleaner.py
---------------------
Cleans and normalizes extracted resume text for NLP processing.
Steps: lowercase, remove noise, normalize whitespace.
"""

import re
import string


def clean_text(text):
    """
    Full cleaning pipeline for resume text.
    1. Convert to lowercase
    2. Remove special characters and noise
    3. Normalize whitespace
    4. Strip leading/trailing spaces
    """
    if not text:
        return ""

    text = text.lower()
    text = remove_noise(text)
    text = normalize_whitespace(text)
    return text.strip()


def remove_noise(text):
    """
    Remove unwanted characters while preserving useful content.
    Keeps: letters, numbers, dots, hyphens, slashes, hashes, plus signs.
    These are common in tech skills (e.g., C++, C#, Node.js, HTML/CSS).
    """
    # Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)

    # Remove email addresses
    text = re.sub(r'\S+@\S+\.\S+', ' ', text)

    # Remove phone numbers
    text = re.sub(r'[\+]?[\d\-\(\)\s]{7,15}', ' ', text)

    # Keep alphanumeric, dots, hyphens, slashes, hash, plus, ampersand
    text = re.sub(r'[^a-z0-9\.\-\+/&#]', ' ', text)

    # Remove isolated single characters (except meaningful ones like c, r, r)
    text = re.sub(r'\b[^aijk]\b', ' ', text) if False else text

    return text


def normalize_whitespace(text):
    """Collapse multiple spaces/tabs/newlines into single spaces."""
    text = re.sub(r'\s+', ' ', text)
    return text


def extract_sections(text):
    """
    Attempt to split resume into sections based on common headers.
    Returns a dictionary of section_name -> section_text.
    """
    section_patterns = {
        'skills': r'(?:skills?|technical skills?|technologies?|competencies?|proficiencies?)',
        'experience': r'(?:experience|work experience|employment|work history|professional experience)',
        'education': r'(?:education|academic|qualification|degree)',
        'projects': r'(?:projects?|personal projects?|key projects?)',
        'certifications': r'(?:certifications?|certificates?|licenses?|credentials?)',
    }

    lines = text.split('\n')
    sections = {}
    current_section = 'general'
    sections[current_section] = []

    for line in lines:
        line_lower = line.lower().strip()
        matched = False
        for section_name, pattern in section_patterns.items():
            if re.search(pattern, line_lower):
                current_section = section_name
                sections[current_section] = []
                matched = True
                break
        if not matched:
            sections[current_section].append(line)

    # Convert lists to strings
    for key in sections:
        sections[key] = ' '.join(sections[key])

    return sections


def get_word_count(text):
    """Count words in cleaned text."""
    if not text:
        return 0
    return len(text.split())


def get_unique_words(text):
    """Return set of unique meaningful words (length > 2)."""
    if not text:
        return set()
    words = text.split()
    return {w for w in words if len(w) > 2}
