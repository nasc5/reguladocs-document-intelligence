# RegulaDocs — ingestão documental e busca com evidências

API para receber PDFs técnicos/regulatórios públicos, extrair texto por página, indexar trechos e responder consultas com referências ao documento e à página.

## Stack
Python, FastAPI, pypdf, SQLite/PostgreSQL, API key, cliente TypeScript e adaptador opcional de LLM.

## Executar
```bash
pip install -r requirements.txt
uvicorn projects.reguladocs.app.main:app --reload --port 8011
```
Documentação interativa: http://127.0.0.1:8011/docs

## Endpoints
- `GET /health`
- `POST /documents` — upload PDF com `X-API-Key`
- `GET /documents`
- `POST /search` — busca lexical com referências de página
- `POST /answer` — resposta baseada nas evidências recuperadas

## Limitações
A busca é lexical, não um embedding search. OCR requer Tesseract. LLM é opcional e requer credenciais. SQLite é o padrão; PostgreSQL pode ser configurado por `DATABASE_URL`. Este é um protótipo de portfólio, não um serviço de produção.
