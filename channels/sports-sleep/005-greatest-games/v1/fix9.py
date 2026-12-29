"""Dec 28 night: t05p lost its center in fix8; move the Bills player standing a step behind the line into the middle gap."""
import json, shutil
from more_art import db
from fix3 import FIX
F = [('t05p', 'there is an empty gap in the middle of the Bills line where the center should be, and just to the right of that gap one Bills player in blue stands a step behind the line. Move that player into the gap so he is the center, in line with the other linemen, crouched with his back to us, blocking the Oilers player in front of him. The Bills still have exactly eleven players. Everything else stays the same.')]
if __name__ == '__main__':
    out, keys = [], []
    A = '/home/claude/sports-sleep/005v1-art'
    for j, (k, t) in enumerate(F):
        out.append({'index': j, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': FIX + t, 'image_urls': [db[k]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}}); keys.append(k)
    for k in keys:
        n = 1
        while f'{k}_x{n}' in db: n += 1
        db[f'{k}_x{n}'] = dict(db[k]); shutil.copy(f'{A}/{k}.png', f'{A}/before_fix/{k}_x{n}.png')
    json.dump(db, open('arts_jobs.json', 'w'), indent=1)
    json.dump({'keys': keys, 'ref': 'fix9'}, open('/tmp/arts_last.json', 'w')); print(json.dumps(out))
