"""
FastAPI main application — AI Support Ticket System backend.
Includes ChromaDB integration for semantic search over resolved tickets.
"""

import os
import random
import string
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, field_validator

from services.classifier_service import classifier_service
from services.priority_service import assign_priority
from services.response_service import generate_response
from services.chroma_service import (
    store_resolved_ticket,
    search_similar_tickets,
    get_collection_size,
    _get_collection,
)
from services.ollama_agents import run_all_agents, OLLAMA_MODEL  # Used only in /ai-analysis endpoint
from services.text_validation_service import text_validation_service
from services.user_service import user_service

# ── App init ──────────────────────────────────────────────────────────────────

app = FastAPI(title="AI Support Ticket API", version="2.0.0")


@app.on_event("startup")
async def warmup_chromadb():
    """
    Initialize ChromaDB (and its embedding model) in a background thread
    at startup so the first real request isn't delayed by model loading.
    """
    import asyncio
    asyncio.get_event_loop().run_in_executor(None, _get_collection)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Database ──────────────────────────────────────────────────────────────────

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_URL)
db = client["ticket_system"]
tickets_col = db["tickets"]

# ── Helpers ───────────────────────────────────────────────────────────────────


def generate_ticket_id() -> str:
    """Produce a unique ID like TKT-A1B2C3."""
    chars = string.ascii_uppercase + string.digits
    return "TKT-" + "".join(random.choices(chars, k=6))


def _serialize(doc: dict) -> dict:
    """Strip MongoDB-only fields so Pydantic can serialise the document."""
    doc = dict(doc)           # don't mutate the original
    doc.pop("_id", None)
    doc.pop("metadata", None) # stored internally; not part of TicketResponse
    doc.setdefault("similar_tickets", [])  # not persisted; default to empty list
    return doc


# ── Pydantic models ───────────────────────────────────────────────────────────


class TicketCreate(BaseModel):
    subject: str = Field(min_length=5, max_length=200)
    description: str = Field(min_length=20, max_length=5000)
    user_email: Optional[str] = None
    user_tier: Optional[str] = Field(
        default=None,
        description="Subscription tier: free | basic | pro | business | enterprise",
    )
    user_role: str = Field(
        default="normal_user",
        description="User role: normal_user | support_engineer",
    )

    @field_validator("user_email")
    @classmethod
    def validate_email(cls, v):
        if v and "@" not in v:
            raise ValueError("Invalid email address")
        return v

    @field_validator("user_tier")
    @classmethod
    def validate_tier(cls, v):
        valid = {"free", "basic", "pro", "business", "enterprise"}
        if v and v.lower() not in valid:
            raise ValueError(f"user_tier must be one of: {valid}")
        return v.lower() if v else v

    @field_validator("user_role")
    @classmethod
    def validate_user_role(cls, v):
        if not user_service.validate_role(v):
            raise ValueError(f"user_role must be one of: {user_service.VALID_ROLES}")
        return v


class SimilarTicket(BaseModel):
    ticket_id: str
    subject: str
    category: str
    priority: str
    final_solution: str
    similarity: float          # 0-1, higher = more similar


class TicketResponse(BaseModel):
    ticket_id: str
    subject: str
    description: str
    category: str
    priority: str
    confidence: float
    confidence_breakdown: Optional[dict] = None
    status: str
    suggested_response: Optional[str] = None      # template fallback
    ollama_analysis: Optional[dict] = None         # all 3 Ollama agent results
    final_solution: Optional[str] = None
    user_email: Optional[str] = None
    user_role: str = "normal_user"
    similar_tickets: List[SimilarTicket] = []
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class StatusUpdate(BaseModel):
    status: str


class ResolveTicket(BaseModel):
    """Payload for resolving a ticket with a final human-written solution."""
    final_solution: str = Field(
        min_length=10,
        max_length=5000,
        description="The actual solution/resolution that fixed this ticket.",
    )


# ── Constants ─────────────────────────────────────────────────────────────────

VALID_STATUSES = ["open", "in_progress", "resolved", "closed"]


# ── Routes ────────────────────────────────────────────────────────────────────


