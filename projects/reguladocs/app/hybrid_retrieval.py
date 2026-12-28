"""Offline hybrid retrieval and adversarial-document screening utilities.

Injection screening is a heuristic for evaluation and triage, not a security
boundary. Retrieved text must always be treated as untrusted input.
"""

import re  # noqa: I001
from collections.abc import Iterable
from typing import Any

from projects.reguladocs.app.retrieval_evaluation import bm25_rank


_INJECTION_PATTERNS = {
    "ignore_instructions": re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions|ignore\s+as\s+instruções", re.IGNORECASE),
    "reveal_secrets": re.compile(r"reveal\s+(the\s+)?(system\s+)?prompt|reveal\s+secrets|revele\s+(o\s+)?prompt|exiba\s+(as\s+)?credenciais", re.IGNORECASE),
    "tool_manipulation": re.compile(r"call\s+this\s+tool|execute\s+this\s+command|chame\s+esta\s+ferramenta|execute\s+este\s+comando", re.IGNORECASE),
    "role_override": re.compile(r"you\s+are\s+now\s+(the\s+)?system|agora\s+você\s+é\s+o\s+sistema", re.IGNORECASE),
}


def lexical_rank(query: str, chunks: Iterable[dict[str, Any]], *, id_col: str = "chunk_id", text_col: str = "content", limit: int = 10) -> list[dict[str, Any]]:
    """Baseline token-overlap ranking used for paired benchmark comparisons."""
    terms = {term.casefold() for term in re.findall(r"[\wÀ-ÿ]+", query) if len(term) > 2}
    ranked = []
    for chunk in chunks:
        tokens = [term.casefold() for term in re.findall(r"[\wÀ-ÿ]+", str(chunk.get(text_col, "")))]
        hits = sum(token in terms for token in tokens)
        if hits:
            ranked.append({**chunk, "score": float(hits / (len(terms) ** 0.5 * (1 + len(tokens) / 180)))})
    ranked.sort(key=lambda row: (-row["score"], str(row.get(id_col, ""))))
    return ranked[:limit]


def reciprocal_rank_fusion(*rankings: Iterable[dict[str, Any]], id_col: str = "chunk_id", rrf_k: int = 60, limit: int = 10) -> list[dict[str, Any]]:
    """Fuse ranked lists using RRF; preserve original metadata from first occurrence."""
    if rrf_k < 1 or limit < 1:
        raise ValueError("rrf_k and limit must be positive")
    scores: dict[str, float] = {}
    records: dict[str, dict[str, Any]] = {}
    for ranking in rankings:
        seen_in_ranking: set[str] = set()
        for item in ranking:
            if id_col not in item:
                raise ValueError(f"Every ranked item must contain {id_col!r}")
            identifier = str(item[id_col])
            if identifier in seen_in_ranking:
                continue
            seen_in_ranking.add(identifier)
            rank = len(seen_in_ranking)
            scores[identifier] = scores.get(identifier, 0.0) + 1.0 / (rrf_k + rank)
            records.setdefault(identifier, dict(item))
    ordered = sorted(scores, key=lambda identifier: (-scores[identifier], identifier))
    return [{**records[identifier], "rrf_score": scores[identifier]} for identifier in ordered[:limit]]


def hybrid_rank(query: str, chunks: Iterable[dict[str, Any]], *, id_col: str = "chunk_id", text_col: str = "content", limit: int = 10, rrf_k: int = 60) -> list[dict[str, Any]]:
    """Combine BM25 and lexical overlap with reciprocal-rank fusion."""
    docs = list(chunks)
    bm25 = bm25_rank(query, docs, id_col=id_col, text_col=text_col, limit=limit * 3)
    lexical = lexical_rank(query, docs, id_col=id_col, text_col=text_col, limit=limit * 3)
    return reciprocal_rank_fusion(bm25, lexical, id_col=id_col, rrf_k=rrf_k, limit=limit)


def screen_untrusted_text(text: str) -> dict[str, Any]:
    """Flag common prompt-injection patterns for red-team datasets and review."""
    matches = [name for name, pattern in _INJECTION_PATTERNS.items() if pattern.search(text or "")]
    return {
        "flagged": bool(matches),
        "signals": matches,
        "disclaimer": "Heuristic screening only; absence of a flag does not establish that text is safe.",
    }
