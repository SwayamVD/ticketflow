"""
ML Training Script for Ticket Classification — ConfiTicketAI
Trains TF-IDF + selected classifier on 10,000 high-quality synthetic samples.
Uses data_loader.py for generation and label mapping.

CLASSIFIER SELECTION:
  Set MODEL_TYPE = "logistic" or "random_forest" to choose algorithm

Run: python train_classifier.py
"""

import sys
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix

# ── MODEL SELECTION ────────────────────────────────────────────────────────────
# Choose your classifier here:
#   "logistic"      → Logistic Regression (fast, 84% accuracy)
#   "random_forest" → Random Forest (slower, 90-95% accuracy)
MODEL_TYPE = "logistic"  # ← CHANGE THIS TO SWITCH MODELS
# ────────────────────────────────────────────────────────────────────────────────

# Import from data_loader
sys.path.insert(0, str(Path(__file__).parent))
from data_loader import load_training_data, train_val_test_split, ALL_CATEGORIES


def load_data():
    """Load high-quality synthetic training data from data_loader (10,000 samples)."""
    df = load_training_data(use_synthetic=True)
    texts = df["text"].tolist()
    labels = df["category"].tolist()
    print(f"✓ Loaded {len(texts)} samples from data_loader")
    print(f"✓ Categories: {sorted(set(labels))}")
    print(f"✓ Distribution:\n{df['category'].value_counts().to_dict()}")
    return texts, labels


def train_model():
    print("=" * 80)
    print("AI Support Ticket Classifier — Training Pipeline")
    print("=" * 80)

    # Load high-quality synthetic data
    print("\n[1/4] Loading training data from all sources...")
    data_dir = Path(__file__).parent / "datasets"
    df = load_training_data(data_dir=str(data_dir), use_synthetic=True)
    texts = df["text"].tolist()
    labels = df["category"].tolist()
    print(f"  ✓ Total samples: {len(texts)}")
    print(f"  ✓ Categories ({len(ALL_CATEGORIES)}): {ALL_CATEGORIES}")

    # Stratified split
    print("\n[2/4] Performing stratified 70/15/15 split...")
    train_df, val_df, test_df = train_val_test_split(df, train_ratio=0.70, val_ratio=0.15)
    X_train = train_df["text"].tolist()
    y_train = train_df["category"].tolist()
    X_val = val_df["text"].tolist()
    y_val = val_df["category"].tolist()
    X_test = test_df["text"].tolist()
    y_test = test_df["category"].tolist()
    print(f"  ✓ Train: {len(X_train)} | Val: {len(X_val)} | Test: {len(X_test)}")

    # TF-IDF vectorization
    print("\n[3/4] Training TF-IDF vectorizer...")
    vectorizer = TfidfVectorizer(
        max_features=2000,        # Increased from 1000 for 10 categories
        ngram_range=(1, 2),
        min_df=2,
        stop_words="english",
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_val_vec = vectorizer.transform(X_val)
    X_test_vec = vectorizer.transform(X_test)
    print(f"  ✓ Vocabulary size: {len(vectorizer.get_feature_names_out())}")

    # Logistic Regression with class weights to handle imbalance
    print("\n[4/4] Training classifier...")
    print(f"  Model Type: {MODEL_TYPE.upper()}")
    
    if MODEL_TYPE == "logistic":
        print("  Initializing Logistic Regression...")
        model = LogisticRegression(
            max_iter=3000,
            C=0.3,
            random_state=42,
            solver="lbfgs",
            n_jobs=-1,
            class_weight='balanced',
        )
    elif MODEL_TYPE == "random_forest":
        print("  Initializing Random Forest...")
        model = RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced',
        )
    else:
        raise ValueError(f"Unknown MODEL_TYPE: {MODEL_TYPE}. Use 'logistic' or 'random_forest'")
    
    model.fit(X_train_vec, y_train)

    # Validation metrics
    print("\n" + "=" * 80)
    print("VALIDATION SET PERFORMANCE")
    print("=" * 80)
    y_val_pred = model.predict(X_val_vec)
    val_accuracy = accuracy_score(y_val, y_val_pred)
    print(f"Validation Accuracy: {val_accuracy:.2%}")

    # Test metrics
    print("\n" + "=" * 80)
    print("TEST SET PERFORMANCE")
    print("=" * 80)
    y_test_pred = model.predict(X_test_vec)
    test_accuracy = accuracy_score(y_test, y_test_pred)
    print(f"Test Accuracy: {test_accuracy:.2%}")
    print("\nDetailed Classification Report:")
    print(classification_report(y_test, y_test_pred, digits=3))

    # Confusion matrix summary
    print("\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_test_pred, labels=sorted(set(y_test)))
    print(f"  Shape: {cm.shape} (10 categories)")

    # Save artifacts
    print("\n" + "=" * 80)
    print("SAVING ARTIFACTS")
    print("=" * 80)
    artifacts_dir = Path(__file__).parent / "artifacts"
    artifacts_dir.mkdir(exist_ok=True)
    joblib.dump(vectorizer, artifacts_dir / "vectorizer.pkl")
    joblib.dump(model, artifacts_dir / "model.pkl")
    print(f"✓ Vectorizer saved to {artifacts_dir}/vectorizer.pkl")
    print(f"✓ Model saved to {artifacts_dir}/model.pkl")

    print("\n" + "=" * 80)
    print("TRAINING COMPLETE")
    print("=" * 80)
    print(f"Classifier: {MODEL_TYPE.upper()}")
    print(f"Final Test Accuracy: {test_accuracy:.2%}")
    print(f"Model ready for production deployment.\n")

    return test_accuracy


if __name__ == "__main__":
    train_model()
