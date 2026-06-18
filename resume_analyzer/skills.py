"""Skill lexicon and extraction helpers."""

import re
from typing import Set

# Common technical & soft skills (extendable for Comau / manufacturing roles)
SKILL_LEXICON = {
    "python", "java", "c++", "c#", "javascript", "typescript", "sql", "r",
    "matlab", "scala", "go", "rust", "kotlin", "swift", "php", "ruby",
    "machine learning", "deep learning", "nlp", "computer vision", "ai",
    "data analysis", "data science", "statistics", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "keras", "spark", "hadoop",
    "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "jenkins",
    "git", "github", "gitlab", "linux", "unix", "windows",
    "agile", "scrum", "kanban", "jira", "confluence",
    "rest api", "graphql", "microservices", "api",
    "html", "css", "react", "angular", "vue", "node.js", "django", "flask",
    "fastapi", "streamlit", "spring", "hibernate", ".net",
    "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
    "tableau", "power bi", "excel", "powerpoint",
    "communication", "leadership", "teamwork", "problem solving",
    "project management", "stakeholder management",
    # Manufacturing / automation (relevant for Comau-style roles)
    "plc", "robotics", "automation", "industry 4.0", "iot", "mes", "erp",
    "cad", "cam", "solidworks", "autocad", "simulation", "lean manufacturing",
    "six sigma", "quality control", "supply chain", "mechanical engineering",
    "electrical engineering", "embedded systems", "scada", "hmi",
}

# Multi-word skills sorted longest-first for greedy matching
_SORTED_SKILLS = sorted(SKILL_LEXICON, key=len, reverse=True)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def extract_skills(text: str) -> Set[str]:
    """Find known skills in text using phrase matching."""
    normalized = normalize_text(text)
    found: Set[str] = set()
    remaining = normalized

    for skill in _SORTED_SKILLS:
        pattern = re.escape(skill)
        if re.search(rf"(?<![a-z0-9]){pattern}(?![a-z0-9])", remaining):
            found.add(skill)
            remaining = remaining.replace(skill, " ")

    # Capture capitalized tech tokens (e.g. TensorFlow in resume)
    for token in re.findall(r"\b[A-Z][a-zA-Z+#.]+\b", text):
        candidate = token.lower()
        if len(candidate) >= 2:
            found.add(candidate)

    return found


def skills_from_job_description(jd_text: str, extra_from_nlp: Set[str] | None = None) -> Set[str]:
    """Skills required or mentioned in the job description."""
    base = extract_skills(jd_text)
    if extra_from_nlp:
        base |= {s.lower() for s in extra_from_nlp if len(s) > 2}
    return base
