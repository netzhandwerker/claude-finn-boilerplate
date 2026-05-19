# About this boilerplate

claude-finn-boilerplate is a minimal but production-ready RAG chatbot built on Anthropic Claude. It demonstrates how to embed a context-aware AI assistant on any website without storing prompts or responses.

## Stack

- FastAPI for the backend
- Anthropic Claude (claude-sonnet-4-6 by default) as the language model
- sentence-transformers for embeddings (all-MiniLM-L6-v2)
- Vanilla JavaScript for the widget — no React, no jQuery
- Server-Sent Events for streaming responses

## Why this exists

Most LLM chatbot tutorials skip the production concerns: rate limiting, CORS, consent, streaming, error handling, DSGVO compliance. This boilerplate covers all of that in under 500 lines of code.

## Production version

The production version running on netzhandwerker.de extends this skeleton with:
- Pseudonymisation of PII before sending to the LLM
- AWS Bedrock Frankfurt (Zero Data Retention) instead of direct Anthropic API
- Per-domain knowledge routing
- Cost tracking and alerting via Grafana
