"""
Check script to verify ClassifierService.predict() is working correctly.
Run from the backend directory: python checks/check_classifier.py
"""

import sys
from pathlib import Path

# Add backend root to path so imports resolve correctly
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.classifier_service import ClassifierService

# Sample tickets covering a range of expected categories
TEST_CASES = [
    ("I can't connect to the VPN from home", "Network"),
    ("The app keeps crashing when I open the dashboard", "Software"),
    ("My laptop screen is flickering constantly", "Hardware"),
    ("I forgot my password and my account is locked", "Access"),
    ("I was charged twice on my invoice this month", "Billing"),
    ("Outlook is not syncing my calendar", "Email"),
    ("I received a suspicious phishing email", "Security"),
]


def check_result_shape(result: dict, text: str) -> list[str]:
    """Return a list of error strings for any structural issues in the result."""
    errors = []
    if not isinstance(result, dict):
        errors.append(f"Expected dict, got {type(result).__name__}")
        return errors
    for key in ("category", "confidence", "all_probabilities"):
        if key not in result:
            errors.append(f"Missing key: '{key}'")
    if "category" in result and not isinstance(result["category"], str):
        errors.append(f"'category' should be str, got {type(result['category']).__name__}")
    if "confidence" in result:
        c = result["confidence"]
        if not isinstance(c, float):
            errors.append(f"'confidence' should be float, got {type(c).__name__}")
        elif not (0.0 <= c <= 1.0):
            errors.append(f"'confidence' {c:.4f} is outside [0, 1]")
    if "all_probabilities" in result:
        ap = result["all_probabilities"]
        if not isinstance(ap, dict):
            errors.append(f"'all_probabilities' should be dict, got {type(ap).__name__}")
        else:
            for k, v in ap.items():
                if not isinstance(v, float):
                    errors.append(f"all_probabilities['{k}'] should be float, got {type(v).__name__}")
    return errors


def main():
    print("=" * 60)
    print("  ClassifierService.predict() — verification check")
    print("=" * 60)

    service = ClassifierService()

    # Determine whether ML model loaded or fallback is active
    using_ml = service.model is not None and service.vectorizer is not None
    mode = "ML model" if using_ml else "fallback (keyword-based)"
    print(f"\nRunning in {mode} mode\n")

    passed = 0
    failed = 0

    for text, expected_category in TEST_CASES:
        try:
            result = service.predict(text)
        except Exception as exc:
            print(f"[FAIL] Exception on input:\n       \"{text}\"\n       {exc}\n")
            failed += 1
            continue

        errors = check_result_shape(result, text)
        category_match = result.get("category") == expected_category

        label = "[PASS]" if not errors else "[FAIL]"
        hint = f"  → got '{result.get('category')}', expected '{expected_category}'" if not category_match else ""
        confidence_str = f"{result.get('confidence', 0):.2%}" if "confidence" in result else "N/A"

        print(f"{label} \"{text[:55]}{'...' if len(text) > 55 else ''}\"")
        print(f"       category={result.get('category')!r}  confidence={confidence_str}{hint}")

        if errors:
            for err in errors:
                print(f"       ✗ {err}")
            failed += 1
        else:
            passed += 1

        print()

    print("-" * 60)
    print(f"  Results: {passed} passed, {failed} failed out of {len(TEST_CASES)} tests")

    # Spot-check: empty string should not raise
    print("\nSpot-check: empty string input ...")
    try:
        result = service.predict("")
        errors = check_result_shape(result, "")
        if errors:
            print(f"  [FAIL] Shape errors: {errors}")
            failed += 1
        else:
            print(f"  [PASS] category={result['category']!r}  confidence={result['confidence']:.2%}")
            passed += 1
    except Exception as exc:
        print(f"  [FAIL] Exception: {exc}")
        failed += 1

    print("=" * 60)
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
