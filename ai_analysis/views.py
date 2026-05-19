from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from maintain_resume.models import Resume

from .models import CandidateProfile
from .serializers import CandidateProfileSerializer


class AIAnalysisDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, resume_id):

        try:

            resume = Resume.objects.get(
                id=resume_id
            )

            profile = CandidateProfile.objects.get(
                resume_id=resume_id
            )

            serializer = CandidateProfileSerializer(
                profile
            )

            return Response(serializer.data)

        except CandidateProfile.DoesNotExist:

            return Response(
                {
                    "error": "AI analysis not found"
                },
                status=404
            )