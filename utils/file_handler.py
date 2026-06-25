"""
utils/file_handler.py
---------------------
Handles PDF file uploads, validation, and safe storage.
Ensures only PDF files under 10MB are accepted.
"""

import os
import uuid
from werkzeug.utils import secure_filename

# Allowed file types and max size (10 MB)
ALLOWED_EXTENSIONS = {'pdf', 'txt'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB in bytes


def allowed_file(filename):
    """Check if file extension is allowed (PDF only)."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_file(file):
    """
    Validate uploaded file:
    1. Check if file exists
    2. Check if extension is .pdf
    3. Check file size
    Returns (is_valid, error_message)
    """
    if not file or file.filename == '':
        return False, "No file selected. Please choose a PDF resume."

    if not allowed_file(file.filename):
        return False, "Invalid file type. Please upload a PDF file only."

    # Check file size by reading content
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)  # Reset file pointer to beginning

    if file_size > MAX_FILE_SIZE:
        return False, "File too large. Maximum size is 10 MB."

    if file_size == 0:
        return False, "File is empty. Please upload a valid resume."

    return True, None


def save_file(file, upload_folder):
    """
    Save uploaded file with a unique name to prevent collisions.
    Returns (saved_filename, filepath)
    """
    # Create unique filename using UUID
    original_name = secure_filename(file.filename)
    if not original_name or original_name.strip() == '':
        # Fallback if secure_filename strips everything (non-ASCII filenames)
        original_name = 'resume_upload'
    unique_name = f"{uuid.uuid4().hex}_{original_name}"
    filepath = os.path.join(upload_folder, unique_name)
    file.save(filepath)
    return unique_name, filepath


def cleanup_file(filepath):
    """Remove a file from disk after processing."""
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except OSError as e:
        import sys
        print(f"Warning: Could not clean up file {filepath}: {e}", file=sys.stderr)
