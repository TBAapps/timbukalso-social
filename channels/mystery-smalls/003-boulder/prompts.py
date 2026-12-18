"""Scene prompts for every drawing in Twistories 003, built from plan.py. Sent to fal google/nano-banana-2.1/edit
(image_urls = the one-person / one-place references the scene names, aspect_ratio 16:9, resolution 2K).
  python3 prompts.py missing          drawings in the plan that are not in art/ or new/ yet
  python3 prompts.py batch N [skip]   the next N missing drawings as ready-made requests; also appends nothing: after submitting,
                                      run `python3 prompts.py ids <saved submit reply>` or paste ids with `pend name=id ...`
  python3 prompts.py one NAME         the request for one drawing"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
from plan import PLAN
R = 'https://raw.githubusercontent.com/TBAapps/timbukalso-social/main/channels/mystery-smalls/003-boulder/art/ref/'
P = lambda who: who + ' from the reference'
TOK = {'JR': ('jr', 'the grey-haired man in the navy sweater (reference)'), 'PR': ('pr', 'the dark-haired woman in the red sweater (reference)'),
       'FW': ('fw', 'the tall brown-haired man in the green sweater (reference)'), 'LA': ('la', 'the blonde woman detective in the grey blazer (reference)'),
       'RF': ('rf', 'the young uniformed police officer (reference)'), 'ST': ('st', 'the dark-haired detective in the brown leather jacket (reference)'),
       'LS': ('ls', 'the old bald detective with round glasses and a tan trench coat (reference)'), 'PP': ('pp', 'the stocky man with the grey moustache and tweed jacket (reference)'),
       'AMN': ('amn', 'the auburn-haired woman in the nightgown and white robe (reference)'), 'AM': ('am', 'the auburn-haired woman in the lavender cardigan (reference)'),
       'AFO': ('afo', 'the grey-bearded old man in the olive cardigan (reference)'), 'AF': ('af', 'the bearded man with glasses in the olive jacket (reference)'),
       'CH': ('ch', 'the grey-haired police chief in the white uniform shirt (reference)'), 'BR': ('br', 'the blond boy in the striped shirt (reference)'),
       'SC': ('sc', 'the Santa Claus (reference)'), 'JRO': ('jro', 'the white-haired old man in the grey blazer (reference)'),
       'RHX': ('rhouse', 'the brick Tudor house (reference)'), 'STX': ('stair', 'the hallway with the white spiral staircase (reference)'),
       'BSX': ('base', 'the cluttered basement corridor (reference)'), 'WNX': ('window', 'the basement room with the open window and blue suitcase (reference)'),
       'AHX': ('ahouse', 'the two-storey house (reference)'), 'HLX': ('ahall', 'the dark upstairs hallway (reference)'), 'BDX': ('abed', "the girl's bedroom (reference)"),
       'DNX': ('dance', 'the dance studio with the balcony (reference)'), 'KTX': ('kitchen', 'the kitchen (reference)'), 'LBX': ('lab', 'the laboratory bench (reference)')}
WORDS = {'GIRLB': 'a small girl seen only from behind (blonde ponytail with a bow, pink coat; her face is never shown)',
         'AMYB': "a girl of about thirteen seen only from behind (dark hair in a dancer's bun, denim jacket; her face is never shown)",
         'SHADOW': 'a featureless solid black silhouette of a man (no face, no details)'}
WRAP = 'Same pencil cartoon style as the references, cream paper, the drawing fills the whole frame edge to edge with no margin, 1990s America, natural poses, correct hands, no letters or numbers anywhere. Only the people named appear. '
QUAL = ('Quality rules: every hand has five fingers and every face two eyes; bodies, furniture and objects keep natural proportions and sit in sensible places; '
        'people keep the faces, hair and clothes of their references; nothing floats, merges or repeats; no extra people, text, logos, signatures, borders or frames; '
        'cars, phones and televisions are 1990s models; the lighting stays the same across the picture; the drawing is finished right to every edge. ')
STYLE = 'kitchen'    # style-only reference for scenes that name nobody and no place


def scene_of(name):
    return next(s for k, c, n, s, no, o in PLAN if n == name and s)


def request(name):
    words = scene_of(name); refs = []
    for t in sorted(TOK, key=len, reverse=True):
        if re.search(r'\b' + t + r'\b', words):
            words = re.sub(r'\b' + t + r'\b', TOK[t][1], words)
            if TOK[t][0] not in refs: refs.append(TOK[t][0])
    for t, w in WORDS.items(): words = re.sub(r'\b' + t + r'\b', w, words)
    pre = ''
    if not refs: refs = [STYLE]; pre = 'Use the reference only for its drawing style; draw a different scene. '
    return {'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': WRAP + pre + words[0].upper() + words[1:] + '.', 'image_urls': [R + r + '.png' for r in refs], 'aspect_ratio': '16:9', 'resolution': '2K'}}


def needed():
    out = []
    for k, c, n, s, no, o in PLAN:
        if s and n not in out: out.append(n)
    return out


def have(n): return os.path.exists(HERE + f'art/{n}.png') or os.path.exists(HERE + f'new/{n}.png')


if __name__ == '__main__':
    cmd = sys.argv[1]; pend = {l.split()[0] for l in open(HERE + 'art/pending.txt')} if os.path.exists(HERE + 'art/pending.txt') else set()
    redo = {l.strip() for l in open(HERE + 'art/redo.txt')} if os.path.exists(HERE + 'art/redo.txt') else set()
    sub = set(open(HERE + "art/submitted.txt").read().split()) if os.path.exists(HERE + "art/submitted.txt") else set()
    miss = [n for n in needed() if (not have(n) and n not in sub) or n in redo]
    if cmd == 'missing': print(len(needed()), 'drawings in the plan;', len(miss), 'to submit:', ' '.join(miss)); print('submitted, not pulled:', ' '.join(n for n in needed() if n in pend and not have(n)))
    elif cmd == 'batch':
        n = int(sys.argv[2]); skip = int(sys.argv[3]) if len(sys.argv) > 3 else 0; names = miss[skip:skip + n]
        open(HERE + 'art/submitted.txt', 'a').write(' ' + ' '.join(names))          # call this only when the batch is really being submitted
        print('NAMES', ' '.join(names))
        if os.environ.get('FULL'): print(json.dumps([dict(index=i, **request(x)) for i, x in enumerate(names)]))
    elif cmd == 'files':     # files N: next N drawings; each prompt goes to art/prompts/<name>.txt (2,000+ chars) and is sent by file reference
        import hashlib; os.makedirs(HERE + 'art/prompts', exist_ok=True); names = sys.argv[3:] or miss[:int(sys.argv[2])]; out = []
        open(HERE + 'art/submitted.txt', 'a').write(' ' + ' '.join(names))
        for i, x in enumerate(names):
            r = request(x); p = r['input']['prompt']; scene = p[len(WRAP):]; t = WRAP + QUAL + scene
            while len(t) < 2050: t += ' To say the scene once more: ' + scene
            f = HERE + f'art/prompts/{x}.txt'; open(f, 'w').write(t); h = hashlib.sha256(t.encode()).hexdigest()
            out.append('{"index":%d,"endpoint_id":"google/nano-banana-2.1/edit","input":{"prompt":"sha256:%s:%s","image_urls":[%s],"aspect_ratio":"16:9","resolution":"2K"}}' % (i, h, f, ','.join('"R/' + u.split('/')[-1] + '"' for u in r['input']['image_urls'])))
        print('NAMES', ' '.join(names)); print('R =', R); print('[' + ',\n'.join(out) + ']')
    elif cmd == 'one': print(json.dumps([dict(index=0, **request(sys.argv[2]))]))
    elif cmd == 'pend':      # pend id0 id1 ... : the request ids of the last batch, in index order
        names = open(HERE + 'art/last_batch.txt').read().split(); ids = sys.argv[2:]; assert len(ids) == len(names), (len(ids), len(names))
        lines = [l for l in open(HERE + 'art/pending.txt') if l.split()[0] not in names]
        open(HERE + 'art/pending.txt', 'w').write(''.join(lines) + ''.join(f'{n} {i}\n' for n, i in zip(names, ids)))
        open(HERE + 'art/redo.txt', 'w').write('\n'.join(sorted(redo - set(names))))
        print('pending now', len(lines) + len(names))
