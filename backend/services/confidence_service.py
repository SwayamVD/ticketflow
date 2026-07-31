"""
Confidence Score Engine
═══════════════════════════════════════════════════════════════════════════════

Final score = weighted ensemble of positive signals minus penalty deductions:

  confidence = (0.40 × model_confidence)   # ML classifier probability
             + (0.15 × similarity_score)   # ChromaDB best-match similarity
             + (0.20 × keyword_boost)      # domain keyword density
             + (0.10 × text_quality)       # description richness/detail
             + (0.10 × tier_trust)         # user subscription level
             - sentiment_penalty           # 0–0.20  frustration / urgency
             - sla_penalty                 # 0–0.15  time-pressure language

Result is clamped to [0.0, 1.0].
"""

import re
import math
from typing import Dict, List, Optional


# ══════════════════════════════════════════════════════════════════════════════
# Component weights
# ══════════════════════════════════════════════════════════════════════════════

W_MODEL      = 0.40
W_SIMILARITY = 0.15
W_KEYWORD    = 0.20
W_QUALITY    = 0.10
W_TIER       = 0.10
MAX_PENALTY_SENTIMENT = 0.20
MAX_PENALTY_SLA       = 0.15


# ══════════════════════════════════════════════════════════════════════════════
# Domain keyword banks  (used for keyword_boost)
# ══════════════════════════════════════════════════════════════════════════════

CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "Network": [
        "vpn", "wifi", "wi-fi", "internet", "connection", "network", "timeout",
        "dns", "ping", "proxy", "ethernet", "firewall", "bandwidth", "latency",
        "router", "ip", "ssl", "ssh", "tunnel", "packet",
    ],
    "Software": [
        "crash", "error", "bug", "freeze", "install", "update", "application",
        "app", "software", "exception", "stack trace", "null pointer", "500",
        "401", "403", "deploy", "build", "plugin", "extension", "script",
    ],
    "Hardware": [
        "printer", "laptop", "screen", "keyboard", "mouse", "monitor", "battery",
        "charger", "usb", "webcam", "fan", "dock", "docking", "cable", "driver",
        "device", "hardware", "peripheral", "disk", "memory",
    ],
    "Access": [
        "password", "login", "permission", "access", "locked", "account", "sso",
        "authentication", "credential", "2fa", "mfa", "token", "certificate",
        "active directory", "ldap", "okta", "saml", "oauth", "unlock",
    ],
    "Billing": [
        "invoice", "payment", "charge", "refund", "billing", "subscription",
        "receipt", "price", "discount", "renewal", "plan", "credit", "tax",
        "transaction", "invoice number", "overcharged", "duplicate",
    ],
}

# All known keywords flattened for a generic keyword density check
ALL_KEYWORDS: List[str] = [kw for kws in CATEGORY_KEYWORDS.values() for kw in kws]


# ══════════════════════════════════════════════════════════════════════════════
# Sentiment / SLA signal words
# ══════════════════════════════════════════════════════════════════════════════

FRUSTRATION_WORDS = [
    "angry", "furious", "frustrated", "unacceptable", "ridiculous", "terrible",
    "awful", "horrible", "disgusting", "useless", "worst", "pathetic",
    "still broken", "not fixed", "keeps happening", "same issue", "again",
    "completely broken", "fed up", "fed-up",
]

URGENCY_WORDS = [
    "urgent", "asap", "immediately", "right now", "emergency", "critical",
    "blocking", "cannot work", "production down", "outage", "all users affected",
    "deadline", "meeting", "presentation", "demo", "client waiting",
]

SLA_WORDS = [
    "sla", "breach", "overdue", "escalate", "escalation", "hours ago",
    "days ago", "waiting since", "still waiting", "no response", "ignored",
    "follow up", "follow-up", "second time", "third time", "fourth time",
    "ticket ignored", "not resolved yet",
]


# ══════════════════════════════════════════════════════════════════════════════
# Tier trust mapping
# ══════════════════════════════════════════════════════════════════════════════

TIER_SCORES: Dict[str, float] = {
    "enterprise": 1.0,
    "business":   0.8,
    "pro":        0.6,
    "basic":      0.4,
    "free":       0.2,
    "unknown":    0.3,   # default when tier not provided
}


# ══════════════════════════════════════════════════════════════════════════════
# Individual component calculators
# ══════════════════════════════════════════════════════════════════════════════

def _model_component(model_confidence: float) -> float:
    """Raw ML probability, already in [0, 1]."""
    return float(max(0.0, min(1.0, model_confidence)))


def _similarity_component(similar_tickets: List[Dict]) -> float:
    """
    Best ChromaDB cosine similarity from the top-3 results.
    Returns 0 if no similar tickets found.
    """
    if not similar_tickets:
        return 0.0
    best = max(t.get("similarity", 0.0) for t in similar_tickets)
    return float(max(0.0, min(1.0, best)))


def _keyword_boost_component(text: str, predicted_category: str) -> float:
    """
    Fraction of category-specific keywords present in the text.
    Rewards tickets that use precise domain vocabulary.

    Score = hits / len(category_keywords), capped at 1.0.
    """
    text_lower = text.lower()
    category_kws = CATEGORY_KEYWORDS.get(predicted_category, ALL_KEYWORDS)
    hits = sum(1 for kw in category_kws if kw in text_lower)
    # Normalise: hitting 5+ keywords → full score
    score = hits / max(1, min(len(category_kws), 5))
    return float(min(1.0, score))


