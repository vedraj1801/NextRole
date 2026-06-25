"""
modules/resume_parser.py
------------------------
Extracts raw text from PDF resumes using PyPDF2.
This is the first step in the analysis pipeline.
"""

import PyPDF2


def parse_resume(filepath):
    """
    Extract text from a PDF file using PyPDF2.
    Reads page by page and concatenates all text.
    Returns the extracted text as a single string.
    """
    text = ""
    try:
        with open(filepath, 'rb') as pdf_file:
            reader = PyPDF2.PdfReader(pdf_file)

            # Check if PDF is encrypted
            if reader.is_encrypted:
                return None, "PDF is encrypted. Please upload an unencrypted file."

            # Extract text from each page
            for page_num in range(len(reader.pages)):
                page = reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        if not text.strip():
            return None, "Could not extract text. The PDF may be image-based or empty."

        return text.strip(), None

    except PyPDF2.errors.PdfReadError:
        return None, "Invalid or corrupted PDF file."
    except FileNotFoundError:
        return None, "File not found."
    except Exception as e:
        return None, f"Error reading PDF: {str(e)}"
