from django.urls import path

from .views import AIAnalysisDetailView


urlpatterns = [

    path(
        "ai-analysis/<int:resume_id>/",
        AIAnalysisDetailView.as_view()
    ),

]