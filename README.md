# NextRole — AI Resume Scoring System

A premium, single-page web application that analyzes resumes against job descriptions and generates ATS-style scores with detailed insights and recommendations.

![NextRole](https://img.shields.io/badge/NextRole-AI%20Resume%20Analyzer-000?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-000?style=for-the-badge&logo=flask&logoColor=white)
![spaCy](https://img.shields.io/badge/spaCy-NLP%20Engine-000?style=for-the-badge&logo=spacy&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-000?style=for-the-badge)

---

## Features

- **AI-Powered Resume Analysis** — Extracts skills, experience, education, and contact info using spaCy NLP
- **JD-Based ATS Scoring** — Compare your resume against any job description for a tailored score
- **Job Database Matching** — TF-IDF + cosine similarity matching against 15 pre-loaded job listings
- **Premium B&W UI** — Pure black & white SaaS-style single-page application
- **PDF Report Generation** — Download a professional PDF report with your analysis
- **Offline Operation** — No APIs, no external services — runs entirely locally
- **History Tracking** — All analyses stored in SQLite for review

## ATS Score Breakdown

| Category     | Points | Description                              |
|-------------|--------|------------------------------------------|
| Skills Match | 50     | How many JD-required skills you have     |
| Experience   | 20     | Experience level compatibility           |
| Education    | 15     | Education background relevance           |
| Projects     | 10     | Project portfolio strength               |
| Formatting   | 5      | Resume structure and quality             |
| **Total**    | **100** |                                         |

## Tech Stack

| Layer        | Technology                          |
|-------------|-------------------------------------|
| Backend     | Python, Flask                       |
| NLP Engine  | spaCy (`en_core_web_sm`)            |
| ML/Matching | scikit-learn (TF-IDF, cosine sim)   |
| PDF Parsing | PyPDF2                              |
| Database    | SQLite                              |
| Frontend    | HTML5, CSS3, Vanilla JavaScript     |
| PDF Export  | jsPDF (client-side)                 |

## Project Structure

```
NextRole/
├── app.py                    # Flask application & routes
├── requirements.txt          # Python dependencies
├── database.db               # SQLite database (auto-created)
│
├── modules/
│   ├── resume_parser.py      # PDF text extraction (PyPDF2)
│   ├── skill_extractor.py    # NLP skill extraction (spaCy)
│   ├── job_matcher.py        # TF-IDF job matching + JD analysis
│   └── scoring.py            # Resume scoring engine
│
├── services/
│   ├── resume_service.py     # Main analysis pipeline orchestrator
│   ├── skill_service.py      # Skill categorization helpers
│   ├── job_service.py        # Job display formatting
│   └── scoring_service.py    # Score display formatting
│
├── utils/
│   ├── file_handler.py       # File upload, validation, storage
│   └── text_cleaner.py       # Text normalization & extraction
│
├── data/
│   └── jobs.json             # 15 job listings across 7 categories
│
├── templates/
│   ├── index.html            # Single-page application
│   └── history.html          # Analysis history page
│
└── static/
    ├── style.css             # Premium B&W SaaS theme
    └── script.js             # SPA logic, animations, PDF generation
```

## Installation

### Prerequisites

- Python 3.8+
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/vedraj1801/NextRole.git
cd NextRole

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Run the application
python app.py
```

The app will start at `http://127.0.0.1:5000`

### Network Access

To access from other devices on your network:

```bash
python app.py
# App binds to 0.0.0.0:5000
# Access via: http://<your-ip>:5000
```

## Usage

1. **Upload Resume** — Drag & drop or click to upload a PDF, DOCX, or TXT file
2. **Paste Job Description** — (Optional) Paste the target job description for tailored ATS scoring
3. **Click Analyze** — The NLP pipeline runs: text extraction → skill parsing → job matching → scoring
4. **View Results** — ATS score, breakdown, matched/missing skills, job recommendations, strengths & weaknesses
5. **Download Report** — Export a professional PDF report with all insights

## API Endpoint

```
POST /api/analyze
Content-Type: multipart/form-data

Fields:
  - resume: PDF file (required)
  - job_description: text (optional)

Response: JSON with full analysis results
```

## How It Works

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Upload PDF  │────▶│  PyPDF2      │────▶│  Text Clean  │
└──────────────┘     │  Extract     │     │  Normalize   │
                     └──────────────┘     └──────┬───────┘
                                                 │
                    ┌──────────────┐     ┌───────▼───────┐
                    │  scikit-learn│◀────│  spaCy NLP    │
                    │  TF-IDF      │     │  Skill Extract│
                    └──────┬───────┘     └───────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │ JD Match │ │ Job DB   │ │ Scoring  │
        │ (ATS)    │ │ Match    │ │ Engine   │
        └──────────┘ └──────────┘ └──────────┘
              │            │            │
              └────────────┼────────────┘
                           ▼
                    ┌──────────────┐
                    │  Results     │
                    │  Dashboard   │
                    └──────────────┘
```

## NLP Pipeline

1. **Text Extraction** — PyPDF2 extracts raw text from PDF
2. **Text Cleaning** — Lowercasing, noise removal, whitespace normalization
3. **Skill Extraction** — spaCy PhraseMatcher with 200+ skills (technical, soft, certifications)
4. **JD Skill Extraction** — Keyword matching against 70+ common skills
5. **TF-IDF Matching** — Vectorize resume + job descriptions, compute cosine similarity
6. **Scoring** — Multi-factor weighted scoring with experience level detection

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## License

MIT License — free to use and modify.

## Author

**Vedraj** — [GitHub](https://github.com/vedraj1801)
