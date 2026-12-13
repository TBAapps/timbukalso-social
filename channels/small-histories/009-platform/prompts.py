"""Scene prompts for every drawing in Twistories 001, built from plan.py. Sent to fal endpoint google/nano-banana-2.1/edit
(image_urls = the reference sheets the scene needs, aspect_ratio 16:9, resolution 2K).
  python3 prompts.py missing        drawings in the plan that are not in art/ yet
  python3 prompts.py batch N [skip] the next N missing drawings as ready-made requests (job index i = i-th name printed); skip = how many missing to pass over
  python3 prompts.py one NAME       the request for one drawing"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
from plan import PLAN
RAW = 'https://raw.githubusercontent.com/TBAapps/timbukalso-social/main/channels/'
REF = {'A': RAW + 'mystery-smalls/001-eleven-days/art/ref/cast-a.png', 'B': RAW + 'mystery-smalls/001-eleven-days/art/ref/cast-b.png',
       'C': RAW + 'mystery-smalls/001-eleven-days/art/ref/car.png', 'Z': RAW + 'small-histories/brand/charles/charles-pose-sheet-B-clean.png'}
TOK = {'W1': ('A', 'the red-haired woman from the cast sheet in her grey felt hat, green jumper and grey cardigan (no fur coat on unless I say so)'),
       'W2': ('A', 'the red-haired woman from the cast sheet in her thin pale blue dress, no hat'),
       'W3': ('A', 'the red-haired woman from the cast sheet in her rose evening dress and fringed shawl'),
       'AR': ('A', 'her husband, the tall dark-haired man from the cast sheet,'), 'RO': ('A', 'the little dark-haired girl from the cast sheet'),
       'PE': ('A', 'the small white and tan terrier from the cast sheet'),
       'CH': ('B', 'the stout police chief with the big moustache from the cast sheet'), 'MA': ('B', 'the young housemaid from the cast sheet'),
       'BJ': ('B', 'the fair-haired young banjo player from the cast sheet'), 'SX': ('B', 'the dark curly-haired young saxophone player from the cast sheet'),
       'NA': ('B', 'the young woman with the short dark bob from the cast sheet'), 'CL': ('B', 'the thin hotel clerk with round glasses from the cast sheet'),
       'CAR': ('C', 'the small open-top 1920s two-seater car from the car reference (no roof, rounded radiator, thin spoked wheels)'),
       'CZ': ('Z', 'the exact man from the reference sheet (blue hoodie, white baseball cap worn backwards with one bill pointing behind his head)')}
WRAP = ('New 16:9 scene in the exact drawing style of the reference images: pencil on cream paper filling the whole frame edge to edge, no border, no notebook edge, '
        'soft coloured pencil, a little colour, friendly exaggerated cartoon. England in the 1920s. Only the characters I name come from the references, with the '
        'same faces, hair and clothes; everyone else is a new invented face. Adults have adult proportions. No text, letters or numbers anywhere. Scene: ')
WRAPZ = ('New 16:9 scene in the same drawing style as the reference sheet: pencil on cream paper filling the whole frame edge to edge, no border, no notebook edge, '
         'soft coloured pencil, fun cartoon. One figure only, plain cream background. No text, letters or numbers anywhere. Scene: ')


def request(name):
    scene = next(s for k, c, n, s, no, o in PLAN if n == name and s)
    refs = []; words = scene
    for t in sorted(TOK, key=len, reverse=True):
        if t in words.split() or any(t + p in words for p in (',', '.', ' ', "'", ';', ':')):
            import re
            if re.search(r'\b' + t + r'\b', words):
                words = re.sub(r'\b' + t + r'\b', TOK[t][1], words)
                if TOK[t][0] not in refs: refs.append(TOK[t][0])
    if not refs: refs = ['A']; words = 'None of the reference characters appear. ' + words
    wrap = WRAPZ if refs == ['Z'] else WRAP
    return {'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': wrap + words[0].upper() + words[1:] + '.', 'image_urls': [REF[r] for r in sorted(refs)], 'aspect_ratio': '16:9', 'resolution': '2K'}}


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
    elif cmd == 'one': print(json.dumps(request(sys.argv[2]), indent=1))
