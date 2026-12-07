"""Talking-character shorts (Nick, Dec 7 2026): a rigged character (characters/<name>/) speaks a voice line on the
pond scene, with the mouth moving to the audio, blinks, laughs on the [laughs] tags, a gentle bob, and big
word-by-word captions.

  python3 talk.py --rig characters/harry --audio line.wav --words words.json --out out.mp4

words.json is the speech-to-text result (fal-ai/elevenlabs/speech-to-text/scribe-v2, tag_audio_events true): the
"words" list with text, start, end and type ("word", "spacing", "audio_event").
"""
import argparse, json, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw
import render
from render import W, H, FPS, SAFE_TOP, font, INK, GOLD

WHITE = (255, 255, 255)


def load_audio(path):
    tmp = '/tmp/talk_mono.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', '16000', tmp], check=True)
    with wave.open(tmp) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a, 16000


def mouth_track(audio, sr, n_frames, words):
    hop = sr // FPS
    rms = np.array([np.sqrt(np.mean(audio[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(audio) else 0
                    for i in range(n_frames)])
    rms = np.convolve(rms, np.ones(3) / 3, mode='same')  # Nick, Dec 7: smoother, less flappy mouth
    ref = np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1
    lvl = rms / ref
    speaking = np.zeros(n_frames, bool)
    laughing = np.zeros(n_frames, bool)
    for w in words:
        a, b = int(w['start'] * FPS), int(math.ceil(w['end'] * FPS))
        if w['type'] == 'word':
            speaking[a:b] = True
        elif w['type'] == 'audio_event' and 'laugh' in w['text'].lower():
            laughing[a:b] = True
    track = []
    last, held = 'closed', 0
    for i in range(n_frames):
        if laughing[i]:
            want = 'laugh'
        elif speaking[i]:
            want = 'closed' if lvl[i] < 0.15 else ('half' if lvl[i] < 0.62 else 'wide')
        else:
            want = 'closed'
        if want != last and held < 4 and last != 'laugh' and want != 'laugh':
            want = last  # Nick, Dec 7: hold each mouth at least 4 frames (about 0.13 s) so it reads as natural speech
        held = held + 1 if want == last else 1
        last = want
        track.append(want)
    return track, lvl, laughing


def caption_chunks(words, max_words=3):
    """Group spoken words into short caption chunks (laugh tags are left out)."""
    chunks, cur = [], []
    for w in words:
        if w['type'] != 'word':
            continue
        cur.append(w)
        end = w['text'].rstrip()[-1:] in '.,!?'
        if len(cur) >= max_words or end:
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks


def draw_caption(frame, chunk, t):
    d = ImageDraw.Draw(frame)
    fo = font(92)
    texts = [w['text'].upper() for w in chunk]
    space = d.textlength(' ', font=fo)
    widths = [d.textlength(s, font=fo) for s in texts]
    total = sum(widths) + space * (len(texts) - 1)
    size = 92
    while total > 900 and size > 50:
        size -= 6; fo = font(size)
        space = d.textlength(' ', font=fo); widths = [d.textlength(s, font=fo) for s in texts]
        total = sum(widths) + space * (len(texts) - 1)
    x = W / 2 - total / 2
    y = SAFE_TOP + 120
    pop = min(1, (t - chunk[0]['start']) / 0.12) if t >= chunk[0]['start'] else 0
    dy = (1 - pop) * 18
    for s, w, wd in zip(texts, chunk, widths):
        on = w['start'] <= t < w['end'] + 0.05
        d.text((x, y + dy), s, font=fo, fill=GOLD if on else WHITE, stroke_width=11, stroke_fill=INK)
        x += wd + space


def render_talk(rig, audio_path, words_path, out, tail=0.6, seed=7):
    frames = {n: Image.open(f'{rig}/{n}.png') for n in ['closed', 'half', 'wide', 'blink', 'laugh']}
    words = json.load(open(words_path))
    words = words.get('words', words) if isinstance(words, dict) else words
    audio, sr = load_audio(audio_path)
    dur = len(audio) / sr + tail
    n = int(dur * FPS)
    track, lvl, laughing = mouth_track(audio, sr, n, words)
    chunks = caption_chunks(words)
    rnd = random.Random(seed)
    blinks, t_b = set(), 1.2
    while t_b < dur:
        for k in range(5):
            blinks.add(int(t_b * FPS) + k)
        t_b += rnd.uniform(3.8, 6.5)  # Nick, Dec 7: blinks were too frequent
    bg = render.background()
    scale = 1150 / frames['closed'].width
    sized = {k: v.resize((1150, round(v.height * scale)), Image.LANCZOS) for k, v in frames.items()}
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', audio_path, '-c:v', 'libx264', '-preset', 'veryfast',
                           '-crf', '20', '-pix_fmt', 'yuv420p', '-af', 'apad', '-c:a', 'aac', '-b:a', '160k', '-shortest', out],
                          stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        f = bg.copy()
        key = track[i]
        if key in ('closed', 'half', 'wide') and i in blinks and key == 'closed':
            key = 'blink'
        im = sized[key]
        bob = 8 * math.sin(2 * math.pi * t / 2.3)
        sx = sy = 0
        if laughing[i]:
            sy = 7 * math.sin(2 * math.pi * t * 7)  # bounces with the laugh
            sx = 3 * math.sin(2 * math.pi * t * 5.3)
        squash = 1 + 0.012 * min(1.5, lvl[i])
        if abs(squash - 1) > 0.002:
            im = im.resize((round(im.width * squash), round(im.height / squash ** 0.5)), Image.BILINEAR)
        x = round(W / 2 - im.width / 2 + sx)
        y = round(780 + bob + sy - (im.height - sized['closed'].height))
        f.alpha_composite(im, (x, y))
        for ch in chunks:
            if ch[0]['start'] - 0.05 <= t < (ch[-1]['end'] + 0.25):
                draw_caption(f, ch, t)
                break
        ff.stdin.write(f.convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
    return {'out': out, 'seconds': round(dur, 2)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--rig', required=True)
    ap.add_argument('--audio', required=True)
    ap.add_argument('--words', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    print(json.dumps(render_talk(a.rig, a.audio, a.words, a.out)))
