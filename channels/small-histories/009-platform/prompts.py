"""Scene prompts for every drawing in History Smalls 009, built from plan.py. Sent to fal endpoint google/nano-banana-2.1/edit
(image_urls = the reference sheets the scene needs, aspect_ratio 16:9, resolution 2K).
  python3 prompts.py missing        drawings in the plan that are not in art/ yet
  python3 prompts.py batch N [skip] the next N missing drawings as ready-made requests (job index i = i-th name printed); skip = how many missing to pass over
  python3 prompts.py one NAME       the request for one drawing"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
from plan import PLAN
RAW = 'https://raw.githubusercontent.com/TBAapps/timbukalso-social/main/channels/'
REF = {'A': 'https://v3b.fal.media/files/b/0ab6486f/79NvMarG-sfGmrR-SrEyX_2smHGZbx.png',   # art/ref/cast-a.png (Rudolph-style sheet, Dec 13)
       'B': 'https://v3b.fal.media/files/b/0ab6486f/ua49fHYQVQp-FVOwtLFXj_B7QYIxQM.png',   # art/ref/cast-b.png
       'Z': RAW + 'small-histories/brand/charles/charles-pose-sheet-B-clean.png'}
TOK = {'ROB': ('A', 'ROBERT from the cast sheet (long dark grey overcoat, small black bow tie)'),
       'ROC': ('A', 'CAPTAIN ROBERT from the cast sheet (dark blue Union captain\'s uniform)'),
       'RON': ('A', 'ROBERT from the cast sheet (the young man with neat dark hair, bareheaded, in a white nightshirt)'),
       'ED': ('A', 'EDWIN from the cast sheet (sad dark eyes, dark wavy hair, clean-shaven, long dark cloak)'),
       'JW': ('A', 'JOHN from the cast sheet (curly jet-black hair, thick black moustache)'),
       'JU': ('A', 'JUNIUS from the cast sheet (receding hairline, short dark beard)'),
       'AL': ('B', 'LINCOLN from the cast sheet (very tall and thin, chin beard, black frock coat)'),
       'MA': ('B', 'MARY from the cast sheet (short and plump, dark hair parted in the middle)'),
       'WI': ('B', 'WILLIE from the cast sheet (boy of eleven, tousled brown hair)'),
       'JB': ('B', 'JUNIUS SENIOR from the cast sheet (wild-eyed old actor, untidy grey hair)'),
       'BA': ('B', 'BADEAU from the cast sheet (Union colonel, round spectacles, neat moustache)'),
       'GR': ('B', 'GRANT from the cast sheet (rumpled Union general, short brown beard, slouch hat)'),
       'CZ': ('Z', 'the exact man from the reference sheet (blue hoodie, white baseball cap worn backwards with one bill pointing behind his head)')}
WRAP = ('Same style as the reference sheet: pencil and soft coloured pencil on cream paper filling the frame, light and airy, a fun exaggerated cartoon with big round heads, '
        'small round noses and rosy cheeks. Night scenes stay light: a soft blue pencil wash over the cream paper, never heavy black shading. 1860s America unless I say otherwise. '
        'Only the characters I name come from the sheet; everyone else is a new invented face. Robert is a grown young man, never child-like. No text, letters or numbers anywhere. Scene: ')
WRAPZ = ('New 16:9 scene with the exact man from the reference sheet, same style (pencil on cream paper filling the whole frame edge to edge with no notebook edge, '
         'soft coloured pencil, fun cartoon). One figure only. No text or letters. Same blue hoodie and white baseball cap worn backwards (one bill only, pointing '
         'behind his head, never a bill over his face). Scene: ')


def request(name):
    scene = next(s for k, c, n, s, no, o in PLAN if n == name and s)
    refs = []; words = scene
    for t in sorted(TOK, key=len, reverse=True):
        if t in words.split() or any(t + p in words for p in (',', '.', ' ', "'", ';', ':')):
            import re
            if re.search(r'\b' + t + r'\b', words):
                words = re.sub(r'\b' + t + r'\b', TOK[t][1], words)
                if TOK[t][0] not in refs: refs.append(TOK[t][0])
    if not refs: refs = ['A']; words = 'No reference characters appear. ' + words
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
