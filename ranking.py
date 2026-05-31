"""
Ranking logic: run screening for a job vs multiple candidates and persist results.
"""
from jobs.models import Job
from candidates.models import Candidate
from .models import ScreeningResult
from .ai_engine import compute_match_score, detect_missing_skills
from .resume_parser import extract_resume_text


def _get_resume_text(candidate) -> str:
    """Get resume text, re-extracting from file if stored text is empty."""
    text = (candidate.resume_text or "").strip()
    if not text and candidate.resume_file:
        try:
            with candidate.resume_file.open('rb') as fh:
                raw = fh.read()
            from io import BytesIO
            text = extract_resume_text(BytesIO(raw), getattr(candidate.resume_file, 'name', '') or '')
            if text.strip():
                candidate.resume_text = text
                candidate.save(update_fields=['resume_text'])
        except Exception:
            pass
    return text or ""


def run_screening(job_id: int, candidate_ids: list = None) -> list:
    """
    Run TF-IDF screening for the given job and candidates.
    If candidate_ids is None, screen all candidates.
    Returns list of ScreeningResult for this job, ordered by match_score desc.
    """
    job = Job.objects.get(pk=job_id)
    job_text = f"{job.title} {job.description} {job.required_skills}"
    required_skills = job.get_skills_list()

    if candidate_ids is not None:
        candidates = Candidate.objects.filter(pk__in=candidate_ids, is_deleted=False, job_id=job_id)
    else:
        # Default: only candidates attached to this job and not deleted
        candidates = Candidate.objects.filter(job_id=job_id, is_deleted=False)

    results = []
    for candidate in candidates:
        resume_text = _get_resume_text(candidate)
        score = compute_match_score(job_text, resume_text)
        missing = detect_missing_skills(required_skills, resume_text)
        missing_str = ",".join(missing)

        result, _ = ScreeningResult.objects.update_or_create(
            candidate=candidate,
            job=job,
            defaults={
                'match_score': score,
                'missing_skills': missing_str,
            }
        )
        results.append(result)

    # Assign ranks by score descending
    sorted_results = sorted(results, key=lambda r: (-r.match_score, r.id))
    for rank, result in enumerate(sorted_results, start=1):
        result.rank = rank
        result.save(update_fields=['rank'])

    return sorted_results
