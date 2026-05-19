"""
claude-finn-boilerplate — FastAPI app entry point.

A production-ready RAG chatbot using Anthropic Claude as LLM and a folder of
Markdown files as knowledge base. Streams responses via Server-Sent Events.
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.knowledge import KnowledgeBase
from app.routes import router

load_dotenv()

MAX_REQUESTS_PER_MIN = int(os.getenv("MAX_REQUESTS_PER_MIN", "30"))
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",")]

limiter = Limiter(key_func=get_remote_address, default_limits=[f"{MAX_REQUESTS_PER_MIN}/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load and index knowledge base on startup."""
    knowledge_dir = os.getenv("KNOWLEDGE_DIR", "./knowledge")
    app.state.kb = KnowledgeBase(knowledge_dir)
    app.state.kb.load()
    yield


app = FastAPI(
    title="claude-finn-boilerplate",
    description="Production-ready RAG chatbot with Anthropic Claude",
    version="0.1.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

app.include_router(router)

if os.path.isdir("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return {"name": "claude-finn-boilerplate", "version": "0.1.0", "status": "ok"}


@app.get("/demo")
async def demo():
    """Serve the demo page with the embedded widget."""
    return FileResponse("static/demo.html")


@app.get("/finn.js")
async def widget():
    """Serve the JS widget for site embedding."""
    return FileResponse("static/finn.js", media_type="application/javascript")
