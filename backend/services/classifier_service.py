"""
Classifier Service — loads the trained ML model and makes predictions.
Falls back to keyword matching when the model artifacts are not found.
"""

import joblib
from pathlib import Path
from typing import Dict


class ClassifierService:
    def __init__(self):
        self.vectorizer = None
        self.model = None
        self._load_models()

    def _load_models(self):
        """Load saved model artifacts from disk."""
        artifacts_dir = Path(__file__).parent.parent / "ml" / "artifacts"
        vectorizer_path = artifacts_dir / "vectorizer.pkl"
        model_path = artifacts_dir / "model.pkl"

        if vectorizer_path.exists() and model_path.exists():
            self.vectorizer = joblib.load(vectorizer_path)
            self.model = joblib.load(model_path)
            print("✓ ML models loaded successfully")
        else:
            print("⚠  ML models not found — using keyword fallback. Run ml/train_classifier.py first.")

    def predict(self, text: str) -> Dict:
        """
        Predict ticket category for the given text.

        Returns:
            {
                'category': str,
                'confidence': float,
                'all_probabilities': dict[str, float]
            }
        """
        if not self.model or not self.vectorizer:
            return self._fallback_predict(text)

        X = self.vectorizer.transform([text])
        category = self.model.predict(X)[0]
        probabilities = self.model.predict_proba(X)[0]
        confidence = float(probabilities.max())

        classes = self.model.classes_
        all_probs = {cls: float(prob) for cls, prob in zip(classes, probabilities)}

        return {
            "category": category,
            "confidence": confidence,
            "all_probabilities": all_probs,
        }

    # ------------------------------------------------------------------
    # Fallback
    # ------------------------------------------------------------------
    def _fallback_predict(self, text: str) -> Dict:
        """Keyword-based classification when the ML model is unavailable."""
        text_lower = text.lower()

        keyword_map = {
            "Network": ["vpn", "wifi", "internet", "connection", "network", "timeout", "dns", "ping", "proxy", "ethernet"],
            "Software": ["crash", "error", "bug", "freeze", "install", "update", "application", "app", "software", "exception"],
            "Hardware": ["printer", "laptop", "screen", "keyboard", "mouse", "monitor", "battery", "charger", "usb", "webcam"],
            "Access": ["password", "login", "permission", "access", "locked", "account", "sso", "authentication", "credential"],
            "Billing": ["invoice", "payment", "charge", "refund", "billing", "subscription", "receipt", "invoice", "price"],
            "Email": ["email", "mail", "inbox", "outlook", "calendar", "smtp", "communication"],
            "Security": ["phishing", "malware", "virus", "ransomware", "breach", "security", "threat", "compromised"],
            "ServiceRequest": ["provision", "provisioning", "new request", "onboarding", "setup", "request"],
            "Database": ["database", "server", "sql", "backup", "storage", "cloud", "infrastructure"],
            "Auth": ["authentication", "login", "password", "sso", "ldap", "oauth", "2fa", "mfa"],
        }

        scores = {
            cat: sum(1 for kw in kws if kw in text_lower)
            for cat, kws in keyword_map.items()
        }
        best_category = max(scores, key=scores.get)
        confidence = 0.65 if scores[best_category] > 0 else 0.30

        return {
            "category": best_category,
            "confidence": confidence,
            "all_probabilities": {cat: 0.2 for cat in keyword_map},
        }


# Module-level singleton — imported by main.py
classifier_service = ClassifierService()
