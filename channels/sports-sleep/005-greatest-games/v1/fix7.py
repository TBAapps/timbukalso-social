"""Dec 28 late: two more small fixes after scrubbing fix6."""
import json, shutil
from more_art import db
from fix3 import FIX
F = [
 ('t06h', 'make the player in red on the far left of the picture, and the player in red on the far right near the wall, Bills players instead: white jerseys with royal blue and red trim, white pants, plain white helmets. The others stay as they are. Everything else stays the same.'),
 ('t05f', 'remove the football lying on the grass behind the quarterback; instead the quarterback, standing in the shotgun, holds the football in both hands at his chest, just caught from the snap. Only one football. Everything else stays the same.'),
]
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
    json.dump({'keys': keys, 'ref': 'fix7'}, open('/tmp/arts_last.json', 'w')); print(json.dumps(out))
