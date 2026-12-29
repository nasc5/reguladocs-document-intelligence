# RegulaDocs: ingestão de documentos e busca por evidências

O módulo recebe arquivos PDF, extrai o texto por página, indexa trechos e permite realizar consultas com referência ao documento e à página de origem.

## Tecnologias

Python, FastAPI, pypdf, SQLite ou PostgreSQL, autenticação por API key, cliente TypeScript e adaptador opcional de LLM.

## Execução

```bash
pip install -r requirements.txt
export REGULADOCS_API_KEY='gere-uma-chave-segura-com-pelo-menos-32-caracteres'
uvicorn projects.reguladocs.app.main:app --reload --port 8011
```

A documentação interativa fica em http://127.0.0.1:8011/docs.

## Endpoints

- `GET /health` e `GET /ready` para verificar o estado da aplicação.
- `POST /documents` para enviar um PDF, com autenticação por `X-API-Key`.
- `GET /documents` para consultar os documentos cadastrados.
- `POST /search` para buscar trechos e referências de página.
- `POST /answer` para gerar uma resposta com base nas evidências recuperadas.

Os endpoints de documentos e busca exigem a chave configurada.

## Limitações

A busca padrão é lexical e não utiliza embeddings. O OCR depende da instalação do Tesseract. O uso de LLM é opcional e requer credenciais próprias. SQLite é o banco padrão; PostgreSQL pode ser configurado por `DATABASE_URL`.

A aplicação ainda não é um serviço de gestão documental em produção. A recuperação de trechos não comprova que uma resposta está correta nem que um documento é juridicamente aplicável. Consulte os protocolos de avaliação antes de interpretar os resultados.

## Proveniência e avaliação

O módulo `projects/reguladocs/app/experiment_provenance.py` calcula o SHA-256 dos arquivos de entrada e gera manifestos de benchmark validados pelo contrato v1.0. Os critérios de avaliação estão em [EMPIRICAL_VALIDATION_RUNBOOK.md](../../docs/EMPIRICAL_VALIDATION_RUNBOOK.md).
