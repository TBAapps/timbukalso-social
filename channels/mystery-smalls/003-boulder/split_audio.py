"""split_audio.py: turn the recorded voice files into one clip + timing file per narration chunk.
 - merged recordings (tts/merge.json: m0 = s00+s01+s02, ...) are cut at the silence between their parts, using the character timings
 - the voice spellings ("John Benay", "Twist Stories") are turned back into the script's spellings in the timing text, keeping the times
Run again after any re-record. Raw recordings stay in audio/raw/."""
import json, os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.')
from narration import SECTIONS
TEXT = dict(SECTIONS); MERGE = json.load(open('tts/merge.json')); os.makedirs('audio/raw', exist_ok=True)
BACK = [('John Benay', 'JonBenét'), ('Twist Stories', 'Twistories'), ('Twist Story', 'Twistory')]
TIMEWORDS = os.environ.get('TIMEWORDS', 'the nine minute mark')

def flat(name):
    raw = json.load(open(f'audio/raw/{name}.json'))
    return (''.join(c for s in raw for c in s['characters']), [t for s in raw for t in s['character_start_times_seconds']], [t for s in raw for t in s['character_end_times_seconds']])

def quiet(name, a, b):
    """the quietest 40 ms between a and b seconds of a raw recording: where to cut between two parts"""
    import numpy as np
    pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'audio/raw/{name}.mp3', '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    best = None
    for x in range(int(a * 16000), int(b * 16000), 80):
        r = float(np.sqrt((pcm[x:x + 640] ** 2).mean()))
        if best is None or r < best[0]: best = (r, (x + 320) / 16000)
    print('   cut', name, 'at %.2f s, level there %.4f' % (best[1], best[0])); return best[1]

def back(ch, st, en, extra=()):
    for a, b in list(BACK) + list(extra):
        i = ch.find(a)
        while i >= 0:
            t0, t1 = st[i], en[i + len(a) - 1]; n = len(b)
            st[i:i + len(a)] = [t0 + (t1 - t0) * k / n for k in range(n)]; en[i:i + len(a)] = [t0 + (t1 - t0) * (k + 1) / n for k in range(n)]
            ch = ch[:i] + b + ch[i + len(a):]; i = ch.find(a, i + len(b))
    return ch, st, en

PARTS = {k for v in MERGE.values() for k in v}
for f in sorted(os.listdir('audio')):                      # a new recording (a whole chunk or a merged file) moves into audio/raw/
    n = f.split('.')[0]
    if f.endswith(('.mp3', '.json')) and (n in MERGE or (n in TEXT and n not in PARTS)):
        if n in MERGE: os.replace('audio/' + f, 'audio/raw/' + f)
        elif f.endswith('.mp3') and (not os.path.exists('audio/raw/' + f) or os.path.getmtime('audio/' + f) > os.path.getmtime('audio/raw/' + f)):
            subprocess.run(['cp', '-p', 'audio/' + f, 'audio/raw/' + f]); subprocess.run(['cp', '-p', 'audio/' + n + '.json', 'audio/raw/' + n + '.json'])
for name in sorted({f.split('.')[0] for f in os.listdir('audio/raw')}):
    ch, st, en = flat(name); parts = MERGE.get(name, [name]); pos = 0
    want = ' '.join(open(f'tts/{k}.txt', encoding='utf-8').read() for k in parts)
    if name == 'm0': want = want.replace('[TIME]', TIMEWORDS)
    if ch.strip() != want.strip(): print('!! TIMED TEXT DIFFERS FROM WHAT WAS SENT', name, len(ch), len(want))
    lead = len(ch) - len(ch.lstrip()); dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/raw/{name}.mp3']))
    cuts = [0.0]; idx = [lead]
    for k in parts[:-1]:
        L = len(open(f'tts/{k}.txt', encoding='utf-8').read().replace('[TIME]', TIMEWORDS) if name == 'm0' else open(f'tts/{k}.txt', encoding='utf-8').read())
        e = idx[-1] + L; cuts.append(quiet(name, en[e - 1] - 0.03, st[e + 1] + 0.12)); idx.append(e + 1)
    cuts.append(dur); idx.append(len(ch) + 1)
    for j, k in enumerate(parts):
        a, b = idx[j], idx[j + 1] - 1; t0, t1 = cuts[j], cuts[j + 1]
        c, s, e = back(ch[a:b], [x - t0 for x in st[a:b]], [x - t0 for x in en[a:b]], [(TIMEWORDS, '[TIME]')] if k == 's02' and os.environ.get('KEEPTIME') else [])
        if len(parts) > 1:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'audio/raw/{name}.mp3', '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-c:a', 'libmp3lame', '-b:a', '192k', f'audio/{k}.mp3'], check=True)
        json.dump([{'characters': list(c), 'character_start_times_seconds': s, 'character_end_times_seconds': e}], open(f'audio/{k}.json', 'w'))
        print(k, f'{t1 - t0:6.1f}s', 'gap at cut %.2fs' % (st[idx[j + 1]] - en[idx[j + 1] - 2]) if j < len(parts) - 1 else '')
