import json
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .models import AnswerRecord, CategoryScore, TestAttempt
from .question_bank import CATEGORIES, QUESTIONS
from .scoring import score_submission


@ensure_csrf_cookie
def index(request):
    """Render the main interactive IQ Test & Cloud Leaderboard web application."""
    return render(request, "iqtest/index.html")


@require_GET
def api_health(request):
    """Health check endpoint for cloud hosting and front-end Cloud Sync verification."""
    return JsonResponse({"status": "ok", "service": "cognimetric-iq-cloud", "attempts": TestAttempt.objects.count()})


@require_GET
def api_questions(request):
    """Return all 9 categories and 44 questions (without exposing correct answers)."""
    safe_questions = [
        {
            "code": q["code"],
            "category": q["category"],
            "difficulty": q["difficulty"],
            "prompt": q["prompt"],
            "options": q["options"],
        }
        for q in QUESTIONS
    ]
    return JsonResponse({"categories": CATEGORIES, "questions": safe_questions})


@csrf_exempt
@require_POST
def api_submit(request):
    """Score a completed test submission, persist to Cloud PostgreSQL, and return full analytics."""
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON payload."}, status=400)

    name = str(payload.get("name", "")).strip()
    if not name or len(name) > 120:
        return JsonResponse({"error": "Please provide a valid name (1-120 characters)."}, status=400)

    try:
        age = int(payload.get("age", 0))
    except (TypeError, ValueError):
        return JsonResponse({"error": "Please provide a valid numeric age."}, status=400)

    if age < 5 or age > 120:
        return JsonResponse({"error": "Age must be between 5 and 120."}, status=400)

    answers = payload.get("answers", {})
    if not isinstance(answers, dict):
        return JsonResponse({"error": "Answers must be a JSON object."}, status=400)

    elapsed_seconds = float(payload.get("elapsed_seconds", 0.0) or 0.0)
    result = score_submission(answers=answers, age=age, elapsed_seconds=elapsed_seconds)

    with transaction.atomic():
        attempt = TestAttempt.objects.create(
            participant_name=name,
            participant_age=age,
            composite_iq=result["composite_iq"],
            raw_correct=result["raw_correct"],
            total_questions=result["total_questions"],
            accuracy_pct=result["accuracy_pct"],
            percentile=result["percentile"],
            elapsed_seconds=result["elapsed_seconds"],
            dominant_category=result["dominant_category"],
            dominant_slug=result["dominant_slug"],
        )
        CategoryScore.objects.bulk_create([
            CategoryScore(
                attempt=attempt,
                category_slug=cs["slug"],
                category_name=cs["name"],
                correct=cs["correct"],
                total=cs["total"],
                percentage=cs["percentage"],
                category_iq=cs["category_iq"],
            )
            for cs in result["category_scores"]
        ])
        AnswerRecord.objects.bulk_create([
            AnswerRecord(
                attempt=attempt,
                question_code=ad["code"],
                selected_index=ad["selected_index"],
                is_correct=ad["is_correct"],
            )
            for ad in result["answer_details"]
        ])

    return JsonResponse({
        "attempt_id": attempt.id,
        "name": attempt.participant_name,
        "age": attempt.participant_age,
        "created_at": attempt.created_at.isoformat(),
        **result,
    }, status=201)


@require_GET
def api_leaderboard(request):
    """Return all test-takers synced in Cloud PostgreSQL ranked by IQ score."""
    attempts = TestAttempt.objects.prefetch_related("category_scores").all()
    entries = []
    dominant_counts = {c["name"]: 0 for c in CATEGORIES}

    for rank, att in enumerate(attempts, start=1):
        dominant_counts[att.dominant_category] = dominant_counts.get(att.dominant_category, 0) + 1
        cat_scores = [
            {
                "slug": cs.category_slug,
                "name": cs.category_name,
                "percentage": cs.percentage,
                "category_iq": cs.category_iq,
                "correct": cs.correct,
                "total": cs.total,
                "color": next((c["color"] for c in CATEGORIES if c["slug"] == cs.category_slug), "#4f46e5"),
            }
            for cs in att.category_scores.all()
        ]
        entries.append({
            "rank": rank,
            "id": att.id,
            "name": att.participant_name,
            "age": att.participant_age,
            "composite_iq": att.composite_iq,
            "raw_correct": att.raw_correct,
            "total_questions": att.total_questions,
            "accuracy_pct": att.accuracy_pct,
            "percentile": att.percentile,
            "elapsed_seconds": att.elapsed_seconds,
            "dominant_category": att.dominant_category,
            "dominant_slug": att.dominant_slug,
            "created_at": att.created_at.isoformat(),
            "category_scores": cat_scores,
        })

    world_average = {
        "id": "world_average",
        "is_benchmark": True,
        "name": "World Average",
        "age": None,
        "composite_iq": 100,
        "raw_correct": 22,
        "total_questions": len(QUESTIONS),
        "accuracy_pct": 50.0,
        "percentile": 50.0,
        "elapsed_seconds": 360.0,
        "dominant_category": "Balanced Baseline",
        "dominant_slug": "balanced",
        "category_scores": [
            {
                "slug": c["slug"],
                "name": c["name"],
                "color": c["color"],
                "percentage": 40.0,
                "category_iq": 100,
                "correct": 2,
                "total": 4,
            }
            for c in CATEGORIES
        ],
    }

    return JsonResponse({
        "count": len(entries),
        "entries": entries,
        "world_average": world_average,
        "dominant_distribution": dominant_counts,
        "categories": CATEGORIES,
    })

