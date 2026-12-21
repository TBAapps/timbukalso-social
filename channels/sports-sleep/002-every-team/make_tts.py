"""make_tts.py: rebuild the 'tts' text of every voice piece from its 'text'.
- paragraph break -> <#0.8#>; a break that starts a new team section -> <#2.0#> (breath between teams)
- pronounce.json respellings, whole words only
- writes team_start flag per piece (piece opens a new section) for audio2.py
"""
import re, glob, json
P = json.load(open('voice_pieces.json'))
PR = json.load(open('pronounce.json'))
# paragraphs that open a '## ' section, in script order (same walk as split_voice.py)
starts = []
for f in sorted(glob.glob('parts/*.md')):
    sec = False
    for block in open(f).read().split('\n\n'):
        b = block.strip()
        if not b: continue
        if b.startswith('## '): sec = True; continue
        spoken = re.sub(r'\[.*?\]', '', b, flags=re.S).strip()
        if spoken:
            starts.append((' '.join(spoken.split()), sec)); sec = False
k = 0
for p in P:
    paras = p['text'].split('\n\n'); out = ''
    p['team_start'] = False
    for j, t in enumerate(paras):
        assert starts[k][0] == t, (p['n'], j)
        sec = starts[k][1]; k += 1
        if j == 0: p['team_start'] = sec; out = t
        else: out += (' <#2.0#> ' if sec else ' <#0.8#> ') + t
    for a, b in PR.items():
        out = re.sub(r'\b' + re.escape(a) + r'\b', b, out)
    p['tts'] = out
assert k == len(starts)
json.dump(P, open('voice_pieces.json', 'w'), indent=1)
print('team breaks inside pieces:', sum(p['tts'].count('<#2.0#>') for p in P),
      '| pieces opening a team:', [p['n'] for p in P if p['team_start']])
print('max len', max(len(p['tts']) for p in P))
