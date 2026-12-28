"""Stress tests for contradictory and time-sensitive regulatory evidence."""
import pytest

from projects.reguladocs.app.retrieval_evaluation import (
    answer_evidence_metrics,\n    retrieval_metrics,
)


def test_conflicting_temporal_sources_are_not_silently_scored_as_supported():
    # Relevance and claim support are independently human-labelled.
    ranked = retrieval_metrics({"older-rule", "newer-amendment"},
                               ["older-rule", "newer-amendment"], k=2)
    evidence = answer_evidence_metrics([
        {"answerable": False, "abstained": True, "claims": []},
        {"answerable": True, "abstained": False, "claims": [True, False]},
    ])
    assert ranked["recall_at_k"] == 1.0
    assert evidence["correct_abstentions"] == 1
    assert evidence["unsupported_claim_rate"] == pytest.approx(0.5)


def test_ranking_metrics_remain_bounded_under_duplicate_and_irrelevant_noise():
    relevant = {"r1", "r2"}
    ranked = ["noise"] * 50 + ["r1", "r1"] + ["noise-2"] * 20 + ["r2"]
    result = retrieval_metrics(relevant, ranked, k=100)
    for metric in ("precision_at_k", "recall_at_k", "reciprocal_rank",
                   "average_precision_at_k", "ndcg_at_k"):
        assert 0 <= result[metric] <= 1
    assert result["recall_at_k"] == 1.0


def test_unanswerable_conflict_requires_abstention_to_avoid_false_claims():
    result = answer_evidence_metrics([
        {"answerable": False, "abstained": True, "claims": []},
        {"answerable": False, "abstained": True, "claims": []},
    ])
    assert result["abstention_recall"] == 1.0
    assert result["unsupported_claim_rate"] is None
