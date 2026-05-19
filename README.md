# claude-finn-boilerplate

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

Production-ready boilerplate for embedding an Anthropic Claude RAG chatbot into any website. FastAPI backend, JavaScript widget, Markdown knowledge base, DSGVO-compliant consent flow.

This is the open-source skeleton of **FINN**, the chatbot running on [netzhandwerker.de](https://netzhandwerker.de) and its sub-brands.

## Features

- **RAG with Markdown files** — drop `.md` files into `knowledge/`, the system loads and chunks them at startup
- **Anthropic Claude** as LLM (works with `claude-opus-4-7`, `claude-sonnet-4-6`, `claude-haiku-4-5`)
- **Streaming responses** via Server-Sent Events
- **DSGVO consent gate** — widget asks for opt-in before opening a session
- **Rate limiting** per IP (default 30 req/min)
- **No prompt or response storage** — stateless by design, only anonymous request counters

## Quickstart

```bash
git clone https://github.com/netzhandwerker/claude-finn-boilerplate.git
cd claude-finn-boilerplate
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env: set ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:8000/demo` to see the widget in action.

## Architecture

```
Browser Widget (JS)
    │  POST /api/chat  (SSE)
    ▼
FastAPI app
    │  loads knowledge/*.md at startup
    │  retrieves top-K chunks by cosine similarity
    │  injects into system prompt
    ▼
Anthropic Claude API
    │  streams tokens back
    ▼
Browser Widget renders streamed reply
```

## Configuration

| Env var | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | required | Your Claude API key |
| `CLAUDE_MODEL` | `claude-sonnet-4-6` | Model identifier |
| `KNOWLEDGE_DIR` | `./knowledge` | Folder with `.md` files |
| `MAX_REQUESTS_PER_MIN` | `30` | Rate limit per IP |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins |
| `CONSENT_REQUIRED` | `true` | Enforce DSGVO consent gate |

## Integration into your site

```html
<script src="https://your-domain.tld/finn.js" defer></script>
<script>
  window.FINN_CONFIG = {
    apiUrl: 'https://your-domain.tld/api/chat',
    welcomeMessage: 'Hi! How can I help?',
    consentText: 'I agree that my message will be sent to Anthropic Claude for processing.'
  };
</script>
```

## What this is not

- **Not a multi-tenant SaaS** — single knowledge base per instance
- **Not a fine-tuning framework** — uses Claude out of the box
- **Not a database** — no message history, no analytics beyond request counts
- **Not free** — you pay Anthropic for API calls

## Production use

This boilerplate is the skeleton. The production version running on netzhandwerker.de adds:
- Pseudonymisation layer for PII in user messages
- AWS Bedrock Frankfurt (Zero Data Retention) instead of direct Anthropic API
- Per-domain knowledge base routing
- Telemetry to Grafana for cost tracking

If you need help adapting it for production, see [netzhandwerker.de](https://netzhandwerker.de).

## License

MIT. Use it, fork it, sell services built on it. No attribution required, no warranty given.

## Author

Built by [Daniel Wesseling](https://github.com/danielwesseling) at [Die Netzhandwerker](https://netzhandwerker.de).
