import pytest

from projects.reguladocs.app.temporal_evidence import classify_temporal_evidence


def test_effective_dates_and_expiry_are_respected():
    docs = [
        {"document_id": "old", "authority_rank": 2, "published_at": "2020-01-01",
         "effective_from": "2020-02-01", "effective_to": "2023-12-31"},
        {"document_id": "new", "authority_rank": 1, "published_at": "2024-01-01",
         "effective_from": "2024-02-01"},
    ]
    result = classify_temporal_evidence(docs, as_of="2024-03-01")
    statuses = {item["document_id"]: item["status"] for item in result["documents"]}
    assert statuses == {"old": "expired", "new": "temporally_applicable"}
    assert result["highest_declared_authority_rank"] == 1


def test_explicit_supersession_overrides_temporal_applicability():
    docs = [
        {"document_id": "a", "authority_rank": 1, "published_at": "2020-01-01",
         "effective_from": "2020-01-01"},
        {"document_id": "b", "authority_rank": 1, "published_at": "2022-01-01",
         "effective_from": "2022-01-01", "supersedes": ["a"]},
    ]
    result = classify_temporal_evidence(docs, as_of="2023-01-01")
    assert result["documents"][0]["status"] == "superseded"
    assert result["documents"][1]["temporally_applicable"] is True


def test_rejects_invalid_date_and_unknown_supersession():
    base = {"document_id": "a", "authority_rank": 1, "published_at": "2020-01-01",
            "effective_from": "2020-01-01"}
    with pytest.raises(ValueError):
        classify_temporal_evidence([{**base, "published_at": "not-a-date"}], as_of="2021-01-01")
    with pytest.raises(ValueError):
        classify_temporal_evidence([{**base, "supersedes": ["missing"]}], as_of="2021-01-01")


def test_rejects_duplicate_ids_and_boolean_authority_rank():
    base = {"document_id": "a", "authority_rank": True, "published_at": "2020-01-01",
            "effective_from": "2020-01-01"}
    with pytest.raises(ValueError):
        classify_temporal_evidence([base], as_of="2021-01-01")
    valid = {**base, "authority_rank": 1}
    with pytest.raises(ValueError):
        classify_temporal_evidence([valid, valid], as_of="2021-01-01")
