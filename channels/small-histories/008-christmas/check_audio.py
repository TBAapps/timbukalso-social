"""Voice checks for every chunk: (1) the timing text matches the script text exactly, (2) no stretch of the clip where words are timed but the audio is silent
(the fault that left the Hunger Games opening without a voice), (3) speaking rate is in a normal range, (4) file length matches the timings."""
import json, subprocess, sys, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from narration import SECTIONS
bad = 0; total = 0
for k, text in SECTIONS:
    raw = json.load(open(f'audio/{k}.json'))
    chars = ''.join(c for s in raw for c in s['characters']); st = [t for s in raw for t in s['character_start_times_seconds']]; en = [t for s in raw for t in s['character_end_times_seconds']]
    pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'audio/{k}.mp3', '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    dur = len(pcm) / 16000; total += dur; msgs = []
    if chars.strip() != text.strip(): msgs.append(f'TEXT DIFFERS (timed {len(chars)} chars, script {len(text)})')
    if abs(en[-1] - dur) > 1.5: msgs.append(f'LENGTH: last word ends {en[-1]:.1f}, file {dur:.1f}')
    # every word: is there sound while it is supposed to be spoken?
    i = 0; silent = []
    while i < len(chars):
        if chars[i].isalnum():
            j = i
            while j < len(chars) and not chars[j].isspace(): j += 1
            a, b = int(st[i] * 16000), int(en[j - 1] * 16000) + 1
            seg = pcm[a:b]
            if len(seg) and np.sqrt((seg ** 2).mean()) < 0.006 and (en[j-1] - st[i]) > 0.12: silent.append((round(st[i], 1), chars[i:j]))
            i = j
        else: i += 1
    if silent: msgs.append(f'SILENT WORDS {len(silent)}: {silent[:6]}')
    rate = len(chars) / dur
    if not 11 < rate < 19: msgs.append(f'RATE {rate:.1f} chars/s')
    gaps = [(round(st[i], 1), round(st[i] - en[i - 1], 2)) for i in range(1, len(st)) if st[i] - en[i - 1] > 2.0]
    if gaps: msgs.append(f'LONG GAPS {gaps}')
    w = np.array([np.sqrt((pcm[x:x + 16000 * 5] ** 2).mean()) for x in range(0, max(1, len(pcm) - 16000 * 5), 16000 * 5)] or [0])
    print(f'{k:6s} {dur:6.1f}s rate {rate:4.1f} quietest 5s window {20 * np.log10(w.min() + 1e-9):6.1f} dB  ', '; '.join(msgs) or 'ok'); bad += bool(msgs)
print('TOTAL', round(total, 1), 's =', round(total / 60, 2), 'min; chunks with problems:', bad)
