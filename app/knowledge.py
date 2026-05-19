"""
Knowledge base: loads Markdown files from a directory, chunks them, computes
embeddings, retrieves top-K relevant chunks for a query via cosine similarity.

Uses sentence-transformers' all-MiniLM-L6-v2 (multilingual, 384-dim, ~80MB).
For production with German content, consider switching to a multilingual model
like paraphrase-multilingual-MiniLM-L12-v2.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


@dataclass
class Chunk:
    source: str
    text: str
    embedding: np.ndarray | None = None


class KnowledgeBase:
    def __init__(self, directory: str, chunk_size: int = 600, overlap: int = 100):
        self.directory = Path(directory)
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.chunks: list[Chunk] = []
        self.model: SentenceTransformer | None = None
        self.embeddings: np.ndarray | None = None

    def load(self) -> None:
        """Load all .md files, chunk them, compute embeddings."""
        if not self.directory.exists():
            self.directory.mkdir(parents=True, exist_ok=True)

        self.model = SentenceTransformer("all-MiniLM-L6-v2")

        for md_file in sorted(self.directory.glob("**/*.md")):
            text = md_file.read_text(encoding="utf-8")
            for chunk_text in self._chunk(text):
                self.chunks.append(Chunk(source=str(md_file.name), text=chunk_text))

        if self.chunks:
            texts = [c.text for c in self.chunks]
            self.embeddings = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

    def _chunk(self, text: str) -> list[str]:
        """Simple character-window chunking with overlap."""
        chunks = []
        start = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunks.append(text[start:end].strip())
            if end == len(text):
                break
            start = end - self.overlap
        return [c for c in chunks if c]

    def retrieve(self, query: str, top_k: int = 4) -> list[Chunk]:
        """Return top-K chunks by cosine similarity."""
        if not self.chunks or self.embeddings is None or self.model is None:
            return []
        q_emb = self.model.encode([query], convert_to_numpy=True, normalize_embeddings=True)[0]
        scores = self.embeddings @ q_emb
        top_idx = np.argsort(scores)[::-1][:top_k]
        return [self.chunks[i] for i in top_idx]
