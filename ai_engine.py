"""
TF-IDF vectorization and cosine similarity for resume-job matching.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .preprocess import preprocess_text


def compute_match_score(job_text: str, resume_text: str) -> float:
    """
    Compute match score between job description and resume text using TF-IDF and cosine similarity.
    job_text: raw job description (will be preprocessed).
    resume_text: raw resume text (will be preprocessed).
    Returns float in [0, 1].
    """
    job_clean = preprocess_text(job_text)
    resume_clean = preprocess_text(resume_text)
    if not job_clean or not resume_clean:
        return 0.0
    vectorizer = TfidfVectorizer()
    try:
        vectors = vectorizer.fit_transform([job_clean, resume_clean])
    except Exception:
        return 0.0
    sim = cosine_similarity(vectors[0:1], vectors[1:2])
    score = float(sim[0][0])
    return max(0.0, min(1.0, score))


def detect_missing_skills(required_skills: list, resume_text: str) -> list:
    """
    Compare required skills (list of strings) with resume text.
    Returns list of required skills that are missing (not found in resume).
    Uses word-boundary-style matching so "Python" matches "Python 3" or "Python,".
    """
    if not required_skills:
        return []
    resume_lower = (resume_text or "").lower()
    missing = []
    for skill in required_skills:
        skill_clean = skill.strip()
        if not skill_clean:
            continue
        sk = skill_clean.lower()
        # Exact substring is enough; also allow as whole word (e.g. "python" in "python 3")
        if sk in resume_lower:
            continue
        # Optional: treat multi-word skill as "all words present" (e.g. "REST API")
        if " " in sk:
            if all(word in resume_lower for word in sk.split()):
                continue
        missing.append(skill_clean)
    return missing
