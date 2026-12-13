"""
Ollama Agent Pipeline
═══════════════════════════════════════════════════════════════════════════════

Six specialised agents that run against a local Ollama LLM instance.

  Agent 1 — ResponseAgent       : generates a personalised support response
  Agent 2 — SecurityAgent       : detects security threats / suspicious intent
  Agent 3 — ClassifierAgent     : zero-shot category + priority classification
  Agent 4 — SentimentAgent      : analyzes user sentiment and frustration level
  Agent 5 — PriorityPredictAgent: predicts ticket priority based on content
  Agent 6 — SLADeadlineAgent    : predicts SLA deadline based on category/priority
"""

import asyncio
import json
import os
import re
from typing import Dict, Optional

import ollama

# ── Config ────────────────────────────────────────────────────────────────────

OLLAMA_BASE   = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL  = os.getenv("OLLAMA_MODEL", "llama3.1")
AGENT_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "120"))   # seconds


# ── Low-level helper ──────────────────────────────────────────────────────────

async def _chat(system_prompt: str, user_prompt: str, json_mode: bool = False) -> str:
    """
    Call Ollama using ollama.chat().
    json_mode=True adds "format":"json" — use only for Agents 2 & 3 which
    must return structured JSON. Agent 1 returns free text so leave it False.
    """
    try:
        messages = [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()},
        ]
        
        if json_mode:
            response = ollama.chat(
                model=OLLAMA_MODEL,
                messages=messages,
                format="json",
            )
        else:
            response = ollama.chat(
                model=OLLAMA_MODEL,
                messages=messages,
            )
        
        return response["message"]["content"].strip()
    except Exception as e:
        raise Exception(f"Ollama chat failed: {str(e)}")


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

SECURITY_SYSTEM = """
You are a cybersecurity analyst reviewing IT support tickets for security threats.

CRITICAL RULE: Only classify as a threat if there is actual evidence of security-related activity.
Do NOT classify normal technical problems as security threats.

Examples:
- "Email crashes on startup" = NOT a threat (technical issue)
- "Email client shows suspicious login from unknown location" = IS a threat

Detect only these REAL security signals:
- Social engineering or phishing attempts
- Credential harvesting or password fishing
- Actual malware or ransomware indicators
- Data exfiltration intent
- Insider threat indicators
- Suspicious access requests
- Urgency manipulation tactics (fake IT support requests, etc.)

If NO suspicious behavior is present, return:
- threat_detected: false
- threat_level: "none"
- threat_types: []
- indicators: []
- recommendation: "No security concerns detected. This is a technical support issue."
- safe_to_proceed: true

You MUST respond with a JSON object containing exactly these fields:
- threat_detected: boolean
- threat_level: one of none, low, medium, high, critical
- threat_types: array of strings naming detected threat types
- indicators: array of strings quoting specific suspicious phrases found
- recommendation: a single sentence for the support team
- safe_to_proceed: boolean
"""

async def run_security_agent(subject: str, description: str) -> Dict:
    user_prompt = f"""Review this ticket for security threats:

Subject: {subject}
Description: {description}

Look only for ACTUAL security threats, not general technical problems.
Return JSON:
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
        }


# ══════════════════════════════════════════════════════════════════════════════
# Agent 3 — Zero-Shot Classifier Agent
# ══════════════════════════════════════════════════════════════════════════════

CLASSIFIER_SYSTEM = """
You are an expert IT support ticket classifier with deep knowledge of IT infrastructure.
Follow these critical rules:

1. Base decisions on actual evidence in the ticket, not assumptions
2. Do NOT assume "account", "access", or "login" = Authentication
3. Use phrases like "may indicate", "likely", "could be" when cause is uncertain
4. Never output 100% confidence unless completely certain
5. Consistency: if another agent classified it, consider that context

Your task is to classify the support ticket into ONE of these exact 10 categories:

