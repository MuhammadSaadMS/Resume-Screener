"""
Text processing utilities for resume and job description analysis
"""
import re
import string
from typing import List, Dict, Any
import PyPDF2
import pdfplumber
from pathlib import Path
from loguru import logger


def extract_text_from_pdf(pdf_path: str, method: str = "pdfplumber") -> str:
    """
    Extract text from PDF file
    
    Args:
        pdf_path: Path to PDF file
        method: Extraction method ('pdfplumber' or 'pypdf2')
        
    Returns:
        Extracted text
    """
    pdf_path = Path(pdf_path)
    
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    try:
        if method == "pdfplumber":
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() or ""
        else:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() or ""
        
        logger.info(f"Extracted {len(text)} characters from {pdf_path.name}")
        return text.strip()
    
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {e}")
        raise


def clean_text(text: str, lowercase: bool = True, remove_punctuation: bool = False) -> str:
    """
    Clean and normalize text
    
    Args:
        text: Input text
        lowercase: Convert to lowercase
        remove_punctuation: Remove punctuation marks
        
    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep useful ones
    text = re.sub(r'[^\w\s\-\.@]', ' ', text)
    
    if remove_punctuation:
        text = text.translate(str.maketrans('', '', string.punctuation))
    
    if lowercase:
        text = text.lower()
    
    return text.strip()


def extract_email(text: str) -> List[str]:
    """
    Extract email addresses from text
    
    Args:
        text: Input text
        
    Returns:
        List of email addresses
    """
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(email_pattern, text)


def extract_phone(text: str) -> List[str]:
    """
    Extract phone numbers from text
    
    Args:
        text: Input text
        
    Returns:
        List of phone numbers
    """
    phone_pattern = r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}'
    return re.findall(phone_pattern, text)


def extract_skills(text: str, skill_keywords: List[str]) -> List[str]:
    """
    Extract skills from text based on keyword matching
    
    Args:
        text: Input text
        skill_keywords: List of skill keywords to search for
        
    Returns:
        List of found skills
    """
    text_lower = text.lower()
    found_skills = []
    
    for skill in skill_keywords:
        if skill.lower() in text_lower:
            found_skills.append(skill)
    
    return list(set(found_skills))


def calculate_skills_match(resume_skills: List[str], job_skills: List[str]) -> float:
    """
    Calculate skill match percentage
    
    Args:
        resume_skills: Skills extracted from resume
        job_skills: Required skills from job description
        
    Returns:
        Match percentage (0-1)
    """
    if not job_skills:
        return 0.0
    
    resume_set = set(skill.lower() for skill in resume_skills)
    job_set = set(skill.lower() for skill in job_skills)
    
    matched = resume_set.intersection(job_set)
    match_percentage = len(matched) / len(job_set)
    
    return match_percentage


def extract_years_of_experience(text: str) -> int:
    """
    Extract years of experience from text (simple heuristic)
    
    Args:
        text: Input text
        
    Returns:
        Estimated years of experience
    """
    patterns = [
        r'(\d+)\+?\s*years?\s*(?:of)?\s*experience',
        r'experience\s*(?:of)?\s*(\d+)\+?\s*years?',
        r'(\d+)\+?\s*yrs?\s*exp',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            return int(matches[0])
    
    return 0


def tokenize_text(text: str, max_length: int = 512) -> List[str]:
    """
    Simple word tokenization
    
    Args:
        text: Input text
        max_length: Maximum number of tokens
        
    Returns:
        List of tokens
    """
    tokens = text.split()
    return tokens[:max_length]


def get_text_statistics(text: str) -> Dict[str, Any]:
    """
    Get basic text statistics
    
    Args:
        text: Input text
        
    Returns:
        Dictionary with text statistics
    """
    words = text.split()
    sentences = re.split(r'[.!?]+', text)
    
    return {
        "num_characters": len(text),
        "num_words": len(words),
        "num_sentences": len([s for s in sentences if s.strip()]),
        "avg_word_length": sum(len(word) for word in words) / len(words) if words else 0,
        "avg_sentence_length": len(words) / len(sentences) if sentences else 0
    }


# Common technical skills for reference
COMMON_TECH_SKILLS = [
    "Python", "Java", "JavaScript", "C++", "C#", "Ruby", "Go", "Rust",
    "SQL", "NoSQL", "MongoDB", "PostgreSQL", "MySQL", "Redis",
    "React", "Angular", "Vue.js", "Node.js", "Django", "Flask", "FastAPI",
    "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
    "TensorFlow", "PyTorch", "Scikit-learn", "Keras",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP",
    "Git", "CI/CD", "Jenkins", "GitHub Actions",
    "REST API", "GraphQL", "Microservices",
    "Agile", "Scrum", "JIRA"
]
