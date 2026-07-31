"""
Ollama Agent Pipeline
═══════════════════════════════════════════════════════════════════════════════

Three specialised agents that run against a local Ollama LLM instance.

  Agent 1 — ResponseAgent      : generates a personalised support response
  Agent 2 — SecurityAgent      : detects security threats / suspicious intent
  Agent 3 — ClassifierAgent    : zero-shot category + priority classification

Root cause of Agent 2/3 failures (fixed here):
  Ollama llama3.1 activates its internal JSON parser when the system prompt
  contains "Respond ONLY with valid JSON" + a literal {…} schema block.
  The schema examples contained  true | false  and  "none" | "low" | …
  which are not valid JSON values, causing a 500 from Ollama's validator.

Fix applied:
  - System prompts describe fields in plain English only (no JSON schema block).
  - The concrete JSON template is placed in the USER turn as a fill-in example,
    where Ollama does not apply format validation.
  - "format": "json"  is added to the payload so Ollama uses proper JSON mode.
  - Agent 1 keeps "format": "json" too for consistency (it already worked
    without it, but explicit is safer).
"""

import asyncio
import json
import os
import re
from typing import Dict, Optional

import httpx

# ── Config ────────────────────────────────────────────────────────────────────

OLLAMA_BASE   = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL  = os.getenv("OLLAMA_MODEL", "llama3.1")
AGENT_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "120"))   # seconds


# ── Low-level helper ──────────────────────────────────────────────────────────

