from django.core.management.base import BaseCommand
from datetime import datetime, timezone, timedelta
from assessments.models import (
    College, Skill, Assessment, Section, Candidate,
    CandidateSkillProfile, Question, CandidateAttempt,
    CandidateAnswer, AssessmentMetric,
)
import random
from django.db import models



class Command(BaseCommand):
    help = 'Seed database with complete, realistic test data for assessments and analytics'

    def handle(self, *args, **kwargs):
        self.stdout.write("Starting database seeding...")

        # 1. Seed Colleges
        colleges_data = [
            {'name': 'Tech University', 'address': '123 Tech St', 'city': 'Tech City', 'state': 'Tech State', 'country': 'India'},
            {'name': 'Global Institute of Engineering', 'address': '456 Global Ave', 'city': 'Global City', 'state': 'Global State', 'country': 'India'},
            {'name': 'National College of Science', 'address': '789 National Rd', 'city': 'National City', 'state': 'National State', 'country': 'India'},
        ]
        colleges = []
        for data in colleges_data:
            c, _ = College.objects.get_or_create(
                name=data['name'],
                defaults={
                    'address': data['address'],
                    'city': data['city'],
                    'state': data['state'],
                    'country': data['country'],
                }
            )
            colleges.append(c)
        self.stdout.write(f"Seeded {len(colleges)} colleges.")

        # 2. Seed Skills
        skill_names = [
            ('Python', 'Programming', 'Python language proficiency'),
            ('Data Structures', 'Computer Science', 'Knowledge of data structures'),
            ('SQL', 'Database', 'SQL querying skills'),
            ('Aptitude', 'General', 'Mathematical and logical aptitude'),
            ('Communication', 'Soft Skill', 'Verbal and written communication'),
        ]
        skills = []
        for name, category, description in skill_names:
            s, _ = Skill.objects.get_or_create(
                name=name,
                defaults={
                    'category': category,
                    'description': description,
                }
            )
            skills.append(s)
        self.stdout.write(f"Seeded {len(skills)} skills.")

        # 3. Seed Assessments and Sections
        assessments_data = [
            {
                'name': 'Aptitude + Tech Round Aug',
                'description': 'Combined aptitude and technical assessment',
                'start_time': datetime(2025, 8, 1, 10, 0, 0, tzinfo=timezone.utc),
                'end_time': datetime(2025, 8, 1, 12, 0, 0, tzinfo=timezone.utc),
                'duration_minutes': 120,
                'sections': [
                    {'name': 'Aptitude', 'duration': 40},
                    {'name': 'Programming', 'duration': 50},
                    {'name': 'SQL', 'duration': 30}
                ],
            },
            {
                'name': 'Technical Round Sep',
                'description': 'Focused technical assessment',
                'start_time': datetime(2025, 9, 5, 10, 0, 0, tzinfo=timezone.utc),
                'end_time': datetime(2025, 9, 5, 12, 0, 0, tzinfo=timezone.utc),
                'duration_minutes': 120,
                'sections': [
                    {'name': 'Programming', 'duration': 70},
                    {'name': 'Communication', 'duration': 50},
                ],
            },
        ]
        assessments = []
        for a_data in assessments_data:
            a, _ = Assessment.objects.get_or_create(
                name=a_data['name'],
                defaults={
                    'description': a_data['description'],
                    'start_time': a_data['start_time'],
                    'end_time': a_data['end_time'],
                    'duration_minutes': a_data['duration_minutes'],
                }
            )
            for idx, sec_data in enumerate(a_data['sections'], start=1):
                Section.objects.get_or_create(
                    assessment=a,
                    name=sec_data['name'],
                    defaults={
                        'duration_minutes': sec_data['duration'],
                        'order': idx,
                        'description': f"Section covering {sec_data['name']}",
                    }
                )
            assessments.append(a)
        self.stdout.write(f"Seeded {len(assessments)} assessments and their sections.")

        # 4. Seed Questions for each Section with skill tags
        question_types = ['MCQ', 'CODE', 'FTB', 'TEXT']
        questions = []
        for assessment in assessments:
            for section in assessment.sections.all():
                for i in range(1, 6):
                    q, _ = Question.objects.get_or_create(
                        section=section,
                        text=f"Sample question {i} for {section.name}",
                        defaults={
                            'question_type': random.choice(question_types),
                            'difficulty': random.randint(2, 4),
                            'max_score': 5.0,
                            'options': ['A', 'B', 'C', 'D'],  
                            'correct_answers': ['A'],
                            'order': i,
                        }
                    )
                    # Assign 2 random skills from skills for realistic tagging
                    selected_skills = random.sample(skills, 2)
                    q.skill_tags.set(selected_skills)
                    questions.append(q)
        self.stdout.write(f"Seeded {len(questions)} questions.")

        # 5. Seed Candidates with realistic diverse data
        candidates_data = [
            {'first_name': 'Alice', 'last_name': 'Johnson', 'email': 'alice.johnson@example.com', 'college': colleges[0], 'branch': 'Computer Science', 'batch_year': 2025, 'gender': 'Female', 'phone': '9876543210'},
            {'first_name': 'Rahul', 'last_name': 'Mehta', 'email': 'rahul.mehta@example.com', 'college': colleges[1], 'branch': 'Electrical', 'batch_year': 2025, 'gender': 'Male', 'phone': '9123456780'},
            {'first_name': 'Priya', 'last_name': 'Verma', 'email': 'priya.verma@example.com', 'college': colleges[0], 'branch': 'Information Technology', 'batch_year': 2024, 'gender': 'Female', 'phone': '9988776655'},
            {'first_name': 'Chen', 'last_name': 'Wei', 'email': 'chen.wei@example.com', 'college': colleges[1], 'branch': 'Mechanical', 'batch_year': 2025, 'gender': 'Male', 'phone': '9191919191'},
            {'first_name': 'Diego', 'last_name': 'Lopez', 'email': 'diego.lopez@example.com', 'college': colleges[2], 'branch': 'Civil', 'batch_year': 2025, 'gender': 'Male', 'phone': '9334455667'},
        ]
        candidates = []
        for c_data in candidates_data:
            c, _ = Candidate.objects.get_or_create(
                email=c_data['email'],
                defaults={
                    'first_name': c_data['first_name'],
                    'last_name': c_data['last_name'],
                    'college': c_data['college'],
                    'branch': c_data['branch'],
                    'batch_year': c_data['batch_year'],
                    'gender': c_data['gender'],
                    'phone': c_data['phone'],
                }
            )
            candidates.append(c)
        self.stdout.write(f"Seeded {len(candidates)} candidates.")

        # 6. Seed CandidateSkillProfiles with realistic scores and percentiles
        for candidate in candidates:
            for skill in skills:
                score = random.uniform(40, 95)
                percentile = random.uniform(10, 90)
                CandidateSkillProfile.objects.get_or_create(
                    candidate=candidate,
                    skill=skill,
                    defaults={
                        'score': round(score, 2),
                        'percentile': round(percentile, 2),
                    }
                )
        self.stdout.write("Seeded candidate skill profiles.")

        # 7. Seed CandidateAttempts and CandidateAnswers with realistic data
        for candidate in candidates:
            for assessment in assessments:
                attempt_number = 1
                start_time = assessment.start_time - timedelta(minutes=random.randint(5, 30))
                end_time = assessment.start_time + timedelta(minutes=assessment.duration_minutes - random.randint(0, 20))
                attempt, _ = CandidateAttempt.objects.get_or_create(
                    candidate=candidate,
                    assessment=assessment,
                    attempt_number=attempt_number,
                    defaults={
                        'start_time': start_time,
                        'end_time': end_time,
                        'total_score': 0,
                        'passed': False,
                    }
                )

                total_score = 0
                for section in assessment.sections.all():
                    for question in section.questions.all():
                        score = round(random.uniform(0, question.max_score), 2)
                        total_score += score
                        CandidateAnswer.objects.get_or_create(
                            candidate=candidate,
                            question=question,
                            defaults={
                                'response': {'answer': 'A'},
                                'score': score,
                                'time_taken_seconds': random.randint(10, 80),
                                'is_correct': score >= (question.max_score * 0.6),
                            }
                        )
                attempt.total_score = round(total_score, 2)
                passing_score = assessment.duration_minutes * 0.3  # Pass if total score >= 30% of max possible
                attempt.passed = total_score >= passing_score
                attempt.save()
        self.stdout.write("Seeded candidate attempts and answers.")

        # 8. Seed AssessmentMetrics with aggregated values from attempts
        for assessment in assessments:
            attempts = CandidateAttempt.objects.filter(assessment=assessment)
            total_candidates = attempts.values('candidate').distinct().count()
            pass_count = attempts.filter(passed=True).count()
            fail_count = total_candidates - pass_count
            avg_score = attempts.aggregate(avg_score=models.Avg('total_score'))['avg_score'] or 0.0
            highest_score = attempts.aggregate(max_score=models.Max('total_score'))['max_score'] or 0.0
            lowest_score = attempts.aggregate(min_score=models.Min('total_score'))['min_score'] or 0.0
            scores = list(attempts.values_list('total_score', flat=True))
            score_stddev = round(0.0, 2)
            if len(scores) > 1:
                mean = sum(scores)/len(scores)
                variance = sum((x - mean) **2 for x in scores) / (len(scores) -1)
                score_stddev = round(variance ** 0.5, 2)

            AssessmentMetric.objects.update_or_create(
                assessment=assessment,
                defaults={
                    'total_candidates': total_candidates,
                    'pass_count': pass_count,
                    'fail_count': fail_count,
                    'average_score': round(avg_score, 2),
                    'highest_score': round(highest_score, 2),
                    'lowest_score': round(lowest_score, 2),
                    'score_std_dev': score_stddev,
                    'time_avg_seconds': 0,
                }
            )
        self.stdout.write("Seeded assessment metrics.")

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))
