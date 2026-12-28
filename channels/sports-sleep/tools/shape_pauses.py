"""shape_pauses.py - set every pause in a narration piece by what the script has there (Nick, Dec 27):
  no punctuation (middle of a sentence)  -> at most 0.12 s, so "the right place to be for anyone" flows
  comma                                  -> at most 0.45 s
  end of a sentence (. ? !)              -> natural pause + 0.20 s ("an extra breath on the periods")
  paragraph / <#..#> marker              -> left as made
Needs a word-timed whisper transcript (fal-ai/whisper, chunk_level "word") of the same audio.
Usage as a module: shape(audio_float32, tts_text, words) -> (audio, report)"""
import re, difflib, numpy as np, subprocess
SR = 48000
CAP_NONE, CAP_COMMA, EXTRA_SENT = 0.12, 0.45, 0.20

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
            out.append((w, b))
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
        for k in range(blk.size): w2s[blk.a + k] = blk.b + k
    # time of each script boundary (end of token k), from whisper; unmatched tokens interpolated
    tb = np.full(len(S), np.nan)
    for k, j in w2s.items(): tb[k] = W[j][1][1] if W[j][1][1] else W[j][1][0]
    idx = np.arange(len(S)); ok = ~np.isnan(tb)
    tb = np.interp(idx, idx[ok], tb[ok]) if ok.sum() > 1 else idx * 0.3
    kinds = [b for _, b in S]
    sil = [x for x in silences(a, mind=0.1) if x[0] > 0.02 and x[1] < len(a) / SR - 0.02]
    # whisper's word times drift by a word or two, so line the pauses up with the script's boundaries in order
    # (dynamic programming): long pauses belong at paragraph and sentence ends, short ones at commas or inside words.
    def cls_cost(L, c):
        if c == "para": return 0 if L > 0.7 else 2.0
        if c == "sent": return 0 if 0.3 < L < 1.0 else (1.0 if L <= 0.3 else 1.5)
        if c == "comma": return 0 if L < 0.6 else 1.5
        return 0 if L < 0.2 else 2 + 4 * (L - 0.2)
    miss = {"para": 4.0, "sent": 1.5, "comma": 0.3, "none": 0.0}
    def null_cost(L): return 0 if L < 0.18 else (1.0 if L < 0.3 else 4 + 4 * L)
    nS, nB = len(sil), len(S); INF = 1e18
    D = np.full((nS + 1, nB + 1), INF); D[0, 0] = 0; bp = np.zeros((nS + 1, nB + 1), np.int8)
    missc = np.array([miss[k] for k in kinds])
    for i in range(nS + 1):
        for k in range(nB + 1):
            if i == 0 and k == 0: continue
            best, how = INF, 0
            if k > 0 and D[i, k - 1] + missc[k - 1] < best: best, how = D[i, k - 1] + missc[k - 1], 1  # boundary without a pause
            if i > 0:
                L = sil[i - 1][1] - sil[i - 1][0]
                if D[i - 1, k] + null_cost(L) < best: best, how = D[i - 1, k] + null_cost(L), 2  # pause inside a word
                if k > 0:
                    m = (sil[i - 1][0] + sil[i - 1][1]) / 2; d = abs(tb[k - 1] - m)
                    c = D[i - 1, k - 1] + min((d / 0.8) ** 2, 9) + cls_cost(L, kinds[k - 1])
                    if c < best: best, how = c, 3
            D[i, k] = best; bp[i, k] = how
    assign = {}; i, k = nS, nB
    while i > 0 or k > 0:
        h = bp[i, k]
        if h == 1: k -= 1
        elif h == 2: i -= 1
        else: assign[i - 1] = kinds[k - 1]; i -= 1; k -= 1
    want = {}; rep = {"none": 0, "comma": 0, "sent": 0, "para": 0, "inword": 0}
    for n, (s, e) in enumerate(sil):
        L = e - s; kind = assign.get(n)
        if kind is None: rep["inword"] += 1; continue
        if kind == "para": rep["para"] += 1; continue
        if kind == "none" and L > CAP_NONE: want[n] = CAP_NONE; rep["none"] += 1
        elif kind == "comma" and L > CAP_COMMA: want[n] = CAP_COMMA; rep["comma"] += 1
        elif kind == "sent" and L < 0.75: want[n] = L + EXTRA_SENT; rep["sent"] += 1
    shape.last = [(s, e, assign.get(n)) for n, (s, e) in enumerate(sil)]
    bidx = {}; i, k = nS, nB
    while i > 0 or k > 0:
        h = bp[i, k]
        if h == 1: k -= 1
        elif h == 2: i -= 1
        else: bidx[i - 1] = k - 1; i -= 1; k -= 1
    out, pos, olen = [], 0, 0
    tmap = [(0.0, 0.0)]  # original time -> shaped time, at each pause end
    bmap = {}  # script boundary index -> (start, end) of its pause in the shaped audio, seconds
    for n, (s, e) in enumerate(sil):
        si, ei = int(s * SR), int(e * SR); L = ei - si
        T = int(want[n] * SR) if n in want else L
        seg = a[pos:si]; out.append(seg); olen += len(seg); st = olen
        if n not in want: piece = a[si:ei]
        elif T <= L: h = T // 2; piece = np.concatenate([a[si:si + h], a[ei - (T - h):ei]])
        else: m = si + L // 2; piece = np.concatenate([a[si:m], np.zeros(T - L, np.float32), a[m:ei]])
        out.append(piece); olen += len(piece); pos = ei
        if n in bidx: bmap[bidx[n]] = (st / SR, olen / SR)
        tmap.append((e, olen / SR))
    out.append(a[pos:])
    shape.bmap = bmap; shape.tokens = S
    # estimated shaped time of every script boundary (for boundaries the pause matching left out)
    def to_shaped(t):
        e0, o0 = max((x for x in tmap if x[0] <= t), key=lambda x: x[0]); return o0 + (t - e0)
    shape.tshaped = [to_shaped(t) for t in tb]
    return np.concatenate(out), rep
