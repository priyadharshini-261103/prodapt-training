from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from django.core.exceptions import ValidationError


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, null=False)
    updated_at = models.DateTimeField(auto_now=True, null=False)

    class Meta:
        abstract = True


class College(TimeStampedModel):
    name = models.CharField(max_length=255, unique=True, null=False, blank=False)
    address = models.TextField(null=False, blank=False, default="Address not provided")
    city = models.CharField(max_length=100, null=False, blank=False)
    state = models.CharField(max_length=100, null=False, blank=False)
    country = models.CharField(max_length=100, null=False, blank=False, default="India")

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('college-detail', args=[str(self.pk)])


class Candidate(TimeStampedModel):
    first_name = models.CharField(max_length=100, null=False, blank=False)
    last_name = models.CharField(max_length=100, null=False, blank=False)
    email = models.EmailField(unique=True, null=False, blank=False)
    college = models.ForeignKey(College, on_delete=models.PROTECT, null=False, related_name='candidates')
    branch = models.CharField(max_length=100, null=False, blank=False)
    batch_year = models.IntegerField(db_index=True, null=False)
    gender = models.CharField(max_length=50, null=False, blank=False, default="Not Specified")
    phone = models.CharField(max_length=20, null=False, blank=False, default="0000000000")

    class Meta:
        indexes = [models.Index(fields=['batch_year'])]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        return reverse('candidate-detail', args=[str(self.pk)])


class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True, null=False, blank=False)
    category = models.CharField(max_length=100, blank=True, null=False, default="General")
    description = models.TextField(blank=True, null=False, default="")

    def __str__(self):
        return self.name


class Assessment(TimeStampedModel):
    name = models.CharField(max_length=255, null=False, blank=False)
    description = models.TextField(blank=True, null=False, default="")
    start_time = models.DateTimeField(null=False)
    end_time = models.DateTimeField(null=False)
    duration_minutes = models.PositiveIntegerField(help_text="Total duration in minutes", null=False)

    def clean(self):
        if self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time.")

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('assessment-detail', args=[str(self.pk)])


class Section(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='sections', null=False)
    name = models.CharField(max_length=255, null=False, blank=False)
    description = models.TextField(blank=True, null=False, default="")
    order = models.PositiveIntegerField(default=1, null=False)
    duration_minutes = models.PositiveIntegerField(help_text="Section time limit in minutes", null=False)
    created_at = models.DateTimeField(auto_now_add=True, null=False)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.assessment.name} - {self.name}"


class Question(models.Model):
    QUESTION_TYPES = [
        ('MCQ', 'Multiple Choice'),
        ('CODE', 'Coding'),
        ('FTB', 'Fill in the Blank'),
        ('TEXT', 'Free Text'),
        ('LINKED', 'Linked/Dependency Question'),
    ]

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='questions', null=False)
    text = models.TextField(null=False, blank=False)
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, null=False, blank=False)
    difficulty = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], null=False, default=3)
    skill_tags = models.ManyToManyField(Skill, related_name='questions')
    max_score = models.FloatField(default=1.0, null=False)
    options = models.JSONField(default=list, blank=True, null=False, help_text="JSON list of options for MCQ")
    correct_answers = models.JSONField(default=list, blank=True, null=False, help_text="Correct answer(s) in JSON format")
    order = models.PositiveIntegerField(default=1, null=False)
    created_at = models.DateTimeField(auto_now_add=True, null=False)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.section.name} - Q{self.pk}"


class CandidateAnswer(models.Model):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='answers', null=False)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='candidate_answers', null=False)
    submitted_at = models.DateTimeField(auto_now_add=True, null=False)
    response = models.JSONField(default=dict, help_text="Candidate's response, supports multiple formats (MCQ, text, code, etc.)", null=False)
    score = models.FloatField(default=0.0, null=False)
    time_taken_seconds = models.FloatField(help_text="Time spent on this question", null=False, default=0)
    is_correct = models.BooleanField(null=False, default=False, help_text="Automatically set for objective questions")

    class Meta:
        unique_together = ('candidate', 'question')

    def __str__(self):
        return f"{self.candidate} - Q{self.question.pk}"


class CandidateSkillProfile(models.Model):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='skill_profiles', null=False)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='candidate_profiles', null=False)
    score = models.FloatField(default=0.0, null=False)
    percentile = models.FloatField(default=0.0, null=False)
    last_updated = models.DateTimeField(auto_now=True, null=False)

    class Meta:
        unique_together = ('candidate', 'skill')

    def __str__(self):
        return f"{self.candidate} - {self.skill.name}"


class AssessmentMetric(TimeStampedModel):
    assessment = models.OneToOneField(Assessment, on_delete=models.CASCADE, related_name='metrics', null=False)
    total_candidates = models.PositiveIntegerField(default=0, null=False)
    pass_count = models.PositiveIntegerField(default=0, null=False)
    fail_count = models.PositiveIntegerField(default=0, null=False)
    average_score = models.FloatField(default=0.0, null=False)
    highest_score = models.FloatField(default=0.0, null=False)
    lowest_score = models.FloatField(default=0.0, null=False)
    score_std_dev = models.FloatField(default=0.0, null=False)
    time_avg_seconds = models.FloatField(default=0.0, null=False)

    def __str__(self):
        return f"Metrics for {self.assessment.name}"


class CandidateAttempt(TimeStampedModel):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='attempts', null=False)
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='attempts', null=False)
    attempt_number = models.PositiveIntegerField(default=1, null=False)
    start_time = models.DateTimeField(null=False)
    end_time = models.DateTimeField(null=False)
    total_score = models.FloatField(default=0.0, null=False)
    passed = models.BooleanField(null=False, default=False)

    class Meta:
        unique_together = ('candidate', 'assessment', 'attempt_number')
        ordering = ['-attempt_number']

    def clean(self):
        if self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time.")

    def __str__(self):
        return f"{self.candidate} - {self.assessment.name} Attempt {self.attempt_number}"
