"""
app.py — NextRole Flask Application
====================================
Main entry point for the AI Resume Analyzer.

Routes:
  GET  /            — Landing page with upload form
  POST /analyze     — Process uploaded resume (HTML redirect)
  GET  /result      — Display analysis results (re-renders from session)
  POST /api/analyze — JSON API endpoint for analysis
  GET  /history     — View past analysis history
  GET  /reset       — Clear session and return to home

Run: python app.py
"""

import os
import sys
import json
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

# Add project root to path for module imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.resume_service import analyze_resume

# ============================================
# Flask App Configuration
# ============================================
app = Flask(__name__)
app.secret_key = os.urandom(24)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10 MB max


# ============================================
# Database Setup
# ============================================
def init_db():
    """Create SQLite database tables if they don't exist."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            candidate_name TEXT DEFAULT '',
            email TEXT DEFAULT '',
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


def save_to_db(filename, score, skills_str, jobs_str, candidate_name="", email=""):
    """Save analysis results to SQLite database."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        'INSERT INTO resumes (filename, score, candidate_name, email, created_at) VALUES (?, ?, ?, ?, ?)',
        (filename, score, candidate_name, email, datetime.now().isoformat())
    )
    resume_id = cursor.lastrowid

    cursor.execute(
        'INSERT INTO results (resume_id, skills, recommended_roles) VALUES (?, ?, ?)',
        (resume_id, skills_str, jobs_str)
    )

    conn.commit()
    conn.close()
    return resume_id


def get_history(limit=20):
    """Fetch recent analysis history from database."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('''
        SELECT r.id, r.filename, r.score, r.candidate_name, r.email, r.created_at,
               res.skills, res.recommended_roles
        FROM resumes r
        LEFT JOIN results res ON r.id = res.resume_id
        ORDER BY r.created_at DESC
        LIMIT ?
    ''', (limit,))

    rows = cursor.fetchall()
    conn.close()

    history = []
    for row in rows:
        try:
            skills = json.loads(row['skills']) if row['skills'] else {}
        except json.JSONDecodeError:
            skills = {}
        try:
            roles = json.loads(row['recommended_roles']) if row['recommended_roles'] else []
        except json.JSONDecodeError:
            roles = []

        history.append({
            "id": row['id'],
            "filename": row['filename'],
            "score": row['score'],
            "candidate_name": row['candidate_name'],
            "email": row['email'],
            "created_at": row['created_at'],
            "skills": skills,
            "recommended_roles": roles,
        })

    return history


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
    Runs the full NLP pipeline, saves to DB, redirects to results page.
    """
    if 'resume' not in request.files:
        flash('No file uploaded. Please select a PDF resume.', 'error')
        return redirect(url_for('index'))

    file = request.files['resume']
    result = analyze_resume(file, UPLOAD_FOLDER, DATA_DIR)

    if not result['success']:
        flash(result['error'], 'error')
        return redirect(url_for('index'))

    # Save to database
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
        jobs_str,
        candidate_name=result.get('candidate', {}).get('name', ''),
        email=result.get('candidate', {}).get('email', ''),
    )

    session['analysis_result'] = result
    return redirect(url_for('result_page'))


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """
    JSON API endpoint for resume analysis.
    Accepts multipart/form-data with 'resume' field.
    Returns JSON response with full analysis results.
    """
    if 'resume' not in request.files:
        return jsonify({"success": False, "error": "No file uploaded."}), 400

    file = request.files['resume']
    result = analyze_resume(file, UPLOAD_FOLDER, DATA_DIR)

    if not result['success']:
        return jsonify(result), 400

    # Save to database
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
        jobs_str,
        candidate_name=result.get('candidate', {}).get('name', ''),
        email=result.get('candidate', {}).get('email', ''),
    )

    return jsonify(result)


@app.route('/result')
def result_page():
    """Display the analysis results dashboard from session."""
    result = session.get('analysis_result')
    if not result:
        flash('No analysis results found. Please upload a resume first.', 'error')
        return redirect(url_for('index'))

    from services.scoring_service import format_score_for_display
    from services.job_service import format_jobs_for_display

    result['score'] = format_score_for_display(result['score'])
    result['job_matches'] = format_jobs_for_display(result['job_matches'])

    return render_template('result.html', result=result)


@app.route('/history')
def history_page():
    """View past analysis history."""
    history = get_history(limit=20)
    return render_template('history.html', history=history)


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
