"""
ChromaDB Health Check
Run from the backend folder:  python check_chroma.py
"""

import sys
from pathlib import Path

# ── 1. Import ──────────────────────────────────────────────────────────────────
print("=" * 55)
print("  ChromaDB Health Check")
print("=" * 55)

try:
    import chromadb
    from chromadb.config import Settings
    print(f"[✓] chromadb installed  (version: {chromadb.__version__})")
except ImportError:
    print("[✗] chromadb is NOT installed — run: pip install chromadb")
    sys.exit(1)

# ── 2. Connect ─────────────────────────────────────────────────────────────────
DB_PATH = str(Path(__file__).parent / "chroma_data")
print(f"\n[~] Connecting to persistent DB at: {DB_PATH}")

try:
    client = chromadb.PersistentClient(
        path=DB_PATH,
        settings=Settings(anonymized_telemetry=False),
    )
    print("[✓] PersistentClient created successfully")
except Exception as e:
    print(f"[✗] Failed to connect: {e}")
    sys.exit(1)

# ── 3. Collection ──────────────────────────────────────────────────────────────
COLLECTION_NAME = "resolved_tickets"
print(f"\n[~] Opening collection: '{COLLECTION_NAME}'")

try:
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    count = collection.count()
    print(f"[✓] Collection found — {count} document(s) stored")
except Exception as e:
    print(f"[✗] Collection error: {e}")
    sys.exit(1)

# ── 4. Write test ──────────────────────────────────────────────────────────────
TEST_ID = "__health_check__"
print("\n[~] Writing test document...")

try:
    collection.upsert(
        ids=[TEST_ID],
        documents=["ChromaDB health check test document"],
        metadatas=[{"test": "true"}],
    )
    print("[✓] Write successful")
except Exception as e:
    print(f"[✗] Write failed: {e}")
    sys.exit(1)

# ── 5. Query test ──────────────────────────────────────────────────────────────
print("\n[~] Running similarity query...")

try:
    results = collection.query(
        query_texts=["health check test"],
        n_results=1,
        include=["metadatas", "distances"],
    )
    dist = results["distances"][0][0]
    similarity = round(1.0 - (dist / 2.0), 4)
    print(f"[✓] Query successful — top result similarity: {similarity:.4f}")
except Exception as e:
    print(f"[✗] Query failed: {e}")
    sys.exit(1)

# ── 6. Cleanup test doc ────────────────────────────────────────────────────────
try:
    collection.delete(ids=[TEST_ID])
    print("[✓] Test document cleaned up")
except Exception as e:
    print(f"[!] Cleanup warning: {e}")

# ── Summary ────────────────────────────────────────────────────────────────────
print("\n" + "=" * 55)
print("  All checks passed — ChromaDB is working correctly!")
print(f"  Collection '{COLLECTION_NAME}' has {count} resolved ticket(s).")
print("=" * 55)
