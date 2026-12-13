"""mkbatch.py N [skip] [base]: the next N missing drawings as a submit_jobs request list, submission keys named after the drawings. Prints the names first."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import prompts
os.chdir(os.path.dirname(os.path.abspath(__file__)))
n = int(sys.argv[1]); skip = int(sys.argv[2]) if len(sys.argv) > 2 else 0; base = int(sys.argv[3]) if len(sys.argv) > 3 else 0
ver = sys.argv[4] if len(sys.argv) > 4 else 'v1'
miss = [x for x in prompts.needed() if not os.path.exists(f'art/{x}.png')][skip:skip + n]
print('NAMES', ' '.join(miss))
out = []
for i, x in enumerate(miss):
    r = prompts.request(x); pass
    out.append(dict(index=base + i, submission_key=f'hs009p-{x}-{ver}', **r))
print(json.dumps(out))
