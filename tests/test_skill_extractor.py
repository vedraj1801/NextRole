import pytest
from modules.skill_extractor import extract_skills


def test_empty_text():
    result = extract_skills("")
    assert result["all_skills"] == []


def test_none_text():
    result = extract_skills(None)
    assert result["all_skills"] == []


def test_extracts_python():
    result = extract_skills("I know Python and JavaScript")
    assert "python" in result["all_skills"]
    assert "javascript" in result["all_skills"]


def test_extracts_docker():
    result = extract_skills("Experience with Docker and Kubernetes")
    assert "docker" in result["all_skills"]


def test_extracts_soft_skills():
    result = extract_skills("Strong communication and leadership skills")
    assert "communication" in result["soft"]


def test_extracts_certifications():
    result = extract_skills("AWS Certified Solutions Architect certification")
    certs = [c.lower() for c in result["certifications"]]
    assert any("aws" in c for c in certs)


def test_no_duplicates():
    result = extract_skills("Python python PYTHON pYtHoN")
    assert len(result["all_skills"]) == len(set(result["all_skills"]))


def test_returns_sorted():
    result = extract_skills("Python Java JavaScript Docker AWS")
    assert result["technical"] == sorted(result["technical"])


def test_dict_keys():
    result = extract_skills("Python developer")
    assert "technical" in result
    assert "soft" in result
    assert "certifications" in result
    assert "all_skills" in result


def test_multi_word_skills():
    result = extract_skills("Experience with machine learning and deep learning")
    assert "machine learning" in result["all_skills"]
