"""Shot list for Twistories 001, in the format video.py expects. The list itself lives in plan.py (with the scene for each drawing)."""
from plan import PLAN
SHOTS = [(k, cue, name, notes, opts) for k, cue, name, scene, notes, opts in PLAN]
