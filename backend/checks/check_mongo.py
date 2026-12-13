"""
MongoDB Health Check
Run from the backend folder:  python check_mongo.py
"""

import sys
from datetime import datetime

# ── 1. Import ──────────────────────────────────────────────────────────────────
print("=" * 55)
print("  MongoDB Health Check")
print("=" * 55)

try:
    import pymongo
    from pymongo import MongoClient
    print(f"[✓] pymongo installed  (version: {pymongo.__version__})")
except ImportError:
    print("[✗] pymongo is NOT installed — run: pip install pymongo")
    sys.exit(1)

# ── 2. Connect ─────────────────────────────────────────────────────────────────
MONGO_URL = "mongodb://localhost:27017"
DB_NAME   = "ticket_system"
COL_NAME  = "tickets"

print(f"\n[~] Connecting to: {MONGO_URL}")

try:
    client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=3000)
    # Force an actual connection attempt
    client.admin.command("ping")
    print("[✓] Connection successful — server is reachable")
except Exception as e:
    print(f"[✗] Connection failed: {e}")
    print("    Is mongod running?  Try: mongod --dbpath <your-data-path>")
    sys.exit(1)

# ── 3. Database & collection ───────────────────────────────────────────────────
print(f"\n[~] Opening database '{DB_NAME}', collection '{COL_NAME}'")

try:
    db  = client[DB_NAME]
    col = db[COL_NAME]
    count = col.count_documents({})
    print(f"[✓] Collection accessible — {count} ticket(s) stored")
except Exception as e:
    print(f"[✗] Failed to access collection: {e}")
    sys.exit(1)

# ── 4. Write test ──────────────────────────────────────────────────────────────
TEST_ID = "__health_check__"
print("\n[~] Writing test document...")

try:
    col.insert_one({"_health": TEST_ID, "ts": datetime.utcnow()})
    print("[✓] Write successful")
except Exception as e:
    print(f"[✗] Write failed: {e}")
    sys.exit(1)

# ── 5. Read test ───────────────────────────────────────────────────────────────
print("\n[~] Reading test document back...")

try:
    doc = col.find_one({"_health": TEST_ID})
    if doc:
        print(f"[✓] Read successful — document found (ts: {doc['ts']})")
    else:
        print("[✗] Document not found after insert")
        sys.exit(1)
except Exception as e:
    print(f"[✗] Read failed: {e}")
    sys.exit(1)

# ── 6. Index check ─────────────────────────────────────────────────────────────
print("\n[~] Checking indexes on tickets collection...")

try:
    indexes = list(col.list_indexes())
    for idx in indexes:
        print(f"    • {idx['name']}  —  key: {dict(idx['key'])}")
    print(f"[✓] {len(indexes)} index(es) found")
except Exception as e:
    print(f"[!] Index check warning: {e}")

# ── 7. Cleanup ─────────────────────────────────────────────────────────────────
try:
    col.delete_one({"_health": TEST_ID})
    print("\n[✓] Test document cleaned up")
except Exception as e:
    print(f"\n[!] Cleanup warning: {e}")

# ── Summary ────────────────────────────────────────────────────────────────────
print("\n" + "=" * 55)
print("  All checks passed — MongoDB is working correctly!")
print(f"  Database '{DB_NAME}' has {count} ticket(s) in '{COL_NAME}'.")
print("=" * 55)
