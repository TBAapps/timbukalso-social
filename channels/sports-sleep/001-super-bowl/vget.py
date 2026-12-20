"""vget.py <wait_result_file>  -> download finished voice pieces to /home/claude/sports-sleep/001-voice/pNN.mp3, record urls in voice_urls.json"""
import json, sys, urllib.request, os
t = open(sys.argv[1]).read(); d = json.loads(t[:t.rfind('}') + 1])
U = json.load(open('voice_urls.json')) if os.path.exists('voice_urls.json') else {}
for j in d['jobs']:
    r = (j.get('result') or {}).get('audio')
    if r:
        urllib.request.urlretrieve(r['url'], f"/home/claude/sports-sleep/001-voice/p{j['index']:02d}.mp3"); U[str(j['index'])] = r['url']
    else: print('NOT DONE', j['index'], j.get('status'))
json.dump(U, open('voice_urls.json', 'w'), indent=0); print(len(U), 'urls')
