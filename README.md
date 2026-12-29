# RegulaDocs — Regulatory Document Intelligence

[**Open the live interactive demo**](https://nasc5.github.io/reguladocs-document-intelligence/) · Free GitHub Pages static demonstration.


[![Tests](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/tests.yml) [![Quality and security](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/quality.yml) [![CodeQL](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/codeql.yml)

A Python/FastAPI application for ingesting public regulatory PDFs, extracting page-level text, indexing evidence and retrieving passages with source references.

## Capabilities
- PDF upload validation, size limits and SHA-256 deduplication.
- Page-aware text extraction and chunking.
- Search results linked to document and page.
- API-key protection for document ingestion, search, document listing and evidence-based answers.
- Optional OCR and OpenAI-compatible LLM adapter.
- SQLite by default, with PostgreSQL configuration documented.

## Run locally
Use Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
uvicorn projects.reguladocs.app.main:app --reload --port 8011
pytest -q
```

API docs: http://127.0.0.1:8011/docs

## Scope and validation
This is an experimental document-intelligence system, not a production document-management service. Search is lexical; semantic retrieval is not claimed. OCR requires Tesseract. External LLM use is optional and requires user-provided credentials. Review `DATA_AND_VALIDATION.md` before interpreting results.

## Security
Never commit credentials, personal documents or confidential employer data. See [SECURITY.md](SECURITY.md).

**Author:** Teresa Nascimento · Python · Statistics · Data Engineering · Energy Analytics


## Retrieval evaluation laboratory

The module projects/reguladocs/app/retrieval_evaluation.py provides:
- A deterministic BM25 ranker for offline experiments.
- Precision@k, Recall@k, MRR, MAP@k and nDCG@k.
- Macro aggregation across benchmark queries.
- Exact document/page citation precision against human-labelled evidence.

These utilities are an evaluation layer; the API's existing lexical retrieval
behavior is not silently replaced. Build a versioned benchmark with human
judgments and compare retrievers on the same corpus and query split. Retrieval
quality does not prove answer faithfulness. See
docs/RETRIEVAL_BENCHMARK_PROTOCOL.md for dataset design, paired comparisons,
unanswerable queries and prompt-injection evaluation.


## Busca híbrida e avaliação adversarial

O módulo `projects/reguladocs/app/hybrid_retrieval.py` combina BM25 e sobreposição lexical por Reciprocal Rank Fusion e oferece uma triagem heurística de padrões comuns de prompt injection em português e inglês. Isso é uma camada experimental offline: não substitui a busca da API nem constitui controle de segurança. Consulte `docs/HYBRID_RETRIEVAL_REDTEAM_PROTOCOL.md`.