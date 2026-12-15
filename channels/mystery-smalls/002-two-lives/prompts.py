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
       'JET': R2 + 'jetty.png', 'KIT': R2 + 'kitchen.png', 'BEA': R2 + 'beach.png', 'HOU': R2 + 'house.png', 'MF': R2 + 'man-face.png', 'MJ': R2 + 'man-jacket.png', 'MS': R2 + 'man-suit.png', 'MB': R2 + 'man-barman.png', 'MPF': R2 + 'man-patch-face.png',
       'MC': R2 + 'man-checked.png', 'MG': R2 + 'man-grey.png', 'MP': R2 + 'man-polo.png', 'ML57': R2 + 'marylou57.png', 'ML65': R2 + 'marylou65.png', 'NAN': R2 + 'nancy.png', 'SUZ': R2 + 'suzanne.png', 'AKR': R2 + 'akron.png',
       'BRO': R2 + 'brothers.png', 'BET': R2 + 'betty.png', 'OWN': R2 + 'owner.png', 'CRW': R2 + 'crew.png',
       'LAW': R2 + 'lawyer.png', 'PAR': R2 + 'parlour.png', 'POR': R2 + 'porch.png', 'BRD': R2 + 'board.png',
       'Z': RAW + 'small-histories/brand/charles/charles-pose-sheet-B-clean.png'}
MAN = 'the cast-sheet man'
PATCH = 'moustache, black eye patch on the same eye as in his reference'
TOK = {'LK': ('MJ', MAN + ' (clean-shaven, tan zip jacket)'), 'FS': ('MS', MAN + ' (clean-shaven, grey suit and tie)'),
       'FB': ('MB', MAN + ' as the bartender (clean-shaven, black waistcoat, bow tie, rolled white sleeves)'), 'LA': ('MF', MAN + ' (clean-shaven)'),
       'FM': ('MC', MAN + ' (moustache, no eye patch, brown checked jacket, red tie)'), 'FMX': ('MC', MAN + ' (moustache, no eye patch)'),
       'FP': ('MG', MAN + ' (' + PATCH + ', grey jacket, blue tie)'), 'FPX': ('MPF', MAN + ' (' + PATCH + ')'),
       'FA': ('MP', MAN + ' (' + PATCH + ', green polo shirt, tan trousers)'), 'FH': ('MPF', MAN + ' (' + PATCH + ', pale blue striped pyjamas)'),
       'FW': ('MPF', MAN + ' as a bartender (' + PATCH + ', black waistcoat, bow tie, rolled white sleeves)'),
       'ML1X': ('ML57', 'the blonde woman from her reference'), 'JETTYX': ('JET', 'the boat-hire jetty from the reference'), 'KITX': ('KIT', 'the kitchen from the reference'),
       'BEACHX': ('BEA', 'the rocky beach from the reference'), 'HOUSEX': ('HOU', 'the suburban house from the reference'),
       'ML1': ('ML57', 'the blonde woman in the yellow dress from her reference'), 'ML2': ('ML65', 'the blonde woman in the navy dress from her reference'),
       'NA': ('NAN', 'the dark-haired woman in the red dress from her reference'), 'SU': ('SUZ', 'the young woman in the teal coat and headband from her reference'),
       'AK': ('AKR', 'the stocky man in the brown coat, hat and round glasses from his reference'), 'BR': ('BRO', 'the two brothers in dark overcoats and grey hats from their reference'),
       'BE': ('BET', 'the red-haired woman bartender from her reference'), 'CO': ('OWN', 'the old man in the flat cap and overalls from his reference'), 'CG': ('CRW', 'the Coast Guard crewman in the orange life vest from his reference'),
       'CGBX': ('CGB', 'the white Coast Guard patrol boat from the reference'), 'BARX': ('BAR', 'the bar from the bar reference'), 'BOATX': ('BOAT', 'the wooden motorboat from the boat reference'),
       'HEARSEX': ('HEARSE', 'the black hearse from the reference'), 'STUDIOX': ('STUDIO', 'the TV studio from the reference'),
       'SHOWX': ('SHOW', 'the archery stand from the reference'), 'HOSPX': ('HOSP', 'the hospital room from the reference'),
       'LAWX': ('LAW', 'the heavy-set lawyer in the three-piece suit from his reference'), 'PARLX': ('PAR', 'the sunlit parlour from the reference'),
       'PORCHX': ('POR', 'the white clapboard building with the porch from the reference'), 'BOARDX': ('BRD', 'the cork board from the reference'),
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
