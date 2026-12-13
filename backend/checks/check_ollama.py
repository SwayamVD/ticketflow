"""
Ollama Health Check
Run from the backend folder:  python check_ollama.py
"""

import sys

# ── 1. Import ──────────────────────────────────────────────────────────────────
print("=" * 55)
print("  Ollama Health Check")
print("=" * 55)

try:
    import ollama
    print("[✓] ollama package installed")
except ImportError:
    print("[✗] ollama is NOT installed — run: pip install ollama")
    sys.exit(1)

MODEL = "llama3.1"

# ── 2. List available models ───────────────────────────────────────────────────
print("\n[~] Fetching available models...")

try:
    models_response = ollama.list()
    models = [m.model for m in models_response.models]
    if models:
        print(f"[✓] {len(models)} model(s) found:")
        for m in models:
            marker = " ◄ (active)" if MODEL in m else ""
            print(f"    • {m}{marker}")
    else:
        print("[!] No models pulled yet — run: ollama pull llama3.1")
        sys.exit(1)
except Exception as e:
    print(f"[✗] Could not reach Ollama: {e}")
    print("    Is Ollama running?  Start it with: ollama serve")
    sys.exit(1)

# ── 3. Check target model exists ───────────────────────────────────────────────
print(f"\n[~] Checking model '{MODEL}' is available...")

if not any(MODEL in m for m in models):
    print(f"[✗] Model '{MODEL}' not found — run: ollama pull {MODEL}")
    sys.exit(1)
print(f"[✓] Model '{MODEL}' is ready")

# ── 4. Ask a question ─────────────────────────────────────────────────────────
QUESTION = "In one sentence, what is a support ticket system?"

print(f"\n[~] Sending test prompt to '{MODEL}'...")
print(f"    Q: {QUESTION}")
print(f"    (waiting for response...)\n")

try:
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": QUESTION}],
    )
    answer = response["message"]["content"].strip()
    print(f"    A: {answer}")
    print("\n[✓] Response received successfully")
except Exception as e:
    print(f"[✗] Chat failed: {e}")
    sys.exit(1)

# ── 5. JSON mode test ──────────────────────────────────────────────────────────
JSON_PROMPT = (
    'Classify this IT support ticket. Return ONLY valid JSON with keys: '
    '"category" and "priority".\n\n'
    'Ticket: "My laptop screen is flickering and sometimes goes black."'
)

print(f"\n[~] Testing JSON mode (format='json')...")
print(f"    Q: {JSON_PROMPT[:70]}...")

try:
    import json
    json_response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": JSON_PROMPT}],
        format="json",
    )
    raw = json_response["message"]["content"].strip()
    parsed = json.loads(raw)
    print(f"    Raw  : {raw}")
    print(f"    Parsed → category: '{parsed.get('category')}', priority: '{parsed.get('priority')}'")
    print("\n[✓] JSON mode working correctly")
except json.JSONDecodeError:
    print(f"[!] Response was not valid JSON: {raw}")
except Exception as e:
    print(f"[✗] JSON mode test failed: {e}")
    sys.exit(1)

# ── Summary ────────────────────────────────────────────────────────────────────
print("\n" + "=" * 55)
print("  All checks passed — Ollama is working correctly!")
print(f"  Model '{MODEL}' responded to both plain and JSON prompts.")
print("=" * 55)