def _text_quality_component(subject: str, description: str) -> float:
    """
    Measures how detailed and well-formed the ticket text is.

    Signals (each contributes ~0.20 to the score):
      1. Word count ≥ 30 words in description
      2. Description has ≥ 2 sentences
      3. Subject is specific (≥ 5 words)
      4. Contains numbers / error codes / versions
      5. No very short low-effort text (< 5 words total)
    """
    score = 0.0

    words = description.split()
    word_count = len(words)

    # 1. Word count — log-normalised, saturates at ~100 words → full mark
    score += min(1.0, math.log1p(word_count) / math.log1p(100)) * 0.30

    # 2. Sentence count in description (split on . ! ?)
    sentences = [s.strip() for s in re.split(r"[.!?]", description) if s.strip()]
    score += min(1.0, len(sentences) / 3) * 0.20

    # 3. Subject specificity (word count)
    subject_words = subject.split()
    score += min(1.0, len(subject_words) / 6) * 0.20

    # 4. Presence of technical signals: digits, error codes, version numbers
    has_technical = bool(re.search(r"\d+", description + " " + subject))
    score += 0.15 if has_technical else 0.0

    # 5. Not a one-liner (description ≥ 5 words)
    score += 0.15 if word_count >= 5 else 0.0

    return float(min(1.0, score))


def _tier_trust_component(user_tier: Optional[str]) -> float:
    """Map subscription tier to a trust score in [0, 1]."""
    tier_key = (user_tier or "unknown").lower().strip()
    return TIER_SCORES.get(tier_key, TIER_SCORES["unknown"])


def _sentiment_penalty(text: str) -> float:
    """
    Deduction for frustration or high emotional urgency language.
    The more signals present, the bigger the penalty (max 0.20).
    Logic: frustrated users tend to exaggerate — confidence in classification
    accuracy drops slightly because emotional text is noisier.
    """
    text_lower = text.lower()
    frustration_hits = sum(1 for w in FRUSTRATION_WORDS if w in text_lower)
    urgency_hits     = sum(1 for w in URGENCY_WORDS if w in text_lower)

    total_hits = frustration_hits + urgency_hits
    # Each hit contributes 0.04, capped at MAX_PENALTY_SENTIMENT
    penalty = min(MAX_PENALTY_SENTIMENT, total_hits * 0.04)
    return round(penalty, 4)


def _sla_penalty(text: str) -> float:
    """
    Deduction for time-pressure / SLA-breach language.
    Tickets written under deadline pressure are often less precise,
    so classification confidence takes a small hit.
    Max deduction: 0.15.
    """
    text_lower = text.lower()
    hits = sum(1 for w in SLA_WORDS if w in text_lower)
    penalty = min(MAX_PENALTY_SLA, hits * 0.05)
    return round(penalty, 4)


# ══════════════════════════════════════════════════════════════════════════════
# Public API
# ══════════════════════════════════════════════════════════════════════════════

def compute_confidence(
    *,
    model_confidence: float,
    subject: str,
    description: str,
    predicted_category: str,
    similar_tickets: List[Dict],
    user_tier: Optional[str] = None,
) -> Dict:
    """
    Compute the weighted ensemble confidence score.

    Returns a dict with the final score and a full breakdown of every component
    so it can be stored in metadata and shown in the UI.

    Parameters
    ----------
    model_confidence    : raw probability from LogisticRegression.predict_proba()
    subject             : ticket subject line
    description         : full ticket description
    predicted_category  : ML-predicted category label
    similar_tickets     : list of ChromaDB similar-ticket dicts (may be empty)
    user_tier           : subscription tier string (free/basic/pro/business/enterprise)
    """
    full_text = f"{subject} {description}"

    # ── Positive components ──────────────────────────────────────────────────
    c_model      = _model_component(model_confidence)
    c_similarity = _similarity_component(similar_tickets)
    c_keyword    = _keyword_boost_component(full_text, predicted_category)
    c_quality    = _text_quality_component(subject, description)
    c_tier       = _tier_trust_component(user_tier)

    raw_score = (
        W_MODEL      * c_model
        + W_SIMILARITY * c_similarity
        + W_KEYWORD    * c_keyword
        + W_QUALITY    * c_quality
        + W_TIER       * c_tier
    )

    # ── Penalties ────────────────────────────────────────────────────────────
    p_sentiment = _sentiment_penalty(full_text)
    p_sla       = _sla_penalty(full_text)

    final = max(0.0, min(1.0, raw_score - p_sentiment - p_sla))

    return {
        "confidence": round(final, 4),
        "breakdown": {
            "model_confidence":  round(c_model,      4),
            "similarity_score":  round(c_similarity, 4),
            "keyword_boost":     round(c_keyword,    4),
            "text_quality":      round(c_quality,    4),
            "tier_trust":        round(c_tier,       4),
            "sentiment_penalty": round(p_sentiment,  4),
            "sla_penalty":       round(p_sla,        4),
            "raw_before_penalty": round(raw_score,   4),
        },
    }
