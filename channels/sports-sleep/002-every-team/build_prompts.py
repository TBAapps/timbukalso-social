"""build_prompts.py [N]  -> prints the next N missing drawings as submit_jobs requests (index i = i-th name printed on stderr)"""
import re, glob, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
WRAP = ('Warm soft coloured-pencil drawing on cream paper, rich warm muted vintage colours filling the frame, calm cosy bedtime mood, wide view. '
        'No text, numbers or logos anywhere (blank signs, plain jerseys and helmets). No close-up faces. Scene: ')
items = []
for f in sorted(glob.glob('parts/*.md')):
    for m in re.finditer(r'\[art (\w+): (.*?)\]', open(f).read(), re.S): items.append((m.group(1), ' '.join(m.group(2).split()))) if m.group(1).startswith('t') else None
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 16; start = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    miss = [(k, d) for k, d in items if not os.path.exists(f'art/{k}.png')][:n]
    print(json.dumps([{'index': start + i, 'endpoint_id': 'google/nano-banana-2.1', 'input': {'prompt': WRAP + d, 'aspect_ratio': '16:9', 'resolution': '2K'}} for i, (k, d) in enumerate(miss)]))
    print(' '.join(k for k, _ in miss), file=sys.stderr)
