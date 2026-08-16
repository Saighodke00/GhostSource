import subprocess, json, random, sys

PYFILE_ORIG   = '../01_proof_it_works/translated/game.py'
PYFILE_AI     = 'translated_output_stitched.py'
EXPECTED_JSON = '../01_proof_it_works/expected_outputs.json'
PY = sys.executable

def gen_random_script(n, seed):
    random.seed(seed)
    cmds = ['attack', 'defend', 'heal', 'quit', 'attack', 'attack']
    return '\n'.join(random.choice(cmds) for _ in range(n)) + '\n'

def run(f, inp):
    p = subprocess.run([PY, f], input=inp, capture_output=True, text=True, timeout=10)
    return p.stdout

test_cases = {
    'aggressive':    'attack\n' * 10,
    'defensive':     'defend\n' * 10,
    'healer':        'heal\nattack\nheal\nattack\nheal\nattack\n' * 3,
    'mixed_fixed':   'attack\ndefend\nheal\nattack\nattack\nquit\n',
    'unknown_cmd':   'attack\nfoobar\nattack\ndefend\n',
    'random_seed_1': gen_random_script(15, 1),
    'random_seed_2': gen_random_script(15, 2),
    'random_seed_3': gen_random_script(20, 3),
    'immediate_quit':'quit\n',
    'long_battle':   gen_random_script(40, 42),
}

with open(EXPECTED_JSON) as f:
    ground_truth = json.load(f)

header = 'TEST CASE             | ORIG vs GROUND | AI vs GROUND'
print(header)
print('-' * len(header))
all_pass = True
for name, script in test_cases.items():
    ref      = ground_truth[name]
    orig_out = run(PYFILE_ORIG, script)
    ai_out   = run(PYFILE_AI,   script)
    orig_ok  = (orig_out == ref)
    ai_ok    = (ai_out   == ref)
    all_pass = all_pass and ai_ok
    print(f'{name:<22}| {"PASS" if orig_ok else "FAIL":<15}| {"PASS" if ai_ok else "FAIL"}')

print()
if all_pass:
    print('AI TRANSLATION: ALL 10/10 PASS -- Groq output verified identical to original binary.')
else:
    n = sum(1 for name, script in test_cases.items() if run(PYFILE_AI, script) == ground_truth[name])
    print(f'AI TRANSLATION: {n}/10 passed.')
