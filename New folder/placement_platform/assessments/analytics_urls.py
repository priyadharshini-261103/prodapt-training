from django.urls import path
from assessments.analytics_views import (
    AssessmentOverallMetricsView,
    QuestionAnalysisView,
    SectionStatsView,
    SkillHeatmapView,
    CandidateClusteringView,
    TrendComparisonsView,
    
)
from assessments.views import (
    AssessmentMetricsView,
)

urlpatterns = [
    path(
        'assessments/<int:assessment_id>/overall',
        AssessmentOverallMetricsView.as_view(),
        name='assessment-overall-metrics'
    ),
      path('assessments/<int:assessment_id>/metrics/', AssessmentMetricsView.as_view(), name='assessment-metrics'),
    path(
        'questions/<int:question_id>/analysis',
        QuestionAnalysisView.as_view(),
        name='question-analysis'
    ),
    path(
        'assessments/<int:assessment_id>/sections',
        SectionStatsView.as_view(),
        name='section-stats'
    ),
    path(
        'assessments/<int:assessment_id>/skills/heatmap',
        SkillHeatmapView.as_view(),
        name='skill-heatmap'
    ),
    path(
        'candidates/clusters',
        CandidateClusteringView.as_view(),
        name='candidate-clustering'
    ),
    path(
        'trends',
        TrendComparisonsView.as_view(),
        name='trend-comparisons'
    ),
]

"""
Sample requests for quick testing:

1) Overall metrics
GET /api/analytics/assessments/12/overall

2) Question analysis
GET /api/analytics/questions/101/analysis

3) Section stats
GET /api/analytics/assessments/12/sections

4) Skill heatmap
GET /api/analytics/assessments/12/skills/heatmap

5) Candidate clustering (POST the heatmap you received above)
POST /api/analytics/candidates/clusters
{
  "heatmap": {
    "assessment_id": 12,
    "candidates": [4,7,9],
    "skills": [2,5],
    "matrix": [[0.6,0.2],[0.9,0.4],[0.1,0.0]]
  },
  "method": "kmeans",
  "n_clusters": 2
}

6) Trends
GET /api/analytics/trends?assessment_ids=12,17&college_ids=3,5
"""
