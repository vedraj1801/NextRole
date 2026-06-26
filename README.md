# NextRole — AI Resume Scoring System

A web application that analyzes resumes against job descriptions and generates ATS-style scores.

## Features

- Resume analysis using spaCy NLP
- ATS scoring against job descriptions
- Job matching with TF-IDF similarity
- Black & white UI design
- PDF report download
- History tracking with SQLite
- Works offline, no APIs needed

## Tech Stack

- Python, Flask
- spaCy (en_core_web_sm)
- scikit-learn
- PyPDF2
- SQLite
- HTML5, CSS3, JavaScript

## Installation

```bash
git clone https://github.com/vedraj1801/NextRole.git
cd NextRole
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python app.py
```

App runs at http://127.0.0.1:5000

## Usage

1. Upload a PDF or TXT resume
2. Optionally paste a job description
3. Click Analyze
4. View score and download report

## How It Works

1. Extract text from PDF using PyPDF2
2. Clean and normalize the text
3. Extract skills using spaCy NLP
4. Match against jobs using TF-IDF
5. Calculate score based on skills, experience, education
6. Generate results and recommendations

## License

MIT

## Author

Vedraj — https://github.com/vedraj1801
