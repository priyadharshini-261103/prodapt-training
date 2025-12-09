from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from assessments.views import (
    AssessmentMetricsView,
)
from django.urls import path
# from assessments.analytics_views import (
#     AssessmentOverallMetricsView,
#     QuestionAnalysisView,
#     SectionStatsView,
#     SkillHeatmapView,
#     CandidateClusteringView,
#     TrendComparisonsView
# )
from assessments.views import (  # make sure this file contains these classes
    CollegeList,
    SkillList,
    AssessmentList,
    CandidateList,
)
urlpatterns = [
    path('colleges/', CollegeList.as_view(), name='college-list'),
    path('skills/', SkillList.as_view(), name='skill-list'),
    path('assessments/', AssessmentList.as_view(), name='assessment-list'),
    path('candidates/', CandidateList.as_view(), name='candidate-list'),
    path('assessments/<int:assessment_id>/metrics/', AssessmentMetricsView.as_view(), name='assessment-metrics')


    # path('assessments/<int:assessment_id>/overall', AssessmentOverallMetricsView.as_view(), name='assessment-overall-metrics'),
    # path('questions/<int:question_id>/analysis', QuestionAnalysisView.as_view(), name='question-analysis'),
    # path('assessments/<int:assessment_id>/sections', SectionStatsView.as_view(), name='section-stats'),
    # path('assessments/<int:assessment_id>/skills/heatmap', SkillHeatmapView.as_view(), name='skill-heatmap'),
    # path('candidates/clusters', CandidateClusteringView.as_view(), name='candidate-clustering'),
    # path('trends', TrendComparisonsView.as_view(), name='trend-comparisons'),
]
