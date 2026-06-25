"""
app.py — NextRole Flask Application
====================================
Single-page AI Resume Analyzer with B&W premium UI.

Routes:
  GET  /            — SPA landing page
  POST /api/analyze — JSON API for analysis (accepts resume + optional JD)
  GET  /history     — Past analyses
  POST /reset       — Clear session

Run: python app.py
"""

import os
import json
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

from services.resume_service import analyze_resume

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'nextrole-dev-key-change-in-production')

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024


def get_db():
    """Get a database connection with row factory enabled."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT NOT NULL,
        score INTEGER DEFAULT 0,
        candidate_name TEXT DEFAULT '',
        email TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resume_id INTEGER NOT NULL,
        skills TEXT,
        recommended_roles TEXT,
        FOREIGN KEY (resume_id) REFERENCES resumes(id)
    )''')
    conn.commit()
    conn.close()


def save_to_db(filename, score, skills_str, jobs_str, candidate_name="", email=""):
    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO resumes (filename, score, candidate_name, email, created_at) VALUES (?, ?, ?, ?, ?)',
              (filename, score, candidate_name, email, datetime.now().isoformat()))
    resume_id = c.lastrowid
    c.execute('INSERT INTO results (resume_id, skills, recommended_roles) VALUES (?, ?, ?)',
              (resume_id, skills_str, jobs_str))
    conn.commit()
    conn.close()
    return resume_id


def get_history(limit=20):
    conn = get_db()
    c = conn.cursor()
    c.execute('''SELECT r.id, r.filename, r.score, r.candidate_name, r.email, r.created_at,
                        res.skills, res.recommended_roles
                 FROM resumes r LEFT JOIN results res ON r.id = res.resume_id
                 ORDER BY r.created_at DESC LIMIT ?''', (limit,))
    rows = c.fetchall()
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
            "id": row['id'], "filename": row['filename'], "score": row['score'],
            "candidate_name": row['candidate_name'], "email": row['email'],
            "created_at": row['created_at'], "skills": skills, "recommended_roles": roles,
        })
    return history


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """
    JSON API endpoint.
    Accepts multipart/form-data with:
      - resume: PDF or TXT file (required)
      - job_description: text (optional)
    Returns JSON with full analysis results.
    """
    if 'resume' not in request.files:
        return jsonify({"success": False, "error": "No file uploaded."}), 400

    file = request.files['resume']

    if not file.filename or file.filename.strip() == '':
        return jsonify({"success": False, "error": "No file selected."}), 400

    jd_text = request.form.get('job_description', '')

    result = analyze_resume(file, UPLOAD_FOLDER, DATA_DIR, jd_text=jd_text if jd_text.strip() else None)

    if not result['success']:
        return jsonify(result), 400

    # Save to DB
    skills_str = json.dumps(result['skills'])
    jobs_str = json.dumps([{
        'title': j['title'], 'company': j['company'], 'match_percent': j['match_percent']
    } for j in result['job_matches']])

    save_to_db(
        result['filename'],
        result['score']['overall_score'],
        skills_str, jobs_str,
        candidate_name=result.get('candidate', {}).get('name', ''),
        email=result.get('candidate', {}).get('email', ''),
    )

    return jsonify(result)


@app.route('/analyze', methods=['POST'])
def analyze():
    """Legacy form-based route — redirects to SPA."""
    return redirect(url_for('index'))


@app.route('/history')
def history_page():
    history = get_history(limit=20)
    return render_template('history.html', history=history)


@app.route('/reset', methods=['POST'])
def reset():
    session.pop('analysis_result', None)
    return redirect(url_for('index'))


@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return jsonify({"success": False, "error": "Endpoint not found."}), 404
    return render_template('index.html'), 404


@app.errorhandler(500)
def server_error(e):
    if request.path.startswith('/api/'):
        return jsonify({"success": False, "error": "Internal server error."}), 500
    return render_template('index.html'), 500


if __name__ == '__main__':
    init_db()
    print("\n" + "=" * 50)
    print("  NextRole — AI Resume Analyzer")
    print("  Running at: http://127.0.0.1:5000")
    print("=" * 50 + "\n")
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    port = int(os.environ.get('FLASK_PORT', 5000))
    app.run(debug=debug, host=host, port=port)
