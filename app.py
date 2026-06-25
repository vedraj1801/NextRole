"""
app.py — NextRole Flask Application
====================================
Main entry point for the AI Resume Analyzer.

Routes:
  GET  /            — Landing page with upload form
  POST /analyze     — Process uploaded resume
  GET  /result      — Display analysis results (re-renders from session)

Run: python app.py
"""

import os
import sys
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash

# Add project root to path for module imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.resume_service import analyze_resume

# ============================================
# Flask App Configuration
# ============================================
app = Flask(__name__)
app.secret_key = os.urandom(24)  # For session management

# File upload settings
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10 MB max


# ============================================
# Database Setup — SQLite
# ============================================
def init_db():
    """
    Create SQLite database tables if they don't exist.
    Tables: resumes, results
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_id INTEGER NOT NULL,
            skills TEXT,
            recommended_roles TEXT,
            FOREIGN KEY (resume_id) REFERENCES resumes(id)
        )
    ''')

    conn.commit()
    conn.close()


def save_to_db(filename, score, skills_str, jobs_str):
    """Save analysis results to SQLite database."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        'INSERT INTO resumes (filename, score, created_at) VALUES (?, ?, ?)',
        (filename, score, datetime.now().isoformat())
    )
    resume_id = cursor.lastrowid

    cursor.execute(
        'INSERT INTO results (resume_id, skills, recommended_roles) VALUES (?, ?, ?)',
        (resume_id, skills_str, jobs_str)
    )

    conn.commit()
    conn.close()
    return resume_id


# ============================================
# Routes
# ============================================
@app.route('/')
def index():
    """Render the landing page with hero and upload form."""
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Handle resume upload and analysis.
    1. Receive uploaded PDF
    2. Run full NLP analysis pipeline
    3. Save results to database
    4. Redirect to results page
    """
    if 'resume' not in request.files:
        flash('No file uploaded. Please select a PDF resume.', 'error')
        return redirect(url_for('index'))

    file = request.files['resume']

    # Run the complete analysis pipeline
    result = analyze_resume(file, UPLOAD_FOLDER, DATA_DIR)

    if not result['success']:
        flash(result['error'], 'error')
        return redirect(url_for('index'))

    # Save results to database
    import json
    skills_str = json.dumps(result['skills'])
    jobs_str = json.dumps([{
        'title': j['title'],
        'company': j['company'],
        'match_percent': j['match_percent']
    } for j in result['job_matches']])

    save_to_db(
        result['filename'],
        result['score']['overall_score'],
        skills_str,
        jobs_str
    )

    # Store result in session for the result page
    session['analysis_result'] = result

    return redirect(url_for('result_page'))


@app.route('/result')
def result_page():
    """
    Display the analysis results dashboard.
    Reads data from session.
    """
    result = session.get('analysis_result')
    if not result:
        flash('No analysis results found. Please upload a resume first.', 'error')
        return redirect(url_for('index'))

    # Add display formatting
    from services.scoring_service import format_score_for_display
    from services.job_service import format_jobs_for_display

    result['score'] = format_score_for_display(result['score'])
    result['job_matches'] = format_jobs_for_display(result['job_matches'])

    return render_template('result.html', result=result)


@app.route('/reset')
def reset():
    """Clear session and return to home."""
    session.pop('analysis_result', None)
    return redirect(url_for('index'))


# ============================================
# App Startup
# ============================================
if __name__ == '__main__':
    init_db()
    print("\n" + "=" * 50)
    print("  NextRole — AI Resume Analyzer")
    print("  Running at: http://127.0.0.1:5000")
    print("=" * 50 + "\n")
    app.run(debug=True, port=5000)