CATEGORIES:
1. Network     : VPN, WiFi, internet, connection, DNS, firewall, latency, bandwidth, router, proxy, ethernet, ping, timeout, connectivity
2. Software    : application crash, software error, bug, freeze, install, update, dependency, compatibility, exception, stack trace
3. Hardware    : printer, laptop, desktop, screen, keyboard, mouse, monitor, USB, webcam, battery, charger, hard drive, SSD, RAM
4. Access      : password reset, login issue, account lock, permission denied, authentication, SSO, LDAP, unlock, two-factor
5. Billing     : invoice, payment, subscription, refund, charge, credit card, payment method, overcharged, duplicate charge
6. Email       : email not working, Outlook, Gmail, email client, inbox, calendar, send/receive, SMTP, email synchronization
7. Security    : phishing, malware, virus, ransomware, security breach, compromise, threat, suspicious activity, data theft, unauthorized access
8. ServiceRequest : onboarding, provisioning, new user setup, account creation, resource allocation, new equipment request
9. Database    : database connection, SQL error, query timeout, data corruption, backup, restore, database access, performance
10. Auth       : authentication failure, login problem, credential issue, OAuth, SAML, Kerberos, MFA, 2FA, token, certificate

CLASSIFICATION RULES:
- Read the entire ticket carefully - do NOT skim
- If a keyword appears but context contradicts it, follow the context, not the keyword
- Example: "My account works at home but not at the office" = likely Network, not Auth (even though "account" is mentioned)
- Choose the PRIMARY category (main reported issue)
- Security takes priority if you detect actual security concerns (phishing, malware, etc.)
- Hardware takes priority over Network if it's a physical device failure
- If multiple categories seem equally valid, use lower confidence and suggest alternative

Output format (JSON):
- category: exact match from the 10 above
- category_confidence: 0.0-1.0 (reflect actual certainty, not importance)
- reasoning: one sentence explaining the classification based on evidence
- keywords_found: array of actual keywords from the ticket that support this classification
- alternative_category: next best category if unsure, or null if very confident
"""

async def run_classifier_agent(subject: str, description: str) -> Dict:
    user_prompt = f"""Classify this support ticket using evidence-based reasoning:

Subject: {subject}
Description: {description}

Analyze carefully. Base your decision on actual evidence, not keyword matching.
Return JSON:
{{"category": "Network/Software/Hardware/Access/Billing/Email/Security/ServiceRequest/Database/Auth", "category_confidence": 0.0, "reasoning": "...", "keywords_found": [], "alternative_category": null}}"""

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
            }
        return {
            "category": "Unknown",
            "category_confidence": 0.0,
            "reasoning": "Could not parse LLM classification response.",
            "keywords_found": [],
            "alternative_category": None,
            "agent": "ClassifierAgent",
            "model": OLLAMA_MODEL,
            "status": "parse_error",
            "error": "LLM response was not valid JSON",
        }
    except Exception as e:
        return {
            "category": "Unknown",
            "category_confidence": 0.0,
            "reasoning": "Classification unavailable — Ollama may be offline.",
            "keywords_found": [],
            "alternative_category": None,
            "agent": "ClassifierAgent",
            "model": OLLAMA_MODEL,
            "status": "error",
            "error": str(e),
        }


# ══════════════════════════════════════════════════════════════════════════════
# Agent 4 — Sentiment Analysis Agent
# ══════════════════════════════════════════════════════════════════════════════

SENTIMENT_SYSTEM = """
You are a sentiment analysis expert for IT support tickets.

RULES:
1. Base sentiment on ACTUAL evidence in the ticket, not assumptions
2. Do NOT assign high frustration unless the user's wording clearly indicates it
3. Use simple categories: Positive, Neutral, Negative (not "Very Positive", etc.)
4. Frustration score reflects actual anger/urgency language present in the ticket

Actual frustration indicators:
- Explicit anger words: "angry", "furious", "frustrated", "fed up"
- Repeated complaints: "still broken", "keeps happening", "again"
- Urgency markers: "ASAP", "emergency", "critical", "deadline"
- Waiting language: "still waiting", "no response", "ignored"

Normal technical language does NOT indicate frustration:
- "The email client is not working" = Neutral (problem reporting, not frustration)
- "I have an issue with WiFi" = Neutral (factual description)
- "I can't print from my laptop" = Neutral (describing a problem)

Output fields:
- sentiment_level: Positive, Neutral, or Negative (not "Very" variants)
- frustration_score: 0.0-1.0 representing actual frustration language found
- detected_emotions: array of emotion keywords actually found in text
- user_satisfaction: 0.0-1.0 based on explicit satisfaction indicators
- recommendation: brief note for support team about handling tone
"""

async def run_sentiment_agent(subject: str, description: str) -> Dict:
    user_prompt = f"""Analyze the sentiment and frustration level based only on ACTUAL evidence in the ticket:

Subject: {subject}
Description: {description}

