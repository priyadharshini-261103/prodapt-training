from rest_framework import serializers
from .models import (
    Candidate, College, Skill, Assessment, Section, Question,
    CandidateAnswer, CandidateSkillProfile, AssessmentMetric, CandidateAttempt
)


class CollegeSerializer(serializers.ModelSerializer):
    """
    Serializer for College entity.
    """
    class Meta:
        model = College
        fields = '__all__'


class SkillSerializer(serializers.ModelSerializer):
    """
    Serializer for Skill entity.
    """
    class Meta:
        model = Skill
        fields = '__all__'


class CandidateSerializer(serializers.ModelSerializer):
    """
    Serializer for Candidate entity with nested read-only college and write-only college_id.
    """
    college = CollegeSerializer(read_only=True)
    college_id = serializers.PrimaryKeyRelatedField(
        queryset=College.objects.all(), source='college', write_only=True
    )

    class Meta:
        model = Candidate
        fields = [
            'id', 'first_name', 'last_name', 'email', 'college', 'college_id',
            'branch', 'batch_year', 'gender', 'phone', 'created_at'
        ]
        read_only_fields = ['created_at']
class SectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Section
        fields = ['id', 'name', 'description', 'order', 'duration_minutes']

class AssessmentSerializer(serializers.ModelSerializer):
    sections = SectionSerializer(many=True, read_only=True)  # Add this nested field

    class Meta:
        model = Assessment
        fields = '__all__' 

class SectionSerializer(serializers.ModelSerializer):
    """
    Serializer for Section entity with nested read-only assessment and write-only assessment_id.
    """
    assessment = AssessmentSerializer(read_only=True)
    assessment_id = serializers.PrimaryKeyRelatedField(
        queryset=Assessment.objects.all(), source='assessment', write_only=True
    )

    class Meta:
        model = Section
        fields = ['id', 'name', 'description', 'order', 'duration_minutes', 'assessment', 'assessment_id']


class QuestionSerializer(serializers.ModelSerializer):
    """
    Serializer for Question entity with nested section and skill tags read-only,
    and write-only foreign key ids for creation/updating.
    """
    section = SectionSerializer(read_only=True)
    section_id = serializers.PrimaryKeyRelatedField(
        queryset=Section.objects.all(), source='section', write_only=True
    )
    skill_tags = SkillSerializer(many=True, read_only=True)
    skill_tag_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Skill.objects.all(), source='skill_tags', write_only=True
    )

    class Meta:
        model = Question
        fields = [
            'id', 'text', 'question_type', 'difficulty', 'max_score', 'options', 'correct_answers',
            'order', 'section', 'section_id', 'skill_tags', 'skill_tag_ids'
        ]


class CandidateAnswerSerializer(serializers.ModelSerializer):
    """
    Serializer for recording Candidate answers, with nested candidate and question read-only
    and write-only ids for creation.
    Includes validation for score within max score of question.
    """
    candidate = CandidateSerializer(read_only=True)
    candidate_id = serializers.PrimaryKeyRelatedField(
        queryset=Candidate.objects.all(), source='candidate', write_only=True
    )
    question = QuestionSerializer(read_only=True)
    question_id = serializers.PrimaryKeyRelatedField(
        queryset=Question.objects.all(), source='question', write_only=True
    )

    class Meta:
        model = CandidateAnswer
        fields = ['id', 'candidate', 'candidate_id', 'question', 'question_id',
                  'response', 'score', 'time_taken_seconds', 'is_correct', 'submitted_at']

    def validate(self, data):
        question = data.get('question') or self.instance.question
        score = data.get('score')
        if score is not None:
            if score < 0:
                raise serializers.ValidationError("Score cannot be negative.")
            if question and score > question.max_score:
                raise serializers.ValidationError("Score cannot exceed question's max_score.")
        return data


class CandidateSkillProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for candidate skill proficiency profiles.
    """
    candidate = CandidateSerializer(read_only=True)
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = CandidateSkillProfile
        fields = ['id', 'candidate', 'skill', 'score', 'percentile', 'last_updated']


class AssessmentMetricSerializer(serializers.ModelSerializer):
    """
    Serializer for overall assessment metrics.
    """
    assessment = AssessmentSerializer(read_only=True)

    class Meta:
        model = AssessmentMetric
        fields = '__all__'


class CandidateAttemptSerializer(serializers.ModelSerializer):
    """
    Serializer for multiple candidate attempts per assessment.
    """
    candidate = CandidateSerializer(read_only=True)
    candidate_id = serializers.PrimaryKeyRelatedField(
        queryset=Candidate.objects.all(), source='candidate', write_only=True
    )
    assessment = AssessmentSerializer(read_only=True)
    assessment_id = serializers.PrimaryKeyRelatedField(
        queryset=Assessment.objects.all(), source='assessment', write_only=True
    )

    class Meta:
        model = CandidateAttempt
        fields = ['id', 'candidate', 'candidate_id', 'assessment', 'assessment_id',
                  'attempt_number', 'start_time', 'end_time', 'total_score', 'passed', 'created_at']
