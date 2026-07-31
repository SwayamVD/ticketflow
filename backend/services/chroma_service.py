"""
ChromaDB Service — semantic vector store for resolved ticket knowledge base.

Lifecycle:
  1. New ticket arrives → query ChromaDB for similar past resolved tickets.
  2. Ticket is resolved → store (subject + description + final_solution) as an embedding.

ChromaDB runs fully in-process (persistent mode), no separate server needed.
Data is stored at:  backend/chroma_data/
"""

import chromadb
from chromadb.config import Settings
from pathlib import Path
from typing import List, Dict, Optional
import re


# ── Persistent client ──────────────────────────────────────────────────────────

_DB_PATH = str(Path(__file__).parent.parent / "chroma_data")

_client = chromadb.PersistentClient(
    path=_DB_PATH,
    settings=Settings(anonymized_telemetry=False),
)

# Single collection holds all resolved tickets
_collection = _client.get_or_create_collection(
    name="resolved_tickets",
    metadata={"hnsw:space": "cosine"},   # cosine similarity for text
)


# ── Public API ─────────────────────────────────────────────────────────────────

def store_resolved_ticket(
    ticket_id: str,
    subject: str,
    description: str,
    category: str,
    priority: str,
    final_solution: str,
) -> None:
    """
    Embed and persist a resolved ticket into the ChromaDB collection.
    The text that gets embedded is:  subject + description
    The solution is stored as metadata so it can be retrieved later.

    If the ticket_id already exists (re-resolved), the record is updated.
    """
    document = _build_document(subject, description)
    metadata = {
        "ticket_id": ticket_id,
        "subject": subject,
        "category": category,
        "priority": priority,
        "final_solution": final_solution,
    }

    # Upsert so re-resolving a ticket updates rather than duplicates
    _collection.upsert(
        ids=[ticket_id],
        documents=[document],
        metadatas=[metadata],
    )
    print(f"✓ ChromaDB: stored resolved ticket {ticket_id}")


def search_similar_tickets(
    subject: str,
    description: str,
    n_results: int = 3,
    similarity_threshold: float = 0.35,
) -> List[Dict]:
    """
    Query ChromaDB for the top-N most semantically similar resolved tickets.

    Returns a list of dicts:
        [
            {
                "ticket_id":     str,
                "subject":       str,
                "category":      str,
                "priority":      str,
                "final_solution": str,
                "similarity":    float,   # 0-1, higher = more similar
            },
            ...
        ]

    Only entries whose cosine similarity exceeds `similarity_threshold` are returned.
    Returns [] if the collection is empty or no match clears the threshold.
    """
    total = _collection.count()
    if total == 0:
        return []

    # Never ask for more results than documents in the collection
    k = min(n_results, total)
    query_text = _build_document(subject, description)

    results = _collection.query(
        query_texts=[query_text],
        n_results=k,
        include=["metadatas", "distances"],
    )

    similar: List[Dict] = []
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]   # cosine distance [0, 2]; 0 = identical

    for meta, dist in zip(metadatas, distances):
        # Convert distance to similarity: similarity = 1 - (distance / 2)
        similarity = round(1.0 - (dist / 2.0), 4)
        if similarity >= similarity_threshold:
            similar.append(
                {
                    "ticket_id": meta["ticket_id"],
                    "subject": meta["subject"],
                    "category": meta["category"],
                    "priority": meta["priority"],
                    "final_solution": meta["final_solution"],
                    "similarity": similarity,
                }
            )

    # Sort highest similarity first
    similar.sort(key=lambda x: x["similarity"], reverse=True)
    return similar


def get_collection_size() -> int:
    """Return total number of resolved tickets stored in ChromaDB."""
    return _collection.count()


# ── Internal helpers ───────────────────────────────────────────────────────────

def _build_document(subject: str, description: str) -> str:
    """
    Combine subject and description into the single text string that will be
    embedded. Light normalisation keeps embeddings consistent.
    """
    combined = f"{subject.strip()}. {description.strip()}"
    # Collapse multiple whitespace / newlines
    combined = re.sub(r"\s+", " ", combined)
    return combined.strip()
