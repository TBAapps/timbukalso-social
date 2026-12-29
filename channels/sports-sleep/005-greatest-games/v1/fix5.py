"""Dec 28 late: Nick's third review. Field goals and end-zone plays now drawn over exact-to-scale plans (plans005.py)."""
import json, shutil
from more_art import db
PL = {k: u for k, u in [l.split() for l in '''t02l https://v3b.fal.media/files/b/0ab8510a/-TbPqvozFRZSqA53VLQM9_p_t02l.png
t02m https://v3b.fal.media/files/b/0ab8510a/BwnEhkV2NavF79NDQXq-j_p_t02m.png
t04l https://v3b.fal.media/files/b/0ab8510a/MTP0nSQaEC9frAghCxJ2t_p_t04l.png
t04o https://v3b.fal.media/files/b/0ab8510a/Z7xnZw6HP60e8Lp7m_94__p_t04o.png
t05p https://v3b.fal.media/files/b/0ab8510a/-PZzC43RUh-rf-Z75cQvs_p_t05p.png
t06h https://v3b.fal.media/files/b/0ab8510a/MTCui1AUTxBURmMNvp9eu_p_t06h.png
t06q https://v3b.fal.media/files/b/0ab8510a/fNOBrqrUuCh4WsG0G4G6L_p_t06q.png
t07k https://v3b.fal.media/files/b/0ab8510a/Y3o8AV1ab9_JiwMCqtkur_p_t07k.png
t07p https://v3b.fal.media/files/b/0ab8510a/wi-gy12jm8IXIi1FewfPC_p_t07p.png'''.splitlines()]}
PLAN = ('The first picture is an exact plan of this scene, drawn to scale. Keep its camera, its horizon and the exact position and size of '
        'everything in it: every white yard line, the end zone, the goal post and every player. The field has exactly the yard lines shown '
        'in the plan, no more and no fewer; do not stretch the field, add field, or move the goal post. The flat cut-outs are people: draw '
        'each one as a real person in a natural pose at exactly that spot and that size, and add nobody else on the field. Use the second '
        'picture only for how this stadium looks ({stad}) and for the drawing style, and put that stadium where the plan shows dark stands. Scene: ')
STYLE = (' Dark, low-key coloured-pencil drawing on deep charcoal-brown paper for a bedtime video: the whole picture dim and gentle, deep muted '
         'warm colours, soft warm glows from the stadium lights, nothing bright or white. No numbers on jerseys or the field, no logos on '
         'helmets or the field, no readable text on signs, nobody\'s face shown up close.')
KICKPOSE = (' The holder is the kneeling player; his hands are empty because the ball is already in the air. The kicker is the player right '
            'beside the holder, caught just after the kick: his kicking leg swung high in follow-through. There is only one kicker and only '
            'one football, the one in the plan.')
ST = {'muni_dark': 'an old ballpark: a roofed grandstand along the left side, open bleachers along the right side with small houses and steel light towers beyond, low bleachers behind the far end zone',
      'oran_dark': 'the Orange Bowl: tall stands along both sidelines, the far end open with low bleachers, a scoreboard, palm trees and the city skyline beyond',
      'rich_dark': 'one big single-level bowl of seats all the way around, flat snowy farmland beyond',
      'arro_dark': 'Arrowhead: a tall bowl of red seats all the way around with a wavy upper rim, a football-shaped video board above the stands behind the far end zone',
      'cand_dark': 'Candlestick Park: an enclosed concrete bowl of stands all the way around, light towers above the rim'}
