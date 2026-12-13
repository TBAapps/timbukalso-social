"""fetch_audio.py <saved wait_for_jobs result file> ...: save each finished voice job as audio/<chunk>.mp3 + .json timings.
The job index is the chunk's position in narration.SECTIONS. Copied from History Smalls 008."""
import json, sys, urllib.request, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.'); import narration
keys = [k for k, _ in narration.SECTIONS]
for f in sys.argv[1:]:
    t = open(f).read(); d = json.loads(t)
    if isinstance(d, list): d = json.loads(d[0]['text'])
    for j in d['jobs']:
        r = j.get('result') or {}; n = keys[j['index']]
        if 'audio' not in r: print(n, 'NO AUDIO IN THIS FILE', j.get('status')); continue
        subprocess.run(['curl', '-s', '-o', f'audio/{n}.mp3', r['audio']['url']], check=True)
        json.dump(r.get('timestamps'), open(f'audio/{n}.json', 'w'))
        print(n, subprocess.run(['ffprobe', '-v', '0', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/{n}.mp3'], capture_output=True, text=True).stdout.strip())
