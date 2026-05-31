from django.conf import settings
from django.db import models
from candidates.models import Candidate
from jobs.models import Job


class ScreeningResult(models.Model):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    match_score = models.FloatField()
    missing_skills = models.TextField(blank=True)  # Comma-separated or JSON
    rank = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name='screening_results_created',
        on_delete=models.SET_NULL,
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name='screening_results_updated',
        on_delete=models.SET_NULL,
    )
    is_deleted = models.BooleanField(default=False)

    class Meta:
        ordering = ['-match_score', 'rank']
        unique_together = [['candidate', 'job']]

    def get_missing_skills_list(self):
        if not self.missing_skills:
            return []
        return [s.strip() for s in self.missing_skills.split(',') if s.strip()]