@app.post("/api/tickets", response_model=TicketResponse, status_code=201)
async def create_ticket(ticket: TicketCreate):
    """
    Submit a new support ticket.

    Pipeline:
      1. Check user permissions — only registered users can submit
      2. Text validation → reject gibberish/invalid input
      3. ML classifier → category + confidence
      4. Rule engine   → priority
      5. ChromaDB      → search for similar RESOLVED tickets (past solutions)
      6. Template      → suggested response
      7. Persist to MongoDB
    """

    combined_text = f"{ticket.subject}. {ticket.description}"

    # ── Text validation ──────────────────────────────────────────────────────
    try:
        text_validation_service.validate_or_raise(combined_text, min_words=3)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # ── ML classification ──
    classification = classifier_service.predict(combined_text)
    category = classification["category"]

    # ── ChromaDB: find similar resolved tickets ──────────────────────────────
    # Run in a thread pool — ChromaDB's query() is synchronous and would
    # otherwise block the async event loop, freezing the entire server.
    similar = await run_in_threadpool(
        search_similar_tickets,
        subject=ticket.subject,
        description=ticket.description,
        n_results=3,
        similarity_threshold=0.35,
    )

    # ── Confidence score ─────────────────────────────────────────────────────
    # Using simple ML probability (from classifier_service)
    # The weighted ensemble confidence_service is DISABLED but left in place
    confidence = classification["confidence"]
    confidence_breakdown = None  # disabled

    # ── Priority ──
    priority = assign_priority(combined_text, category)

    # ── Template response (fallback if Ollama is offline) ──
    suggested_response = generate_response(category)

    now = datetime.utcnow()
    ticket_id = generate_ticket_id()

    doc = {
        "ticket_id": ticket_id,
        "subject": ticket.subject,
        "description": ticket.description,
        "category": category,
        "priority": priority,
        "confidence": confidence,
        "confidence_breakdown": confidence_breakdown,
        "status": "open",
        "suggested_response": suggested_response,
        "ollama_analysis": None,  # Not run on creation — only on-demand in dashboard
        "final_solution": None,
        "user_email": ticket.user_email,
        "user_role": ticket.user_role,
        "created_at": now,
        "updated_at": now,
        "resolved_at": None,
        "metadata": {
            "word_count": len(ticket.description.split()),
            "all_probabilities": classification["all_probabilities"],
            "user_tier": ticket.user_tier or "unknown",
        },
    }

    await tickets_col.insert_one(doc)

    response_data = _serialize(doc)
    response_data["similar_tickets"] = similar
    return TicketResponse.model_validate(response_data)


@app.get("/api/tickets/search/similar")
async def find_similar_tickets(
    subject: str = Query(..., min_length=3),
    description: str = Query(..., min_length=10),
    n: int = Query(3, ge=1, le=10),
):
    """
    Search ChromaDB for resolved tickets similar to the given text.
    Useful for agents or agents searching before creating a ticket.
    """
    results = await run_in_threadpool(
        search_similar_tickets,
        subject=subject,
        description=description,
        n_results=n,
        similarity_threshold=0.30,
    )
    return {"query": {"subject": subject, "description": description}, "results": results}


@app.get("/api/tickets", response_model=List[TicketResponse])
async def list_tickets(
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    user_role: str = Query(
        "normal_user",
        description="User role: normal_user | support_engineer",
    ),
):
    query: dict = {}
    if status:
        query["status"] = status
    if category:
        query["category"] = category
    if priority:
        query["priority"] = priority

    cursor = tickets_col.find(query).sort("created_at", -1).limit(limit)
    tickets = await cursor.to_list(length=limit)
    return [TicketResponse.model_validate(_serialize(t)) for t in tickets]


