"""
ChromaDB Service — semantic vector store for resolved ticket knowledge base.

Lifecycle:
  1. New ticket arrives → query ChromaDB for similar past resolved tickets.
  2. Ticket is resolved → store (subject + description + final_solution) as an embedding.

ChromaDB runs fully in-process (persistent mode), no separate server needed.
Data is stored at:  backend/chroma_data/

Initialization is intentionally lazy: the PersistentClient and embedding model
are created on first use (inside a threadpool call), not at import time.
This prevents the sentence-transformers model download from blocking the
FastAPI startup / event loop.
"""

import chromadb
from chromadb.config import Settings
from pathlib import Path
from typing import List, Dict, Optional
import threading
import re


# ── Lazy singleton ─────────────────────────────────────────────────────────────

_DB_PATH = str(Path(__file__).parent.parent / "chroma_data")

_lock = threading.Lock()
_client: Optional[chromadb.PersistentClient] = None
_collection = None


def _get_collection():
    """
    Return the ChromaDB collection, initializing it on the first call.
    Thread-safe. Safe to call from a threadpool worker.
    """
    global _client, _collection
    if _collection is not None:
        return _collection
    with _lock:
        # Double-checked locking
        if _collection is not None:
            return _collection
        _client = chromadb.PersistentClient(
            path=_DB_PATH,
            settings=Settings(anonymized_telemetry=False),
        )
        _collection = _client.get_or_create_collection(
            name="resolved_tickets",
            metadata={"hnsw:space": "cosine"},
        )
        print("✓ ChromaDB collection ready")
        return _collection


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
    collection = _get_collection()
    document = _build_document(subject, description)
    metadata = {
        "ticket_id": ticket_id,
        "subject": subject,
        "category": category,
        "priority": priority,
        "final_solution": final_solution,
    }

    # Upsert so re-resolving a ticket updates rather than duplicates
    collection.upsert(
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

    Returns a list of dicts with keys:
        ticket_id, subject, category, priority, final_solution, similarity

    Only entries whose cosine similarity exceeds `similarity_threshold` are
    returned. Returns [] if the collection is empty or no match clears the
    threshold.
    """
    collection = _get_collection()
    total = collection.count()
    if total == 0:
        return []

    # Never ask for more results than documents in the collection
    k = min(n_results, total)
    query_text = _build_document(subject, description)

    results = collection.query(
        query_texts=[query_text],
        n_results=k,
        include=["metadatas", "distances"],
    )

    similar: List[Dict] = []
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]   # cosine distance [0, 2]; 0 = identical

    for meta, dist in zip(metadatas, distances):
        # Convert distance → similarity: similarity = 1 - (distance / 2)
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

    similar.sort(key=lambda x: x["similarity"], reverse=True)
    return similar


def get_collection_size() -> int:
    """
    Return the number of resolved tickets stored in ChromaDB.

    Uses the SQLite file directly when ChromaDB hasn't been initialized yet,
    so the analytics endpoint never blocks waiting for the embedding model.
    """
    # Fast path: collection already loaded, just call count()
    if _collection is not None:
        return _collection.count()

    # Slow path: ChromaDB not yet initialized — read the count directly from
    # the SQLite metadata store to avoid triggering the embedding model load.
    db_file = Path(_DB_PATH) / "chroma.sqlite3"
    if not db_file.exists():
        return 0
    try:
        import sqlite3
        con = sqlite3.connect(str(db_file))
        cur = con.execute(
            "SELECT COUNT(*) FROM embeddings "
            "WHERE segment_id = ("
            "  SELECT id FROM segments "
            "  WHERE collection_id = ("
            "    SELECT id FROM collections WHERE name = 'resolved_tickets'"
            "  ) LIMIT 1"
            ")"
        )
        row = cur.fetchone()
        con.close()
        return row[0] if row else 0
    except Exception:
        # If the schema differs, return 0 rather than crashing analytics
        return 0


# ── Internal helpers ───────────────────────────────────────────────────────────

def _build_document(subject: str, description: str) -> str:
    """
    Combine subject and description into the single string that gets embedded.
    Light normalisation keeps embeddings consistent.
    """
    combined = f"{subject.strip()}. {description.strip()}"
    combined = re.sub(r"\s+", " ", combined)
    return combined.strip()
