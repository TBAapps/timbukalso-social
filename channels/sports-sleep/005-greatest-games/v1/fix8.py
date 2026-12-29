"""Dec 28 night, Nick's fourth review: 3 fixes."""
import json, shutil
from more_art import db
from fix3 import FIX
F = [
 ('t05p', 'there are thirteen Bills players in blue. Remove the two Bills players in blue standing just behind the middle of their line of blockers, so the Bills have exactly eleven players: the line, the holder and the kicker. Everything else stays the same.'),
 ('t06r', 'this view looks across the field at the far sideline, so there is no video board there. Remove the big oval video board and the two small boards above the far stands, and fill that space with more of the same red upper-deck seats, the stadium rim and the dark night sky. Everything else stays the same.'),
 ('t06q', 'the kicker is in the wrong pose for a ball already halfway to the goal post. Show him just after the kick, in full follow-through: his kicking leg swung high up in front of him, his body leaning back, his arms out for balance. Everything else stays the same.'),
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
    json.dump({'keys': keys, 'ref': 'fix8'}, open('/tmp/arts_last.json', 'w')); print(json.dumps(out))
