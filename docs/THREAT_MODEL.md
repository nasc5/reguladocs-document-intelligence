# Threat model

## Assets
Credentials, uploaded documents, source data, derived datasets, model artifacts, session history and cloud resources.

## Trust boundaries
HTTP clients, uploaded files, third-party APIs, LLM providers, public data catalogs, databases and cloud storage are separate trust zones.

## Principal threats
- Malicious or malformed uploads and resource-exhaustion payloads.
- Unauthorized access to write endpoints and session data.
- Prompt injection embedded in documents or user messages.
- Credential leakage through logs, commits or error messages.
- Duplicate/replayed webhooks and race conditions.
- Data poisoning, schema drift and incorrect temporal interpretation.
- Excessive cloud permissions or public object exposure.

## Baseline controls
Validate inputs, cap payload sizes, keep secrets out of Git, use TLS at deployment, scope credentials, avoid logging sensitive payloads, make webhook processing idempotent, preserve data provenance and test negative paths.

## Residual risks
This document is a design aid, not a security certification. A production deployment needs threat review against its actual infrastructure, identity model, data classification and operational procedures.
