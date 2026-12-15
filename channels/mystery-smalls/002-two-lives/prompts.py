"""Scene prompts for every drawing in Twistories 002, built from plan.py. Sent to fal endpoint google/nano-banana-2.1/edit
(image_urls = the reference sheets the scene needs, aspect_ratio 16:9, resolution 2K).
  python3 prompts.py missing        drawings in the plan that are not in art/ yet
  python3 prompts.py batch N [skip] [base] the next N missing drawings as ready-made requests (job index = base + position)
  python3 prompts.py one NAME       the request for one drawing"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
from plan import PLAN
RAW = 'https://raw.githubusercontent.com/TBAapps/timbukalso-social/main/channels/'
R2 = RAW + 'mystery-smalls/002-two-lives/art/ref/'
REF = {'A1': R2 + 'cast-a1.png', 'A2': R2 + 'cast-a2.png', 'B1': R2 + 'cast-b1.png', 'B2': R2 + 'cast-b2.png', 'BAR': R2 + 'bar.png', 'BOAT': R2 + 'boat.png',
       'HEARSE': R2 + 'hearse.png', 'STUDIO': R2 + 'studio.png', 'SHOW': R2 + 'show.png', 'HOSP': R2 + 'hosp.png',
       'Z': RAW + 'small-histories/brand/charles/charles-pose-sheet-B-clean.png'}
MAN = 'the man from the cast sheet'
PATCH = 'thin moustache, black eye patch over his own left eye, which is the eye on the right-hand side of the picture when he faces us'
TOK = {'LK': ('A1', MAN + ' (clean-shaven, tan zip jacket, white shirt, dark grey trousers)'),
       'FS': ('A1', MAN + ' (clean-shaven, grey suit, white shirt, narrow dark tie)'),
       'FB': ('A1', MAN + ' as a bartender (clean-shaven, white shirt with rolled sleeves, black waistcoat, black bow tie)'),
       'LA': ('A1', MAN + ' (clean-shaven, no moustache)'),
       'FM': ('A2', MAN + ' (thin moustache, no eye patch, brown checked sports jacket, white shirt, dark red tie)'),
       'FP': ('A2', MAN + ' (' + PATCH + ', grey sports jacket, white shirt, dark blue tie)'),
       'FA': ('A2', MAN + ' (' + PATCH + ', dark green polo shirt, tan trousers)'),
       'FH': ('A2', MAN + ' (' + PATCH + ', pale blue striped pyjamas)'),
       'FW': ('A2', MAN + ' as a bartender (' + PATCH + ', white shirt with rolled sleeves, black waistcoat, black bow tie)'),
       'ML1': ('B1', 'the blonde woman in the yellow dress from the cast sheet'), 'ML2': ('B1', 'the blonde woman in the navy blue dress from the cast sheet (about 36)'),
       'NA': ('B1', 'the dark-haired young woman in the red dress from the cast sheet'), 'SU': ('B1', 'the young woman with the headband and teal coat from the cast sheet'),
       'AK': ('B2', 'the stocky man with round glasses, brown overcoat and brown hat from the cast sheet'),
       'BR': ('B2', 'the two brothers in dark overcoats and grey hats from the cast sheet (the taller one with glasses)'),
       'BE': ('B2', 'the red-haired woman bartender in the green apron from the cast sheet'), 'CO': ('B2', 'the old man in the flat cap and denim overalls from the cast sheet'),
       'CG': ('B2', 'the young Coast Guard crewman in the white cap and orange life vest from the cast sheet'),
       'BARX': ('BAR', 'the bar room from the bar reference (same long bar with red stools on the left, tables on the right, glass-panelled door at the far end)'),
       'BOATX': ('BOAT', 'the small open wooden motorboat from the boat reference (same hull, green outboard motor, lamp on a pole)'),
       'HEARSEX': ('HEARSE', 'the long black hearse from the hearse reference'), 'STUDIOX': ('STUDIO', 'the television studio from the studio reference (same desk, backdrop and camera)'),
       'SHOWX': ('SHOW', 'the archery stand from the show reference (same pegboard of bows, same straw target)'), 'HOSPX': ('HOSP', 'the hospital room from the hospital reference (same bed, window and chair)'),
       'CZ': ('Z', 'the exact man from the reference sheet (blue hoodie, white baseball cap worn backwards)')}
WRAP = ('Same style as the references: pencil and coloured pencil cartoon on cream paper, full frame, no border. America, 1950s-60s. Named people and places match the '
        'references exactly; others are new faces; natural poses, correct hands. No letters, words or numbers anywhere. Scene: ')
WRAPZ = 'New 16:9 drawing in the same style as the reference sheet: pencil and soft coloured pencil cartoon, one figure only, plain cream background, full frame, no border, no text. Scene: '


def request(name):
    scene = next(s for k, c, n, s, no, o in PLAN if n == name and s)
    refs = []; words = scene
    for t in sorted(TOK, key=len, reverse=True):
        if re.search(r'\b' + t + r'\b', words):
            words = re.sub(r'\b' + t + r'\b', TOK[t][1], words)
            if TOK[t][0] not in refs: refs.append(TOK[t][0])
    if not refs: refs = ['A1']; words = 'None of the reference characters appear. ' + words
    wrap = WRAPZ if refs == ['Z'] else WRAP
    return {'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': wrap + words[0].upper() + words[1:] + '.', 'image_urls': [REF[r] for r in refs], 'aspect_ratio': '16:9', 'resolution': '2K'}}


def needed():
    out = []
    for k, c, n, s, no, o in PLAN:
        if s and n not in out: out.append(n)
    return out


if __name__ == '__main__':
    cmd = sys.argv[1]; miss = [n for n in needed() if not os.path.exists(HERE + f'art/{n}.png')]
    if cmd == 'missing': print(len(needed()), 'drawings in the plan;', len(miss), 'missing:', ' '.join(miss))
    elif cmd == 'batch':
        n = int(sys.argv[2]); skip = int(sys.argv[3]) if len(sys.argv) > 3 else 0; names = miss[skip:skip + n]
        base = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        print('NAMES', ' '.join(names))
        print(json.dumps([dict(index=base + i, **request(x)) for i, x in enumerate(names)]))
    elif cmd == 'one': print(json.dumps([dict(index=int(sys.argv[3]) if len(sys.argv) > 3 else 0, **request(sys.argv[2]))]))
