"""Quick smoke test for ChromaDB 1.x compatibility."""
import chromadb
import shutil
import os

print(f"ChromaDB version: {chromadb.__version__}")

# Test PersistentClient
try:
    c = chromadb.PersistentClient(path="./test_chroma_tmp")
    print("✓ PersistentClient created")
except Exception as e:
    print(f"✗ PersistentClient failed: {e}")
    raise

# Test collection creation
try:
    col = c.get_or_create_collection(
        name="test_col",
        metadata={"hnsw:space": "cosine"},
    )
    print("✓ Collection created")
except Exception as e:
    print(f"✗ Collection creation failed: {e}")
    raise

# Test upsert
try:
    col.upsert(
        ids=["t1", "t2"],
        documents=[
            "vpn not connecting timeout error cannot authenticate",
            "printer not printing offline status paper jam",
        ],
        metadatas=[
            {"ticket_id": "t1", "subject": "VPN issue", "category": "Network",
             "priority": "High", "final_solution": "Renewed the expired VPN certificate."},
            {"ticket_id": "t2", "subject": "Printer offline", "category": "Hardware",
             "priority": "Medium", "final_solution": "Restarted the print spooler service."},
        ],
    )
    print("✓ Upsert succeeded")
except Exception as e:
    print(f"✗ Upsert failed: {e}")
    raise

# Test query
try:
    r = col.query(
        query_texts=["cannot connect to vpn from home"],
        n_results=2,
        include=["metadatas", "distances"],
    )
    distances = r["distances"][0]
    metadatas = r["metadatas"][0]
    print(f"✓ Query succeeded — top result: '{metadatas[0]['subject']}' "
          f"similarity={round(1 - distances[0]/2, 3)}")
except Exception as e:
    print(f"✗ Query failed: {e}")
    raise

# Cleanup
shutil.rmtree("./test_chroma_tmp", ignore_errors=True)
print("✓ Cleanup done")
print("\nAll checks passed — ChromaDB is working correctly.")
