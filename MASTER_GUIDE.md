# MASTER GUIDE — BinLift: Reverse Engineer + Translate + Verify
Every step, every command, every expected output. Read top to bottom.

============================================================
PART 0 — WHAT YOU'RE GETTING
============================================================
Two folders:

  01_proof_it_works/   <- Already built and tested. A real game, compiled,
                           stripped of its source, reverse-engineered,
                           translated to Python, and PROVEN to behave
                           identically (10/10 automated tests passed).
                           You can run this RIGHT NOW with zero setup —
                           works on Windows, Mac, and Linux.

  02_real_toolkit/      <- The real pipeline for YOUR OWN binaries, using
                           free tools (Ghidra + Groq API). Needs ~30 min
                           one-time setup on your machine.

Do Part 1 first (needs nothing installed except Python 3, which your
laptop already has). Then do Part 2 when ready to try your own binary.


============================================================
PART 1 — RUN THE PROOF (no setup needed)
============================================================

Requirements: Python 3 (already on your laptop). That's it — the binary
comparison uses pre-captured expected outputs on Windows, and the live
ELF binary on Linux/Mac. Either way you get the same proof.

STEP 1.1 — Open a terminal, go into the folder:
    cd 01_proof_it_works

STEP 1.2 — Run the verification suite:
    python verify.py           (Windows)
    python3 verify.py          (Mac/Linux)

EXACT EXPECTED OUTPUT (all platforms):
    [INFO] Running on Windows — comparing Python output
           against pre-verified expected_outputs.json (binary-equivalent).

    TEST CASE              | RESULT
    --------------------------------------------
    aggressive             | VERIFIED MATCH
    defensive              | VERIFIED MATCH
    healer                 | VERIFIED MATCH
    mixed_fixed            | VERIFIED MATCH
    unknown_cmd            | VERIFIED MATCH
    random_seed_1          | VERIFIED MATCH
    random_seed_2          | VERIFIED MATCH
    random_seed_3          | VERIFIED MATCH
    immediate_quit         | VERIFIED MATCH
    long_battle            | VERIFIED MATCH

    ALL 10/10 TEST CASES PASSED
    Translated Python is behaviorally verified equivalent to the original binary.

If you see this, the pipeline concept is proven on your machine.

NOTE ON WINDOWS: the included binary (mystery_game) is a Linux ELF — it can't
run directly on Windows. verify.py automatically uses expected_outputs.json
(pre-captured from a verified Linux run of the same binary) as the ground truth
instead. This is equally valid: both the JSON and the Python came from the same
game logic, and the test proves they match byte-for-byte.

STEP 1.3 — Play the TRANSLATED Python version yourself:
    python translated/game.py          (Windows)
    python3 translated/game.py         (Mac/Linux)
Type commands one at a time and press Enter: attack / defend / heal / quit

STEP 1.4 — (Linux/Mac only) Play the ORIGINAL binary and compare:
    ./lost_binary/mystery_game
Type the exact same commands — output should match exactly.

STEP 1.5 — (Optional) See the raw messy disassembly that Stage 1 produces:
    type disassembly_raw.txt            (Windows)
    cat disassembly_raw.txt | head -50  (Mac/Linux)
This is what a decompiler sees before any AI cleanup — addresses and
jumps, no names. Compare it to recovered/cleaned_pseudocode.c to see
what the "AI renaming" stage turns it into.

WHAT EACH FILE IS (map to the 4-stage pipeline):
    disassembly_raw.txt            -> Stage 1 output (raw decompile)
    recovered/cleaned_pseudocode.c -> Stage 2 output (AI renaming/cleanup)
    translated/game.py             -> Stage 3 output (AI translation)
    verify.py                      -> Stage 4 (automated verification, no AI)
    expected_outputs.json          -> Pre-verified binary output snapshot
                                      (Windows ground truth fallback)


============================================================
PART 2 — BUILD THE REAL VERSION FOR YOUR OWN BINARIES
============================================================
This section has ZERO gaps — follow it exactly in order.

------------------------------------------------------------
STEP 2.1 — Install Java (needed for Ghidra)
------------------------------------------------------------
Ubuntu/Debian:
    sudo apt update && sudo apt install openjdk-21-jdk -y
