import os
import io
import json
import pytest
from app import app, init_db, get_db


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        with app.app_context():
            init_db()
            conn = get_db()
            conn.execute('DELETE FROM rate_limits')
            conn.execute('DELETE FROM resumes')
            conn.execute('DELETE FROM results')
            conn.commit()
            conn.close()
        yield client


def test_index_page(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'NextRole' in resp.data


def test_analyze_no_file(client):
    resp = client.post('/api/analyze')
    assert resp.status_code == 400


def test_analyze_valid_txt(client):
    resume = b"""John Doe
john@email.com | +1-555-123-4567
Skills: Python, JavaScript, Docker, AWS, React
Experience: 5 years software engineering
Education: BS Computer Science, MIT
Projects: Built AI resume analyzer
"""
    data = {'resume': (io.BytesIO(resume), 'resume.txt')}
    resp = client.post('/api/analyze', data=data, content_type='multipart/form-data')
    assert resp.status_code == 200
    result = json.loads(resp.data)
    assert result["success"] is True
    assert "score" in result


def test_analyze_with_jd(client):
    resume = b"""John Doe
Skills: Python, Docker, AWS
Experience: 5 years
Education: BS CS
"""
    jd = "Looking for Python developer with Docker experience"
    data = {
        'resume': (io.BytesIO(resume), 'resume.txt'),
        'job_description': jd
    }
    resp = client.post('/api/analyze', data=data, content_type='multipart/form-data')
    assert resp.status_code == 200


def test_history_page(client):
    resp = client.get('/history')
    assert resp.status_code == 200


def test_reset_redirects(client):
    resp = client.post('/reset', follow_redirects=True)
    assert resp.status_code == 200


def test_404_page(client):
    resp = client.get('/nonexistent')
    assert resp.status_code == 404


def test_404_api(client):
    resp = client.get('/api/nonexistent')
    assert resp.status_code == 404
