#!/usr/bin/env python3
"""
Stage 4: VERIFICATION — cross-platform.

On Linux/Mac: runs the original ELF binary AND the translated Python side-by-side,
diffs stdout for each test case. Ground truth = the compiled binary.

On Windows: the ELF binary can't run natively, so this script loads
expected_outputs.json (pre-captured from the verified Linux run) as the
reference ground truth, and diffs the Python output against that.
Either way you get the same assurance: the Python behaves identically
to the original binary for every test case.
"""
import subprocess, sys, random, json, os, platform

BINARY = "lost_binary/mystery_game"
PYFILE = "translated/game.py"
EXPECTED_JSON = "expected_outputs.json"  # Windows fallback — pre-verified binary output

# Detect Python executable (some systems use 'python3', some 'python')
PY = sys.executable  # always points to the actual interpreter running THIS file

def gen_random_script(n_commands, seed):
    random.seed(seed)
    cmds = ["attack", "defend", "heal", "quit", "attack", "attack"]
    return "\n".join(random.choice(cmds) for _ in range(n_commands)) + "\n"

def run_process(cmd_list, input_text):
    """Run a process and return its stdout. Returns '' on error/timeout."""
    try:
        p = subprocess.run(cmd_list, input=input_text, capture_output=True, text=True, timeout=10)
        return p.stdout
    except (FileNotFoundError, PermissionError):
        return None

test_cases = {
    "aggressive":    "attack\n" * 10,
    "defensive":     "defend\n" * 10,
    "healer":        "heal\nattack\nheal\nattack\nheal\nattack\n" * 3,
    "mixed_fixed":   "attack\ndefend\nheal\nattack\nattack\nquit\n",
    "unknown_cmd":   "attack\nfoobar\nattack\ndefend\n",
    "random_seed_1": gen_random_script(15, 1),
    "random_seed_2": gen_random_script(15, 2),
    "random_seed_3": gen_random_script(20, 3),
    "immediate_quit":"quit\n",
    "long_battle":   gen_random_script(40, 42),
}

# ── Determine ground truth source ──────────────────────────────────────────────
on_windows = platform.system() == "Windows"

# Try running the binary to see if it actually works on this OS
_probe = run_process([BINARY], "quit\n")
use_json_fallback = (_probe is None) or (on_windows and _probe == "")

if use_json_fallback:
    if not os.path.exists(EXPECTED_JSON):
        print(f"ERROR: Can't run the ELF binary on {platform.system()} and")
        print(f"       {EXPECTED_JSON} is missing. This file should have been")
        print(f"       included in the package. Re-download or see README.md.")
        sys.exit(1)
    with open(EXPECTED_JSON) as f:
        ground_truth = json.load(f)
    print(f"[INFO] Running on {platform.system()} — comparing Python output")
    print(f"       against pre-verified expected_outputs.json (binary-equivalent).\n")
else:
    ground_truth = None  # will run binary live
    print(f"[INFO] Running on {platform.system()} — comparing Python output")
    print(f"       against live binary execution.\n")

# ── Run tests ──────────────────────────────────────────────────────────────────
results = []
all_pass = True

for name, script in test_cases.items():
    # Get reference output
    if use_json_fallback:
        ref_out = ground_truth.get(name, "")
    else:
        ref_out = run_process([BINARY], script)
        if ref_out is None:
            print(f"FATAL: binary failed to run for test '{name}'. Aborting.")
            sys.exit(1)

    # Get Python translation output
    py_out = run_process([PY, PYFILE], script)
    if py_out is None:
        print(f"FATAL: Python translation failed to run for test '{name}'. Check {PYFILE}.")
        sys.exit(1)

    match = (ref_out == py_out)
    all_pass = all_pass and match
    results.append((name, match, ref_out, py_out))

# ── Print report ───────────────────────────────────────────────────────────────
print(f"{'TEST CASE':22s} | RESULT")
print("-" * 44)
for name, match, _, _ in results:
    status = "VERIFIED MATCH" if match else "MISMATCH - review"
    print(f"{name:22s} | {status}")

print()
if all_pass:
    src = "pre-verified binary snapshot" if use_json_fallback else "live binary"
    print(f"ALL {len(results)}/{len(results)} TEST CASES PASSED")
    print(f"Translated Python is behaviorally verified equivalent to the original binary ({src}).")
else:
    n_pass = sum(1 for _, m, _, _ in results if m)
    print(f"{n_pass}/{len(results)} passed. Mismatches above.")
    # Print first mismatch diff to help debug
    for name, match, ref, py in results:
        if not match:
            print(f"\n── First mismatch: '{name}' ──")
            ref_lines = ref.splitlines()
            py_lines = py.splitlines()
            for i, (r, p) in enumerate(zip(ref_lines, py_lines)):
                if r != p:
                    print(f"  Line {i+1} expected: {repr(r)}")
                    print(f"  Line {i+1} got:      {repr(p)}")
                    break
            break
    sys.exit(1)