Assign sentiment: Positive, Neutral, or Negative (no "Very" variants).
Only assign frustration if there's explicit anger/urgency language.
Return JSON:
{{"sentiment_level": "Positive/Neutral/Negative", "frustration_score": 0.0, "detected_emotions": [], "user_satisfaction": 0.0, "recommendation": "..."}}"""

    try:
        raw = await _chat(SENTIMENT_SYSTEM, user_prompt, json_mode=True)
        parsed = _safe_json(raw)
        if parsed:
            return {
                **parsed,
                "agent": "SentimentAgent",
                "model": OLLAMA_MODEL,
                "status": "ok",
                "error": None,
            }
        return {
            "sentiment_level": "Neutral",
            "frustration_score": 0.0,
            "detected_emotions": [],
            "user_satisfaction": 0.5,
            "recommendation": "Could not parse sentiment — assume neutral.",
            "agent": "SentimentAgent",
            "model": OLLAMA_MODEL,
            "status": "parse_error",
            "error": "LLM response was not valid JSON",
        }
    except Exception as e:
        return {
            "sentiment_level": "Neutral",
            "frustration_score": 0.0,
            "detected_emotions": [],
            "user_satisfaction": 0.5,
            "recommendation": "Sentiment analysis unavailable — Ollama may be offline.",
            "agent": "SentimentAgent",
            "model": OLLAMA_MODEL,
            "status": "error",
            "error": str(e),
        }


# ══════════════════════════════════════════════════════════════════════════════
# Agent 5 — Priority Prediction Agent
# ══════════════════════════════════════════════════════════════════════════════

PRIORITY_SYSTEM = """
You are an expert at predicting support ticket priority.

CRITICAL RULES:
1. Base priority on BUSINESS IMPACT, not technical severity
2. Do NOT automatically assign High/Critical to every issue
3. Do NOT output 100% confidence unless the priority is determined by explicit rule
4. Use phrases like "appears to", "likely", "could be" when uncertain
5. Consider actual evidence: how many users, is work blocked, business criticality

Priority guidelines:
- Critical: Production down, data loss, security breach, ALL users affected, business stops
- High: Single user/dept completely blocked, urgent deadline, significant revenue impact
- Medium: Degraded functionality, workaround available, non-critical systems, some users affected
- Low: Cosmetic issue, feature request, general question, no urgency, workaround exists

Example: "My email is slow" = Medium (inconvenient but not blocking)
Example: "No one can access the database" = Critical (production impact, all users)
Example: "Printer won't print" = Low-Medium (depends on how many users, what printer)

Output fields:
- predicted_priority: one of Critical, High, Medium, Low
- confidence: 0.0-1.0 (reflect actual certainty, not importance)
- urgency_signals: array of actual signals found in ticket
- impact_assessment: brief description of business impact based on evidence
- recommendation: recommended response time (e.g., "Respond within 30 minutes")
"""

async def run_priority_agent(subject: str, description: str, category: str) -> Dict:
    user_prompt = f"""Predict priority based on BUSINESS IMPACT:

Category: {category}
Subject: {subject}
Description: {description}

Do NOT assign high priority just because it's a technical issue.
Base decision on: how many users affected, is work blocked, business impact.
Return JSON:
{{"predicted_priority": "Critical/High/Medium/Low", "confidence": 0.0, "urgency_signals": [], "impact_assessment": "...", "recommendation": "..."}}"""

    try:
        raw = await _chat(PRIORITY_SYSTEM, user_prompt, json_mode=True)
        parsed = _safe_json(raw)
        if parsed:
            return {
                **parsed,
                "agent": "PriorityPredictAgent",
                "model": OLLAMA_MODEL,
                "status": "ok",
                "error": None,
            }
        return {
            "predicted_priority": "Medium",
            "confidence": 0.5,
            "urgency_signals": [],
            "impact_assessment": "Could not parse priority prediction — assuming medium impact.",
            "recommendation": "Assign based on manual triage.",
            "agent": "PriorityPredictAgent",
            "model": OLLAMA_MODEL,
            "status": "parse_error",
            "error": "LLM response was not valid JSON",
        }
    except Exception as e:
        return {
            "predicted_priority": "Medium",
            "confidence": 0.5,
            "urgency_signals": [],
            "impact_assessment": "Priority prediction unavailable.",
            "recommendation": "Ollama may be offline — manual triage required.",
            "agent": "PriorityPredictAgent",
            "model": OLLAMA_MODEL,
            "status": "error",
            "error": str(e),
        }


# ══════════════════════════════════════════════════════════════════════════════
# Agent 6 — SLA Deadline Prediction Agent
# ══════════════════════════════════════════════════════════════════════════════

SLA_SYSTEM = """
You are an SLA management expert predicting ticket resolution deadlines.

