"""Reproducible retrieval benchmark utilities without external services."""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any
from collections.abc import Iterable


_TOKEN_RE = re.compile(r"[\wÀ-ÿ]+", flags=re.UNICODE)


def tokenize(text: str) -> list[str]:
    return [token.casefold() for token in _TOKEN_RE.findall(text or "")]


def bm25_rank(
    query: str,
    chunks: Iterable[dict[str, Any]],
    *,
    id_col: str = "chunk_id",
    text_col: str = "content",
    k1: float = 1.5,
    b: float = 0.75,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Rank chunks with Okapi BM25; ties are deterministic by chunk identifier."""
    if k1 <= 0 or not 0 <= b <= 1 or limit < 1:
        raise ValueError("Require k1 > 0, 0 <= b <= 1 and limit >= 1")
    documents = list(chunks)
    if not documents:
        return []
    tokenized = [tokenize(str(doc.get(text_col, ""))) for doc in documents]
    query_terms = set(tokenize(query))
    if not query_terms:
        return []
    n_docs = len(documents)
    lengths = [len(tokens) for tokens in tokenized]
    average_length = sum(lengths) / n_docs or 1.0
    document_frequency = Counter(
        term for tokens in tokenized for term in set(tokens)
    )
    ranked = []
    for doc, tokens, length in zip(documents, tokenized, lengths):
        frequencies = Counter(tokens)
        score = 0.0
        for term in query_terms:
            tf = frequencies[term]
            if not tf:
                continue
            df = document_frequency[term]
            inverse_frequency = math.log(1 + (n_docs - df + 0.5) / (df + 0.5))
            denominator = tf + k1 * (1 - b + b * length / average_length)
            score += inverse_frequency * tf * (k1 + 1) / denominator
        if score > 0:
            ranked.append({**doc, "score": float(score)})
    ranked.sort(key=lambda item: (-item["score"], str(item.get(id_col, ""))))
    return ranked[:limit]


def retrieval_metrics(
    relevant_ids: Iterable[str],
    ranked_ids: Iterable[str],
    *,
    k: int = 10,
) -> dict[str, float | int]:
    """Compute precision/recall@k, reciprocal rank, AP and nDCG@k."""
    if k < 1:
        raise ValueError("k must be >= 1")
    relevant = set(relevant_ids)
    ranked = list(ranked_ids)
    if not relevant:
        raise ValueError("At least one relevant identifier is required")
    top = ranked[:k]
    hits = [1 if item in relevant else 0 for item in top]
    hit_count = sum(hits)
    first_rank = next((i + 1 for i, hit in enumerate(hits) if hit), None)
    cumulative = 0
    precision_sum = 0.0
    seen: set[str] = set()
    for rank, item in enumerate(top, start=1):
        if item in relevant and item not in seen:
            cumulative += 1
            precision_sum += cumulative / rank
            seen.add(item)
    average_precision = precision_sum / len(relevant)
    dcg = sum(hit / math.log2(rank + 1) for rank, hit in enumerate(hits, start=1))
    ideal_hits = min(len(relevant), k)
    idcg = sum(1 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    return {
        "precision_at_k": hit_count / k,
        "recall_at_k": hit_count / len(relevant),
        "reciprocal_rank": 0.0 if first_rank is None else 1.0 / first_rank,
        "average_precision_at_k": average_precision,
        "ndcg_at_k": 0.0 if idcg == 0 else dcg / idcg,
        "hits_at_k": hit_count,
        "relevant_count": len(relevant),
    }


def citation_precision(
    citations: Iterable[tuple[str, int]],
    supported_evidence: Iterable[tuple[str, int]],
) -> dict[str, float | int]:
    """Measure exact document/page citation precision against human-labelled evidence."""
    cited = list(citations)
    supported = set(supported_evidence)
    if not cited:
        return {"citation_precision": 0.0, "supported_citations": 0, "citation_count": 0}
    valid = sum(1 for citation in cited if citation in supported)
    return {
        "citation_precision": valid / len(cited),
        "supported_citations": valid,
        "citation_count": len(cited),
    }


def aggregate_benchmark(
    cases: Iterable[dict[str, Any]],
    *,
    k: int = 10,
) -> dict[str, Any]:
    """Aggregate query-level metrics; cases require relevant_ids and ranked_ids."""
    results = []
    for case in cases:
        results.append(retrieval_metrics(case["relevant_ids"], case["ranked_ids"], k=k))
    if not results:
        raise ValueError("Benchmark requires at least one query case")
    metric_names = (
        "precision_at_k", "recall_at_k", "reciprocal_rank",
        "average_precision_at_k", "ndcg_at_k",
    )
    return {
        "queries": len(results),
        "k": k,
        "macro_averages": {
            name: sum(float(result[name]) for result in results) / len(results)
            for name in metric_names
        },
        "query_results": results,
    }
