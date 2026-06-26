import pytest
from modules.scoring import calculate_score


def test_score_between_0_and_100():
    skills = {"technical": ["python"], "soft": [], "certifications": [], "all_skills": ["python"]}
    result = calculate_score(skills, "some text here", "some text here")
    assert 0 <= result["overall_score"] <= 100


def test_dict_keys():
    skills = {"technical": ["python"], "soft": [], "certifications": [], "all_skills": ["python"]}
    result = calculate_score(skills, "some text here", "some text here")
    assert "overall_score" in result
    assert "grade" in result
    assert "breakdown" in result
    assert "tips" in result


def test_more_skills_higher_score():
    few = {"technical": ["python"], "soft": [], "certifications": [], "all_skills": ["python"]}
    many = {"technical": ["python", "javascript", "react", "docker", "aws", "kubernetes"], "soft": ["leadership"], "certifications": ["aws certified"], "all_skills": ["python", "javascript", "react", "docker", "aws", "kubernetes", "leadership", "aws certified"]}
    score_few = calculate_score(few, "Short text", "short text")["overall_score"]
    score_many = calculate_score(many, "Experienced developer with many skills", "experienced developer with many skills")["overall_score"]
    assert score_many >= score_few


def test_handles_empty_text():
    skills = {"technical": ["python"], "soft": [], "certifications": [], "all_skills": ["python"]}
    result = calculate_score(skills, "", "")
    assert result["overall_score"] >= 0
