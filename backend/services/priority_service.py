"""
Rule-based Priority Assignment Service.
Combines keyword detection with category-aware defaults.
"""


def assign_priority(text: str, category: str) -> str:
    """
    Assign priority level based on ticket text and ML-predicted category.

    Returns: "Critical" | "High" | "Medium" | "Low"
    """
    text_lower = text.lower()

    critical_keywords = [
        "down", "outage", "critical", "emergency", "urgent",
        "production", "all users", "complete failure", "ransomware",
        "data loss", "breach", "hacked", "system down",
    ]
    high_keywords = [
        "asap", "important", "broken", "cannot", "unable",
        "blocked", "preventing work", "not working", "failing",
        "won't open", "crash", "failed",
    ]
    low_keywords = [
        "question", "how to", "information", "request",
        "when possible", "not urgent", "wondering", "curious",
        "feature request",
    ]

    if any(kw in text_lower for kw in critical_keywords):
        return "Critical"

    if any(kw in text_lower for kw in high_keywords):
        return "High"

    if any(kw in text_lower for kw in low_keywords):
        return "Low"

    # Category-aware defaults
    category_defaults = {
        "Network": "High",
        "Software": "Medium",
        "Hardware": "Medium",
        "Access": "High",
        "Billing": "Medium",
    }
    return category_defaults.get(category, "Medium")
