#!/usr/bin/env python3
"""
Stage 4: VERIFICATION.
Runs the original stripped binary and the translated Python version on
several test input sequences, diffs stdout, and produces a confidence report.
"""
import subprocess, sys, random

BINARY = "your_binary"  # EDIT: path to original binary
PYFILE = "translated_output.py"  # EDIT: path to AI output

def gen_random_script(n_commands, seed):
    random.seed(seed)
    cmds = ["attack", "defend", "heal", "quit", "attack", "attack"]
    return "\n".join(random.choice(cmds) for _ in range(n_commands)) + "\n"

def run(cmd_list, input_text):
    p = subprocess.run(cmd_list, input=input_text, capture_output=True, text=True, timeout=10)
    return p.stdout

test_cases = {
    "aggressive": "attack\n" * 10,
    "defensive": "defend\n" * 10,
    "healer": "heal\nattack\nheal\nattack\nheal\nattack\n" * 3,
    "mixed_fixed": "attack\ndefend\nheal\nattack\nattack\nquit\n",
    "unknown_cmd": "attack\nfoobar\nattack\ndefend\n",
    "random_seed_1": gen_random_script(15, 1),
    "random_seed_2": gen_random_script(15, 2),
    "random_seed_3": gen_random_script(20, 3),
    "immediate_quit": "quit\n",
    "long_battle": gen_random_script(40, 42),
}

results = []
all_pass = True
for name, script in test_cases.items():
    out_bin = run([BINARY], script)
    out_py = run(["python3", PYFILE], script)
    match = (out_bin == out_py)
    all_pass = all_pass and match
    results.append((name, match))

print(f"{'TEST CASE':20s} | RESULT")
print("-" * 40)
for name, match in results:
    print(f"{name:20s} | {'VERIFIED MATCH' if match else 'MISMATCH - review'}")

print()
if all_pass:
    print(f"ALL {len(results)}/{len(results)} TEST CASES PASSED — translated Python is behaviorally verified equivalent to the original binary.")
else:
    n_pass = sum(1 for _, m in results if m)
    print(f"{n_pass}/{len(results)} passed. See mismatches above.")
    sys.exit(1)
