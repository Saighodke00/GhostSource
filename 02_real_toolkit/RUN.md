# RUN.md — Full A-Z pipeline on YOUR machine

## A. One-time setup
Follow SETUP.md (install Ghidra, get a Groq API key, install Python deps).

## B. Pick a target binary
Start SMALL. A tiny compiled C program (under ~500 lines) is realistic for
week 1. Compile your own test target first:
```
gcc -O0 -o my_test_binary my_test_program.c
strip my_test_binary        # simulate "lost source"
```

## C. Stage 1 — Decompile with Ghidra
```
cd 02_real_toolkit
chmod +x run_ghidra.sh       # Mac/Linux only
./run_ghidra.sh ./my_test_binary
```
Output: `functions_export.json` — raw pseudo-C per function.

Takes 1-5 minutes. At the end you'll see:
```
Exported N functions to functions_export.json
Done. Output: functions_export.json
```

## D. Stage 2 + 3 — AI cleanup + translate (Groq free API)
```
python3 orchestrator.py functions_export.json --target python
```
Output:
- `cleaned_functions.txt` — human-readable renamed/commented C
- `translated_output.py` — the Python translation
- `symbol_table.json` — the running rename map (your consistency proof)

If you see "Rate limited, waiting Ns..." that's normal. The script waits
and retries automatically — don't Ctrl+C.

NOTE: the orchestrator translates function-by-function. For a real working
program you'll need to manually stitch the functions together into one valid
Python file with a shared state/global section — the AI does the
per-function translation, YOU do the assembly. This is the single hardest
part to automate well; start by doing it by hand for your first few
binaries so you understand the seams.

## E. Stage 4 — Verify
Edit verify.py: set BINARY and PYFILE paths to your real files, then:
```
python3 verify.py
```
If you get MISMATCH results, that tells you exactly which behavior differs —
go back to Stage 2/3 for that function, fix by hand or re-prompt the AI.

## F. Iterate
Repeat C-E on slightly bigger binaries as your pipeline gets more reliable.
Keep a running note of what function patterns the AI gets wrong (e.g. loops,
pointer arithmetic) — these become your "known hard cases" to special-case.
