"""Shot list for Twistories 002, in the format video.py expects. The list itself lives in plan.py (with the scene for each drawing).
FOCUS = where the subject sits in each finished drawing (x, y as fractions of the picture), set on Dec 15 after looking at every drawing
on gridded sheets (focus_sheets.py), so each slow zoom-in drifts onto the subject and each zoom-out starts from it.
CUTIN = for a long shot split in two on the same drawing: the second half is a straight cut to a closer view of this point.
MOVE = a change of move for a shot (in / out / left / right) made after looking at the drawing."""
from plan import PLAN
FOCUS = {
 'o_boat': (0.26, 0.56), 'o_eyes': (0.42, 0.42), 'o_sky': (.55, .40), 'o_cg': (.62, .50), 'o_along': (0.40, 0.55), 'o_shout': (.50, .35), 'o_thanks': (0.45, 0.40),
 'o_stay': (0.50, 0.72), 'o_wind': (0.42, 0.45), 'o_rain': (.42, .45), 'o_grip': (0.42, 0.45), 'o_bow': (0.50, 0.50), 'o_behind': (0.35, 0.42), 'o_roll': (0.62, 0.45),
 'o_water': (.72, .35), 'o_hand': (.52, .40), 'o_empty': (.50, .55), 'o_morning': (.60, .55), 'o_beached': (0.48, 0.52), 'o_nobody': (0.50, 0.50),
 'ch_board': (.50, .45), 'title_card': (.50, .50), 'b_street': (.62, .50), 'b_rag': (.55, .55), 'b_regulars': (0.38, 0.42), 'b_door': (0.66, 0.42),
 'b_walk': (0.80, 0.40), 'b_case': (.42, .65), 'b_hi': (0.38, 0.52), 'b_name': (0.25, 0.50), 'b_job': (0.33, 0.45), 'b_betty': (0.24, 0.42), 'b_debonair': (.63, .45),
 'b_joke': (0.38, 0.42), 'b_orphan': (.55, .62), 'b_navy': (.58, .40), 'b_suitcase': (.70, .60), 'b_crowd': (0.50, 0.45), 'b_six': (0.30, 0.42),
 'f_city': (.50, .50), 'f_hearse': (.63, .52), 'f_grin': (.63, .40), 'f_back': (.42, .52), 'f_licence': (.50, .45), 'f_fish': (.62, .55),
 'f_archery': (.40, .40), 'f_champ': (.58, .40), 'f_radio': (.62, .45), 'f_pole': (.52, .28), 'f_cars': (0.50, 0.50), 'f_wave': (.52, .45),
 'f_month': (.55, .22), 'f_down': (.55, .50), 'g_wedding': (.50, .40), 'g_nancy': (.50, .35), 'g_girl': (0.42, 0.50), 'g_baby': (.48, .42),
 'g_studio': (.55, .55), 'g_red': (.30, .42), 'g_smile': (.60, .50), 'g_living': (.72, .45), 'g_house': (.62, .50), 'e_doctor': (.35, .42),
 'e_hospital': (.55, .42), 'e_patch': (.60, .50), 'e_bow': (.50, .55), 'e_yard': (.62, .45), 'e_train': (.68, .48), 'q_hall': (.50, .55),
 'q_stand': (.50, .50), 'q_man': (.42, .42), 'q_face': (.55, .40), 'q_back': (.48, .50), 'q_suzanne': (.75, .40), 'q_notice': (.48, .42),
 'q_close': (.55, .35), 'q_walkup': (.48, .45), 'q_pardon': (.60, .42), 'q_uncle': (.45, .35), 'q_laugh': (.58, .42), 'q_wrong': (.52, .42),
 'q_phone': (.36, .42), 'q_plane': (.52, .42), 'q_stare': (.58, .45), 'q_brothers': (.50, .42), 'q_strangers': (.48, .38), 'q_stay': (.60, .45),
 'q_navyfile': (.60, .45), 'q_sure': (.52, .38), 'q_station': (.35, .50), 'q_ink': (.48, .55), 'q_fbi': (.50, .50), 'q_match': (.50, .52),
 'l_photo': (.48, .52), 'l_akron': (.50, .50), 'l_navy': (.55, .35), 'l_college': (.55, .40), 'l_wedding': (.52, .42), 'l_cookware': (.48, .45),
 'l_family': (.50, .50), 'l_archer': (.42, .42), 'l_kitchen': (.52, .48), 'l_door': (.30, .45), 'l_livery': (.47, .58), 'l_court': (.48, .48),
 'l_prop': (0.30, 0.48), 'l_search': (.50, .60), 'd_lawyer': (.55, .45), 'd_room': (.27, .52), 'd_team': (.45, .52), 'd_test': (.42, .55),
 'd_report': (.50, .45), 'd_blank': (.62, .38), 'd_shock': (.72, .35), 'd_door': (.50, .50), 'm_house': (.52, .40), 'm_shore': (.70, .45),
 'm_baby': (.45, .45), 'm_window': (.72, .40), 'm_court': (.40, .55), 'm_cheque': (.45, .50), 'm_ring': (.50, .60), 'm_life': (.45, .45),
 'm_date': (.55, .45), 'm_call': (.65, .35), 'm_paper': (.50, .55), 'm_church': (.65, .45), 'm_no': (.48, .42), 'm_dress': (.57, .45),
 'm_reporter': (.42, .50), 'm_kids': (.60, .50), 'n_frame': (.55, .50), 'n_nancy': (.62, .42), 'n_apart': (.42, .55), 'n_out': (.47, .40),
 'n_fired': (.62, .35), 'n_other': (.55, .50), 'n_letters': (.50, .50), 'n_insure': (.60, .45), 'n_barman': (0.33, 0.45), 'n_post': (.45, .45),
 'n_ymca': (.50, .45), 'w_board': (.55, .45), 'w_bills': (.70, .50), 'w_tax': (.50, .55), 'w_policy': (.50, .50), 'w_maybe': (.60, .35),
 'w_cleveland': (.52, .55), 'w_cash': (.55, .45), 'w_owner': (.62, .62), 'w_lights': (0.48, 0.42), 'w_push': (.30, .68), 'w_walk': (.50, .62),
 'w_case': (.50, .45), 'w_jacket': (.48, .58), 'w_gas': (.50, .50), 'w_owner2': (.50, .40), 'w_map': (.50, .50), 'w_board2': (.78, .45),
 'w_away': (.42, .65), 'y_split': (.50, .40), 'y_sold': (.55, .60), 'y_same': (0.32, 0.35), 'y_lawyer': (.68, .35), 'z_town': (.50, .50),
 'z_room': (.60, .50), 'z_youngest': (.50, .45), 'z_talk': (.55, .50), 'z_hope': (.72, .45), 'z_alone': (.48, .50), 'z_bed': (.38, .55),
 'z_leaves': (.50, .55), 'z_cemetery': (.50, .60), 'z_stone': (.58, .55), 'c_two': (.50, .38)}
CUTIN = {'f_radio': (.78, .42), 'm_church': (.72, .38)}
MOVE = {'w_map': 'left'}
# WIDE = how close the open end of the move is. The bar drawings all share one wide view (same room, same seats), so the camera frames the part that matters.
WIDE = {'b_regulars': 1.12, 'b_door': 1.30, 'b_walk': 1.25, 'b_hi': 1.45, 'b_name': 1.45, 'b_job': 1.50, 'b_betty': 1.50, 'b_joke': 1.50, 'b_six': 1.30, 'b_crowd': 1.12, 'f_cars': 1.12, 'y_same': 1.25}
SHOTS = []
for k, cue, name, scene, notes, opts in PLAN:
    o = dict(opts)
    if name in FOCUS: o['focus'] = FOCUS[name]
    if name in MOVE: o['move'] = MOVE[name]
    if name in WIDE: o['wide'] = WIDE[name]
    c = o.get('cutin')
    if c == 1: o['focus'] = CUTIN[name]; o['wide'] = 1.27
    elif c: o['focus'] = c[:2]; o['wide'] = c[2]          # a straight cut to a closer view of the same drawing
    SHOTS.append((k, cue, name, notes, o))
