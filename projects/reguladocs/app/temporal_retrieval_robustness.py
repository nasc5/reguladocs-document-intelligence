"""Temporal-cohort robustness diagnostics for regulatory retrieval benchmarks."""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from typing import Any

from projects.reguladocs.app.retrieval_evaluation import retrieval_metrics


def temporal_retrieval_robustness(
    cases: list[dict[str, Any]],
    *,
    date_key: str = "query_date",
    relevant_key: str = "relevant_ids",
    ranked_key: str = "ranked_ids",
    k: int = 10,
) -> dict[str, Any]:
    """Compare retrieval metrics across calendar-year query cohorts.

    Each query is scored independently and cohorts are descriptive. Query
    overlap, repeated users, changing relevance judgements and unequal query
    difficulty can confound differences; this function makes no causal or
    inferential claim about temporal drift.
    """
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a non-empty list")
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError("k must be an integer")
    if k < 1:
        raise ValueError("k must be at least 1")

    cohorts: dict[int, list[dict[str, float | int]]] = defaultdict(list)
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            raise TypeError("Each query case must be a dictionary")
        raw_date = case.get(date_key)
        if not isinstance(raw_date, str):
            raise TypeError(f"{date_key} must be an ISO date string")
        try:
            query_date = date.fromisoformat(raw_date)
        except ValueError as exc:
            raise ValueError(f"{date_key} must use YYYY-MM-DD") from exc
        if relevant_key not in case or ranked_key not in case:
            raise ValueError(
                f"Each case requires {relevant_key!r} and {ranked_key!r}"
            )
        metrics = retrieval_metrics(
            case[relevant_key], case[ranked_key], k=k
        )
        cohorts[query_date.year].append(metrics)

    metric_names = (
        "precision_at_k",
        "recall_at_k",
        "reciprocal_rank",
        "average_precision_at_k",
        "ndcg_at_k",
    )
    summaries = []
    for year, rows in sorted(cohorts.items()):
        summaries.append({
            "year": year,
            "query_count": len(rows),
            "metrics": {
                name: sum(float(row[name]) for row in rows) / len(rows)
                for name in metric_names
            },
        })

    comparisons = {}
    if len(summaries) >= 2:
        first = summaries[0]
        latest = summaries[-1]
        comparisons = {
            name: {
                "first_cohort_year": first["year"],
                "latest_cohort_year": latest["year"],
                "first_cohort_value": first["metrics"][name],
                "latest_cohort_value": latest["metrics"][name],
                "latest_minus_first": (
                    latest["metrics"][name] - first["metrics"][name]
                ),
            }
            for name in metric_names
        }
    return {
        "query_count": len(cases),
        "k": k,
        "cohorts": summaries,
        "first_vs_latest": comparisons,
        "interpretation": (
            "Cohort differences are descriptive, not causal. Changes may reflect "
            "query mix, document coverage, relevance-label policy or difficulty. "
            "Use a fixed, versioned query set and blinded relevance judgements "
            "before attributing changes to retrieval-system drift."
        ),
    }
