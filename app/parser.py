"""
parser.py — Document loading and information extraction.

Responsible for:
  1. Pulling raw text out of PDF / DOCX / TXT files.
  2. Extracting structured signals from that text: contact info,
     skills, education level, and years of experience.

This is intentionally rule-based (regex + keyword matching) rather than
another LLM call — it's fast, free, deterministic, and easy to audit/debug.
See README.md "Design tradeoffs" for the reasoning.
"""

import os
import re
from datetime import datetime

import docx
import pdfplumber

# ---------------------------------------------------------------------------
# Text extraction
# ---------------------------------------------------------------------------

def extract_text(filepath: str) -> str:
    """Extract raw text from a .pdf, .docx, or .txt file."""
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".pdf":
        text_parts = []
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
        return "\n".join(text_parts)

    elif ext == ".docx":
        document = docx.Document(filepath)
        return "\n".join(p.text for p in document.paragraphs)

    elif ext == ".txt":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    else:
        raise ValueError(f"Unsupported file type: {ext} ({filepath})")


# ---------------------------------------------------------------------------
# Skill vocabulary
# ---------------------------------------------------------------------------
# A curated list of common tech + soft skills. Matching is case-insensitive
# and uses word boundaries so "Go" doesn't match inside "Google".

SKILL_VOCAB = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
    "rust", "php", "ruby", "swift", "kotlin", "scala", "r",
    "react", "angular", "vue", "next.js", "node.js", "express", "django",
    "flask", "fastapi", "spring", "spring boot", "laravel", ".net",
    "html", "css", "tailwind", "bootstrap", "sass",
    "sql", "mysql", "postgresql", "mongodb", "redis", "sqlite", "oracle",
    "elasticsearch", "dynamodb", "cassandra",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "jenkins",
    "ci/cd", "git", "github", "gitlab", "linux", "bash",
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "scikit-learn", "keras", "pandas", "numpy",
    "data analysis", "data science", "data engineering", "etl",
    "rest api", "graphql", "microservices", "system design",
    "agile", "scrum", "jira", "figma",
    "communication", "leadership", "teamwork", "problem solving",
    "project management", "stakeholder management", "mentoring",
]

_SKILL_PATTERNS = {
    skill: re.compile(r"(?<![\w+#.]){}(?![\w+#])".format(re.escape(skill)), re.IGNORECASE)
    for skill in SKILL_VOCAB
}


def extract_skills(text: str) -> list:
    """Return the subset of SKILL_VOCAB found in the text, preserving vocab order."""
    found = []
    for skill, pattern in _SKILL_PATTERNS.items():
        if pattern.search(text):
            found.append(skill)
    return found


# ---------------------------------------------------------------------------
# Education
# ---------------------------------------------------------------------------

EDUCATION_LEVELS = {
    "phd": 5, "ph.d": 5, "doctorate": 5,
    "master": 4, "m.tech": 4, "m.sc": 4, "msc": 4, "mba": 4,
    "bachelor": 3, "b.tech": 3, "btech": 3, "b.sc": 3, "bsc": 3,
    "b.e.": 3, "undergraduate": 3,
    "diploma": 2, "associate": 2,
    "high school": 1, "hsc": 1,
}

# Word-boundary regex per keyword avoids false positives like "teams on"
# matching a naive substring search for "ms ".
_EDUCATION_PATTERNS = {
    keyword: re.compile(r"(?<!\w){}(?!\w)".format(re.escape(keyword)), re.IGNORECASE)
    for keyword in EDUCATION_LEVELS
}


def extract_education(text: str) -> dict:
    """Return the highest education level detected and the matched keyword."""
    best_level, best_keyword = 0, None
    for keyword, level in EDUCATION_LEVELS.items():
        if level > best_level and _EDUCATION_PATTERNS[keyword].search(text):
            best_level, best_keyword = level, keyword
    return {"level": best_level, "keyword": best_keyword}


# ---------------------------------------------------------------------------
# Experience (years)
# ---------------------------------------------------------------------------

_YEAR_RANGE_PATTERN = re.compile(
    r"(19|20)\d{2}\s*(?:-|–|—|to)\s*((19|20)\d{2}|present|current|now)",
    re.IGNORECASE,
)
_EXPLICIT_YEARS_PATTERN = re.compile(r"(\d+)\+?\s*years?", re.IGNORECASE)


def extract_experience_years(text: str) -> float:
    """
    Estimate years of experience two ways and return the larger (more
    generous) of the two, since resumes vary a lot in how they state this:

    1. Explicit statements like "5+ years of experience".
    2. Summing date ranges found in a work-history section (e.g. 2019-2023).
    """
    explicit_matches = [int(m.group(1)) for m in _EXPLICIT_YEARS_PATTERN.finditer(text)]
    explicit_years = max(explicit_matches) if explicit_matches else 0

    current_year = datetime.now().year
    total_from_ranges = 0.0
    for match in re.finditer(
        r"((?:19|20)\d{2})\s*(?:-|–|—|to)\s*((?:19|20)\d{2}|present|current|now)",
        text, re.IGNORECASE,
    ):
        start = int(match.group(1))
        end_raw = match.group(2).lower()
        end = current_year if end_raw in ("present", "current", "now") else int(end_raw)
        if 0 <= (end - start) <= 45:
            total_from_ranges += (end - start)

    return float(max(explicit_years, round(total_from_ranges, 1)))


# ---------------------------------------------------------------------------
# Contact info + name (best-effort, used for display only)
# ---------------------------------------------------------------------------

_EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PHONE_PATTERN = re.compile(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3,4}\)?[-.\s]?\d{3}[-.\s]?\d{3,4}")


def extract_contact_info(text: str, fallback_name: str) -> dict:
    email_match = _EMAIL_PATTERN.search(text)
    phone_match = _PHONE_PATTERN.search(text)

    first_line = next((l.strip() for l in text.splitlines() if l.strip()), "")
    # Heuristic: if the first non-empty line is short and has no digits/@ it's
    # probably the candidate's name.
    name = fallback_name
    if 0 < len(first_line) <= 40 and not any(c.isdigit() for c in first_line) and "@" not in first_line:
        name = first_line

    return {
        "name": name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
    }


# ---------------------------------------------------------------------------
# Full pipeline for one resume file
# ---------------------------------------------------------------------------

def parse_resume(filepath: str) -> dict:
    filename = os.path.basename(filepath)
    fallback_name = os.path.splitext(filename)[0].replace("_", " ").replace("-", " ").title()

    text = extract_text(filepath)
    contact = extract_contact_info(text, fallback_name)

    return {
        "filename": filename,
        "name": contact["name"],
        "email": contact["email"],
        "phone": contact["phone"],
        "raw_text": text,
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience_years": extract_experience_years(text),
    }
