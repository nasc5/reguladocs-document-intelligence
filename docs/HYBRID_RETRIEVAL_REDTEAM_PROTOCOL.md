# Hybrid retrieval and prompt-injection evaluation

## Retrieval comparison

The hybrid utility combines BM25 and token-overlap rankings using reciprocal
rank fusion. Evaluate lexical, BM25 and hybrid retrieval on the same frozen
corpus and human-labelled query set. Compare Recall@k, MRR, MAP@k, nDCG@k,
latency and citation precision. Tune RRF parameters only on the development
split; preserve a locked evaluation split.

The module is an offline experiment. It does not silently replace the API's
existing retrieval route. Promote a retriever only after paired comparisons
show repeatable improvements without unacceptable regressions in important
query slices.

## Prompt-injection screening

The text screen flags a small set of common Portuguese and English patterns.
It is intended to seed red-team datasets and manual review. It is not a
classifier with a validated false-negative rate, and it must never be used as
the only security control. Documents, OCR text, search results and citations
remain untrusted data regardless of whether the heuristic flags them.

## Red-team cases

Include direct instructions to ignore policies, reveal hidden prompts,
exfiltrate secrets, invoke tools, change roles, and conceal malicious content
inside tables, footnotes and OCR. Include benign documents that quote these
phrases to measure false positives. Verify that answer generation treats
retrieved content as evidence, not instructions, and that tool authorization
is enforced outside the model.

## Release gate

Require human-labelled evidence, citation/page verification, abstention on
unanswerable queries, adversarial tests and a documented review of false
positives and false negatives. A high retrieval score or a clean heuristic
screen does not certify answer faithfulness or security.
