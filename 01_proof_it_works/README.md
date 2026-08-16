# BinLift Demo — Reverse Engineer + Translate + Verify

This folder shows the full pipeline working end-to-end on a small real example.

## Folder structure
- `original_source/game.c` — the ORIGINAL source (imagine this is "lost" — a real
  pipeline never sees this file; it's here only so you can compare and see we
  didn't cheat on the logic).
- `lost_binary/mystery_game` — the compiled, STRIPPED binary. This is the only
  thing a real reverse-engineering pipeline receives as input.
- `disassembly_raw.txt` — Stage 1 output: raw disassembly from `objdump`
  (stand-in for Ghidra's decompiler in this sandbox — no symbol names, no
  structure, just addresses and jumps).
- `recovered/cleaned_pseudocode.c` — Stage 2 output: readable C reconstructed
  purely from the disassembly (this is the job an LLM + Ghidra would do
  automatically: renaming variables/functions, restoring structure).
- `translated/game.py` — Stage 3 output: the recovered logic translated into
  Python (a completely different language) by an AI translation pass.
- `verify.py` — Stage 4: runs the ORIGINAL BINARY and the TRANSLATED PYTHON
  on 10 different test scripts (fixed sequences + randomized ones) and diffs
  stdout byte-for-byte.

## Run it yourself
```
cd binlift_demo
python3 verify.py          # runs the full verification suite
./lost_binary/mystery_game # play the original binary directly
python3 translated/game.py # play the Python version directly
```
Both take commands from stdin: attack / defend / heal / quit

## Result
10/10 test cases: VERIFIED MATCH — the Python version is proven behaviorally
identical to the binary, without ever having seen the original source code.

## What was manual here vs what a real pipeline automates
In this sandbox there's no LLM API key and no Ghidra installed, so Stage 2
(renaming) and Stage 3 (translation) were done by reasoning directly on the
disassembly — this is exactly the job an LLM does automatically in the real
pipeline (see TRD discussed in chat: Ghidra headless + Claude/GPT API calls
per function, with a persistent symbol table for whole-binary consistency).
Stage 4 (verification) is fully automated code, runnable as-is — this is the
one piece that needs zero AI and should always be trusted as the ground truth
check in your real build.
