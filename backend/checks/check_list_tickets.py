"""
Diagnostic script for the GET /api/tickets empty-response bug.

Reproduces the exact logic from the list_tickets endpoint and shows
what goes wrong when building TicketResponse objects from stored docs.

Run from the backend directory:
    python checks/check_list_tickets.py
"""

import sys
import asyncio
from pathlib import Path

# ── Path setup ────────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent.parent))

import os
from dotenv import load_dotenv  # optional — only if installed

try:
    load_dotenv(Path(__file__).parent.parent / ".env")
except Exception:
    pass  # dotenv not installed — env vars already set or using defaults

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")

# ── Imports ───────────────────────────────────────────────────────────────────
print("=" * 65)
print("  list_tickets diagnostic")
print("=" * 65)

try:
    from motor.motor_asyncio import AsyncIOMotorClient
    from pydantic import ValidationError
except ImportError as e:
    print(f"[FAIL] Missing dependency: {e}")
    sys.exit(1)

# Import the actual TicketResponse model so we test the real thing
try:
    from main import TicketResponse, _serialize
    print("[OK]  Imported TicketResponse and _serialize from main.py")
except Exception as e:
    print(f"[FAIL] Could not import from main.py: {e}")
    sys.exit(1)


# ── Async main ────────────────────────────────────────────────────────────────

async def run():
    client = AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=4000)

    try:
        await client.admin.command("ping")
        print(f"[OK]  Connected to MongoDB at {MONGO_URL}")
    except Exception as e:
        print(f"[FAIL] Cannot reach MongoDB: {e}")
        sys.exit(1)

    db = client["ticket_system"]
    tickets_col = db["tickets"]

    total = await tickets_col.count_documents({})
    print(f"[INFO] Total documents in tickets collection: {total}")

    if total == 0:
        print("\n[WARN] No tickets in DB — nothing to test.")
        sys.exit(0)

    # Replicate the exact query from list_tickets
    cursor = tickets_col.find({}).sort("created_at", -1).limit(50)
    raw_docs = await cursor.to_list(length=50)
    print(f"[INFO] Fetched {len(raw_docs)} documents from MongoDB\n")

    # ── Try building TicketResponse for each doc ──────────────────────────────
    ok_count = 0
    fail_count = 0

    for i, doc in enumerate(raw_docs):
        ticket_id = doc.get("ticket_id", f"<doc #{i}>")
        serialized = _serialize(dict(doc))  # copy so pop doesn't affect original

        try:
            TicketResponse(**serialized)
            ok_count += 1
        except ValidationError as ve:
            fail_count += 1
            print(f"[FAIL] ValidationError on ticket {ticket_id!r}:")
            for err in ve.errors():
                field = " → ".join(str(x) for x in err["loc"])
                print(f"       field={field!r}  type={err['type']}  msg={err['msg']}")
            # Show the raw field values that caused issues
            for err in ve.errors():
                field_key = err["loc"][0] if err["loc"] else None
                if field_key and field_key in serialized:
                    print(f"       raw value of {field_key!r}: {serialized[field_key]!r}")
            print()
        except Exception as exc:
            fail_count += 1
            print(f"[FAIL] Unexpected error on ticket {ticket_id!r}: {type(exc).__name__}: {exc}\n")

    print("-" * 65)
    print(f"[RESULT] {ok_count} OK  |  {fail_count} failed  |  {total} total in DB")

    if fail_count == 0 and ok_count > 0:
        print("\n[OK]  All documents deserialize fine — the issue is elsewhere.")
        print("      Likely causes to check:")
        print("      1. CORS: browser URL doesn't match allow_origins in main.py")
        print("         Allowed: http://localhost:3001, http://127.0.0.1:5173, http://localhost:5173")
        print("         Make sure your browser opens one of those exact origins.")
        print("      2. Backend not running or running on a different port.")
        print("      3. Frontend API base URL mismatch (currently: http://localhost:8000)")
        print("      4. A silent exception in the frontend catch block eating the error.")
    elif fail_count > 0:
        print(f"\n[FAIL] {fail_count} document(s) cannot be deserialized into TicketResponse.")
        print("       The endpoint raises a 500 / 422, frontend gets an error,")
        print("       the catch block fires, and tickets stays as [].")
        print("\n       Fix: add the missing/invalid fields shown above to the doc or model.")

    client.close()


if __name__ == "__main__":
    asyncio.run(run())
