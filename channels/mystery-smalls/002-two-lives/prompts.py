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
       'HEARSE': R2 + 'hearse.png', 'STUDIO': R2 + 'studio.png', 'SHOW': R2 + 'show.png', 'HOSP': R2 + 'hosp.png', 'CGB': R2 + 'cgboat.png',
       'Z': RAW + 'small-histories/brand/charles/charles-pose-sheet-B-clean.png'}
MAN = 'the cast-sheet man'
PATCH = 'moustache, black eye patch over his own left eye as on the cast sheet'
TOK = {'LK': ('A1', MAN + ' (clean-shaven, tan zip jacket)'), 'FS': ('A1', MAN + ' (clean-shaven, grey suit and tie)'),
       'FB': ('A1', MAN + ' as the bartender (clean-shaven, black waistcoat, bow tie, rolled white sleeves)'), 'LA': ('A1', MAN + ' (clean-shaven)'),
       'FM': ('A2', MAN + ' (moustache, no eye patch, brown checked jacket, red tie)'), 'FMX': ('A2', MAN + ' (moustache, no eye patch)'), 'FP': ('A2', MAN + ' (' + PATCH + ', grey jacket, blue tie)'),
       'FPX': ('A2', MAN + ' (' + PATCH + ')'), 'FA': ('A2', MAN + ' (' + PATCH + ', green polo shirt, tan trousers)'), 'FH': ('A2', MAN + ' (' + PATCH + ', pale blue striped pyjamas)'),
       'FW': ('A2', MAN + ' as a bartender (' + PATCH + ', black waistcoat, bow tie, rolled white sleeves)'),
       'ML1': ('B1', 'the blonde woman in the yellow dress'), 'ML2': ('B1', 'the blonde woman in the navy dress'),
       'NA': ('B1', 'the dark-haired woman in the red dress'), 'SU': ('B1', 'the young woman in the teal coat and headband'),
       'AK': ('B2', 'the stocky man in the brown coat, hat and round glasses'), 'BR': ('B2', 'the two brothers in dark overcoats and grey hats'),
       'BE': ('B2', 'the red-haired woman bartender'), 'CO': ('B2', 'the old man in the flat cap and overalls'), 'CG': ('B2', 'the Coast Guard crewman in the orange life vest'),
       'CGBX': ('CGB', 'the white Coast Guard patrol boat from the reference'), 'BARX': ('BAR', 'the bar from the bar reference'), 'BOATX': ('BOAT', 'the wooden motorboat from the boat reference'),
       'HEARSEX': ('HEARSE', 'the black hearse from the reference'), 'STUDIOX': ('STUDIO', 'the TV studio from the reference'),
       'SHOWX': ('SHOW', 'the archery stand from the reference'), 'HOSPX': ('HOSP', 'the hospital room from the reference'),
       'CZ': ('Z', 'the exact man from the reference sheet (blue hoodie, white cap worn backwards)')}
WRAP = 'Same pencil cartoon style as the references, cream paper, full frame, no border, 1950s-60s America, natural poses, no letters or numbers anywhere. Only the people the scene names appear; extras look clearly different from the cast-sheet man. '
WRAPZ = 'Same pencil cartoon style as the reference sheet, one figure only, plain cream background, full frame, no border, no text. '


def request(name):
    scene = next(s for k, c, n, s, no, o in PLAN if n == name and s)
    refs = []; words = scene
    for t in sorted(TOK, key=len, reverse=True):
        if re.search(r'\b' + t + r'\b', words):
            words = re.sub(r'\b' + t + r'\b', TOK[t][1], words)
            if TOK[t][0] not in refs: refs.append(TOK[t][0])
    if not refs: refs = ['A1']; words = 'Nobody from the references appears. ' + words[0].upper() + words[1:]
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
