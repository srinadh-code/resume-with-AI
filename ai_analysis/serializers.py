from rest_framework import serializers
from .models import CandidateProfile


class CandidateProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = CandidateProfile

        fields = [
            "id",
            "skills_detected",
            "strengths",
            "weaknesses",
            "ai_summary",
            "fit_score",
            "raw_text",
            "analysis_status",
            "analyzed_at"
        ]