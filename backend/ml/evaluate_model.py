"""
Model Evaluation Script
Displays confusion matrix, accuracy, precision, recall, and F1-score
Run: python evaluate_model.py
"""

import sys
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
)

# Import data loader
sys.path.insert(0, str(Path(__file__).parent))
from data_loader import load_training_data, train_val_test_split, ALL_CATEGORIES

# ── Load trained model ────────────────────────────────────────────────────────

artifacts_dir = Path(__file__).parent / "artifacts"

try:
    vectorizer = joblib.load(artifacts_dir / "vectorizer.pkl")
    model = joblib.load(artifacts_dir / "model.pkl")
    print("✓ Model loaded successfully\n")
except FileNotFoundError:
    print("❌ Model files not found. Run: python train_classifier.py")
    sys.exit(1)

# ── Load and prepare test data ────────────────────────────────────────────────

print("Loading test data...")
df = load_training_data(use_synthetic=True)
train_df, val_df, test_df = train_val_test_split(df)

X_test = test_df["text"].tolist()
y_test = test_df["category"].tolist()

# Vectorize test data
X_test_vec = vectorizer.transform(X_test)
print(f"✓ Test data: {len(X_test)} samples\n")

# ── Make predictions ──────────────────────────────────────────────────────────

print("Making predictions...")
y_pred = model.predict(X_test_vec)
y_pred_proba = model.predict_proba(X_test_vec)
print("✓ Predictions complete\n")

# ── Calculate metrics ─────────────────────────────────────────────────────────

accuracy = accuracy_score(y_test, y_pred)
precision_macro = precision_score(y_test, y_pred, average="macro", zero_division=0)
precision_weighted = precision_score(y_test, y_pred, average="weighted", zero_division=0)
recall_macro = recall_score(y_test, y_pred, average="macro", zero_division=0)
recall_weighted = recall_score(y_test, y_pred, average="weighted", zero_division=0)
f1_macro = f1_score(y_test, y_pred, average="macro", zero_division=0)
f1_weighted = f1_score(y_test, y_pred, average="weighted", zero_division=0)

# ── Print metrics ─────────────────────────────────────────────────────────────

print("=" * 80)
print("OVERALL METRICS")
print("=" * 80)
print(f"Accuracy:              {accuracy:.2%}")
print(f"Precision (Macro):     {precision_macro:.4f}")
print(f"Precision (Weighted):  {precision_weighted:.4f}")
print(f"Recall (Macro):        {recall_macro:.4f}")
print(f"Recall (Weighted):     {recall_weighted:.4f}")
print(f"F1-Score (Macro):      {f1_macro:.4f}")
print(f"F1-Score (Weighted):   {f1_weighted:.4f}")
print()

# ── Detailed classification report ────────────────────────────────────────────

print("=" * 80)
print("DETAILED CLASSIFICATION REPORT")
print("=" * 80)
print(classification_report(y_test, y_pred, labels=ALL_CATEGORIES, digits=4))

# ── Confusion matrix ──────────────────────────────────────────────────────────

cm = confusion_matrix(y_test, y_pred, labels=ALL_CATEGORIES)

print("=" * 80)
print("CONFUSION MATRIX")
print("=" * 80)

# Create DataFrame for better readability
cm_df = pd.DataFrame(
    cm,
    index=[f"True {cat}" for cat in ALL_CATEGORIES],
    columns=[f"Pred {cat}" for cat in ALL_CATEGORIES],
)

print("\nNumeric Confusion Matrix:")
print(cm_df.to_string())

# ── Per-class metrics ─────────────────────────────────────────────────────────

print("\n" + "=" * 80)
print("PER-CLASS METRICS")
print("=" * 80)

per_class_data = []
for i, category in enumerate(ALL_CATEGORIES):
    tp = cm[i, i]
    fp = cm[:, i].sum() - tp
    fn = cm[i, :].sum() - tp
    tn = cm.sum() - tp - fp - fn

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    support = cm[i, :].sum()

    per_class_data.append({
        "Category": category,
        "Precision": precision,
        "Recall": recall,
        "F1-Score": f1,
        "Support": int(support),
        "TP": int(tp),
    })

per_class_df = pd.DataFrame(per_class_data)
print(per_class_df.to_string(index=False))

# ── Visualize confusion matrix ────────────────────────────────────────────────

print("\n" + "=" * 80)
print("GENERATING CONFUSION MATRIX HEATMAP")
print("=" * 80)

plt.figure(figsize=(12, 10))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=ALL_CATEGORIES,
    yticklabels=ALL_CATEGORIES,
    cbar_kws={"label": "Count"},
)
plt.title("Confusion Matrix - Ticket Classification", fontsize=16, fontweight="bold")
plt.xlabel("Predicted Category", fontsize=12)
plt.ylabel("True Category", fontsize=12)
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)
plt.tight_layout()

output_path = Path(__file__).parent / "confusion_matrix.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"✓ Confusion matrix saved to: {output_path}")

# ── Summary statistics ────────────────────────────────────────────────────────

print("\n" + "=" * 80)
print("SUMMARY STATISTICS")
print("=" * 80)

# Diagonal elements (correct predictions)
correct = np.diag(cm).sum()
total = cm.sum()
print(f"Total Predictions:     {int(total)}")
print(f"Correct Predictions:   {int(correct)} ({correct/total:.2%})")
print(f"Incorrect Predictions: {int(total - correct)} ({(total-correct)/total:.2%})")
print()

# Most confused categories
print("Most Confused Pairs (top 5):")
confusion_pairs = []
for i in range(len(ALL_CATEGORIES)):
    for j in range(len(ALL_CATEGORIES)):
        if i != j:  # Exclude diagonal
            confusion_pairs.append({
                "True": ALL_CATEGORIES[i],
                "Predicted": ALL_CATEGORIES[j],
                "Count": cm[i, j],
            })

confusion_pairs_sorted = sorted(confusion_pairs, key=lambda x: x["Count"], reverse=True)[:5]
for idx, pair in enumerate(confusion_pairs_sorted, 1):
    if pair["Count"] > 0:
        print(f"  {idx}. {pair['True']:15} → {pair['Predicted']:15} ({pair['Count']:3} times)")

print()

# Best and worst performing categories
print("Category Performance:")
best_category = per_class_df.loc[per_class_df["F1-Score"].idxmax()]
worst_category = per_class_df.loc[per_class_df["F1-Score"].idxmin()]

print(f"  Best:  {best_category['Category']:15} (F1: {best_category['F1-Score']:.4f})")
print(f"  Worst: {worst_category['Category']:15} (F1: {worst_category['F1-Score']:.4f})")

print("\n" + "=" * 80)
print("✓ Evaluation complete!")
print("=" * 80)
