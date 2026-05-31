from django.db import models


class DemoRequest(models.Model):
    """Enterprise demo requests from the landing page contact form."""
    company_name = models.CharField(max_length=255)
    work_email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Demo Request'
        verbose_name_plural = 'Demo Requests'

    def __str__(self):
        return f"{self.company_name} ({self.work_email})"
