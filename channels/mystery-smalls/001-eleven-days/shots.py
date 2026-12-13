"""Shot list for Twistories 001, in the format video.py expects. The list itself lives in plan.py (with the scene for each drawing).
FOCUS = where the subject sits in each finished drawing (x, y as fractions of the picture, optional zoom), set after looking at the
drawings, so the push-in on a long shot lands on the right thing. It replaces any guess made in plan.py before the art existed."""
from plan import PLAN
FOCUS = {'ch_board': (0.55, 0.40, 1.30), 'c_car': (0.30, 0.38), 'c_lights': (0.45, 0.48, 1.30), 'n_thanks': (0.58, 0.50), 'n_thin': (0.45, 0.52),
         't_cape': (0.40, 0.40), 't_sign': (0.33, 0.45, 1.40), 's_chief': (0.36, 0.50), 's_pool': (0.50, 0.60, 1.30), 'l_parcels': (0.68, 0.55), 'o_still': (0.66, 0.42), 'c_gone': (0.70, 0.62),
         'l_library': (0.45, 0.50), 'h_interview': (0.45, 0.42), 'h_letters': (0.45, 0.68, 1.50), 'g_hats': (0.60, 0.50), 'g_coats': (0.55, 0.40),
         'm_name': (0.65, 0.60, 1.50), 'b_house': (0.50, 0.68), 'w_golf': (0.50, 0.40), 'x_arrive': (0.50, 0.50), 'p_angry': (0.43, 0.45),
         'q_thousand': (0.50, 0.38, 1.30), 'a_road': (0.42, 0.60), 'v_door': (0.52, 0.40, 1.50), 'z_young': (0.50, 0.50), 'z_ackroyd': (0.50, 0.50),
         'z_sayers': (0.52, 0.50), 'p_slippers': (0.30, 0.85, 1.90), 'w_trunks': (0.52, 0.58)}
SHOTS = []
for k, cue, name, scene, notes, opts in PLAN:
    o = dict(opts)
    if name in FOCUS:
        f = FOCUS[name]; o['focus'] = f[:2]
        if len(f) > 2: o['zoom'] = f[2]
    SHOTS.append((k, cue, name, notes, o))
