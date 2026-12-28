"""Transparent conflict flags for overlapping regulatory evidence metadata."""
from __future__ import annotations

from projects.reguladocs.app.temporal_evidence import classify_temporal_evidence


def detect_evidence_conflicts(documents, *, as_of: str) -> dict[str, object]:
    """Flag overlapping applicable documents sharing topic, jurisdiction and rank.

    Conflict flags are review queues, not legal conclusions. The function
    deliberately abstains from selecting a winning document.
    """
    rows = list(documents)
    temporal = classify_temporal_evidence(rows, as_of=as_of)
    applicable_ids = {
        item["document_id"] for item in temporal["applicable_documents"]
    }
    by_scope = {}
    for item in rows:
        identifier = item["document_id"]
        if identifier not in applicable_ids:
            continue
        topic = item.get("topic")
        jurisdiction = item.get("jurisdiction")
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError(f"Document {identifier} requires a non-empty topic")
        if not isinstance(jurisdiction, str) or not jurisdiction.strip():
            raise ValueError(f"Document {identifier} requires a non-empty jurisdiction")
        key = (topic.strip().casefold(), jurisdiction.strip().casefold(), item["authority_rank"])
        by_scope.setdefault(key, []).append(identifier)

    conflicts = []
    for (topic, jurisdiction, rank), identifiers in sorted(by_scope.items()):
        if len(identifiers) > 1:
            conflicts.append({
                "topic": topic,
                "jurisdiction": jurisdiction,
                "authority_rank": rank,
                "document_ids": sorted(identifiers),
                "status": "potential_conflict_requires_review",
                "automatic_winner": None,
            })
    return {
        "as_of": temporal["as_of"],
        "applicable_document_count": len(applicable_ids),
        "potential_conflicts": conflicts,
        "conflict_count": len(conflicts),
        "requires_human_review": bool(conflicts),
        "temporal_exclusions": [
            {"document_id": item["document_id"], "status": item["status"]}
            for item in temporal["documents"] if not item["temporally_applicable"]
        ],
        "warning": "Shared metadata scope is only a conflict candidate. The tool does not compare legal text, determine normative hierarchy, or infer repeal, amendment or transitional effects.",
    }
