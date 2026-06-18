"""Scoring and comparison logic using scikit-learn."""

from dataclasses import dataclass
from typing import List, Set

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from resume_analyzer.nlp_processor import extract_noun_phrases_spacy, preprocess_for_similarity
from resume_analyzer.skills import extract_skills, skills_from_job_description


@dataclass
class AnalysisResult:
    resume_score: int
    matching_percentage: float
    matched_skills: List[str]
    missing_skills: List[str]
    suggestions: List[str]
    skill_coverage: float
    text_similarity: float


def compute_text_similarity(resume_text: str, jd_text: str) -> float:
    resume_clean = preprocess_for_similarity(resume_text)
    jd_clean = preprocess_for_similarity(jd_text)
    if not resume_clean or not jd_clean:
        return 0.0

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=5000)
    matrix = vectorizer.fit_transform([resume_clean, jd_clean])
    similarity = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
    return float(max(0.0, min(1.0, similarity)))


def generate_suggestions(
    missing_skills: List[str],
    resume_text: str,
    skill_coverage: float,
    text_similarity: float,
) -> List[str]:
    suggestions: List[str] = []
    resume_lower = resume_text.lower()

    if missing_skills:
        top = missing_skills[:8]
        suggestions.append(
            f"Add these job-relevant skills if you have experience: {', '.join(top)}."
        )

    if skill_coverage < 0.5:
        suggestions.append(
            "Your resume covers fewer than half of the skills mentioned in the job description. "
            "Mirror the JD vocabulary in a dedicated Skills section."
        )

    if text_similarity < 0.25:
        suggestions.append(
            "Overall wording differs strongly from the job description. "
            "Reuse key phrases from the posting in your summary and experience bullets."
        )

    if len(resume_text.split()) < 200:
        suggestions.append(
            "Resume text is short. Add quantified achievements (metrics, %, timelines) "
            "to strengthen ATS and recruiter screening."
        )

    sections = ["experience", "education", "skills", "projects", "certification"]
    missing_sections = [s for s in sections if s not in resume_lower]
    if missing_sections:
        suggestions.append(
            f"Consider adding clear section headings such as: {', '.join(missing_sections[:3]).title()}."
        )

    if "@" not in resume_text and "email" not in resume_lower:
        suggestions.append("Include a professional email address in the header.")

    if not suggestions:
        suggestions.append(
            "Strong alignment detected. Tailor a short cover letter highlighting your top 3 matching skills."
        )

    return suggestions


def analyze(resume_text: str, jd_text: str) -> AnalysisResult:
    if not resume_text.strip():
        raise ValueError("Could not extract text from the resume. Try another PDF/DOCX file.")
    if not jd_text.strip():
        raise ValueError("Please enter a job description.")

    spacy_phrases = extract_noun_phrases_spacy(jd_text)
    jd_skills = skills_from_job_description(jd_text, spacy_phrases)
    resume_skills = extract_skills(resume_text)

    if not jd_skills:
        # Fallback: treat significant resume overlap with JD tokens as skills
        jd_skills = {w for w in preprocess_for_similarity(jd_text).split() if len(w) > 4}

    matched = jd_skills & resume_skills
    missing = jd_skills - resume_skills

    skill_coverage = len(matched) / len(jd_skills) if jd_skills else 0.0
    text_similarity = compute_text_similarity(resume_text, jd_text)

    matching_percentage = round(
        (0.55 * skill_coverage + 0.45 * text_similarity) * 100, 1
    )

    # Composite score out of 100
    length_bonus = min(10, len(resume_text.split()) / 50)
    resume_score = int(
        round(
            min(
                100,
                40 * skill_coverage
                + 40 * text_similarity
                + 10 * (matching_percentage / 100)
                + length_bonus,
            )
        )
    )

    matched_sorted = sorted(matched)
    missing_sorted = sorted(missing)

    suggestions = generate_suggestions(
        missing_sorted, resume_text, skill_coverage, text_similarity
    )

    return AnalysisResult(
        resume_score=resume_score,
        matching_percentage=matching_percentage,
        matched_skills=matched_sorted,
        missing_skills=missing_sorted,
        suggestions=suggestions,
        skill_coverage=round(skill_coverage * 100, 1),
        text_similarity=round(text_similarity * 100, 1),
    )
