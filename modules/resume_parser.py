"""
modules/resume_parser.py
------------------------
Extracts raw text and metadata from PDF resumes using PyPDF2.
Also handles plain text (.txt) files directly.
Returns a structured dict with text, page count, author, etc.
"""

import os
import re
import PyPDF2


def parse_resume(filepath):
    """
    Extract text and metadata from a resume file.
    Supports PDF (via PyPDF2) and TXT (direct read).

    Returns:
        (dict, None) on success — keys: text, page_count, author, title, char_count
        (None, error_string) on failure
    """
    ext = os.path.splitext(filepath)[1].lower()

    if ext == '.txt':
        return _parse_txt(filepath)
    else:
        return _parse_pdf(filepath)


def _parse_txt(filepath):
    """Parse a plain text resume file."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            text = f.read()

        if not text.strip():
            return None, "Text file is empty."

        return {
            "text": text.strip(),
            "page_count": 1,
            "author": "",
            "title": os.path.basename(filepath),
            "char_count": len(text.strip()),
        }, None

    except Exception as e:
        return None, f"Error reading text file: {str(e)}"


def _parse_pdf(filepath):
    """Parse a PDF resume file using PyPDF2."""
    try:
        with open(filepath, 'rb') as pdf_file:
            reader = PyPDF2.PdfReader(pdf_file)

            # Check if PDF is encrypted
            if reader.is_encrypted:
                return None, "PDF is encrypted. Please upload an unencrypted file."

            page_count = len(reader.pages)

            if page_count == 0:
                return None, "PDF has no pages."

            # Extract metadata
            meta = reader.metadata
            author = ""
            title = ""
            if meta:
                author = str(meta.author or "").strip()
                title = str(meta.title or "").strip()

            # Extract text from each page
            text = ""
            for page_num in range(page_count):
                page = reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        if not text.strip():
            return None, "Could not extract text. The PDF may be image-based or empty."

        clean_text = text.strip()
        char_count = len(clean_text)

        return {
            "text": clean_text,
            "page_count": page_count,
            "author": author,
            "title": title,
            "char_count": char_count,
        }, None

    except PyPDF2.errors.PdfReadError:
        return None, "Invalid or corrupted PDF file."
    except FileNotFoundError:
        return None, "File not found."
    except Exception as e:
        return None, f"Error reading PDF: {str(e)}"
