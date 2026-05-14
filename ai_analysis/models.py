from django.db import models
from django.utils import timezone

class AnalysisStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    DONE = "done", "Done"
    FAILED = "failed", "Failed"


class CandidateProfile(models.Model):

    resume = models.OneToOneField(
        "maintain_resume.Resume",
        on_delete=models.CASCADE,
        related_name="ai_profile"
    )

    raw_text = models.TextField(blank=True)

    skills_detected = models.JSONField(default=list)

    years_experience = models.IntegerField(
        null=True,
        blank=True
    )

    strengths = models.JSONField(default=list)

    weaknesses = models.JSONField(default=list)

    ai_summary = models.TextField(blank=True)

    fit_score = models.FloatField(
        null=True,
        blank=True
    )

    analysis_status = models.CharField(
        max_length=20,
        choices=AnalysisStatus.choices,
        default=AnalysisStatus.PENDING
    )

    error_message = models.TextField(blank=True)

    analyzed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def mark_done(self):
        self.analysis_status = AnalysisStatus.DONE
        self.analyzed_at = timezone.now()
        self.save()

    def mark_failed(self, error):
        self.analysis_status = AnalysisStatus.FAILED
        self.error_message = error
        self.save()