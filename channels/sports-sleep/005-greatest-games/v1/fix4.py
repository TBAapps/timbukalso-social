"""Dec 28 night, scrub of fix3: 6 small fixes (extra balls, helmet logos, a lineman facing the wrong way, faint field numbers)."""
import json, shutil
from more_art import db
from fix3 import FIX, NUMS
HELM = 'make every Chargers helmet plain dark blue with no lightning bolt or any other mark on it'
F = [
 ('t02l', 'remove the football from the arms of the 49ers receiver running in the corner of the end zone, so his arms are empty as he runs and the only football is the one in the quarterback\'s raised hand; and make every Cowboys helmet plain silver with no star or any other mark on it. Everything else stays the same.'),
 ('t04o', HELM + '. Everything else stays the same.'),
 ('t04l', HELM + '. Everything else stays the same.'),
 ('t05d', 'the Maryland lineman in the middle of the line is facing the wrong way, toward us; turn him around so his back is to us, crouched and blocking the Miami player in front of him, like the other Maryland linemen. Everything else stays the same.'),
 ('t05p', 'remove the football from the holder\'s hands, so his hands are empty near the grass and the only football is the one high in the air near the goal post. Everything else stays the same.'),
 ('t07k', 'remove the faint numbers painted on the grass on both sides of the field, so the field has only plain white yard lines; and ' + NUMS + '. Everything else stays the same.'),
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
    json.dump({'keys': keys, 'ref': 'fix4'}, open('/tmp/arts_last.json', 'w')); json.dump(out, open('/tmp/fix4.json', 'w')); print(json.dumps(out))
