"""prep_audio.py: audio/raw/cNN.mp3 + cNN.json (as recorded) -> audio/<clip>.mp3 + <clip>.json, one per clip the video uses.
c00 is cut in two at the silence after the opening note (c00a = the note, c00b = cold open + Charles), so the video can hold
a long pause between them (Nick, Dec 22: "there needs to be a good pause between the warning to start and the start of the story")."""
import json, os, subprocess, shutil
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CUT = 15.03
def flat(i):
    raw = json.load(open('audio/raw/c%02d.json' % i))
    return ([c for s in raw for c in s['characters']], [t for s in raw for t in s['character_start_times_seconds']], [t for s in raw for t in s['character_end_times_seconds']])
def save(k, ch, st, en): json.dump([{'characters': ch, 'character_start_times_seconds': st, 'character_end_times_seconds': en}], open(f'audio/{k}.json', 'w'))
ch, st, en = flat(0); n = ''.join(ch).index('On a warm summer')
# the cut is at the quietest point of the real audio (found by ear/level on Dec 22); the character times run a little late there
save('c00a', ch[:n], st[:n], en[:n]); save('c00b', ch[n:], [max(0.0, t - CUT) for t in st[n:]], [max(0.05, t - CUT) for t in en[n:]])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/raw/c00.mp3', '-to', str(CUT), '-c:a', 'libmp3lame', '-b:a', '192k', 'audio/c00a.mp3'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/raw/c00.mp3', '-ss', str(CUT), '-c:a', 'libmp3lame', '-b:a', '192k', 'audio/c00b.mp3'], check=True)
for i in range(1, 20):
    shutil.copy('audio/raw/c%02d.mp3' % i, 'audio/c%02d.mp3' % i); save('c%02d' % i, *flat(i))
print('ok')
