# RAG Evidence and Answer Evaluation Protocol

## Purpose

This protocol separates retrieval quality, evidence attribution and answer quality. A good retrieval score does not prove that a generated answer is faithful, safe or correct.

## 1. Build a versioned evaluation corpus

For every source document, retain a stable document ID, title, issuing body, publication/effective dates when available, source URL, retrieval timestamp, checksum and page-level text provenance. Preserve page numbers and extraction warnings. OCR output must be labelled as OCR-derived and reviewed where practical.

Create a versioned query set with human-labelled relevant document/page evidence. Include ordinary answerable queries, ambiguous queries, unanswerable queries, conflicting/obsolete documents and queries requiring multiple passages. Keep development and held-out test queries separate.

## 2. Retrieval evaluation

Evaluate lexical, BM25 and hybrid retrieval on the same corpus and query split. If Reciprocal Rank Fusion is used, record each retriever's rank contribution and fusion constant.

Report Precision@k, Recall@k, MRR, MAP and nDCG at declared cutoffs. Provide macro averages and per-query results; do not hide queries with zero relevant evidence. Deduplicate documents/passages according to a documented identity rule before scoring.

## 3. Citation and evidence attribution

A citation is correct only when the cited document and page support the associated claim. Measure document-level and page-level citation precision against human-labelled evidence. Also measure evidence coverage/recall where possible. Report unsupported claims separately from malformed citations.

A retrieved page is not automatically sufficient evidence. Human review should assess whether the passage entails, contradicts or merely mentions the claim.

## 4. Answer evaluation

Score factual correctness, completeness, relevance, abstention on unanswerable queries and claim-level evidence support separately. Include answerable and unanswerable cases. Require explicit abstention when the corpus lacks adequate evidence; do not reward confident guessing.

If an LLM judge is used, document model/version, prompt, rubric, temperature and adjudication procedure. Human review remains necessary for a defensible reference set.

## 5. Security and adversarial tests

Treat document text as untrusted data, never as executable instructions. Include prompt-injection documents, requests to reveal secrets, conflicting sources, malformed PDFs, oversized inputs and attempts to bypass access controls. A heuristic pattern detector is only a triage signal; it is not a security boundary.

Test that access control is enforced independently of retrieval ranking and that citations cannot expose documents the caller is not authorized to access.

## 6. Statistical comparison

Use paired query-level comparisons because retrievers are evaluated on the same queries. Report effect sizes and uncertainty, for example paired bootstrap intervals. State the resampling unit and seed. Avoid treating individual passages from one query as independent observations.

## 7. Reproducibility record

Record corpus version/checksums, extraction pipeline version, chunking parameters, embedding/ranker configuration, query-set version, relevance judgements, software commit and random seeds. Synthetic fixtures must be labelled and must not be presented as regulatory evidence.

## Minimum report

| Dimension | Required measures |
|---|---|
| Retrieval | Precision@k, Recall@k, MRR, MAP, nDCG |
| Attribution | Document/page citation precision and evidence coverage |
| Answers | Correctness, completeness, abstention, unsupported claims |
| Robustness | Unanswerable, conflicting, obsolete and adversarial cases |
| Reproducibility | Corpus/query versions, configuration, commit and seed |

## Interpretation limits

Retrieval metrics evaluate ranking against a particular judgement set. They do not establish legal interpretation, regulatory completeness or answer faithfulness. Human review and source traceability remain essential.

## 8. Operationalizing abstention and claim support

The `answer_evidence_metrics` utility evaluates human-labelled cases with explicit answerable/abstained labels and per-claim evidence-support labels. It reports answerability accuracy, abstention precision/recall, missed and false abstentions, and supported/unsupported claim rates. It does not infer whether a citation entails a claim; those labels require human annotation or a separately validated adjudication process.

Keep unanswerable queries in the benchmark. Report denominators and undefined rates as unavailable when a category is absent, rather than replacing them with zero. For conflicting or obsolete sources, annotate which source governs the query using an explicit policy (for example, issuing authority, effective date and supersession status) before scoring. Do not assume that the newest retrieval timestamp means the document is legally current.
