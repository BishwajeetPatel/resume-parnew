"""
scorer.py — NLP similarity + rule-based scoring for resume ranking.

Method (see README.md "Approach" section for the full writeup):

  final_score = 0.5 * semantic_similarity   (TF-IDF + cosine similarity, JD vs resume)
              + 0.3 * skill_overlap         (skills in resume that JD also asks for)
              + 0.1 * experience_fit        (candidate years vs JD-required years)
              + 0.1 * education_fit         (candidate degree level vs JD-required level)

All four sub-scores are normalized to 0-100 before weighting, so the final
score is also 0-100.
"""

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.parser import extract_education, extract_experience_years, extract_skills

WEIGHTS = {
    "semantic": 0.5,
    "skills": 0.3,
    "experience": 0.1,
    "education": 0.1,
}


def compute_semantic_similarity(jd_text: str, resume_texts: list) -> list:
    """
    TF-IDF vectorize the JD + all resumes together, then compute cosine
    similarity of each resume vector against the JD vector.

    Why TF-IDF instead of a transformer embedding model (e.g. Sentence-BERT)?
    It requires no model download / GPU / API key, runs in milliseconds, and
    is fully deterministic — important for a 24-hour, reviewer-run submission.
    See README.md tradeoffs for what a v2 with real embeddings would add.
    """
    corpus = [jd_text] + resume_texts
    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000, ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(corpus)

    jd_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]

    similarities = cosine_similarity(jd_vector, resume_vectors)[0]
    return [round(float(s) * 100, 2) for s in similarities]


def extract_jd_requirements(jd_text: str) -> dict:
    """Pull the skills, minimum years, and minimum education level the JD asks for."""
    required_skills = extract_skills(jd_text)

    years_matches = [int(m) for m in re.findall(r"(\d+)\+?\s*years?", jd_text, re.IGNORECASE)]
    required_years = max(years_matches) if years_matches else 0

    required_education = extract_education(jd_text)

    return {
        "skills": required_skills,
        "years": required_years,
        "education_level": required_education["level"],
    }


def score_skill_overlap(candidate_skills: list, required_skills: list) -> tuple:
    """Return (score 0-100, matching skills, missing skills)."""
    if not required_skills:
        return 100.0, candidate_skills, []

    candidate_set = set(candidate_skills)
    required_set = set(required_skills)

    matching = sorted(candidate_set & required_set)
    missing = sorted(required_set - candidate_set)

    score = (len(matching) / len(required_set)) * 100
    return round(score, 2), matching, missing


def score_experience_fit(candidate_years: float, required_years: float) -> float:
    if required_years <= 0:
        return 100.0
    if candidate_years >= required_years:
        return 100.0
    ratio = candidate_years / required_years
    return round(max(ratio, 0) * 100, 2)


def score_education_fit(candidate_level: int, required_level: int) -> float:
    if required_level <= 0:
        return 100.0
    if candidate_level >= required_level:
        return 100.0
    if candidate_level == required_level - 1:
        return 70.0
    return 40.0


def build_reasoning(candidate: dict, matching_skills: list, missing_skills: list,
                     required_years: float, required_level: int) -> str:
    """A short, human-readable justification for the score — not another LLM call,
    just a template filled in from the numbers we already computed."""
    parts = []

    if matching_skills:
        shown = ", ".join(matching_skills[:6])
        extra = f" (+{len(matching_skills) - 6} more)" if len(matching_skills) > 6 else ""
        parts.append(f"Matches {len(matching_skills)} required skill(s): {shown}{extra}.")
    else:
        parts.append("No direct overlap with the JD's required skills.")

    if missing_skills:
        shown = ", ".join(missing_skills[:5])
        parts.append(f"Missing: {shown}.")

    years = candidate["experience_years"]
    if required_years > 0:
        if years >= required_years:
            parts.append(f"Meets the {required_years}+ year experience requirement ({years} yrs found).")
        else:
            parts.append(f"Below the {required_years}+ year requirement ({years} yrs found).")

    edu_keyword = candidate["education"]["keyword"]
    if edu_keyword:
        parts.append(f"Education: {edu_keyword}.")
    elif required_level > 0:
        parts.append("No clear education match found in resume.")

    return " ".join(parts)


def rank_candidates(jd_text: str, parsed_resumes: list) -> list:
    """
    Take the JD text and a list of parsed resume dicts (from parser.parse_resume),
    return the same resumes annotated with scores, sorted best-first.
    """
    requirements = extract_jd_requirements(jd_text)

    resume_texts = [r["raw_text"] for r in parsed_resumes]
    semantic_scores = compute_semantic_similarity(jd_text, resume_texts)

    results = []
    for candidate, semantic_score in zip(parsed_resumes, semantic_scores):
        skill_score, matching, missing = score_skill_overlap(
            candidate["skills"], requirements["skills"]
        )
        experience_score = score_experience_fit(candidate["experience_years"], requirements["years"])
        education_score = score_education_fit(
            candidate["education"]["level"], requirements["education_level"]
        )

        final_score = (
            WEIGHTS["semantic"] * semantic_score
            + WEIGHTS["skills"] * skill_score
            + WEIGHTS["experience"] * experience_score
            + WEIGHTS["education"] * education_score
        )

        reasoning = build_reasoning(
            candidate, matching, missing, requirements["years"], requirements["education_level"]
        )

        results.append({
            "name": candidate["name"],
            "filename": candidate["filename"],
            "email": candidate["email"],
            "phone": candidate["phone"],
            "final_score": round(final_score, 2),
            "semantic_score": semantic_score,
            "skill_score": skill_score,
            "experience_score": experience_score,
            "education_score": education_score,
            "matching_skills": matching,
            "missing_skills": missing,
            "experience_years": candidate["experience_years"],
            "education": candidate["education"]["keyword"],
            "reasoning": reasoning,
        })

    results.sort(key=lambda r: r["final_score"], reverse=True)
    for i, r in enumerate(results, start=1):
        r["rank"] = i

    return results, requirements