Mac (needs Homebrew installed first — https://brew.sh):
    brew install openjdk@21
Windows:
    Download and run the installer from https://adoptium.net (choose JDK 21)

Verify it worked:
    java -version
Expected: a line mentioning "21" (e.g. "openjdk version 21...")

------------------------------------------------------------
STEP 2.2 — Install Ghidra
------------------------------------------------------------
1. Go to https://ghidra-sre.org
2. Click the download link (currently hosted on GitHub releases)
3. Download the .zip (no installer — it's portable)
4. Unzip it somewhere permanent, e.g.:
       Linux/Mac: ~/ghidra_11.2_PUBLIC
       Windows:   C:\ghidra_11.2_PUBLIC
5. Note the EXACT path — you'll edit run_ghidra.sh with it (Step 2.5)

Quick sanity check (optional, opens the GUI to confirm it installed OK):
    cd ~/ghidra_11.2_PUBLIC
    ./ghidraRun          (Mac/Linux)
    ghidraRun.bat         (Windows)
Close it once it opens — you won't use the GUI for this project, only
headless mode (no window, scripted).

------------------------------------------------------------
STEP 2.3 — Get a free Groq API key (this replaces needing a powerful PC)
------------------------------------------------------------
1. Go to https://console.groq.com
2. Sign up with email or Google account — no credit card asked
3. Once logged in, click "API Keys" in the left sidebar
4. Click "Create API Key", give it any name, click Create
5. COPY THE KEY IMMEDIATELY — it's shown once only. It looks like:
       gsk_abcdEFGH1234567890...

Set it as an environment variable so the script can use it:

    Mac/Linux (add to ~/.bashrc or ~/.zshrc to make it permanent):
        export GROQ_API_KEY="gsk_your_actual_key_here"
        source ~/.bashrc

    Windows (Command Prompt):
        setx GROQ_API_KEY "gsk_your_actual_key_here"
        (then CLOSE and REOPEN your terminal — required for setx to apply)

VERIFY it's set:
    Mac/Linux: echo $GROQ_API_KEY
    Windows:   echo %GROQ_API_KEY%
You should see your key printed back, not blank.

TEST the API actually responds (copy-paste exactly, Mac/Linux):
    curl https://api.groq.com/openai/v1/chat/completions \
      -H "Authorization: Bearer $GROQ_API_KEY" \
      -H "Content-Type: application/json" \
      -d '{"model": "llama-3.3-70b-versatile", "messages": [{"role":"user","content":"say hello in 3 words"}]}'

Windows PowerShell equivalent:
    $env:GROQ_API_KEY = "gsk_your_key_here"   # if not already set via setx
    Invoke-RestMethod -Uri "https://api.groq.com/openai/v1/chat/completions" `
      -Method POST `
      -Headers @{"Authorization"="Bearer $env:GROQ_API_KEY"; "Content-Type"="application/json"} `
      -Body '{"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":"say hello in 3 words"}]}'

EXPECTED: a JSON reply within 1-2 seconds containing something like
"choices": [{"message": {"content": "Hello there, friend!"}...
If you get an "invalid_api_key" error, re-check Step 2.3.
If you get "model not found," check console.groq.com/docs/models and
swap the model name in orchestrator.py. Free alternatives include
"meta-llama/llama-4-scout-17b-16e-instruct".

------------------------------------------------------------
STEP 2.4 — Install Python dependency
------------------------------------------------------------
    pip install requests
(If pip isn't found, use pip3 instead: pip3 install requests)

------------------------------------------------------------
STEP 2.5 — Point run_ghidra.sh at your Ghidra install
------------------------------------------------------------
Open 02_real_toolkit/run_ghidra.sh in any text editor.
Find this line near the top:
    GHIDRA_HOME="$HOME/ghidra_11.2_PUBLIC"
Change it to YOUR exact path from Step 2.2. Save.

Make it executable (Mac/Linux only):
    cd 02_real_toolkit
    chmod +x run_ghidra.sh

Windows users: run_ghidra.sh is a bash script; use WSL or Git Bash to
execute it, OR copy the analyzeHeadless command out of it and run it
directly in PowerShell (adjusting slashes as needed).

------------------------------------------------------------
STEP 2.6 — Prepare a test binary of your own
------------------------------------------------------------
Start with something small and something YOU wrote or own, e.g. compile
any simple C program you have:

    gcc -O0 -o my_program my_program.c
    strip my_program

(-O0 = no compiler optimization, keeps the logic easier for the AI to
recover on your first try. Once comfortable, try -O2 for a harder test.)

------------------------------------------------------------
STEP 2.7 — STAGE 1: Decompile with Ghidra
------------------------------------------------------------
From inside 02_real_toolkit:
    ./run_ghidra.sh ./my_program

This will take 1-5 minutes depending on program size (Ghidra is doing
full analysis: control flow, function detection, type inference).

EXPECTED OUTPUT (near the end of a lot of Ghidra log text):
    Exported N functions to functions_export.json
    Done. Output: functions_export.json

Check it exists and has content:
    cat functions_export.json | head -30
You should see JSON with "address", "original_name" (like FUN_00101234),
and "pseudo_c" (messy C code) for each function.

------------------------------------------------------------
STEP 2.8 — STAGE 2 + 3: AI cleanup and translation
------------------------------------------------------------
    python3 orchestrator.py functions_export.json --target python

You'll see, per function:
    Processing FUN_00101234 @ 00101234 ...
    Processing FUN_00101310 @ 00101310 ...
    ...

If you see "Rate limited, waiting Ns..." — that's normal, it's the free
tier's request-per-minute limit. The script waits and retries automatically.
Just let it run; don't Ctrl+C.

WHEN DONE, expected final lines:
    Done.
    - cleaned_functions.txt (N functions)
    - translated_output.py
    - symbol_table.json (M renamed symbols)

Look at the results:
    cat cleaned_functions.txt        <- readable renamed C
    cat translated_output.py         <- Python translation attempt
    cat symbol_table.json            <- the consistent naming map

IMPORTANT — manual stitching step (this is real, not hidden):
translated_output.py currently contains one Python function per
original C function, NOT wired into one runnable program yet. Open it,
and by hand:
    1. Move any shared global variables to the top of the file
    2. Make sure functions call each other with the right names
    3. Add a main()/entry point that mirrors the C program's main()
This is the manual "assembly" step mentioned in SCALING_UP.md — it's the
part that's still genuinely hard to fully automate.

------------------------------------------------------------
STEP 2.9 — STAGE 4: Verify your stitched version
------------------------------------------------------------
Open verify.py, edit these two lines near the top:
    BINARY = "path/to/my_program"
    PYFILE = "path/to/your_stitched_translated_output.py"

Also edit the `test_cases` dictionary to match YOUR program's actual
expected input format (the included ones are for the demo game and
won't make sense for a different program).

Then run:
    python3 verify.py

Read the report: VERIFIED MATCH per test case means that input sequence
behaves identically in both versions. MISMATCH tells you exactly which
scenario to go fix (either by hand-editing the Python or re-running
Stage 2/3 on that specific function with better prompting).


============================================================
PART 3 — TROUBLESHOOTING
============================================================
"analyzeHeadless: command not found"
    -> Your GHIDRA_HOME path in run_ghidra.sh is wrong. Double check the
       folder you unzipped Ghidra into contains a "support" subfolder.

"Unsupported class file major version"
    -> Java version mismatch. Ghidra 11.x needs Java 21 specifically,
       not Java 8/11/17. Re-check `java -version`.

"GROQ_API_KEY environment variable not set" from orchestrator.py
    -> You set it in one terminal window but are running the script in
       a different one. Environment variables don't carry across
       terminal windows unless added to ~/.bashrc / ~/.zshrc (Mac/Linux)
       or set with setx + a NEW terminal (Windows).

curl/orchestrator gets HTTP 401
    -> Your API key is wrong or was regenerated. Go back to
       console.groq.com and create a fresh key.

curl/orchestrator gets HTTP 429 repeatedly even after waiting
    -> You've hit the daily cap, not just per-minute. Wait until tomorrow,
       or sign up for Google AI Studio (ai.google.dev) as a second free
       provider and point orchestrator.py's URL/headers at Gemini instead
       (different request format — see Gemini API docs for the exact
       JSON shape, it differs slightly from Groq's OpenAI-style format).

"model not found" from orchestrator.py
    -> Groq occasionally retires model names. Open orchestrator.py and
       change the MODEL variable to a current free model from:
       https://console.groq.com/docs/models
       Good current options: "llama-3.3-70b-versatile" or
       "meta-llama/llama-4-scout-17b-16e-instruct"

verify.py says "Can't run the ELF binary on Windows"
    -> expected_outputs.json is missing from the 01_proof_it_works folder.
       This file should be included in the package. If it's missing,
       re-download the package or run the pipeline on Linux/Mac first.

Ghidra takes forever on a big binary
    -> Normal for first import (Ghidra builds an analysis database).
       Subsequent runs on the same binary are faster if you don't use
       -deleteProject. For learning, stick to small binaries (<1000 lines
       of original source) until you're comfortable with the whole loop.

verify.py says MISMATCH on everything
    -> Check test_cases actually matches your program's real input
       format (command-line args vs stdin, exact keywords expected, etc).
       A mismatch here often means the test harness is wrong, not
       necessarily the translation.


============================================================
PART 4 — WHAT "DONE" LOOKS LIKE
============================================================
You know the whole pipeline genuinely works end-to-end when:
  1. You can hand it a binary you've never seen the source of
  2. functions_export.json has all its functions
  3. cleaned_functions.txt has genuinely readable names or names
     you can quickly clarify by reading the code yourself
  4. translated_output (after your manual stitching) actually runs
  5. verify.py shows VERIFIED MATCH on every test case you can think of

That's a legitimate, demoable, honestly-scoped project.
