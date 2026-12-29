# Security policy

Never commit credentials, tokens, private keys, personal data or confidential employer data. Configure secrets through environment variables or a deployment secret manager.

The API has no built-in development key: protected endpoints return HTTP 503 until `REGULADOCS_API_KEY` is configured, and reject missing or invalid keys. Generate a strong random key and provide it through the environment before using protected endpoints. Do not expose the service publicly without TLS, rate limiting, request-size controls, access logging with redaction, backup/restore procedures and an independent security review.

PDF ingestion enforces a byte-size limit, but document parsing and optional OCR still require operational CPU, memory and page-count limits before processing untrusted files at scale.

Report suspected vulnerabilities privately to the repository owner.
