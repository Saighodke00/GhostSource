# GhostSource 👻

> **Reverse engineer a stripped binary → rename every function with AI → translate to modern Python → verify it behaves identically. All free.**

## What this does

Takes a binary you have no source code for and runs it through a 4-stage pipeline:

| Stage | Tool | What it does |
|---|---|---|
| 1 | Ghidra (free, NSA) | Decompiles binary → messy pseudo-C |
| 2 | Groq API (free) | AI renames `FUN_00101160` → `printTurnInfo` |
| 3 | Groq API (free) | AI translates cleaned C → Python |
| 4 | `verify.py` (no AI) | Proves the Python behaves identically to the binary |

**No local GPU needed. No paid APIs. Runs on a normal laptop.**

## Proven results

10/10 automated test cases pass on the included demo — a real compiled, stripped binary reverse-engineered and translated to Python with zero access to the original source.

## Quick start (2 minutes, no setup)

```bash
cd 01_proof_it_works
python verify.py         # Windows
python3 verify.py        # Mac/Linux
```

Expected output:
```
ALL 10/10 TEST CASES PASSED
Translated Python is behaviorally verified equivalent to the original binary.
```

## Full pipeline on your own binary (~30 min setup)

See [`MASTER_GUIDE.md`](MASTER_GUIDE.md) — every command, every expected output, every troubleshooting step.

### Requirements
- Python 3 (for the proof — already installed on most machines)
- [Ghidra](https://ghidra-sre.org) — free decompiler (for your own binaries)
- [Groq API key](https://console.groq.com) — free, no credit card

### Run it
```bash
# Stage 1 — decompile with Ghidra (Windows)
.\02_real_toolkit\run_ghidra.bat path\to\your_binary.exe

# Stages 2+3 — AI rename + translate
cd 02_real_toolkit
python orchestrator.py functions_export.json --target python

# Stage 4 — verify
python verify.py
```

## Repo structure

```
01_proof_it_works/          Pre-built demo — run right now, zero setup
  lost_binary/mystery_game    Stripped binary (Linux ELF)
  recovered/                  AI-renamed pseudo-C (Stage 2 output)
  translated/game.py          AI-translated Python (Stage 3 output)
  expected_outputs.json       Pre-captured binary output (Windows ground truth)
  verify.py                   Stage 4 verifier — cross-platform

02_real_toolkit/            Pipeline for YOUR own binaries
  orchestrator.py             Stage 2+3: calls Groq API per function
  run_ghidra.bat              Stage 1: Ghidra headless (Windows)
  run_ghidra.sh               Stage 1: Ghidra headless (Mac/Linux)
  scripts/export_functions.java  Ghidra export script (Java, all versions)
  verify.py                   Stage 4 template for your binary
  SETUP.md                    Setup guide
  RUN.md                      Run guide
  SCALING_UP.md               How to go beyond the demo

MASTER_GUIDE.md             Complete A-Z guide with exact expected outputs
```

## Honest scope

- ✅ Works reliably on small programs (< ~1000 lines)
- ✅ Stage 4 verification is fully automated — no AI, ground truth only
- ⚠️ Manual "stitching" step needed after Stage 3 (wiring functions together)
- ❌ Full automation of large, complex binaries is still open research

## Tech stack

- **Ghidra 12.x** — NSA's open-source reverse engineering framework
- **Groq API** — free cloud inference, model: `llama-3.3-70b-versatile`
- **Python 3** — orchestrator, verifier, translated output
- **Java** — Ghidra export script (`export_functions.java`)
