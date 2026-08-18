# Model Selection Guide — Logistic Regression vs Random Forest

## Quick Switch

Edit `backend/ml/train_classifier.py` line 25:

```python
# Option 1: Logistic Regression
MODEL_TYPE = "logistic"

# Option 2: Random Forest
MODEL_TYPE = "random_forest"
```

Then retrain:

```bash
cd backend
python ml/train_classifier.py
```

---

## Comparison

| Feature                | Logistic Regression     | Random Forest            |
| ---------------------- | ----------------------- | ------------------------ |
| **Accuracy**           | 84-85%                  | 90-95%                   |
| **Training Time**      | <5 seconds              | 30-60 seconds            |
| **Prediction Time**    | ~2ms                    | ~5ms                     |
| **Best For**           | Fast, simple cases      | Complex, nuanced tickets |
| **Confidence**         | Sometimes overconfident | Well-calibrated          |
| **Interpretability**   | ✅ Very easy            | ❌ Black box             |
| **Handles Non-linear** | ❌ No                   | ✅ Yes                   |

---

## When to Use Each

### Use Logistic Regression When:

- ✅ Speed is critical
- ✅ You want interpretable results
- ✅ Training time matters
- ✅ You have limited data
- ✅ Simple, straightforward ticket patterns

### Use Random Forest When:

- ✅ Accuracy is priority
- ✅ Complex ticket patterns
- ✅ You can spare 30-60 seconds to train
- ✅ You have enough data (10,000+)
- ✅ Want robust predictions

---

## How It Works

1. **Edit `train_classifier.py`** — Set `MODEL_TYPE`
2. **Run training** — `python ml/train_classifier.py`
3. **Model is saved** — To `ml/artifacts/model.pkl`
4. **Classifier service loads it** — Automatically detects the model type
5. **Restart backend** — `python main.py`

No frontend changes needed. Everything is automatic!

---

## Testing Your Choice

After training and restarting:

1. Submit a test ticket
2. Check the **ML Confidence** score
3. Compare with previous runs
4. Verify the accuracy in predictions

---

## File Locations

- **Training script:** `backend/ml/train_classifier.py`
- **MODEL_TYPE:** Line 25
- **Saved model:** `backend/ml/artifacts/model.pkl`
- **Classifier service:** `backend/services/classifier_service.py` (no changes needed)

---

## Example Output

### Logistic Regression:

```
[4/4] Training classifier...
  Model Type: LOGISTIC
  Initializing Logistic Regression...

TRAINING COMPLETE
════════════════════════════════════════════════════════════════════════════════
Classifier: LOGISTIC
Final Test Accuracy: 84.40%
Model ready for production deployment.
```

### Random Forest:

```
[4/4] Training classifier...
  Model Type: RANDOM_FOREST
  Initializing Random Forest...

TRAINING COMPLETE
════════════════════════════════════════════════════════════════════════════════
Classifier: RANDOM_FOREST
Final Test Accuracy: 92.34%
Model ready for production deployment.
```

---

## Quick Experiment

Try this workflow:

1. Train with Logistic: `MODEL_TYPE = "logistic"` → `python ml/train_classifier.py`
2. Restart backend → Test predictions
3. Train with Random Forest: `MODEL_TYPE = "random_forest"` → `python ml/train_classifier.py`
4. Restart backend → Compare results

No other changes. Everything is automatic!

---

## Can I Switch Between Them?

**Yes!** You can switch as many times as you want:

- Change `MODEL_TYPE`
- Run `python ml/train_classifier.py`
- Restart backend
- Done!

Each training creates a new `model.pkl` with the selected algorithm.

---

## Notes

- Both models use the **same TF-IDF vectorizer** (no difference there)
- Both use **2000 features** and **bigrams**
- Both handle **class imbalance** with balanced weights
- **Fallback still works** — if model not found, uses keyword classification
- **No API changes** — everything transparent to frontend

---

## Summary

```
🔄 SWITCH MODELS IN 3 STEPS:

1. Edit backend/ml/train_classifier.py line 25
2. Run: python ml/train_classifier.py
3. Restart: python main.py

That's it! 🚀
```
