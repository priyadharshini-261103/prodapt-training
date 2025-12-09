# services/analytics.py
# Modular analytics utilities for the placement assessment platform.
# These functions operate on Django ORM querysets and return JSON-serializable dicts.
# They are designed to be imported by DRF views or Celery jobs.
#
# Requirements (optional): numpy, pandas, scikit-learn
# The module degrades gracefully if these libraries are unavailable (clustering & heatmap use pure-Python fallbacks).


from __future__ import annotations
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Any

from django.db.models import Avg, Max, Min, Count, Q, Sum, QuerySet
from django.utils.timezone import now
from ..models import (
    Assessment, Section, Question,
    CandidateAnswer, CandidateAttempt
)


# --- Optional scientific stack imports (graceful fallback) ---
try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None  # type: ignore


try:
    from sklearn.cluster import KMeans, AgglomerativeClustering
    from sklearn.preprocessing import StandardScaler
except Exception:  # pragma: no cover
    KMeans = AgglomerativeClustering = StandardScaler = None  # type: ignore



# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _safe_div(num: float, den: float) -> float:
    return float(num) / float(den) if den else 0.0


def _pearson_corr(xs: List[float], ys: List[float]) -> float:
    """
    Minimal Pearson correlation (fallback if numpy is unavailable).
    Returns 0.0 if variance is zero or lists are empty.

    Example:
        _pearson_corr([1,2,3], [1,2,9]) -> ~0.866
    """
    n = len(xs)
    if n == 0 or len(ys) != n:
        return 0.0
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den_x = sum((x - mean_x) ** 2 for x in xs)
    den_y = sum((y - mean_y) ** 2 for y in ys)
    den = (den_x * den_y) ** 0.5
    return num / den if den else 0.0


def _np_corr(xs: List[float], ys: List[float]) -> float:
    if np is None or len(xs) == 0:
        return 0.0
    a = np.array(xs)
    b = np.array(ys)
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def _corr(xs: List[float], ys: List[float]) -> float:
    """Dispatch to numpy if available, else fallback."""
    if np is not None:
        return _np_corr(xs, ys)
    return _pearson_corr(xs, ys)



# ---------------------------------------------------------------------------
# 1) Overall Metrics
# ---------------------------------------------------------------------------


def overall_metrics_for_assessment(assessment_id: int) -> Dict[str, Any]:
    attempts_qs: QuerySet[CandidateAttempt] = CandidateAttempt.objects.filter(assessment_id=assessment_id)
    attempts_count = attempts_qs.count()
    total_candidates = attempts_qs.values('candidate_id').distinct().count()

    agg = attempts_qs.aggregate(
        avg_score=Avg('total_score'),
        highest=Max('total_score'),
        lowest=Min('total_score'),
        pass_count=Count('id', filter=Q(passed=True)),
    )
    pass_count = agg['pass_count'] or 0
    fail_count = attempts_count - pass_count

    # stddev (client-friendly): compute in Python to avoid DB-specific functions
    scores_list = list(attempts_qs.values_list('total_score', flat=True))
    stddev = None
    if np is not None and scores_list:
        stddev = float(np.std(np.array(scores_list), ddof=1)) if len(scores_list) > 1 else 0.0

    # Build scores dict: candidate_id -> total_score
    scores = {str(attempt.candidate_id): attempt.total_score for attempt in attempts_qs}

    return {
        "assessment_id": assessment_id,
        "total_candidates": total_candidates,
        "attempts": attempts_count,
        "pass_count": pass_count,
        "fail_count": fail_count,
        "pass_rate": round(_safe_div(pass_count, attempts_count) * 100, 2),
        "avg_score": float(agg['avg_score'] or 0.0),
        "highest_score": float(agg['highest'] or 0.0),
        "lowest_score": float(agg['lowest'] or 0.0),
        "score_stddev": (round(stddev, 4) if stddev is not None else None),
        "last_updated": now().isoformat(),
        "scores": scores,  # <-- Add this
    }

# ---------------------------------------------------------------------------
# 2) Question-Level Analysis
# ---------------------------------------------------------------------------


