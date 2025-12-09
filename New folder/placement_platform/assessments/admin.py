from django.contrib import admin
from .models import (
    College, Candidate, Skill, Assessment, Section,
    Question, CandidateAnswer, CandidateSkillProfile,
    AssessmentMetric, CandidateAttempt
)

@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'state', 'country', 'created_at')
    search_fields = ('name', 'city', 'state', 'country')
    ordering = ('name',)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    search_fields = ('name', 'category')
    ordering = ('name',)


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_time', 'end_time', 'duration_minutes', 'created_at')
    search_fields = ('name',)
    ordering = ('-start_time',)


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('name', 'assessment', 'order', 'duration_minutes', 'created_at')
    search_fields = ('name', 'assessment__name')
    list_filter = ('assessment',)
    ordering = ('assessment', 'order')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text_summary', 'section', 'question_type', 'difficulty', 'order', 'max_score', 'created_at')
    search_fields = ('text', 'section__name')
    list_filter = ('question_type', 'difficulty', 'section__assessment')
    ordering = ('section', 'order')
    readonly_fields = ('created_at',)

    def text_summary(self, obj):
        return (obj.text[:75] + '...') if len(obj.text) > 75 else obj.text
    text_summary.short_description = 'Question Text'


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'college', 'branch', 'batch_year')
    search_fields = ('first_name', 'last_name', 'email', 'college__name')
    list_filter = ('college', 'branch', 'batch_year')
    ordering = ('last_name', 'first_name')
    autocomplete_fields = ['college']


@admin.register(CandidateAnswer)
class CandidateAnswerAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'question_summary', 'score', 'time_taken_seconds', 'is_correct', 'submitted_at')
    search_fields = ('candidate__first_name', 'candidate__last_name', 'question__text')
    list_filter = ('is_correct',)
    ordering = ('-submitted_at',)

    def question_summary(self, obj):
        return (obj.question.text[:75] + '...') if len(obj.question.text) > 75 else obj.question.text
    question_summary.short_description = 'Question'


@admin.register(CandidateSkillProfile)
class CandidateSkillProfileAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'skill', 'score', 'percentile', 'last_updated')
    search_fields = ('candidate__first_name', 'candidate__last_name', 'skill__name')
    ordering = ('-last_updated',)


@admin.register(AssessmentMetric)
class AssessmentMetricAdmin(admin.ModelAdmin):
    list_display = ('assessment', 'total_candidates', 'pass_count', 'fail_count', 'average_score', 'highest_score', 'lowest_score', 'score_std_dev', 'time_avg_seconds', 'created_at')
    search_fields = ('assessment__name',)
    ordering = ('-created_at',)


@admin.register(CandidateAttempt)
class CandidateAttemptAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'assessment', 'attempt_number', 'start_time', 'end_time', 'total_score', 'passed', 'created_at')
    search_fields = ('candidate__first_name', 'candidate__last_name', 'assessment__name')
    list_filter = ('passed',)
    ordering = ('-start_time',)
    autocomplete_fields = ['candidate', 'assessment']
