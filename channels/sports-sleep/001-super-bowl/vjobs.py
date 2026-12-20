"""vjobs.py save <submit_result_file>  -> appends to voice_jobs.txt and checks submitted text == planned text
   vjobs.py print a b                 -> print tts text JSON for pieces a..b
   vjobs.py wait                      -> wait JSON for all voice jobs without audio yet"""
import json, sys, os
a = sys.argv[1:]
P = json.load(open('voice_pieces.json'))
if a[0] == 'save':
    t = open(a[1]).read(); d = json.loads(t[:t.rfind('}') + 1])
    with open('voice_jobs.txt', 'a') as f:
        for j in d['jobs']:
            n = j['index']; sent = j['recipe']['input']['text']
            ok = sent == P[n].get('tts', P[n]['text'])
            f.write(f"{n} {j['request_id']}\n"); print(n, j.get('status'), 'TEXT OK' if ok else 'TEXT DIFFERS')
elif a[0] == 'print':
    for i in range(int(a[1]), int(a[2]) + 1): print(i, json.dumps(P[i]['tts']))
else:
    L = [l.split() for l in open('voice_jobs.txt')]
    done = {int(n) for n in range(31) if os.path.exists(f'/home/claude/sports-sleep/001-voice/p{n:02d}.mp3')}
    print(json.dumps([{'index': int(n), 'endpoint_id': 'fal-ai/minimax/speech-02-hd', 'request_id': r} for n, r in L if int(n) not in done], separators=(',', ':')))
