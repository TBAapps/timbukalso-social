"""Shot list for History Smalls 009, in the format video.py expects. The list itself lives in plan.py (with the scene for each drawing).
FOCUS = {}
SHOTS = []
for k, cue, name, scene, notes, opts in PLAN:
    o = dict(opts)
    if name in FOCUS:
        f = FOCUS[name]; o['focus'] = f[:2]
        if len(f) > 2: o['zoom'] = f[2]
    SHOTS.append((k, cue, name, notes, o))