async def _chat(system_prompt: str, user_prompt: str, json_mode: bool = False) -> str:
    """
    Call Ollama /api/chat.
    json_mode=True adds "format":"json" — use only for Agents 2 & 3 which
    must return structured JSON. Agent 1 returns free text so leave it False.
    """
    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user",   "content": user_prompt.strip()},
        ],
    }
    if json_mode:
        payload["format"] = "json"

    async with httpx.AsyncClient(timeout=AGENT_TIMEOUT) as client:
        resp = await client.post(f"{OLLAMA_BASE}/api/chat", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"].strip()


def _safe_json(text: str) -> Optional[dict]:
    """
    Extract the first JSON object from the LLM response.
    Tries the full text first, then falls back to regex extraction.
    """
    # Try the whole string first (works when json_mode=True)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Fallback: find first {...} block
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return None


# ══════════════════════════════════════════════════════════════════════════════
# Agent 1 — Response Agent
# ══════════════════════════════════════════════════════════════════════════════

# No JSON schema in system prompt — plain instructions only.
RESPONSE_SYSTEM = """
You are a senior IT support specialist writing replies to end-users.

Rules:
- Be professional, empathetic, and concise.
- Provide 3-5 specific, actionable troubleshooting steps tailored to the ticket.
- End with a clear next-step or escalation path.
- Do NOT include greetings like "Dear" — start directly with the helpful content.
- Plain text only, no markdown headers.
"""

async def run_response_agent(
    subject: str,
    description: str,
    category: str,
    priority: str,
) -> Dict:
    user_prompt = f"""Support Ticket Details
Subject    : {subject}
Category   : {category}
Priority   : {priority}
Description: {description}

Write a helpful, specific support response for this ticket."""

    try:
        # Free-text output — do NOT use json_mode here
        reply = await _chat(RESPONSE_SYSTEM, user_prompt, json_mode=False)
        return {
            "response": reply,
            "agent": "ResponseAgent",
            "model": OLLAMA_MODEL,
            "status": "ok",
            "error": None,
        }
    except Exception as e:
        return {
            "response": None,
            "agent": "ResponseAgent",
            "model": OLLAMA_MODEL,
            "status": "error",
            "error": str(e),
        }


# ══════════════════════════════════════════════════════════════════════════════
# Agent 2 — Security Agent
# ══════════════════════════════════════════════════════════════════════════════

# FIX: system prompt has NO literal JSON block — only plain-English field
# descriptions.  The JSON template lives in the user turn where Ollama's
# format validator does not apply.
SECURITY_SYSTEM = """
You are a cybersecurity analyst reviewing IT support tickets for security threats.

Detect any of these signals:
- Social engineering or phishing attempts
- Credential harvesting or password fishing
- Malware or ransomware indicators
- Data exfiltration intent
- Insider threat indicators
- Suspicious access requests
- Urgency manipulation tactics

You must respond with a JSON object containing exactly these fields:
- threat_detected: boolean
- threat_level: one of none, low, medium, high, critical
- threat_types: array of strings naming detected threat types
- indicators: array of strings quoting specific suspicious phrases found
- recommendation: a single sentence for the support team
- safe_to_proceed: boolean
"""

async def run_security_agent(subject: str, description: str) -> Dict:
    # The JSON template is in the USER turn — not the system prompt.
    # This prevents Ollama from running format validation on the schema itself.
    user_prompt = f"""Ticket Subject    : {subject}
Ticket Description: {description}

Analyse the ticket above for security threats.
Return your analysis as a JSON object with this exact structure:
{{"threat_detected": true or false, "threat_level": "none/low/medium/high/critical", "threat_types": [], "indicators": [], "recommendation": "...", "safe_to_proceed": true or false}}"""

    try:
        raw = await _chat(SECURITY_SYSTEM, user_prompt, json_mode=True)
        parsed = _safe_json(raw)
        if parsed:
            return {
                **parsed,
                "agent": "SecurityAgent",
                "model": OLLAMA_MODEL,
                "status": "ok",
                "error": None,
                "raw": raw,
            }
        return {
            "threat_detected": False,
            "threat_level": "none",
            "threat_types": [],
            "indicators": [],
            "recommendation": "Could not parse security analysis — manual review recommended.",
            "safe_to_proceed": True,
            "agent": "SecurityAgent",
            "model": OLLAMA_MODEL,
            "status": "parse_error",
            "error": "LLM response was not valid JSON",
            "raw": raw,
        }
    except Exception as e:
        return {
            "threat_detected": False,
            "threat_level": "none",
            "threat_types": [],
            "indicators": [],
            "recommendation": "Security check unavailable — Ollama may be offline.",
            "safe_to_proceed": True,
            "agent": "SecurityAgent",
            "model": OLLAMA_MODEL,
            "status": "error",
            "error": str(e),
            "raw": None,
        }


# ══════════════════════════════════════════════════════════════════════════════
# Agent 3 — Zero-Shot Classifier Agent
# ══════════════════════════════════════════════════════════════════════════════

# FIX: same pattern — plain-English field descriptions in system prompt,
# JSON template example in the user turn only.
CLASSIFIER_SYSTEM = """
You are an expert IT support ticket classifier.

Categories you must choose from (pick exactly one):
- Network  : VPN, WiFi, internet, DNS, firewall, latency issues
- Software : application crashes, bugs, errors, install or update failures
- Hardware : physical devices such as laptop, printer, monitor, keyboard, mouse
- Access   : passwords, login, permissions, account locks, SSO
- Billing  : invoices, payments, subscriptions, refunds, charges

Priority levels (pick exactly one):
- Critical : production down, data loss, security breach, all users affected
- High     : single user completely blocked, urgent deadline
- Medium   : degraded functionality, workaround available
- Low      : cosmetic issue, feature request, general question

You must respond with a JSON object containing exactly these fields:
- category: one of the five category names above
- priority: one of Critical, High, Medium, Low
- category_confidence: a decimal number between 0.0 and 1.0
- priority_confidence: a decimal number between 0.0 and 1.0
- reasoning: one sentence explaining the classification
- tags: an array of short keyword strings relevant to this ticket
"""

async def run_classifier_agent(subject: str, description: str) -> Dict:
    # JSON template in the USER turn — not the system prompt.
    user_prompt = f"""Ticket Subject    : {subject}
Ticket Description: {description}

Classify the ticket above and return a JSON object with this exact structure:
{{"category": "Network/Software/Hardware/Access/Billing", "priority": "Critical/High/Medium/Low", "category_confidence": 0.0, "priority_confidence": 0.0, "reasoning": "...", "tags": []}}"""

    try:
        raw = await _chat(CLASSIFIER_SYSTEM, user_prompt, json_mode=True)
        parsed = _safe_json(raw)
        if parsed:
            return {
                **parsed,
                "agent": "ClassifierAgent",
                "model": OLLAMA_MODEL,
                "status": "ok",
                "error": None,
                "raw": raw,
            }
        return {
            "category": "Unknown",
            "priority": "Medium",
            "category_confidence": 0.0,
            "priority_confidence": 0.0,
            "reasoning": "Could not parse LLM classification response.",
            "tags": [],
            "agent": "ClassifierAgent",
            "model": OLLAMA_MODEL,
            "status": "parse_error",
            "error": "LLM response was not valid JSON",
            "raw": raw,
        }
    except Exception as e:
        return {
            "category": "Unknown",
            "priority": "Medium",
            "category_confidence": 0.0,
            "priority_confidence": 0.0,
            "reasoning": "Classification unavailable — Ollama may be offline.",
            "tags": [],
            "agent": "ClassifierAgent",
            "model": OLLAMA_MODEL,
            "status": "error",
            "error": str(e),
            "raw": None,
        }


# ══════════════════════════════════════════════════════════════════════════════
# Orchestrator — run all 3 agents concurrently
# ══════════════════════════════════════════════════════════════════════════════

async def run_all_agents(
    subject: str,
    description: str,
    category: str,
    priority: str,
) -> Dict:
    response_result, security_result, classifier_result = await asyncio.gather(
        run_response_agent(subject, description, category, priority),
        run_security_agent(subject, description),
        run_classifier_agent(subject, description),
        return_exceptions=False,
    )

    all_errored = all(
        r.get("status") == "error"
        for r in [response_result, security_result, classifier_result]
    )

    return {
        "response_agent":   response_result,
        "security_agent":   security_result,
        "classifier_agent": classifier_result,
        "ollama_model":     OLLAMA_MODEL,
        "agents_available": not all_errored,
    }
