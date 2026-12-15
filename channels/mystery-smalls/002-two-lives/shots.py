"""Shot list for Twistories 002, in the format video.py expects. The list itself lives in plan.py (with the scene for each drawing).
FOCUS = where the subject sits in each finished drawing (x, y as fractions of the picture, optional zoom at the close end of the move),
set after looking at every drawing, so each slow zoom-in lands on the subject and each zoom-out starts from it.
MOVE = a change of move for a shot (in / out / left / right) made after looking at the drawing."""
from plan import PLAN
FOCUS = {}
MOVE = {}
SHOTS = []
for k, cue, name, scene, notes, opts in PLAN:
    o = dict(opts)
    if name in FOCUS:
        f = FOCUS[name]; o['focus'] = f[:2]
        if len(f) > 2: o['zoom'] = f[2]
    if name in MOVE: o['move'] = MOVE[name]
    SHOTS.append((k, cue, name, notes, o))
