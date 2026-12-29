# Scientific Validation Gates for Regulatory Retrieval and Answers

## Purpose

This protocol evaluates retrieval, evidence traceability and answer support as separate layers. A high retrieval score does not prove that a generated legal or regulatory answer is correct.

## Corpus governance

- Preserve source URL or repository identifier, issuing authority, jurisdiction, document identifier, version, publication date, effective interval and retrieval timestamp.
- Record page/section/chunk identifiers and content hashes.
- Represent amendments, revocations and supersession explicitly; never infer legal hierarchy from an undocumented numeric rank.
- Keep original documents immutable and version each normalization or chunking pipeline.

## Retrieval evaluation

1. Build a versioned, human-labelled query set with relevant documents and passages.
2. Split by document family/time where possible to reduce near-duplicate leakage.
3. Report Precision@k, Recall@k, MRR, MAP@k and nDCG@k by query category and difficulty.
4. Compare lexical, BM25, dense (if available), and hybrid retrieval on the same cases.
5. Tune retrieval and reranking only on development data; reserve a locked test set.
6. Report confidence intervals at query level and document-cluster sensitivity where repeated queries share documents.

## Answer and evidence evaluation

- Score claim support, contradiction, insufficient evidence, citation correctness and abstention separately.
- Require citations to resolve to the exact document version, page/section and excerpt.
- Track unsupported-claim rate, citation precision/recall, evidence coverage and answerability.
- Use independent human reviewers and report agreement; disagreement requires adjudication.
- Evaluate temporal applicability and jurisdiction explicitly; retrieval timestamp is not evidence of legal validity.

## Red-team and stress scenarios

Include ambiguous questions, conflicting versions, superseded text, missing pages, OCR corruption, prompt injection in retrieved content, unanswerable questions, paraphrases and questions outside jurisdiction. Heuristic injection detectors are triage signals, not security guarantees.

## Acceptance gates

No answer is eligible for automatic release solely because retrieval metrics are high. Require traceable evidence, correct version and jurisdiction, claim-level support, calibrated abstention, human review for unresolved conflicts and a reproducible locked benchmark.

## Required report

Record corpus snapshot/hash, authority metadata, query-set version, split strategy, retrieval configuration, ranking metrics, claim labels, reviewer agreement, citation checks, abstention, red-team outcomes and unresolved limitations.
