"""Dec 28 late: scrub of the plan-based redraws (fix5) - 7 small fixes."""
import json, shutil
from more_art import db
from fix3 import FIX
F = [
 ('t07k', 'there are two kneeling players behind the line. Remove the kneeling player in the middle, between the kicker and the holder on the right, so there is only one holder (the one on the right with his hands out) and one kicker. Everything else stays the same.'),
 ('t05p', 'there are two kneeling players behind the line. Remove the kneeling player in the middle, between the kicker and the holder on the right, so there is only one holder (the one on the right with his hands out) and one kicker. Everything else stays the same.'),
 ('t04l', 'remove the small second goal post standing in the far end of the stadium on the right, so the only goal post is the big one in the middle. Everything else stays the same.'),
 ('t06h', 'of the two players in white leaping side by side for the ball, keep the one on the left catching it; make the one on the right a Chiefs defender in a red jersey, white pants and a plain red helmet, leaping a moment too late. Everything else stays the same.'),
 ('t02m', 'remove the player in a red jersey and gold pants standing behind the end line among the photographers, so only photographers, officials and fans stand along that wall. Everything else stays the same.'),
 ('t05f', 'remove the football lying on the grass near the hand of the defender in blue; put the football on the grass directly under the hands of the lineman in white who is right in front of the quarterback, the center, crouched over it. Only one football. Everything else stays the same.'),
 ('t05g', 'make every football helmet lying on the floor white with a red stripe, like the Bills helmets in every other picture. Everything else stays the same.'),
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
    json.dump({'keys': keys, 'ref': 'fix6'}, open('/tmp/arts_last.json', 'w')); print(json.dumps(out))
