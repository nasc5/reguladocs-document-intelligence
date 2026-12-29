import pytest

from projects.reguladocs.app.temporal_retrieval_robustness import (
    temporal_retrieval_robustness,
)


def test_temporal_cohorts_report_yearly_metrics_and_differences():
    cases = [
        {
            "query_date": "2023-01-10",
            "relevant_ids": ["a"],
            "ranked_ids": ["a", "b"],
        },
        {
            "query_date": "2024-04-15",
            "relevant_ids": ["a"],
            "ranked_ids": ["b", "a"],
        },
    ]
    result = temporal_retrieval_robustness(cases, k=2)
    assert [row["year"] for row in result["cohorts"]] == [2023, 2024]
    assert result["cohorts"][0]["metrics"]["recall_at_k"] == 1.0
    assert result["first_vs_latest"]["reciprocal_rank"]["latest_minus_first"] == -0.5
    assert "not causal" in result["interpretation"]


def test_temporal_robustness_supports_single_cohort_without_comparison():
    result = temporal_retrieval_robustness([
        {
            "query_date": "2025-05-01",
            "relevant_ids": ["x"],
            "ranked_ids": ["x"],
        }
    ])
    assert len(result["cohorts"]) == 1
    assert result["first_vs_latest"] == {}


@pytest.mark.parametrize(
    "cases",
    [
        [],
        [{"query_date": "not-a-date", "relevant_ids": ["x"], "ranked_ids": ["x"]}],
        [{"query_date": "2024-01-01", "relevant_ids": [], "ranked_ids": ["x"]}],
    ],
)
def test_temporal_robustness_rejects_invalid_cases(cases):
    with pytest.raises(ValueError):
        temporal_retrieval_robustness(cases)


def test_temporal_robustness_rejects_missing_fields_and_wrong_types():
    with pytest.raises(TypeError):
        temporal_retrieval_robustness([
            {"query_date": 20240101, "relevant_ids": ["x"], "ranked_ids": ["x"]}
        ])
    with pytest.raises(ValueError, match="requires"):
        temporal_retrieval_robustness([{"query_date": "2024-01-01"}])