def question_analysis(question_id: int) -> Dict[str, Any]:
    """
    Computes correctness %, distractor analysis (for MCQs), and difficulty alignment.

    Returns:
        {
          "question_id": int,
          "question_type": "MCQ"|"CODE"|...,
          "total_attempts": int,
          "correct_count": int,
          "accuracy_percent": float,
          "avg_score": float,
          "avg_time_seconds": float,
          "distractor_counts": {"A": 30, "B": 45, ...} or None,
          "difficulty": int (1-5),
          "difficulty_alignment": "easy|ok|hard" (observed vs intended)
        }

    Example (MCQ):
        {
          "question_id": 101,
          "question_type": "MCQ",
          "total_attempts": 150,
          "correct_count": 96,
          "accuracy_percent": 64.0,
          "avg_score": 0.78,
          "avg_time_seconds": 41.2,
          "distractor_counts": {"A": 18, "B": 21, "C": 12, "D": 3},
          "difficulty": 3,
          "difficulty_alignment": "ok"
        }
    """
    q = Question.objects.get(pk=question_id)
    ans_qs: QuerySet[CandidateAnswer] = q.candidate_answers.all()
    total = ans_qs.count()
    correct = ans_qs.filter(is_correct=True).count()
    agg = ans_qs.aggregate(avg_score=Avg('score'), avg_time=Avg('time_taken_seconds'))

    distractor_counts: Optional[Dict[str, int]] = None
    if q.question_type == 'MCQ':
        # Expecting response shape like {"answer": "A"} or {"answers": ["A","C"]}
        counts = Counter()
        for resp in ans_qs.values_list('response', flat=True):
            if not isinstance(resp, dict):
                continue
            if 'answer' in resp:
                counts[str(resp['answer'])] += 1
            elif 'answers' in resp and isinstance(resp['answers'], (list, tuple)):
                for a in resp['answers']:
                    counts[str(a)] += 1
        distractor_counts = dict(counts)

    # Difficulty alignment heuristic:
    # Lower observed accuracy should align with higher difficulty and vice versa.
    # Map difficulty 1..5 to target accuracy bands:
    #   1: >=80%, 2: 65-80, 3: 50-65, 4: 35-50, 5: <35
    acc = _safe_div(correct, total) * 100
    band = None
    if acc >= 80:
        band = 1
    elif acc >= 65:
        band = 2
    elif acc >= 50:
        band = 3
    elif acc >= 35:
        band = 4
    else:
        band = 5
    diff_alignment = "ok" if band == q.difficulty else ("easy" if band < q.difficulty else "hard")

    return {
        "question_id": q.id,
        "question_type": q.question_type,
        "total_attempts": total,
        "correct_count": correct,
        "accuracy_percent": round(acc, 2),
        "avg_score": float(agg['avg_score'] or 0.0),
        "avg_time_seconds": float(agg['avg_time'] or 0.0),
        "distractor_counts": distractor_counts,
        "difficulty": q.difficulty,
        "difficulty_alignment": diff_alignment,
    }



# ---------------------------------------------------------------------------
# 3) Section-Level Stats (time, accuracy correlation, drop-off)
# ---------------------------------------------------------------------------


