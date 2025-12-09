from rest_framework import viewsets, status, generics, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.db.models import Avg

from .models import (
    Candidate, College, Skill, Assessment, Section, Question,
    CandidateAnswer, CandidateSkillProfile, AssessmentMetric, CandidateAttempt
)
from .serializers import (
    CandidateSerializer, CollegeSerializer, SkillSerializer,
    AssessmentSerializer, SectionSerializer, QuestionSerializer,
    CandidateAnswerSerializer, CandidateSkillProfileSerializer, AssessmentMetricSerializer,
    CandidateAttemptSerializer
)
from assessments.services.analytics import overall_metrics_for_assessment


# Explicit ListAPIView classes to match urls.py explicit references

class CollegeList(generics.ListAPIView):
    queryset = College.objects.all()
    serializer_class = CollegeSerializer
    # permission_classes = [IsAuthenticated]


class SkillList(generics.ListAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    # permission_classes = [IsAuthenticated]


class AssessmentList(generics.ListAPIView):
    queryset = Assessment.objects.prefetch_related('sections').all()
    serializer_class = AssessmentSerializer
    # permission_classes = [IsAuthenticated]


class CandidateList(generics.ListAPIView):
    serializer_class = CandidateSerializer
    # permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['first_name', 'last_name', 'email']
    ordering_fields = ['batch_year', 'first_name']

    def get_queryset(self):
        queryset = Candidate.objects.select_related('college').all()
        college_id = self.request.query_params.get('college')
        batch_year = self.request.query_params.get('batch_year')
        if college_id:
            queryset = queryset.filter(college_id=college_id)
        if batch_year:
            queryset = queryset.filter(batch_year=batch_year)
        return queryset


# Your existing ModelViewSets - full CRUD APIs

class AssessmentMetricsView(APIView):
    """
    Returns overall metrics for a given assessment.
    GET /api/assessments/{assessment_id}/metrics/
    """
    def get(self, request, assessment_id):
        data = overall_metrics_for_assessment(assessment_id)
        return Response(data)


class CollegeViewSet(viewsets.ModelViewSet):
    queryset = College.objects.all()
    serializer_class = CollegeSerializer
    filterset_fields = ['name', 'city', 'state', 'country']
    # permission_classes = [IsAuthenticated]


class SkillViewSet(viewsets.ModelViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    filterset_fields = ['name', 'category']
    # permission_classes = [IsAuthenticated]


class CandidateViewSet(viewsets.ModelViewSet):
    queryset = Candidate.objects.all()
    serializer_class = CandidateSerializer
    filterset_fields = ['college', 'branch', 'batch_year']
    # permission_classes = [IsAuthenticated]


# class AssessmentViewSet(viewsets.ModelViewSet):
#     queryset = Assessment.objects.all()
#     serializer_class = AssessmentSerializer
#     filterset_fields = ['start_time', 'end_time']
#     # permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['get'])
    def metrics(self, request, pk=None):
        """
        Returns assessment metric details.
        GET /api/assessments/{pk}/metrics/
        """
        assessment = self.get_object()
        metric = getattr(assessment, 'metrics', None)
        if metric:
            serializer = AssessmentMetricSerializer(metric)
            return Response(serializer.data)
        return Response({'detail': 'No metrics available'}, status=status.HTTP_404_NOT_FOUND)


class SectionViewSet(viewsets.ModelViewSet):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    filterset_fields = ['assessment', 'name']
    # permission_classes = [IsAuthenticated]


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    filterset_fields = ['section', 'question_type', 'difficulty']
    # permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """
        Returns question-level statistics.
        GET /api/questions/{pk}/stats/
        """
        question = self.get_object()
        answers = question.candidate_answers.all()
        total_attempts = answers.count()
        correct_count = answers.filter(is_correct=True).count()
        avg_score = answers.aggregate(avg_score=Avg('score'))['avg_score'] or 0
        data = {
            'total_attempts': total_attempts,
            'correct_count': correct_count,
            'accuracy_percent': (correct_count / total_attempts * 100) if total_attempts else 0,
            'average_score': avg_score
        }
        return Response(data)


class CandidateAnswerViewSet(viewsets.ModelViewSet):
    queryset = CandidateAnswer.objects.all()
    serializer_class = CandidateAnswerSerializer
    filterset_fields = ['candidate', 'question']
    # permission_classes = [IsAuthenticated]


class CandidateSkillProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CandidateSkillProfile.objects.all()
    serializer_class = CandidateSkillProfileSerializer
    filterset_fields = ['candidate', 'skill']
    # permission_classes = [IsAuthenticated]


class CandidateAttemptViewSet(viewsets.ModelViewSet):
    queryset = CandidateAttempt.objects.all()
    serializer_class = CandidateAttemptSerializer
    filterset_fields = ['candidate', 'assessment']
    # permission_classes = [IsAuthenticated]


class SkillGapReportView(APIView):
    """
    GET /api/skill-gap-report/?candidate=<id>&top_n=5
    Returns candidate's weakest skills.
    """
    # permission_classes = [IsAuthenticated]

    def get(self, request):
        candidate_id = request.query_params.get('candidate')
        top_n = int(request.query_params.get('top_n', 5))
        if not candidate_id:
            return Response({'error': 'candidate parameter required'}, status=400)
        profiles = CandidateSkillProfile.objects.filter(candidate_id=candidate_id).order_by('score')[:top_n]
        serializer = CandidateSkillProfileSerializer(profiles, many=True)
        return Response(serializer.data)
