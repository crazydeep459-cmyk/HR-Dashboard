from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from jobs.models import Job
from candidates.models import Candidate
from .models import ScreeningResult
from .ranking import run_screening


@api_view(['POST'])
def run_screen(request):
    """
    Run screening for a job. Body: { "job_id": int, "candidate_ids": [int, ...] (optional) }.
    If candidate_ids omitted, all candidates are screened.
    """
    job_id = request.data.get('job_id')
    if job_id is None:
        return Response(
            {'error': 'job_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    try:
        job_id = int(job_id)
    except (TypeError, ValueError):
        return Response(
            {'error': 'job_id must be an integer'},
            status=status.HTTP_400_BAD_REQUEST
        )
    candidate_ids = request.data.get('candidate_ids')
    if candidate_ids is not None and not isinstance(candidate_ids, list):
        return Response(
            {'error': 'candidate_ids must be a list'},
            status=status.HTTP_400_BAD_REQUEST
        )
    if request.user.is_authenticated and not request.user.is_superuser:
        try:
            job = Job.objects.get(pk=job_id, is_deleted=False)
        except Job.DoesNotExist:
            return Response({'error': 'Job not found'}, status=status.HTTP_404_NOT_FOUND)
        if job.created_by_id != request.user.id:
            return Response(
                {'error': 'You can only run screening for jobs you created.'},
                status=status.HTTP_403_FORBIDDEN
            )
        if candidate_ids:
            allowed = set(Candidate.objects.filter(pk__in=candidate_ids, created_by=request.user, is_deleted=False).values_list('pk', flat=True))
            if len(allowed) != len(candidate_ids):
                return Response(
                    {'error': 'Some candidate IDs are invalid or not created by you.'},
                    status=status.HTTP_403_FORBIDDEN
                )
    try:
        results = run_screening(job_id, candidate_ids)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    out = [
        {
            'candidate_id': r.candidate_id,
            'candidate_name': r.candidate.name,
            'job_id': r.job_id,
            'match_score': round(r.match_score * 100, 2),
            'missing_skills': r.get_missing_skills_list(),
            'rank': r.rank,
        }
        for r in results
    ]
    return Response({'results': out})


@api_view(['GET'])
def get_results(request):
    """
    Dashboard data: top candidates, full ranking, skill gaps.
    Query params: job_id (optional). If provided, filter by job; else latest job or all.
    """
    job_id = request.query_params.get('job_id')
    if job_id:
        try:
            job_id = int(job_id)
        except (TypeError, ValueError):
            job_id = None

    qs = ScreeningResult.objects.filter(is_deleted=False)
    if request.user.is_authenticated and not request.user.is_superuser:
        qs = qs.filter(job__created_by=request.user)
    if job_id:
        qs = qs.filter(job_id=job_id)
    if not job_id:
        qs = qs.order_by('job_id', '-match_score')

    # Build ranking list (by job then by rank)
    ranking = []
    seen_jobs = set()
    for r in qs.select_related('candidate', 'job'):
        if r.job_id not in seen_jobs:
            seen_jobs.add(r.job_id)
        ranking.append({
            'rank': r.rank,
            'candidate_id': r.candidate_id,
            'candidate_name': r.candidate.name,
            'job_id': r.job_id,
            'job_title': r.job.title,
            'match_score': round(r.match_score * 100, 2),
        })

    # Top 5 per job (or global top 5 if single job)
    top_candidates = []
    by_job = {}
    for r in qs.select_related('candidate', 'job'):
        if r.job_id not in by_job:
            by_job[r.job_id] = []
        if len(by_job[r.job_id]) < 5:
            by_job[r.job_id].append({
                'rank': r.rank,
                'candidate_name': r.candidate.name,
                'candidate_id': r.candidate_id,
                'match_score': round(r.match_score * 100, 2),
            })
    for jid, tops in by_job.items():
        top_candidates.append({'job_id': jid, 'top_5': tops})

    # Skill gaps: list of { candidate_name, job_title, missing_skills }
    skill_gaps = []
    for r in qs.select_related('candidate', 'job'):
        missing = r.get_missing_skills_list()
        if missing:
            skill_gaps.append({
                'candidate_name': r.candidate.name,
                'candidate_id': r.candidate_id,
                'job_id': r.job_id,
                'job_title': r.job.title,
                'missing_skills': missing,
            })

    return Response({
        'top_candidates': top_candidates,
        'ranking': ranking,
        'skill_gaps': skill_gaps,
    })
