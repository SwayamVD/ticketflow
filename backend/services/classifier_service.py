import joblib
from pathlib import Path
from typing import Dict


def calculate_custom_confidence(raw_probability):
    """Calculate confidence score from ML model probability."""
    # Keep value between 0 and 1
    confidence = max(0.0, min(1.0, raw_probability))
    return confidence


class ClassifierService:
    def __init__(self):
        self.vectorizer = None
        self.model = None
        self.load_models()

    def load_models(self):
        """Load ML model and vectorizer from saved files."""
        artifacts_dir = Path(__file__).parent.parent / "ml" / "artifacts"
        vectorizer_path = artifacts_dir / "vectorizer.pkl"
        model_path = artifacts_dir / "model.pkl"

        if vectorizer_path.exists() and model_path.exists():
            self.vectorizer = joblib.load(vectorizer_path)
            self.model = joblib.load(model_path)
            print("✓ ML models loaded successfully")
        else:
            print("⚠ ML models not found. Run ml/train_classifier.py first.")

    def predict(self, text):
        """Predict ticket category and confidence."""
        if not self.model or not self.vectorizer:
            return self.fallback_predict(text)

        # Convert text to features using vectorizer
        features = self.vectorizer.transform([text])
        
        # Get prediction
        category = self.model.predict(features)[0]
        probabilities = self.model.predict_proba(features)[0]
        
        # Calculate confidence
        raw_confidence = float(probabilities.max())
        confidence = calculate_custom_confidence(raw_confidence)

        # Get all category probabilities
        classes = self.model.classes_
        all_probs = {cls: float(prob) for cls, prob in zip(classes, probabilities)}

        return {
            "category": category,
            "confidence": confidence,
            "all_probabilities": all_probs,
        }

    def fallback_predict(self, text):
        """Simple keyword-based classification if ML model not available."""
        text_lower = text.lower()

        keywords = {
            "Network": ["vpn", "wifi", "internet", "connection", "network", "timeout", "dns"],
            "Software": ["crash", "error", "bug", "freeze", "install", "update", "app"],
            "Hardware": ["printer", "laptop", "screen", "keyboard", "mouse", "monitor"],
            "Access": ["password", "login", "permission", "access", "locked", "account"],
            "Billing": ["invoice", "payment", "charge", "refund", "billing"],
            "Email": ["email", "mail", "inbox", "outlook", "calendar"],
            "Security": ["phishing", "malware", "virus", "ransomware", "breach"],
            "ServiceRequest": ["provision", "onboarding", "setup", "request"],
            "Database": ["database", "server", "sql", "backup", "storage"],
            "Auth": ["authentication", "login", "password", "sso", "ldap"],
        }

        # Count keyword matches for each category
        scores = {}
        for category, kws in keywords.items():
            count = sum(1 for kw in kws if kw in text_lower)
            scores[category] = count

        # Find best matching category
        best_category = max(scores, key=scores.get)
        confidence = 0.65 if scores[best_category] > 0 else 0.30

        return {
            "category": best_category,
            "confidence": confidence,
            "all_probabilities": {cat: 0.2 for cat in keywords},
        }

# Create single instance of classifier service
classifier_service = ClassifierService()
