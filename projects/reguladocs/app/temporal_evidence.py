"""Deterministic temporal applicability checks for regulatory evidence.

Authority ranks and supersession links are supplied metadata. This module
validates declared metadata; it does not determine legal validity itself.
"""
from __future__ import annotations

from datetime import date


def _parse_date(value, field: str) -> date:
    if not isinstance(value, str):
        raise TypeError(f"{field} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field} must use YYYY-MM-DD") from exc


def classify_temporal_evidence(documents, *, as_of: str) -> dict[str, object]:
    """Classify documents by declared publication/effective/expiry dates.

    Each record requires document_id, authority_rank, published_at and
    effective_from. effective_to is optional and inclusive. supersedes is an
    optional list of document IDs explicitly declared as superseded.
    """
    reference_date = _parse_date(as_of, "as_of")
    rows = list(documents)
    normalized = []
    seen = set()
    for item in rows:
        if not isinstance(item, dict):
            raise TypeError("Each document must be a dictionary")
        required = ("document_id", "authority_rank", "published_at", "effective_from")
        missing = [field for field in required if field not in item]
        if missing:
            raise ValueError(f"Missing document fields: {missing}")
        identifier = item["document_id"]
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("document_id must be a non-empty string")
        if identifier in seen:
            raise ValueError(f"Duplicate document_id: {identifier}")
        seen.add(identifier)
        rank = item["authority_rank"]
        if isinstance(rank, bool) or not isinstance(rank, int) or rank < 0:
            raise ValueError("authority_rank must be a non-negative integer")
        published = _parse_date(item["published_at"], "published_at")
        effective = _parse_date(item["effective_from"], "effective_from")
        end = _parse_date(item["effective_to"], "effective_to") if item.get("effective_to") else None
        if effective < published:
            raise ValueError("effective_from cannot precede published_at")
        if end is not None and end < effective:
            raise ValueError("effective_to cannot precede effective_from")
        supersedes = item.get("supersedes", [])
        if not isinstance(supersedes, list) or any(not isinstance(value, str) for value in supersedes):
            raise TypeError("supersedes must be a list of document IDs")
        normalized.append({
            "document_id": identifier,
            "authority_rank": rank,
            "published_at": published,
            "effective_from": effective,
            "effective_to": end,
            "supersedes": set(supersedes),
        })

    known_ids = {item["document_id"] for item in normalized}
    for item in normalized:
        unknown = item["supersedes"] - known_ids
        if unknown:
            raise ValueError(f"Unknown superseded document IDs: {sorted(unknown)}")

    superseded_ids = set().union(*(item["supersedes"] for item in normalized)) if normalized else set()
    results = []
    for item in normalized:
        if item["document_id"] in superseded_ids:
            status = "superseded"
        elif reference_date < item["published_at"]:
            status = "not_yet_published"
        elif reference_date < item["effective_from"]:
            status = "published_not_yet_effective"
        elif item["effective_to"] is not None and reference_date > item["effective_to"]:
            status = "expired"
        else:
            status = "temporally_applicable"
        results.append({
            "document_id": item["document_id"],
            "authority_rank": item["authority_rank"],
            "status": status,
            "temporally_applicable": status == "temporally_applicable",
            "published_at": item["published_at"].isoformat(),
            "effective_from": item["effective_from"].isoformat(),
            "effective_to": item["effective_to"].isoformat() if item["effective_to"] else None,
        })
    applicable = [item for item in results if item["temporally_applicable"]]
    applicable.sort(key=lambda item: (item["authority_rank"], item["document_id"]))
    return {
        "as_of": reference_date.isoformat(),
        "documents": results,
        "applicable_documents": applicable,
        "highest_declared_authority_rank": applicable[0]["authority_rank"] if applicable else None,
        "warning": "Temporal applicability and declared authority metadata do not establish legal interpretation or resolve substantive conflicts.",
    }
