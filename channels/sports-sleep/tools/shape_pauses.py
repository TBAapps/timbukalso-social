"""shape_pauses.py - set every pause in a narration piece by what the script has there (Nick, Dec 27):
  no punctuation (middle of a sentence)  -> at most 0.12 s, so "the right place to be for anyone" flows
  comma                                  -> at most 0.30 s
  end of a sentence (. ? !)              -> natural pause + 0.20 s ("an extra breath on the periods")
  paragraph / <#..#> marker              -> left as made
Needs a word-timed whisper transcript (fal-ai/whisper, chunk_level "word") of the same audio.
Usage as a module: shape(audio_float32, tts_text, words) -> (audio, report)"""
import re, difflib, numpy as np, subprocess
SR = 48000
CAP_NONE, CAP_COMMA, EXTRA_SENT = 0.12, 0.30, 0.20

def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())

def script_tokens(tts):
    """[(word, boundary_after)] boundary: none / comma / sent / para"""
    out = []
    for part in re.split(r"(<#[\d.]+#>)", tts):
        if part.startswith("<#"):
            if out: out[-1] = (out[-1][0], "para")
            continue
        for w in part.split():
            b = "sent" if re.search(r"[.?!][\"')]*$", w) else "comma" if re.search(r"[,;:]$", w) else "none"
            out += [(t, "none") for t in w.split("-")[:-1]] + [(w.split("-")[-1], b)]
    return out

def silences(a, db=-40, mind=0.06):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                        '-af', f'silencedetect=n={db}dB:d={mind}', '-f', 'null', '-'], input=a.tobytes(), capture_output=True)
    t = p.stderr.decode()
    s = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', t)]
    e = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', t)]
    return list(zip(s, e))

def shape(a, tts, words):
    S = script_tokens(tts)
    W = [(norm(c['text']), c['timestamp']) for c in words if c.get('timestamp') and c['timestamp'][0] is not None]
    W = [w for w in W if w[0]]
    sm = difflib.SequenceMatcher(None, [norm(w) for w, _ in S], [w for w, _ in W], autojunk=False)
    w2s = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): w2s[blk.b + k] = blk.a + k
    # whisper tends to stretch the word after a pause back over the pause, so a pause inside word j's
    # time span belongs to the boundary before word j; a pause between two words belongs to that gap.
    want = {}
    sil = [x for x in silences(a, mind=0.1) if x[0] > 0.02 and x[1] < len(a) / SR - 0.02]
    rep = {"none": 0, "comma": 0, "sent": 0, "para": 0, "unmatched": 0}
    for n, (s, e) in enumerate(sil):
        m = (s + e) / 2
        inside = [j for j, (_, (t0, t1)) in enumerate(W) if t0 <= m < (t1 or t0)]
        j = inside[0] - 1 if inside else max([j for j, (_, (t0, t1)) in enumerate(W) if (t1 or t0) <= m] or [-1])
        if j < 0 or j not in w2s: rep["unmatched"] += 1; continue
        kind = S[w2s[j]][1]; L = e - s
        if kind == "para": rep["para"] += 1; continue
        if kind == "none" and L > CAP_NONE: want[n] = CAP_NONE; rep["none"] += 1
        elif kind == "comma" and L > CAP_COMMA: want[n] = CAP_COMMA; rep["comma"] += 1
        elif kind == "sent" and L < 0.75: want[n] = L + EXTRA_SENT; rep["sent"] += 1
    out, pos = [], 0
    for n, (s, e) in enumerate(sil):
        if n not in want: continue
        si, ei = int(s * SR), int(e * SR); L = ei - si; T = int(want[n] * SR)
        out.append(a[pos:si])
        if T <= L:  # keep the edges of the silence, drop the middle
            h = T // 2; out += [a[si:si + h], a[ei - (T - h):ei]]
        else:
            m = si + L // 2; out += [a[si:m], np.zeros(T - L, np.float32), a[m:ei]]
        pos = ei
    out.append(a[pos:])
    return np.concatenate(out), rep
