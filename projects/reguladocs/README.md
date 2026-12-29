# RegulaDocs — ingestão documental e busca com evidências

API para receber PDFs técnicos/regulatórios públicos, extrair texto por página, indexar trechos e responder consultas com referências ao documento e à página.

## Stack
Python, FastAPI, pypdf, SQLite/PostgreSQL, API key, cliente TypeScript e adaptador opcional de LLM.

## Executar
```bash
pip install -r requirements.txt
export REGULADOCS_API_KEY='gere-uma-chave-segura-com-pelo-menos-32-caracteres'
uvicorn projects.reguladocs.app.main:app --reload --port 8011
```
Documentação interativa: http://127.0.0.1:8011/docs

## Endpoints
- `GET /health` e `GET /ready`
- Endpoints de documentos e busca exigem `X-API-Key`
- `POST /documents` — upload PDF com `X-API-Key`
- `GET /documents`
- `POST /search` — busca lexical com referências de página
- `POST /answer` — resposta baseada nas evidências recuperadas

## Limitações
A busca é lexical, não embedding search. OCR requer Tesseract. LLM é opcional e requer credenciais. SQLite é o padrão; PostgreSQL pode ser configurado por `DATABASE_URL`. Este é um protótipo de portfólio, não um serviço de produção.


## Proveniência e validação empírica

Use `projects/reguladocs/app/experiment_provenance.py` para gerar SHA-256 do arquivo de entrada e salvar manifestos de benchmark validados pelo contrato v1.0. O protocolo específico de dados, métricas, cortes de validação e limitações está em [EMPIRICAL_VALIDATION_RUNBOOK.md](../../docs/EMPIRICAL_VALIDATION_RUNBOOK.md). As regras de interoperabilidade entre os quatro projetos estão em [CROSS_PROJECT_BENCHMARK_INTEROPERABILITY.md](../../docs/CROSS_PROJECT_BENCHMARK_INTEROPERABILITY.md).