def section_stats_for_assessment(assessment_id: int) -> Dict[str, Any]:
    """
    Computes per-section:
      - average time spent (sum of time on all questions / distinct candidates)
      - accuracy correlation (Pearson corr between per-answer time and correctness)
      - drop-off rate: 1 - (#completed candidates / #started candidates)
        where completed = answered all questions in section

    Returns:
        {
          "assessment_id": int,
          "sections": [
             {
               "section_id": int, "section_name": str,
               "avg_time_per_candidate_seconds": float,
               "accuracy_time_correlation": float (-1..1),
               "started_candidates": int,
               "completed_candidates": int,
               "dropoff_rate_percent": float
             }, ...
          ]
        }

    Example (Shape):
        {
          "assessment_id": 12,
          "sections": [
            {
              "section_id": 30,
              "section_name": "Aptitude",
              "avg_time_per_candidate_seconds": 312.4,
              "accuracy_time_correlation": -0.18,
              "started_candidates": 170,
              "completed_candidates": 150,
              "dropoff_rate_percent": 11.76
            }
          ]
        }
    """
    data = {"assessment_id": assessment_id, "sections": []}
    sections = Section.objects.filter(assessment_id=assessment_id).order_by('order')

    # Distinct candidates in assessment (based on any answer)
    assessment_answers = CandidateAnswer.objects.filter(question__section__assessment_id=assessment_id)

    for s in sections:
        s_answers = assessment_answers.filter(question__section_id=s.id)

        # avg time per candidate
        time_sum = s_answers.aggregate(total_time=Sum('time_taken_seconds'))['total_time'] or 0.0
        started_candidates = s_answers.values('candidate_id').distinct().count()
        avg_time_per_candidate = _safe_div(time_sum, started_candidates)

        # correlation between time and correctness (per answer)
        times = list(s_answers.values_list('time_taken_seconds', flat=True))
        corrects = [1.0 if c else 0.0 for c in s_answers.values_list('is_correct', flat=True)]
        corr = _corr(times, corrects) if times and corrects else 0.0

        # drop-off: completed if candidate answered all questions in the section
        total_questions = s.questions.count()
        if total_questions == 0:
            completed_candidates = started_candidates
        else:
            candidate_counts = (
                s_answers.values('candidate_id')
                .annotate(cnt=Count('id', distinct=True))
            )
            completed_candidates = sum(1 for row in candidate_counts if row['cnt'] >= total_questions)

        dropoff = (1 - _safe_div(completed_candidates, started_candidates)) * 100.0

        data["sections"].append({
            "section_id": s.id,
            "section_name": s.name,
            "avg_time_per_candidate_seconds": round(float(avg_time_per_candidate), 2),
            "accuracy_time_correlation": round(float(corr), 4),
            "started_candidates": int(started_candidates),
            "completed_candidates": int(completed_candidates),
            "dropoff_rate_percent": round(float(dropoff), 2),
        })

    return data



# ---------------------------------------------------------------------------
# 4) Skill Gap Heatmaps & Candidate Clustering
# ---------------------------------------------------------------------------


def skill_heatmap_for_assessment(assessment_id: int) -> Dict[str, Any]:
    """
    Builds a candidate x skill matrix of normalized scores based on answers in the assessment.

    Returns:
        {
          "assessment_id": int,
          "candidates": [candidate_id, ...],
          "skills": [skill_id, ...],
          "matrix": [[float, ...], ...]  # row per candidate, col per skill (0..1)
        }

    Notes:
      - Normalization per skill uses max_score observed in this assessment for that skill.
      - If numpy/pandas are available, they are used for speed; otherwise a pure-Python build is used.

    Example (Shape):
        {
          "assessment_id": 12,
          "candidates": [4, 7, 9],
          "skills": [2, 5],
          "matrix": [[0.6, 0.2], [0.9, 0.4], [0.1, 0.0]]
        }
    """
    answers = CandidateAnswer.objects.filter(question__section__assessment_id=assessment_id)
    # Build mapping question -> skills (many-to-many)
    q_skills = (
        Question.objects
        .filter(section__assessment_id=assessment_id)
        .prefetch_related('skill_tags')
    )
    q2skills: Dict[int, List[int]] = {}
    for q in q_skills:
        q2skills[q.id] = list(q.skill_tags.values_list('id', flat=True))

    # Aggregate score per candidate x skill and track max possible per skill (sum of max_score for questions tagged with that skill)
    cand_skill_score = defaultdict(float)
    skill_max_possible = defaultdict(float)
    # compute max possible per skill within this assessment:
    for q in q_skills:
        for sid in q2skills[q.id]:
            skill_max_possible[sid] += float(q.max_score or 0.0)

    # sum earned
    for cid, qid, score in answers.values_list('candidate_id', 'question_id', 'score'):
        for sid in q2skills.get(qid, []):
            cand_skill_score[(cid, sid)] += float(score or 0.0)

    candidates = list(answers.values_list('candidate_id', flat=True).distinct())
    skills = list(skill_max_possible.keys())

    # normalize to 0..1
    matrix: List[List[float]] = []
    for cid in candidates:
        row = []
        for sid in skills:
            denom = skill_max_possible.get(sid, 0.0)
            val = _safe_div(cand_skill_score.get((cid, sid), 0.0), denom) if denom else 0.0
            row.append(round(float(val), 4))
        matrix.append(row)

    return {
        "assessment_id": assessment_id,
        "candidates": candidates,
        "skills": skills,
        "matrix": matrix
    }