R = [
 ('t07k', 'muni_dark', 'Christmas afternoon 1971, a gray dusk, the Chiefs try a short field goal and miss. The Chiefs (red jerseys, white pants, plain red helmets) are the kicking team on our side of the ball, linemen crouched and blocking with their backs to us; the Dolphins (white jerseys with aqua trim, white pants, plain white helmets) rush from the far side, facing us, some leaping with arms up. The ball sails just wide of the right upright.' + KICKPOSE),
 ('t07p', 'muni_dark', 'dusk in the second overtime, Christmas 1971, the Dolphins kick the winning field goal. The Dolphins (white jerseys with aqua trim, white pants, plain white helmets) are the kicking team on our side, linemen blocking with their backs to us; the Chiefs (red jerseys, white pants, plain red helmets) rush from the far side facing us. The ball flies straight toward the middle of the uprights.' + KICKPOSE),
 ('t06q', 'arro_dark', 'a January night in 2022, the Chiefs kick the tying field goal as time runs out. The Chiefs (red jerseys, white pants, plain red helmets, no gold) are the kicking team on our side, linemen blocking with their backs to us; the Bills (white jerseys with royal blue and red trim, white pants, plain white helmets) rush from the far side facing us. The ball rises high toward the uprights.' + KICKPOSE),
 ('t05p', 'rich_dark', 'a gray January afternoon in 1993, the Bills kick the winning field goal in overtime. The Bills (royal blue jerseys, white pants, plain white helmets) are the kicking team on our side, linemen blocking with their backs to us; the Oilers (white jerseys, light blue pants, plain light blue helmets) rush from the far side facing us. The ball rises toward the middle of the uprights.' + KICKPOSE),
 ('t04o', 'oran_dark', 'a humid January night in 1982, the Chargers kick the winning field goal in overtime. The Chargers (white jerseys with blue and gold trim, white pants, plain dark blue helmets) are the kicking team on our side, linemen blocking with their backs to us; the Dolphins (aqua jerseys, white pants, plain white helmets) rush from the far side facing us. The ball rises toward the middle of the uprights.' + KICKPOSE),
 ('t04l', 'oran_dark', 'the last play of regulation, January 1982: the Dolphins try a field goal and it is blocked. The Dolphins (aqua jerseys, white pants, plain white helmets) are the kicking team on our side, linemen blocking with their backs to us; the Chargers (white jerseys with blue and gold trim, white pants, plain dark blue helmets) rush from the far side facing us. The raised cut-out in the middle of the far side is a very tall Chargers player leaping high with his arms straight up, his hand hitting the ball just after it left the kicker\'s foot; the ball is the one in the plan, just above his hand.'
  ' The holder is the kneeling player, hands empty. The kicker is the player right beside him, leg just swung through. There is only one kicker and one football.'),
 ('t06h', 'arro_dark', 'a January night in 2022, thirteen seconds left: a tall Bills receiver (white jersey with royal blue and red trim, white pants, plain white helmet) is the raised cut-out in the middle of the end zone, leaping to catch the ball with both hands; the Chiefs cornerback (red jersey, white pants, plain red helmet) is just behind him reaching too late. The other cut-outs are Bills and Chiefs players in the end zone and near the goal line, turning toward the catch. The end zone is plain green with no lettering.'),
 ('t02l', 'cand_dark', 'January 1982, under a minute left, the 49ers on the Cowboys\' six-yard line. The 49ers (red jerseys, gold pants, plain gold helmets) and the Cowboys (white jerseys, silver-blue pants, plain silver helmets). The cut-out on the right near the sideline is the 49ers quarterback, a white man, backpedaling toward us with the ball raised high to throw toward the back of the end zone; the two Cowboys beside him are big pass rushers chasing him with arms up, the taller one leaping. The 49ers linemen are blocking the Cowboys linemen at the line. At the back of the end zone a 49ers receiver is running along the end line with a Cowboys defender. The end zone is painted dark red with no lettering. Beyond the end line and the right sideline, fans, photographers and officials stand along a low wall, the stands rising behind them.'),
 ('t02m', 'cand_dark', 'January 1982, The Catch. The raised cut-out on the left is the 49ers receiver, a tall white man (red jersey, gold pants, plain gold helmet), leaping high at the back of the end zone with both arms stretched straight up, the football at his fingertips; the Cowboys defender (white jersey, silver-blue pants, plain silver helmet) jumps beside him a moment too late. Two more players in the foreground are turning to watch. The end zone is painted dark red with no lettering. Right behind the end line, fans, photographers and officials stand along a low wall with blank hand-painted banners hanging on it, the stands rising behind them.'),
]
FIX = 'Keep this drawing exactly the same in every way (camera, stadium, people, colours, style). Change only this: '
F = [
 ('t05f', 'the football on the grass is under the wrong lineman. Move it so it sits under the middle lineman of the five, the one directly in front of the quarterback; he is the center, crouched over the ball. Only one football. Everything else stays the same.'),
 ('t05g', 'make every player\'s pants white, the same white pants the Bills wear in every other picture; jerseys stay royal blue. Everything else stays the same.'),
]
if __name__ == '__main__':
    out, keys = [], []
    A = '/home/claude/sports-sleep/005v1-art'
    for i, (k, m, s) in enumerate(R):
        out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': PLAN.format(stad=ST[m]) + s + STYLE, 'image_urls': [PL[k], db[m]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}}); keys.append(k)
    for j, (k, t) in enumerate(F):
        out.append({'index': len(R) + j, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': FIX + t, 'image_urls': [db[k]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}}); keys.append(k)
    for k in keys:
        n = 1
        while f'{k}_x{n}' in db: n += 1
        db[f'{k}_x{n}'] = dict(db[k]); shutil.copy(f'{A}/{k}.png', f'{A}/before_fix/{k}_x{n}.png')
    json.dump(db, open('arts_jobs.json', 'w'), indent=1)
    json.dump({'keys': keys, 'ref': 'fix5'}, open('/tmp/arts_last.json', 'w')); json.dump(out, open('/tmp/fix5.json', 'w')); print(json.dumps(out))
