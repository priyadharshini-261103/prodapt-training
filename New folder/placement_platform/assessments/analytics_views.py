from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.exceptions import ValidationError, NotFound

from .services.analytics import (
    overall_metrics_for_assessment,
    question_analysis,
    section_stats_for_assessment,
    skill_heatmap_for_assessment,
    candidate_clustering_from_heatmap,
    trend_comparisons
)


class AssessmentOverallMetricsView(APIView):
    # permission_classes = [permissions.IsAuthenticated]

    def get(self, request, assessment_id: int):
        """
        GET /api/analytics/assessments/{assessment_id}/overall
        Returns overall metrics for a given assessment.
        """
        data = overall_metrics_for_assessment(assessment_id)
        if not data:
            raise NotFound(detail="Assessment not found.")
        return Response(data)


class QuestionAnalysisView(APIView):
    # permission_classes = [permissions.IsAuthenticated]

    def get(self, request, question_id: int):
        """
        GET /api/analytics/questions/{question_id}/analysis
        Returns question-level analysis.
        """
        try:
            data = question_analysis(question_id)
        except Exception:
            raise NotFound(detail="Question not found or processing error.")
        return Response(data)


class SectionStatsView(APIView):
    # permission_classes = [permissions.IsAuthenticated]

    def get(self, request, assessment_id: int):
        """
        GET /api/analytics/assessments/{assessment_id}/sections
        Returns section-level stats for an assessment.
        """
        try:
            data = section_stats_for_assessment(assessment_id)
        except Exception:
            raise NotFound(detail="Assessment not found or processing error.")
        return Response(data)


class SkillHeatmapView(APIView):
    # permission_classes = [permissions.IsAuthenticated]

    def get(self, request, assessment_id: int):
        """
        GET /api/analytics/assessments/{assessment_id}/skills/heatmap
        Returns skill gap heatmap data.
        """
        try:
            data = skill_heatmap_for_assessment(assessment_id)
        except Exception:
            raise NotFound(detail="Assessment not found or processing error.")
        return Response(data)


class CandidateClusteringView(APIView):
    # permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """
        POST /api/analytics/candidates/clusters
        {
          "heatmap": { ... },
          "method": "kmeans"|"hierarchical",
          "n_clusters": 3
        }
        Performs candidate clustering on provided heatmap.
        """
        heatmap = request.data.get("heatmap")
        if not heatmap:
            raise ValidationError({"heatmap": "This field is required."})

        method = request.data.get("method", "kmeans")
        if method not in ("kmeans", "hierarchical"):
            raise ValidationError({"method": "Allowed values: 'kmeans', 'hierarchical'."})

        try:
            n_clusters = int(request.data.get("n_clusters", 3))
            if n_clusters < 1:
                raise ValidationError({"n_clusters": "Must be a positive integer."})
        except (ValueError, TypeError):
            raise ValidationError({"n_clusters": "Must be a positive integer."})

        result = candidate_clustering_from_heatmap(heatmap, method=method, n_clusters=n_clusters)
        return Response(result)


class TrendComparisonsView(APIView):
    # permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """
        GET /api/analytics/trends?assessment_ids=1,2,3&college_ids=5,7
        Returns trend comparisons across assessments and colleges.
        """
        assessment_ids = request.query_params.get('assessment_ids')
        college_ids = request.query_params.get('college_ids')

        def parse_ids(param: str) -> list[int] | None:
            if param:
                try:
                    return [int(x) for x in param.split(',') if x.strip().isdigit()]
                except Exception:
                    return None
            return None

        a_ids = parse_ids(assessment_ids)
        c_ids = parse_ids(college_ids)

        data = trend_comparisons(assessment_ids=a_ids, college_ids=c_ids)
        return Response(data)