def candidate_clustering_from_heatmap(
    heatmap: Dict[str, Any],
    method: str = "kmeans",
    n_clusters: int = 3
) -> Dict[str, Any]:
    """
    Clusters candidates based on the heatmap matrix.

    Args:
      method: "kmeans" or "hierarchical"
      n_clusters: number of clusters (ignored for some hierarchical configs)

    Returns:
        {
          "candidates": [...],
          "labels": [...],  # label per candidate in same order
          "method": "kmeans"|"hierarchical",
          "n_clusters": int
        }

    Example (Response Shape):
        {
          "candidates": [4,7,9],
          "labels": [0, 2, 1],
          "method": "kmeans",
          "n_clusters": 3
        }
    """
    X = heatmap["matrix"]
    candidates = heatmap["candidates"]

    # If sklearn unavailable or matrix empty, return trivial single cluster
    if KMeans is None or StandardScaler is None or len(X) == 0:
        return {"candidates": candidates, "labels": [0] * len(candidates), "method": method, "n_clusters": 1}

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    if method == "hierarchical":
        model = AgglomerativeClustering(n_clusters=n_clusters) if AgglomerativeClustering else None
        if model is None:
            return {"candidates": candidates, "labels": [0] * len(candidates), "method": method, "n_clusters": 1}
        labels = model.fit_predict(X_scaled).tolist()
    else:
        # default kmeans
        model = KMeans(n_clusters=n_clusters, n_init=10, random_state=42)
        labels = model.fit_predict(X_scaled).tolist()

    return {
        "candidates": candidates,
        "labels": labels,
        "method": "hierarchical" if method == "hierarchical" else "kmeans",
        "n_clusters": n_clusters
    }



# ---------------------------------------------------------------------------
# 5) Trend Comparisons (across assessments and colleges)
# ---------------------------------------------------------------------------


def trend_comparisons(
    assessment_ids: Optional[List[int]] = None,
    college_ids: Optional[List[int]] = None
) -> Dict[str, Any]:
    """
    Produces time-ordered trend lines of average total_score by assessment and college.

    Returns:
        {
          "assessments": [
            {"assessment_id": int, "name": str, "start_time": iso, "avg_score": float},
            ...
          ],
          "colleges": [
            {"college_id": int, "assessment_id": int, "avg_score": float, "attempts": int},
            ...
          ]
        }

    Example (Shape):
        {
          "assessments": [
            {"assessment_id": 12, "name": "Aptitude Sep", "start_time": "2025-09-01T10:00:00Z", "avg_score": 58.2},
            {"assessment_id": 17, "name": "Aptitude Oct", "start_time": "2025-10-05T10:00:00Z", "avg_score": 61.7}
          ],
          "colleges": [
            {"college_id": 3, "assessment_id": 12, "avg_score": 60.1, "attempts": 42},
            {"college_id": 5, "assessment_id": 12, "avg_score": 55.4, "attempts": 38}
          ]
        }
    """
    a_qs = Assessment.objects.all()
    if assessment_ids:
        a_qs = a_qs.filter(id__in=assessment_ids)

    # Assessment-level average scores (from attempts)
    attempts = (
        CandidateAttempt.objects
        .filter(assessment_id__in=a_qs.values_list('id', flat=True))
        .values('assessment_id')
        .annotate(avg_score=Avg('total_score'))
    )
    attempt_map = {row['assessment_id']: float(row['avg_score'] or 0.0) for row in attempts}

    assessments_data = []
    for a in a_qs.order_by('start_time'):
        assessments_data.append({
            "assessment_id": a.id,
            "name": a.name,
            "start_time": a.start_time.isoformat(),
            "avg_score": attempt_map.get(a.id, 0.0)
        })

    # College-level slice per assessment (join CandidateAttempt -> Candidate -> College)
    ca_qs = CandidateAttempt.objects.filter(assessment_id__in=[a['assessment_id'] for a in assessments_data])\
        .select_related('candidate')
    if college_ids:
        ca_qs = ca_qs.filter(candidate__college_id__in=college_ids)

    colleges_rows = (
        ca_qs.values('candidate__college_id', 'assessment_id')
        .annotate(avg_score=Avg('total_score'), attempts=Count('id'))
    )
    colleges_data = []
    for row in colleges_rows:
        colleges_data.append({
            "college_id": row['candidate__college_id'],
            "assessment_id": row['assessment_id'],
            "avg_score": float(row['avg_score'] or 0.0),
            "attempts": int(row['attempts'] or 0)
        })

    return {"assessments": assessments_data, "colleges": colleges_data}

