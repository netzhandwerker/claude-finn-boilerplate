"""
Chat endpoint. Streams Anthropic Claude responses via Server-Sent Events.
Injects retrieved knowledge-base chunks into the system prompt.
"""
from __future__ import annotations

import json
import os
from typing import AsyncIterator

import anthropic
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

router = APIRouter()

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
CONSENT_REQUIRED = os.getenv("CONSENT_REQUIRED", "true").lower() == "true"

SYSTEM_PROMPT_TEMPLATE = """You are a helpful assistant embedded on a website.

Answer based primarily on the knowledge base below. If the answer is not in the
knowledge base, say so clearly rather than guessing. Be concise and direct.

Knowledge base:
{knowledge}
"""


class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., min_length=1, max_length=20)
    consent: bool = False


@router.post("/api/chat")
async def chat(request: Request, body: ChatRequest):
    if CONSENT_REQUIRED and not body.consent:
        raise HTTPException(status_code=400, detail="Consent required (DSGVO).")

    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(status_code=500, detail="ANTHROPIC_API_KEY not configured.")

    user_query = body.messages[-1].content
    kb = request.app.state.kb
    chunks = kb.retrieve(user_query, top_k=4)

    knowledge_block = "\n\n---\n\n".join(
        f"[Source: {c.source}]\n{c.text}" for c in chunks
    ) if chunks else "(empty knowledge base)"

    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(knowledge=knowledge_block)

    return StreamingResponse(
        _stream_claude(system_prompt, body.messages),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


async def _stream_claude(system: str, messages: list[ChatMessage]) -> AsyncIterator[str]:
    """Stream Claude response as Server-Sent Events."""
    client = anthropic.AsyncAnthropic()
    api_messages = [{"role": m.role, "content": m.content} for m in messages]

    try:
        async with client.messages.stream(
            model=CLAUDE_MODEL,
            max_tokens=1024,
            system=system,
            messages=api_messages,
        ) as stream:
            async for text in stream.text_stream:
                payload = json.dumps({"type": "delta", "text": text})
                yield f"data: {payload}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"
    except anthropic.APIError as e:
        err = json.dumps({"type": "error", "message": str(e)})
        yield f"data: {err}\n\n"
