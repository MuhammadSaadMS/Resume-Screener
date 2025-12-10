"""
Unit tests for utilities
"""
import pytest
from utils import clean_text, extract_email, extract_skills, calculate_skills_match


def test_clean_text():
    """Test text cleaning"""
    text = "  Python   Developer with  EXPERIENCE  "
    cleaned = clean_text(text, lowercase=True)
    
    assert "python" in cleaned
    assert "developer" in cleaned
    assert cleaned.count(' ') < text.count(' ')


def test_extract_email():
    """Test email extraction"""
    text = "Contact me at john.doe@example.com or jane@test.org"
    emails = extract_email(text)
    
    assert len(emails) == 2
    assert "john.doe@example.com" in emails
    assert "jane@test.org" in emails


def test_extract_skills():
    """Test skill extraction"""
    text = "I am proficient in Python, Java, and Machine Learning"
    skills_keywords = ["Python", "Java", "Machine Learning", "C++", "JavaScript"]
    
    skills = extract_skills(text, skills_keywords)
    
    assert "Python" in skills
    assert "Java" in skills
    assert "Machine Learning" in skills
    assert "C++" not in skills


def test_calculate_skills_match():
    """Test skills matching"""
    resume_skills = ["Python", "Java", "SQL"]
    job_skills = ["Python", "SQL", "Docker"]
    
    match = calculate_skills_match(resume_skills, job_skills)
    
    assert 0 <= match <= 1
    assert match == pytest.approx(2/3, rel=0.01)
