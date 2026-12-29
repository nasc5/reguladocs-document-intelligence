import pytest

from projects.reguladocs.app.evidence_conflicts import detect_evidence_conflicts


def _doc(identifier, **extra):
    return {
        "document_id": identifier, "authority_rank": 1,
        "published_at": "2020-01-01", "effective_from": "2020-01-01",
        "topic": "distributed generation", "jurisdiction": "Brazil", **extra,
    }


def test_overlapping_same_scope_documents_are_flagged_without_winner():
    result = detect_evidence_conflicts(
        [_doc("a"), _doc("b")], as_of="2024-01-01"
    )
    assert result["conflict_count"] == 1
    assert result["potential_conflicts"][0]["automatic_winner"] is None
    assert result["requires_human_review"] is True


def test_temporally_inactive_documents_are_excluded_from_conflicts():
    result = detect_evidence_conflicts(
        [_doc("a"), _doc("b", effective_to="2022-12-31")],
        as_of="2024-01-01",
    )
    assert result["conflict_count"] == 0
    assert result["temporal_exclusions"] == [{"document_id": "b", "status": "expired"}]


def test_missing_scope_metadata_fails_closed():
    with pytest.raises(ValueError, match="topic"):
        detect_evidence_conflicts(
            [{"document_id": "a", "authority_rank": 1,
              "published_at": "2020-01-01", "effective_from": "2020-01-01"}],
            as_of="2024-01-01",
        )