CRITICAL RULE: Use the ticket's final category and priority to calculate SLA.
Do NOT invent a new category or contradict the classification.
If ticket is Network + Medium priority, calculate SLA using those values.

Standard SLA deadlines (typical):
- Critical: 1 hour response, 4 hours resolution
- High: 4 hour response, 24 hours resolution
- Medium: 8 hour response, 48 hours resolution
- Low: 24 hour response, 5 days resolution

Category adjustments (multiply by base SLA):
- Security: -50% (faster response needed)
- Network: +50% (often complex diagnosis)
- Hardware: +1 day (may need physical components)
- Billing: Standard (administrative, predictable)
- Email: Standard (most issues resolved quickly)
- Software: Standard (depends on complexity)
- Database: +50% (requires careful handling)
- Access/Auth: Standard (usually quick resolution)
- ServiceRequest: 1 business day response (provisioning)

Output fields:
- response_deadline_hours: decimal hours from now for first response
- resolution_deadline_hours: decimal hours from now for full resolution
- sla_level: the priority level used (Critical/High/Medium/Low)
- adjusted_for_category: brief explanation of adjustment applied
- escalation_rule: condition for escalating (or "None" if unlikely to escalate)
"""

async def run_sla_agent(subject: str, description: str, category: str, priority: str) -> Dict:
    user_prompt = f"""Calculate SLA deadlines using the ticket's category and priority:

Category: {category}
Priority: {priority}
Subject: {subject}
Description: {description}

Base response/resolution times on the priority level.
Adjust by category if applicable.
Do NOT create new categories - use only what is provided.
Return JSON:
{{"response_deadline_hours": 0.0, "resolution_deadline_hours": 0.0, "sla_level": "Critical/High/Medium/Low", "adjusted_for_category": "...", "escalation_rule": "..."}}"""

    try:
        raw = await _chat(SLA_SYSTEM, user_prompt, json_mode=True)
        parsed = _safe_json(raw)
        if parsed:
            return {
                **parsed,
                "agent": "SLADeadlineAgent",
                "model": OLLAMA_MODEL,
                "status": "ok",
                "error": None,
            }
        return {
            "response_deadline_hours": 24.0,
            "resolution_deadline_hours": 72.0,
            "sla_level": "Medium",
            "adjusted_for_category": "Could not parse SLA calculation — using default.",
            "escalation_rule": "None",
            "agent": "SLADeadlineAgent",
            "model": OLLAMA_MODEL,
            "status": "parse_error",
            "error": "LLM response was not valid JSON",
        }
    except Exception as e:
        return {
            "response_deadline_hours": 24.0,
            "resolution_deadline_hours": 72.0,
            "sla_level": "Medium",
            "adjusted_for_category": "SLA prediction unavailable.",
            "escalation_rule": "Manual SLA assignment required.",
            "agent": "SLADeadlineAgent",
            "model": OLLAMA_MODEL,
            "status": "error",
            "error": str(e),
        }



# ══════════════════════════════════════════════════════════════════════════════
# Orchestrator — run all 6 agents concurrently
# ══════════════════════════════════════════════════════════════════════════════

async def run_all_agents(
    subject: str,
    description: str,
    category: str,
    priority: str,
) -> Dict:
    response_result, security_result, classifier_result, sentiment_result, priority_result, sla_result = await asyncio.gather(
        run_response_agent(subject, description, category, priority),
        run_security_agent(subject, description),
        run_classifier_agent(subject, description),
        run_sentiment_agent(subject, description),
        run_priority_agent(subject, description, category),
        run_sla_agent(subject, description, category, priority),
        return_exceptions=False,
    )

    all_errored = all(
        r.get("status") == "error"
        for r in [response_result, security_result, classifier_result, sentiment_result, priority_result, sla_result]
    )

    return {
        "response_agent":   response_result,
        "security_agent":   security_result,
        "classifier_agent": classifier_result,  # Now only returns category (no priority)
        "sentiment_agent":  sentiment_result,
        "priority_agent":   priority_result,    # Separate agent for priority
        "sla_agent":        sla_result,
        "ollama_model":     OLLAMA_MODEL,
        "agents_available": not all_errored,
    }
