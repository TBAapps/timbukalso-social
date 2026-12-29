"""Dec 28 night, my scrub of the fix2 results: 3 redraws + 9 small fixes (numbers, extra balls, formation)."""
import json, shutil
from more_art import REF, DARK, U, db
from fix2 import GEOM, SCALE, TAIL

def kick(near, far, lines, posts):
    return (f' The view is from just behind and slightly above the holder and kicker, standing on the grass, looking straight down the field '
            f'at the goal post, so the ball flies straight away from us. On our side of the line of scrimmage there is only the kicking team, '
            f'{near}: the holder kneeling about seven yards behind the line, the kicker just behind him, and their linemen shoulder to shoulder '
            f'at the line with their backs to us. On the far side of the line, facing us, there is only the rushing team, {far}. '
            f'The line of scrimmage is {lines}, then the goal line, then the end zone with no lines in it, and {posts}. No people on the '
            'grass around us and no crowd in front of us; the stands are only beyond the sidelines and the end line.')

R = [
 ('t02l', 2, 'cand_dark', 'the last drive, under a minute left, the 49ers six yards from the end zone. Seen from high in the stands behind the end zone, '
  'looking back up the field: in the front of the picture the goal post at the back of the end zone, then the empty end zone, then the goal '
  'line, and just six yards beyond it the line of scrimmage, where the 49ers linemen in red are blocking the Cowboys linemen in white. The 49ers '
  'quarterback in red has rolled out toward the left side of the picture, near the left sideline, about seven yards behind the line, '
  'backpedaling with the ball raised to throw, three Cowboys in white chasing him with their arms up. In the left corner of the end zone '
  'nearest us, a tall 49ers receiver in red runs along the end line with a Cowboys defender in white beside him. All players are inside '
  'this small area near the end zone.'),
 ('t04l', 4, 'oran_dark', 'the last play of regulation, a Dolphins field goal try of forty-three yards that gets blocked: a very tall Chargers '
  'player in white in the middle of the far side of the line has leaped high with his arms straight up and his hand is hitting the ball just '
  'after it leaves the kicker\'s foot, so the ball is right above the line.'
  + kick('the Dolphins in aqua jerseys and white helmets', 'the Chargers in white jerseys and dark blue helmets',
         'on the twenty-six-yard line, with five white yard lines between it and the goal line',
         'the goal post stands at the back of the end zone, ten yards past the goal line')),
 ('t05p', 5, 'rich_dark', 'the winning field goal in overtime, a kick of thirty-two yards: the ball rising end over end straight toward the '
  'middle of the uprights; the holder\'s hands are empty now.'
  + kick('the Bills in royal blue jerseys and white helmets', 'the Oilers in white jerseys, light blue pants and light blue helmets',
         'on the fifteen-yard line, with three white yard lines between it and the goal line',
         'the goal post stands at the back of the end zone, ten yards past the goal line')),
]
FIX = 'Keep this drawing exactly the same in every way (camera, stadium, people, colours, style). Change only this: '
NUMS = 'remove every number from every jersey, helmet and pant leg, so all jerseys are plain'
F = [
 ('t02m', NUMS + '. Everything else stays the same.'),
 ('t04o', 'remove all the numbers and arrows painted on the grass, so the field has only plain white yard lines; remove the lower football '
          'flying just above the players, so the only football is the one between the uprights; and ' + NUMS + '. Everything else stays the same.'),
 ('t05d', 'turn the quarterback around so we see him from behind, his back to us, looking down the field as he drops back; and put one more '
          'Maryland lineman in white, the center, in the middle of the line between the two pairs of linemen, blocking, so there is no gap '
          'in the middle of the line. Everything else stays the same.'),
 ('t05h', 'remove the football next to the quarterback\'s raised hand, so his hand is empty after the throw and the only football is the one '
          'flying far down the field toward the receiver; and ' + NUMS + '. Everything else stays the same.'),
 ('t06q', 'remove the football from the holder\'s hands, so his hands are empty on the grass and the only football is the one high in the air; '
          'and ' + NUMS + '. Everything else stays the same.'),
 ('t06h', 'remove the round curved mark painted on the grass on the right side of the field, so the grass there has only plain white yard '
          'lines. Everything else stays the same.'),
 ('t07i', 'remove all the numbers painted on the grass, so the field has only plain white yard lines; and ' + NUMS + '. Everything else stays the same.'),
 ('t07k', NUMS + '. Everything else stays the same.'),
 ('t07p', 'remove the football lying on the grass by the kicker\'s foot, so the only football is the one high in the air; remove all the numbers '
          'and arrows painted on the grass, so the field has only plain white yard lines; and remove the light streak below the flying ball. '
          'Everything else stays the same.'),
]
if __name__ == '__main__':
    out, keys = [], []
    A = '/home/claude/sports-sleep/005v1-art'
    for i, (k, g, m, s) in enumerate(R):
        out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': REF(m) + DARK + s + GEOM + SCALE + U[g] + TAIL, 'image_urls': [db[m]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}}); keys.append(k)
    for j, (k, t) in enumerate(F):
        out.append({'index': len(R) + j, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': FIX + t, 'image_urls': [db[k]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}}); keys.append(k)
    for k in keys:
        n = 1
        while f'{k}_x{n}' in db: n += 1
        db[f'{k}_x{n}'] = dict(db[k]); shutil.copy(f'{A}/{k}.png', f'{A}/before_fix/{k}_x{n}.png')
    json.dump(db, open('arts_jobs.json', 'w'), indent=1)
    json.dump({'keys': keys, 'ref': 'fix3'}, open('/tmp/arts_last.json', 'w')); json.dump(out, open('/tmp/fix3.json', 'w')); print(len(out))
