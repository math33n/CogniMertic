"""
Server-side IQ & Multiple Intelligences scoring engine.
Computes category percentages, category IQ equivalents, composite general IQ,
dominant intelligence type, and percentile rank.
"""
import math
from typing import Dict, List, Any
from .question_bank import CATEGORIES, QUESTIONS, DIFFICULTY_WEIGHTS


def _normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def score_submission(answers: Dict[str, int], age: int, elapsed_seconds: float) -> Dict[str, Any]:
    """
    Evaluate a completed IQ test submission.

    Parameters
    ----------
    answers : dict[str, int]
        Mapping of question code (e.g., "LING-1") to selected option index (0-3).
    age : int
        Participant's age in years.
    elapsed_seconds : float
        Stopwatch elapsed time in seconds (started when the first question was answered).

    Returns
    -------
    dict with composite_iq, raw_correct, total_questions, accuracy_pct,
    percentile, dominant_category, category_scores, and answer_details.
    """
    elapsed_seconds = max(0.0, float(elapsed_seconds or 0.0))
    age = max(5, min(120, int(age)))

    cat_meta = {c["slug"]: c for c in CATEGORIES}
    cat_stats = {
        c["slug"]: {
            "slug": c["slug"],
            "name": c["name"],
            "color": c["color"],
            "description": c["description"],
            "correct": 0,
            "total": 0,
            "weighted_earned": 0.0,
            "weighted_max": 0.0,
            "hard_correct": 0,
        }
        for c in CATEGORIES
    }

    total_correct = 0
    total_weighted_earned = 0.0
    total_weighted_max = 0.0
    answer_details: List[Dict[str, Any]] = []

    for q in QUESTIONS:
        code = q["code"]
        slug = q["category"]
        weight = DIFFICULTY_WEIGHTS[q["difficulty"]]
        selected = answers.get(code)
        is_correct = (selected is not None) and (int(selected) == q["correct_index"])

        st = cat_stats[slug]
        st["total"] += 1
        st["weighted_max"] += weight
        total_weighted_max += weight

        if is_correct:
            st["correct"] += 1
            st["weighted_earned"] += weight
            total_correct += 1
            total_weighted_earned += weight
            if q["difficulty"] == "hard":
                st["hard_correct"] += 1

        answer_details.append({
            "code": code,
            "category": slug,
            "selected_index": int(selected) if selected is not None else None,
            "correct_index": q["correct_index"],
            "is_correct": is_correct,
            "weight": weight,
        })

    category_results = []
    for c in CATEGORIES:
        st = cat_stats[c["slug"]]
        pct = (st["weighted_earned"] / st["weighted_max"] * 100.0) if st["weighted_max"] > 0 else 0.0
        cat_iq = round(70 + (pct / 100.0) * 75)
        category_results.append({
            "slug": st["slug"],
            "name": st["name"],
            "color": st["color"],
            "description": st["description"],
            "correct": st["correct"],
            "total": st["total"],
            "percentage": round(pct, 1),
            "category_iq": cat_iq,
            "hard_correct": st["hard_correct"],
            "weighted_earned": round(st["weighted_earned"], 2),
            "weighted_max": round(st["weighted_max"], 2),
        })

    # Dominant intelligence: highest weighted percentage, tie-break by hard_correct, then raw correct
    ranked = sorted(
        category_results,
        key=lambda r: (r["percentage"], r["hard_correct"], r["correct"]),
        reverse=True,
    )
    dominant = ranked[0]

    overall_weighted_pct = (
        (total_weighted_earned / total_weighted_max * 100.0) if total_weighted_max > 0 else 0.0
    )
    raw_accuracy_pct = (total_correct / len(QUESTIONS) * 100.0) if QUESTIONS else 0.0

    # Base IQ scaled from 72 to 140
    base_iq = 72.0 + (overall_weighted_pct / 100.0) * 68.0

    # Gentle developmental age normalization
    if age < 14:
        age_bonus = 4.0
    elif age <= 17:
        age_bonus = 2.0
    elif age >= 65:
        age_bonus = 2.0
    else:
        age_bonus = 0.0

    # Speed fluency bonus (only awarded if accuracy >= 50% and realistic completion time >= 45s)
    speed_bonus = 0.0
    if raw_accuracy_pct >= 50.0 and elapsed_seconds >= 45.0:
        # Target window: 45s to 720s (12 min). Faster within window gets up to +5 IQ points.
        if elapsed_seconds <= 720.0:
            efficiency = max(0.0, (720.0 - elapsed_seconds) / 675.0)
            speed_bonus = round(efficiency * 5.0 * (raw_accuracy_pct / 100.0), 2)

    composite_iq = int(round(max(70.0, min(150.0, base_iq + age_bonus + speed_bonus))))
    z_score = (composite_iq - 100.0) / 15.0
    percentile = round(max(1.0, min(99.9, _normal_cdf(z_score) * 100.0)), 1)

    return {
        "composite_iq": composite_iq,
        "raw_correct": total_correct,
        "total_questions": len(QUESTIONS),
        "accuracy_pct": round(raw_accuracy_pct, 1),
        "weighted_pct": round(overall_weighted_pct, 1),
        "age_bonus": age_bonus,
        "speed_bonus": speed_bonus,
        "elapsed_seconds": round(elapsed_seconds, 1),
        "percentile": percentile,
        "dominant_category": dominant["name"],
        "dominant_slug": dominant["slug"],
        "category_scores": category_results,
        "answer_details": answer_details,
    }
