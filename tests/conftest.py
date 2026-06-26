import os
import sys
import pytest
import tempfile
import shutil

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


@pytest.fixture
def tmp_upload_dir():
    d = tempfile.mkdtemp()
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def sample_resume_text():
    return """John Doe
john.doe@email.com | +1-555-123-4567

Skills: Python, JavaScript, Docker, AWS, React
Experience: 5 years software engineering
Education: BS Computer Science, MIT
Projects: Built AI resume analyzer, developed web apps
"""


@pytest.fixture
def sample_jd_text():
    return """Senior Full Stack Developer

Requirements:
- 5+ years with JavaScript, TypeScript, React, Node.js
- Experience with AWS, Docker, Kubernetes
- Strong SQL database skills
"""


@pytest.fixture
def sample_txt_resume(tmp_upload_dir):
    content = """Jane Smith
jane.smith@company.com | +44-20-7946-0958

Skills: Python, Java, SQL, Docker, AWS
Experience: 3 years at TechCorp
Education: BSc Computer Science, Oxford University
"""
    path = os.path.join(tmp_upload_dir, "resume.txt")
    with open(path, 'w') as f:
        f.write(content)
    return path