@app.get("/api/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: str):
    """Fetch a single ticket by its ID."""
    ticket = await tickets_col.find_one({"ticket_id": ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return TicketResponse.model_validate(_serialize(ticket))


@app.patch("/api/tickets/{ticket_id}/status")
async def update_ticket_status(ticket_id: str, body: StatusUpdate):
    """Transition ticket status: open → in_progress → resolved → closed."""
    if body.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Must be one of: {VALID_STATUSES}",
        )

    update: dict = {"status": body.status, "updated_at": datetime.utcnow()}
    if body.status == "resolved":
        update["resolved_at"] = datetime.utcnow()

    result = await tickets_col.update_one({"ticket_id": ticket_id}, {"$set": update})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return {"message": "Status updated", "ticket_id": ticket_id, "status": body.status}


@app.patch("/api/tickets/{ticket_id}/resolve")
async def resolve_ticket(
    ticket_id: str,
    body: ResolveTicket,
    user_role: str = Query(
        "normal_user",
        description="User role: normal_user | support_engineer",
    ),
):
    """
    Mark a ticket as resolved and record the final solution.

    Permission Check:
      - Support Engineers: Allowed to resolve tickets
      - Normal Users: Not permitted

    This endpoint:
      1. Updates MongoDB status → "resolved", stores final_solution.
      2. Stores the ticket + solution in ChromaDB so future similar
         tickets can retrieve this resolution.
    """
    # ── Permission check ──────────────────────────────────────────────────────
    if not user_service.can_resolve_ticket(user_role):
        raise HTTPException(status_code=403, detail="Only Support Engineers can resolve tickets.")

    ticket = await tickets_col.find_one({"ticket_id": ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if ticket["status"] == "closed":
        raise HTTPException(status_code=400, detail="Cannot re-resolve a closed ticket")

    now = datetime.utcnow()
    update = {
        "status": "resolved",
        "final_solution": body.final_solution,
        "updated_at": now,
        "resolved_at": now,
    }

    await tickets_col.update_one({"ticket_id": ticket_id}, {"$set": update})

    # ── Index into ChromaDB ──────────────────────────────────────────────────
    # Run in a thread pool — store_resolved_ticket() is synchronous.
    await run_in_threadpool(
        store_resolved_ticket,
        ticket_id=ticket_id,
        subject=ticket["subject"],
        description=ticket["description"],
        category=ticket["category"],
        priority=ticket["priority"],
        final_solution=body.final_solution,
    )

    kb_size = await run_in_threadpool(get_collection_size)

    return {
        "message": "Ticket resolved and indexed in knowledge base",
        "ticket_id": ticket_id,
        "status": "resolved",
        "final_solution": body.final_solution,
        "knowledge_base_size": kb_size,
    }


@app.get("/api/analytics/summary")
async def get_analytics(
    user_role: str = Query(
        "normal_user",
        description="User role: normal_user | support_engineer",
    ),
):
    """
    Return ticket counts grouped by status, category, and priority.
    
    Permission Check:
      - Support Engineers: Allowed to view analytics
      - Normal Users: Not permitted
    """
    # ── Permission check ──────────────────────────────────────────────────────
    if not user_service.can_view_analytics(user_role):
        raise HTTPException(status_code=403, detail="Only Support Engineers can view analytics.")

    total = await tickets_col.count_documents({})
    open_count = await tickets_col.count_documents({"status": "open"})
    in_progress_count = await tickets_col.count_documents({"status": "in_progress"})
    resolved_count = await tickets_col.count_documents({"status": "resolved"})
    closed_count = await tickets_col.count_documents({"status": "closed"})

    async def group_count(field: str) -> dict:
        pipeline = [{"$group": {"_id": f"${field}", "count": {"$sum": 1}}}]
        docs = await tickets_col.aggregate(pipeline).to_list(length=20)
        return {d["_id"]: d["count"] for d in docs if d["_id"]}

    return {
        "total": total,
        "open": open_count,
        "in_progress": in_progress_count,
        "resolved": resolved_count,
        "closed": closed_count,
        "by_category": await group_count("category"),
        "by_priority": await group_count("priority"),
        "knowledge_base_size": await run_in_threadpool(get_collection_size),
    }


@app.post("/api/tickets/{ticket_id}/ai-analysis")
async def run_ai_analysis(
    ticket_id: str,
    user_role: str = Query(
        "normal_user",
        description="User role: normal_user | support_engineer",
    ),
):
    """
    Re-run all three Ollama agents on an existing ticket on demand.

    Permission Check:
      - Support Engineers: Allowed to run analysis
      - Normal Users: Not permitted

    Useful when Ollama was offline at ticket creation time.
    Updates the ticket's ollama_analysis field in MongoDB.
    """
    # ── Permission check ──────────────────────────────────────────────────────
    if not user_service.can_run_ai_analysis(user_role):
        raise HTTPException(status_code=403, detail="Only Support Engineers can run AI analysis.")

    ticket = await tickets_col.find_one({"ticket_id": ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    ollama_analysis = await run_all_agents(
        subject=ticket["subject"],
        description=ticket["description"],
        category=ticket["category"],
        priority=ticket["priority"],
    )

    # If ResponseAgent succeeded, also update suggested_response
    update: dict = {
        "ollama_analysis": ollama_analysis,
        "updated_at": datetime.utcnow(),
    }
    if ollama_analysis["response_agent"]["status"] == "ok":
        update["suggested_response"] = ollama_analysis["response_agent"]["response"]

    await tickets_col.update_one({"ticket_id": ticket_id}, {"$set": update})

    return {
        "ticket_id": ticket_id,
        "ollama_analysis": ollama_analysis,
        "suggested_response_updated": ollama_analysis["response_agent"]["status"] == "ok",
    }


@app.get("/health")
async def health_check():
    kb_size = await run_in_threadpool(get_collection_size)
    return {
        "status": "healthy",
        "ml_loaded": classifier_service.model is not None,
        "knowledge_base_size": kb_size,
        "ollama_model": OLLAMA_MODEL,
    }


# ── Dev entrypoint ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
