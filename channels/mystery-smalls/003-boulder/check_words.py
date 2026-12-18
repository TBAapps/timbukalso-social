"""check_words.py WIZPER_HISTORY_FILE TTS_HISTORY_FILE: compare the transcript of every raw recording with the text that was sent
(word by word; name spellings evened out). Prints only the differences."""
import json, re, difflib, sys
res = json.loads(json.load(open(sys.argv[1]))[0]['text'])['results']
tts = {r['request_id']: r for f in sys.argv[2:] for r in json.loads(json.load(open(f))[0]['text'])['results']}
url2name = {}
for line in open('audio/jobs.txt'):
    n, rid = line.split()
    if rid in tts and tts[rid].get('json_output'): url2name[tts[rid]['json_output']['audio']['url']] = n
def norm(t):
    t = t.lower().replace('jonbenét', 'jonbenet').replace('john benay', 'jonbenet').replace('twist stories', 'twistories').replace('twist story', 'twistory')
    return re.sub(r"[^a-z0-9' ]+", ' ', t).split()
seen = set()
for r in res:
    n = url2name.get((r.get('json_input') or {}).get('audio_url'))
    if not n or n in seen or not r.get('json_output'): continue
    seen.add(n); a = norm(open(f'tts/{n}.txt', encoding='utf-8').read()); b = norm(r['json_output']['text'])
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    d = [(' '.join(a[i1:i2]), ' '.join(b[j1:j2])) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal']
    print(n, len(a), 'words', 'match %.3f' % sm.ratio(), d)
print('no transcript yet:', sorted(set(url2name.values()) - seen))
