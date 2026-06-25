# NextRole — AI Resume Analyzer & Job Recommendation System using NLP

A production-quality, offline AI-powered resume analyzer that parses PDFs, extracts skills using spaCy NLP, matches jobs using TF-IDF + cosine similarity (scikit-learn), and scores your resume — all running locally without any API keys.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Run the Application

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python + Flask |
| PDF Parsing | PyPDF2 |
| NLP Engine | spaCy (en_core_web_sm) |
| Skill Matching | spaCy PhraseMatcher |
| Job Matching | TF-IDF + Cosine Similarity (scikit-learn) |
| Database | SQLite |
| Frontend | HTML + CSS + Vanilla JS |

## Features

- **Smart PDF Parsing** — PyPDF2 extracts text from PDF resumes
- **NLP Skill Extraction** — spaCy PhraseMatcher with lemmatization detects 200+ technical skills, soft skills, and certifications
- **TF-IDF Job Matching** — scikit-learn's TF-IDF vectorizer + cosine similarity matches your profile against job listings
- **Resume Scoring** — Weighted scoring system (skill match 40%, diversity 20%, keywords 20%, quality 20%)
- **Skill Gap Analysis** — Identifies missing skills for your top job matches
- **Offline Operation** — Works without internet or API keys

## Project Structure

```
NextRole/
├── app.py                     # Flask main application
├── requirements.txt           # Python dependencies
├── database.db                # SQLite database (auto-created)
│
├── data/
│   └── jobs.json              # Job listings database (15 jobs)
│
├── modules/                   # Core NLP and analysis modules
│   ├── resume_parser.py       # PDF text extraction (PyPDF2)
│   ├── skill_extractor.py     # NLP skill extraction (spaCy)
│   ├── job_matcher.py         # TF-IDF job matching (scikit-learn)
│   └── scoring.py             # Resume scoring engine
│
├── services/                  # Business logic layer
│   ├── resume_service.py      # Orchestrates full analysis pipeline
│   ├── skill_service.py       # Skill categorization helpers
│   ├── job_service.py         # Job display formatting
│   └── scoring_service.py     # Score display formatting
│
├── utils/                     # Helper utilities
│   ├── file_handler.py        # File upload, validation, storage
│   └── text_cleaner.py        # Text normalization and cleaning
│
├── templates/                 # Jinja2 HTML templates
│   ├── index.html             # Landing page with upload form
│   └── result.html            # Analysis results dashboard
│
├── static/                    # Frontend assets
│   ├── style.css              # Premium Liquid Glass UI
│   └── script.js              # Animations and upload logic
│
└── uploads/                   # Temporary upload storage
```

## How It Works

1. **Upload** — User uploads a PDF resume via the web interface
2. **Parse** — PyPDF2 extracts raw text from each page of the PDF
3. **Clean** — Text is normalized: lowercased, noise removed, whitespace collapsed
4. **Extract Skills** — spaCy NLP with PhraseMatcher identifies technical skills, soft skills, and certifications from a database of 200+ known skills
5. **Match Jobs** — TF-IDF vectorizer converts resume and job descriptions into vectors, then cosine similarity finds the best matches
6. **Score** — Resume gets scored out of 100 based on four weighted factors
7. **Results** — Dashboard shows score, extracted skills, job recommendations, missing skills, and improvement tips

## NLP Pipeline

```
PDF → PyPDF2 → Raw Text → Text Cleaner → Cleaned Text
                                                    ↓
                                            spaCy NLP
                                                ↓
                                    PhraseMatcher + Token Matcher
                                                ↓
                                    Extracted Skills (tech/soft/cert)
                                                ↓
                                        TF-IDF Vectorizer
                                                ↓
                                    Cosine Similarity vs Jobs
                                                ↓
                                    Top 3 Job Matches + Score
```

## Run Instructions (Step-by-Step)

```bash
# 1. Navigate to project directory
cd NextRole

# 2. Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download spaCy model
python -m spacy download en_core_web_sm

# 5. Run the application
python app.py

# 6. Open browser to http://127.0.0.1:5000
```

## License

Built as a Final Year College Project.
