# Contact sheets of every scene drawing in story order, and jpg copies into art/scenes/.
import os, sys
from PIL import Image, ImageDraw, ImageFont
ORDER = """o_arrive o_corner o_look o_stairs o_room o_door
m_coronado h_spreckels h_quake h_build h_wedding h_ellis h_forsale m_guest
x_bible x_clinic x_church x_easel x_family x_soccer x_breakfast x_gym
x_landing x_911 x_run x_ambulance x_hospwait x_maxroom x_airport_nina x_cartalk
x_kennel x_airport_xena x_tug x_adam_arrive x_dinner x_driveback x_guestnight x_phone_reb
x_mary_phone x_nina_text x_nina_walk x_nina_door x_witness x_two_phones x_jonah_call x_phone_dark
x_neighbor x_adam_morning x_adam_911 x_callcentre x_jonah_sit x_police x_detectives x_balcony
x_gore_office x_carry_door x_poly x_lab_rope x_lab_knife x_lab_paint x_nails x_boot
x_gloves x_phone_notes x_missouri_visit x_press x_press_gore x_serg_screen x_reporter x_mary_tv
x_family_table x_statement x_letter x_capitol x_reply x_cemetery x_wecht_read x_tvstudio
x_dina_experts x_dina_press x_hosp_camera x_nina_detective x_two_families x_greer_office x_lawsuit_steps x_filing
x_three_board x_apology x_trial_open x_greer_jury x_jurybox x_mary_bench x_adam_defence x_door_court
x_knot_expert x_knot_close x_wecht_stand x_handwriting x_print_examiner x_neighbor_video x_911_tape x_webb_jury
x_webb_rope x_jonah_stand x_adam_oath x_greer_cross x_jury_room x_clerk_verdict x_mary_cry x_adam_down
x_mary_mics x_webb_press x_adam_walk x_mother_phone x_adam_angry x_gore_handover x_review_team x_greer_door
x_press2 x_judge_write x_judge_bench x_settlement x_insurer x_mary_greer_press x_records x_tvcrew
x_booktable x_mary_signing x_certificate x_examiner x_mary_sheriff x_dna x_mary_window x_memorial
x_remodel x_viewers x_mary_interview x_scales x_door_store x_balcony_empty""".split("\n")
names = [n for row in ORDER for n in row.split()]
have = {f[:-4] for f in os.listdir("new") if f.endswith(".png") and f[:2] in ("o_","h_","x_")} | {"m_coronado","m_guest"}
print("missing from order:", sorted(have - set(names)), "| not on disk:", [n for n in names if not os.path.exists(f"new/{n}.png")])
out = sys.argv[1]; os.makedirs(out, exist_ok=True); os.makedirs("art/scenes", exist_ok=True)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
W, H, PAD = 800, 450, 34
k = 0
for i in range(0, len(names), 8):
    grp = names[i:i+8]
    s = Image.new("RGB", (W*4, (H+PAD)*2), "white"); d = ImageDraw.Draw(s)
    for j, n in enumerate(grp):
        im = Image.open(f"new/{n}.png").convert("RGB")
        im.save(f"art/scenes/{n}.jpg", quality=93)
        x, y = (j % 4)*W, (j//4)*(H+PAD)
        s.paste(im.resize((W, H)), (x, y)); d.text((x+8, y+H+4), f"{i+j+1}. {n}", fill="black", font=font)
    k += 1; s.save(f"{out}/Twistories 004 drawings sheet {k:02d}.jpg", quality=88)
print(len(names), "drawings,", k, "sheets")
