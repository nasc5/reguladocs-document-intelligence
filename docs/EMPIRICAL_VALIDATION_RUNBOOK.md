# Empirical validation runbook : RegulaDocs

## Status and data boundary

No real regulatory-document corpus or human relevance judgments are committed. Existing fixtures are synthetic. Retrieval metrics cannot be called empirical until the corpus, queries and relevance labels are versioned and reviewed.

## Required evaluation set

Create an approved corpus of public regulatory documents with stable document IDs, publication dates, effective dates, issuing body, version/revocation status and page-level text. Create query sets with human-judged relevant document/page evidence, including unanswerable questions and temporal conflicts.

## Execution protocol

1. Record each source URL, retrieval date, document checksum, publication/effective dates and extraction version.
2. Freeze corpus and query splits before tuning. Keep a held-out query set untouched.
3. Compare lexical BM25 and hybrid/RRF retrieval on the same corpus and queries.
4. Report Recall@k, Precision@k, MRR, MAP@k, nDCG@k and exact document/page citation precision.
5. Stratify by document type, date range, query difficulty and answerability. Use paired query-level inference and multiplicity control for planned comparisons.
6. Evaluate temporal applicability and evidence conflicts separately from ranking quality. Have qualified reviewers adjudicate ambiguous labels.
7. Test prompt-injection and unsupported-answer cases without treating regex screening as proof of safety.
8. Store corpus/query fingerprints, label version, ranking parameters and metrics in the v1.0 manifest.

## Acceptance and reporting

Report inter-rater agreement, adjudication procedure, confidence intervals, error examples and limitations. Never place confidential, personal or licensed documents in public fixtures. Do not claim semantic retrieval or answer faithfulness based only on lexical retrieval scores.

No real corpus was ingested or scored by this repository change.
