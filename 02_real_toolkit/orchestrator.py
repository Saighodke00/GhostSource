#!/usr/bin/env python3
"""
orchestrator.py — Stages 2 & 3: AI cleanup + AI translation
Uses Groq's free API (no local compute needed — good for lower-spec laptops).

Setup:
    1. Sign up free, no credit card: https://console.groq.com
    2. Create an API key there
    3. Set it as an environment variable before running:
         export GROQ_API_KEY="your_key_here"      (Mac/Linux)
         setx GROQ_API_KEY "your_key_here"         (Windows, new terminal after)

Usage:
    python3 orchestrator.py functions_export.json --target python
"""
import json, requests, sys, argparse, re, os, time

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"  # Groq free-tier model (no credit card needed).
                                   # If you get "model not found", check
                                   # console.groq.com/docs/models for the current
                                   # free list. Alternative free option:
                                   # "meta-llama/llama-4-scout-17b-16e-instruct"
API_KEY = os.environ.get("GROQ_API_KEY")

if not API_KEY:
    print("ERROR: set GROQ_API_KEY environment variable first. See top of this file.")
    sys.exit(1)

def call_llm(prompt, max_tokens=800, retries=3):
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": max_tokens,
    }
    for attempt in range(retries):
        resp = requests.post(GROQ_URL, headers=headers, json=body, timeout=60)
        if resp.status_code == 429:
            # free-tier rate limit hit — wait and retry
            wait = 5 * (attempt + 1)
            print(f"Rate limited, waiting {wait}s...")
            time.sleep(wait)
            continue
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
    raise RuntimeError("Failed after retries — check your GROQ_API_KEY and rate limits.")

def clean_function(pseudo_c, symbol_table):
    """Stage 2: ask the LLM to rename vars/functions + comment, using the
    running symbol table so names stay consistent across the whole binary."""
    known = "\n".join(f"- {old} -> {new}" for old, new in symbol_table.items()) or "(none yet)"
    prompt = f"""You are a reverse engineering assistant. Rewrite this decompiled C
function with meaningful variable/function names and short comments.
Keep it valid, compilable-style C. Do not change the logic.

Already-known renamed symbols in this binary (reuse these exact names if you
see the same original names again, for consistency):
{known}

Decompiled function:
```c
{pseudo_c}
```

Respond with ONLY the cleaned C code, then on a new line "RENAMES:" followed
by a JSON object mapping any old_name->new_name you introduced.
"""
    out = call_llm(prompt, max_tokens=1000)
    return out

def translate_function(clean_c, target_lang):
    """Stage 3: translate cleaned C into the target language."""
    prompt = f"""Translate this C function into idiomatic {target_lang}.
Preserve exact behavior (same inputs -> same outputs, same side effects/prints).
Respond with ONLY the {target_lang} code, no explanation.

```c
{clean_c}
```
"""
    return call_llm(prompt, max_tokens=1000)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("export_json")
    ap.add_argument("--target", default="python")
    args = ap.parse_args()

    with open(args.export_json) as f:
        functions = json.load(f)

    symbol_table = {}
    cleaned_all = []
    translated_all = []

    for fn in functions:
        print(f"Processing {fn['original_name']} @ {fn['address']} ...")
        cleaned = clean_function(fn["pseudo_c"], symbol_table)

        # crude parse of RENAMES json block, update running symbol table
        m = re.search(r"RENAMES:\s*(\{.*\})", cleaned, re.DOTALL)
        if m:
            try:
                new_map = json.loads(m.group(1))
                symbol_table.update(new_map)
            except Exception:
                pass

        cleaned_code_only = cleaned.split("RENAMES:")[0].strip()
        cleaned_all.append(cleaned_code_only)

        translated = translate_function(cleaned_code_only, args.target)
        translated_all.append(translated)

    with open("cleaned_functions.txt", "w") as f:
        f.write("\n\n// ---- next function ----\n\n".join(cleaned_all))

    with open(f"translated_output.{('py' if args.target=='python' else 'txt')}", "w") as f:
        f.write("\n\n# ---- next function ----\n\n".join(translated_all))

    with open("symbol_table.json", "w") as f:
        json.dump(symbol_table, f, indent=2)

    print("\nDone.")
    print(f"- cleaned_functions.txt ({len(cleaned_all)} functions)")
    print(f"- translated_output.{args.target if args.target=='python' else 'txt'}")
    print(f"- symbol_table.json ({len(symbol_table)} renamed symbols)")

if __name__ == "__main__":
    main()
