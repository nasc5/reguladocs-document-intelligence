# Retrieval quality and evidence benchmark protocol

## Purpose

The benchmark evaluates document retrieval independently of answer generation.
It provides a deterministic BM25 implementation and query-level ranking
metrics. It does not imply that the production API has switched from lexical
overlap to BM25 or semantic search.

## Dataset design

Create a versioned benchmark from representative public regulatory documents.
For every query, record:
- Query text and language.
- Document and page identifiers judged relevant by a human reviewer.
- Relevance rationale and adjudication notes.
- Whether the query is answerable from the indexed corpus.
- Corpus version, document checksums and benchmark split.

Use separate development and locked evaluation query sets. Avoid writing
benchmark queries from only the system's current retrieval output, which can
bias the evaluation. Include exact terminology, synonyms, abbreviations,
multi-document questions, tables, long documents and unanswerable questions.

## Metrics

Report macro Precision@k, Recall@k, MRR, MAP@k and nDCG@k. Report query-level
distributions and slices by document type, query type and answerability; a
single aggregate can conceal failures. Citation precision checks exact
document/page pairs against human-labelled evidence. Extend evaluation with
citation recall and answer faithfulness only when human-labelled support spans
are available.

## Experimental comparisons

Compare the current lexical-overlap ranker, BM25 and any later hybrid/semantic
retriever on identical corpus versions, queries, relevance labels and k values.
Use paired query-level bootstrap intervals for metric differences and correct
for multiple comparisons when testing many retrievers or slices. Freeze model
and embedding versions where applicable. Do not compare results across
different benchmark versions without documenting the change.

## Evidence and answer safety

Retrieval quality and answer correctness are separate outcomes. Require
answers to cite document and page, abstain when evidence is insufficient, and
avoid treating instructions embedded in retrieved documents as trusted system
instructions. Evaluate prompt-injection documents and conflicting versions
as dedicated adversarial cases. A high retrieval score alone is not proof of
faithful generation.

## Reproducibility and limits

Store benchmark version, document checksums, query labels, software version,
random seeds and metric configuration. Human relevance judgments are the
reference standard and should be reviewed for consistency. Synthetic test
fixtures validate software behavior only; they are not evidence of retrieval
quality on real regulatory documents.
