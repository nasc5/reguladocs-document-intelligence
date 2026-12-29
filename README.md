# RegulaDocs: busca e análise de documentos regulatórios

[Demonstração no navegador](https://nasc5.github.io/reguladocs-document-intelligence/)

[![Testes](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/tests.yml) [![Qualidade e segurança](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/quality.yml) [![CodeQL](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/nasc5/reguladocs-document-intelligence/actions/workflows/codeql.yml)

O RegulaDocs recebe arquivos PDF, extrai o texto por página e permite buscar trechos relacionados a uma consulta. Cada resultado mantém a referência ao documento e à página de origem, para que o conteúdo possa ser conferido no arquivo original.

A aplicação utiliza Python e FastAPI. O armazenamento pode ser feito em SQLite ou PostgreSQL. O OCR e a integração com um modelo de linguagem são opcionais.

## Funcionalidades

- Validação de arquivos PDF, limite de tamanho e identificação por SHA-256.
- Extração de texto com preservação da página de origem.
- Divisão do conteúdo em trechos para indexação.
- Busca lexical com referências ao documento e à página.
- Proteção dos endpoints por chave de API.
- Ferramentas offline para avaliar a recuperação de documentos e trechos.
- Experimentos com BM25, combinação de rankings e casos adversariais.

## Execução local

Requer Python 3.11 ou superior.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Defina uma chave local para a API e inicie o servidor:

```bash
export REGULADOCS_API_KEY='gere-uma-chave-segura-com-pelo-menos-32-caracteres'
uvicorn projects.reguladocs.app.main:app --reload --port 8011
```

A documentação interativa fica em http://127.0.0.1:8011/docs.

## Avaliação da busca

O módulo `projects/reguladocs/app/retrieval_evaluation.py` calcula Precision@k, Recall@k, MRR, MAP@k e nDCG@k em benchmarks offline. A avaliação de citações verifica se o documento e a página retornados correspondem à evidência identificada por revisores.

Há também um experimento de busca híbrida com BM25 e Reciprocal Rank Fusion. Esses módulos são utilizados para comparação e análise. Eles não substituem automaticamente a busca da API.

## Limitações

A busca principal é lexical. Não há recuperação semântica por embeddings ativada como comportamento padrão. O OCR depende da instalação do Tesseract. A integração com LLM é opcional e exige credenciais fornecidas por quem executa o sistema.

As métricas de recuperação indicam se os trechos relevantes foram encontrados. Não comprovam que uma resposta está correta, que uma citação sustenta semanticamente uma afirmação ou que um documento possui validade jurídica. A conferência da fonte e a revisão humana continuam necessárias.

Consulte `DATA_AND_VALIDATION.md` e os protocolos na pasta `docs/` antes de interpretar os resultados.

**Autora:** Teresa Nascimento
