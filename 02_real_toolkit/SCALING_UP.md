# SCALING_UP.md — from demo to real tool

## 1. Function stitching (the biggest real gap)
The orchestrator translates functions one at a time. A real tool needs to:
- Recover a shared "global state" section (globals each function touches)
- Recover the call graph (which function calls which) so translated files
  import/call each other correctly
- Ghidra already gives you this: use `getReferencesFrom()` / call graph APIs
  in your export script to also dump a `call_graph.json`

## 2. Bigger binaries = smarter batching
- Don't send the WHOLE binary's functions to the LLM one huge context.
- Process leaf functions (no calls to unresolved functions) first, since
  they need the least context, then work up the call graph.
- Keep the symbol_table.json growing as you go — this is your single
  source of truth for consistent naming.

## 3. When Ollama (free/local) isn't accurate enough
- Bigger local models (14B, 32B) are more accurate but need more RAM/VRAM.
- If your PC can't run a big enough model well, a very cheap path (not
  fully free, but very low cost) is a pay-as-you-go API (Claude/GPT) only
  for the hardest 10-20% of functions Ollama got wrong — hybrid approach.
- Always keep verify.py as the judge — never trust either AI blindly.

## 4. Turning this into a real product/tool
- Wrap Stage 1-4 into ONE CLI command: `binlift run mybinary.exe --target python`
- Add a simple web UI (free): a small FastAPI backend + plain HTML/JS frontend,
  deployed free on Hugging Face Spaces or Render's free tier.
- Add a "confidence report" HTML page (function name, renamed?, verified match?)
  — this is literally what you'd demo in SIH.

## 5. Legal/ethical note
Only reverse engineer binaries you own or have explicit permission to
analyze (your own compiled test programs, open-source projects, or your
organization's own legacy software). Reverse engineering someone else's
proprietary software without permission can be illegal depending on
jurisdiction and license terms.

## 6. Realistic milestones
- Week 1: pipeline works on your own tiny test C programs (like our demo)
- Week 2-3: works on a small real open-source CLI tool (200-500 lines)
- Week 4+: handles a program with 2-3 source files / basic structs
- Beyond that (full apps, GUIs, multi-threading) is genuinely open research —
  don't promise that in a pitch; promise the above, honestly scoped.
