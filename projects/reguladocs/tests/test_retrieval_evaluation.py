import pytest

from projects.reguladocs.app.retrieval_evaluation import (
    aggregate_benchmark,
    bm25_rank,
    citation_precision,
    retrieval_metrics,
)


def test_bm25_ranks_relevant_chunk_first():
    chunks = [
        {"chunk_id": "a", "content": "tarifa de energia elétrica"},
        {"chunk_id": "b", "content": "receita de bolo de chocolate"},
        {"chunk_id": "c", "content": "energia solar e geração distribuída"},
    ]
    ranked = bm25_rank("energia solar", chunks, limit=3)
    assert ranked[0]["chunk_id"] == "c"
    assert ranked[0]["score"] > ranked[1]["score"]


def test_retrieval_metrics_known_ranking():
    result = retrieval_metrics({"a", "c"}, ["b", "a", "c"], k=3)
    assert result["precision_at_k"] == pytest.approx(2 / 3)
    assert result["recall_at_k"] == 1.0
    assert result["reciprocal_rank"] == 0.5
    assert result["ndcg_at_k"] < 1.0


def test_retrieval_metrics_deduplicates_repeated_document_ids():
    result = retrieval_metrics({"a", "b"}, ["a", "a", "b"], k=3)
    assert result["precision_at_k"] == pytest.approx(2 / 3)
    assert result["recall_at_k"] == 1.0
    assert result["reciprocal_rank"] == 1.0


def test_citation_precision_checks_document_and_page_pair():
    result = citation_precision(
        [("doc-a", 2), ("doc-b", 9)],
        [("doc-a", 2), ("doc-b", 3)],
    )
    assert result["citation_precision"] == 0.5


def test_aggregate_benchmark_averages_queries():
    result = aggregate_benchmark([
        {"relevant_ids": {"a"}, "ranked_ids": ["a", "b"]},
        {"relevant_ids": {"c"}, "ranked_ids": ["b", "c"]},
    ], k=2)
    assert result["queries"] == 2
    assert result["macro_averages"]["reciprocal_rank"] == pytest.approx(0.75)


def test_metrics_reject_empty_relevance():
    with pytest.raises(ValueError, match="relevant"):
        retrieval_metrics([], ["a"], k=5)


def test_answer_evidence_metrics_scores_abstention_and_claim_support():
    from projects.reguladocs.app.retrieval_evaluation import answer_evidence_metrics

    result = answer_evidence_metrics([
        {"answerable": True, "abstained": False, "claims": [True, True, False]},
        {"answerable": False, "abstained": True, "claims": []},
        {"answerable": False, "abstained": False, "claims": [False]},
        {"answerable": True, "abstained": True, "claims": []},
    ])
    assert result["answerability_accuracy"] == pytest.approx(0.5)
    assert result["abstention_recall"] == pytest.approx(0.5)
    assert result["correct_abstentions"] == 1
    assert result["missed_abstentions"] == 1
    assert result["false_abstentions"] == 1
    assert result["unsupported_claim_rate"] == pytest.approx(2 / 4)


def test_answer_evidence_metrics_handles_missing_denominators():
    from projects.reguladocs.app.retrieval_evaluation import answer_evidence_metrics

    result = answer_evidence_metrics([{
        "answerable": True, "abstained": False, "claims": [],
    }])
    assert result["abstention_recall"] is None
    assert result["claim_support_rate"] is None


@pytest.mark.parametrize(("case", "exception"), [
    ({"answerable": "yes", "abstained": False}, TypeError),
    ({"answerable": True, "abstained": 0}, TypeError),
    ({"answerable": False, "abstained": True, "claims": [True]}, ValueError),
    ({"answerable": True, "abstained": False, "claims": [1]}, ValueError),
])
def test_answer_evidence_metrics_rejects_invalid_labels(case, exception):
    from projects.reguladocs.app.retrieval_evaluation import answer_evidence_metrics

    with pytest.raises(exception):
        answer_evidence_metrics([case])


def test_answer_evidence_metrics_rejects_empty_benchmark():
    from projects.reguladocs.app.retrieval_evaluation import answer_evidence_metrics

    with pytest.raises(ValueError, match="At least one"):
        answer_evidence_metrics([])