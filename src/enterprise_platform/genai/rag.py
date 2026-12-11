"""RAG interfaces and retrieval helpers. Plug in an approved embedding/LLM provider in deployment."""
from dataclasses import dataclass
from typing import Protocol
import math

class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...

@dataclass
class Chunk:
    document_id: str
    chunk_id: int
    text: str
    metadata: dict[str, str]


def chunk_text(document_id: str, text: str, chunk_size: int = 500, overlap: int = 50) -> list[Chunk]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0")
    words = text.split()
    chunks = []
    step = chunk_size - overlap
    for index, start in enumerate(range(0, len(words), step)):
        piece = " ".join(words[start:start + chunk_size])
        if piece:
            chunks.append(Chunk(document_id, index, piece, {"document_id": document_id}))
    return chunks


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right) or not left:
        raise ValueError("Vectors must have the same non-zero dimension")
    dot = sum(a * b for a, b in zip(left, right))
    norm = math.sqrt(sum(a * a for a in left)) * math.sqrt(sum(b * b for b in right))
    return dot / norm if norm else 0.0


def top_k(query_vector: list[float], vectors: list[tuple[str, list[float]]], k: int = 5) -> list[tuple[str, float]]:
    if k <= 0:
        raise ValueError("k must be positive")
    ranked = [(item_id, cosine_similarity(query_vector, vector)) for item_id, vector in vectors]
    return sorted(ranked, key=lambda item: item[1], reverse=True)[:k]
