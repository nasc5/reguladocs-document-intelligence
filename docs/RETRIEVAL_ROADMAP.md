# Retrieval roadmap

Current retrieval uses transparent lexical overlap and returns document/page provenance. This is intentionally explainable and works without external model credentials.

A production retrieval upgrade should be evaluated in stages:
1. PostgreSQL full-text search with language-aware tokenization.
2. pgvector embeddings with a versioned embedding model and index.
3. Hybrid lexical/vector retrieval with reciprocal-rank fusion.
4. Reranking on a labeled evaluation set.
5. Citation entailment checks and abstention when evidence is weak.
6. Regression evaluation using Recall@k, MRR, nDCG, citation precision and answer faithfulness.

Do not select an embedding model or claim better retrieval without a representative Portuguese regulatory-document benchmark. Treat document text as untrusted input and isolate it from system instructions.
