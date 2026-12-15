# Twistories 002: build notes (read this first if you are picking the build up part-way)

- script.md is LOCKED (draft 9, Dec 14). narration.py = 18 voice chunks (s01a, s01b, s02 ... s15). audio/<chunk>.mp3 + .json = Bill,
  eleven-v4, stability 0.35 (job ids in audio/jobs.txt). Total voice 1131 s. Transcripts checked against the script: all match.
- plan.py = one line per shot (chunk, cue phrase, drawing name, scene, notes, options). 266 shots, 217 new drawings. Tokens in
  the header of plan.py; prompts.py expands them and picks the reference images (art/ref/*.png by raw GitHub URL: push before use).
- References: art/ref/cast-a1.png (the man clean-shaven: portrait, tan jacket, grey suit + suitcase, bartender), cast-a2.png (the
  man with moustache / eye patch: portrait, checked jacket, grey jacket, green polo + bow, pyjamas), cast-b1.png (Mary Lou 1957,
  Mary Lou 1965, Nancy, Suzanne), cast-b2.png (Akron man, two brothers, Betty, boat owner, Coast Guard crewman), masters with no
  people: bar.png, boat.png, hearse.png, studio.png, show.png, hosp.png.
- Reused from 001 (copied into art/): ch_wave ch_guy ch_board ch_bell ch_ear ch_heart ch_twist, end_card. New: ch_toast, title_card.
- Drawing loop: `python3 prompts.py batch 16 [skip] [base]` prints NAMES + requests; submit with fal submit_jobs; wait_for_jobs
  (results over the size limit are saved to a file); `python3 get_art.py @<file> name1 ...` (job index minus the lowest index ->
  i-th name) downloads and makes /tmp/art_sheet.jpg. View every sheet at full size; move rejects to art/rejected/ and redo.
- THE EYE PATCH is over HIS LEFT eye = the right-hand side of the picture when he faces us. Check it in every drawing.
- The s03/s12b bartender is never shown from the front. Nothing before s07a shows or says Larry, Bader, Akron, Ohio, Lake Erie,
  Mary Lou. The cold open has no place or date.
- Camera (Nick, Dec 14 10:17 pm): one slow move per shot, aimed at the subject, no quick push-ins, pull-backs mixed in.
- Nick's QA bar: look at every drawing, fix anything unnatural, before he sees it.

## Log
- Dec 14, 10:45 pm: voice done; plan written; cast-a1, cast-b1, cast-b2 drawn (jobs 01a277f3-6c6e-7aa3-a32f-d84ffb645750, 01a277f3-6c6e-7840-b67b-ade7a9bf57b4, 01a277f3-6c6e-7063-89a8-9638a725b6a2). Submitted: cast-a2 (01a277f4-ebe6-7140-afc8-e35e98d8b194), cast-b1 redo with a younger 1965 Mary Lou (01a277f4-ec42-7c10-9f82-3eb4e5ca8899), masters bar (01a277f4-ec3d-7270-b638-7723834a08c4), boat (01a277f4-ec41-7043-9fc8-ed84b1c85b1c), hearse (01a277f4-ec3c-7351-be0b-6050b0d46537), studio (01a277f4-ec3f-7e40-a3a7-7c8071ec9546), show (01a277f4-ec43-79e1-9e80-105bdb940219), hosp (01a277f4-ec45-7310-90a0-ae30e59fe80f).
- Dec 14, 11:10 pm: cast-a2 redrawn (01a277f6-d113-7a60-95d0-fd8ad6b300e7; patch now on the correct side; first try rejected:
  patch on the wrong eye and two outfits merged). cast-b1 replaced by the redo. All masters viewed and good. Plan trimmed to 223
  shots / 173 drawings. prompts.py shortened (each fal submit echoes every prompt back, which is heavy: keep prompts short).
  HOW TO FETCH NOW: do not use wait_for_jobs for drawings (the result is long). Call fal search_request_history with
  endpoint_ids ["google/nano-banana-2.1/edit"], limit 100, include_payloads true: the result is saved to a file; then
  `python3 pull2.py <file>` downloads every finished drawing whose prompt matches a missing drawing of this video and writes
  /tmp/art_sheet_<n>.jpg (6 per sheet). To submit: `python3 prompts.py batch 16` lists names and requests (they are typed into
  fal submit_jobs by hand; pull2 tolerates tiny wording differences).
  Batch 1 submitted (o_boat o_eyes o_sky o_cg o_along o_shout o_thanks o_stay o_wind o_rain o_grip o_bow o_behind o_roll o_water
  o_hand). Next to submit: o_empty onward (`python3 prompts.py missing` shows what has no file yet).
- Dec 14, 11:25 pm: batch 1 viewed. Good: o_boat o_eyes o_sky o_stay o_shout o_grip o_bow o_behind o_roll o_water o_hand.
  Rejected (in art/rejected/): o_thanks, o_along, o_cg (three different Coast Guard boats, pale blank skies, a wooded shore),
  o_wind (blank sky), o_rain (trees close behind, blue jeans). Fix: new master art/ref/cgboat.png (job
  01a277fa-e122-7080-bdc8-73fa573bb5a1), token CGBX; those scenes now say dark storm sky / open water / no land.
  LESSON: always say the sky and that there is no land in outdoor lake scenes; the model leaves backgrounds blank otherwise.
- Dec 14, 11:35 pm: batch 2 submitted (redos o_cg o_along o_thanks o_wind o_rain + o_empty o_morning o_beached o_nobody ch_toast b_street b_rag b_regulars b_door b_walk b_case). Next to submit: b_hi onward.
- Dec 14, 11:45 pm: batch 3 submitted (b_hi b_name b_job b_betty b_debonair b_joke b_orphan b_navy b_suitcase b_crowd b_six f_city f_hearse f_grin f_back f_licence). Batches 2 and 3 not yet pulled or viewed. Next to submit: f_fish onward.
- Dec 14, 11:55 pm: batch 2 and part of batch 3 viewed. Good: o_cg o_along o_thanks o_wind o_rain (redos), o_empty o_beached
  o_nobody ch_toast b_street b_rag b_case b_hi b_betty b_crowd. Rejected and scenes fixed in plan.py: o_morning (a fishing couple
  was invented: now "no people at all"), b_door (the man in the doorway wore a hat; he is bare-headed everywhere else), b_walk (a
  young bartender in a bow tie stood behind the bar, facing us, looking like Fritz: now "nobody behind the bar"), b_orphan (1950s
  cars in a 1930s memory), b_regulars (night in the windows; every other bar shot has sunset). The s03 bartender, when seen from
  behind, is a brown-haired man in a white shirt (b_hi). LESSON: say "no people" for empty landscapes; say who is NOT in a shot.
  Still to pull from batch 3: b_name b_job b_debonair b_joke b_navy b_suitcase b_six f_city f_hearse f_grin f_back f_licence.
- Dec 15, 12:05 am: rest of batch 3 viewed. Good: b_debonair b_navy b_job b_suitcase f_city f_grin f_hearse f_licence.
  Rejected: b_name (a second Fritz was drawn as the bartender), b_joke and b_six (the customers were clones of him), f_back (a
  couple was drawn lounging in the hearse). WRAP in prompts.py now ends "Only the people the scene names appear; extras look
  clearly different from the cast-sheet man." LESSON: describe extras (bald, old, bearded...) or the model reuses his face.
  Redo list for the next batch: o_morning b_regulars b_door b_walk b_orphan b_name b_joke b_six f_back.
- Dec 15, 12:15 am: batch 4 submitted (redos o_morning b_regulars b_door b_walk b_name b_joke b_orphan b_six f_back + f_fish f_archery f_champ f_radio f_pole f_cars f_wave; the three archery/fish shots now put him in a plain white shirt, not bartender clothes). Next to submit: f_month onward.
- Dec 15, 12:25 am: batch 4 viewed. Good: o_morning b_regulars b_door b_walk b_joke b_orphan b_six f_back f_fish f_archery
  f_champ f_radio f_pole f_cars. Rejected: b_name again (a second bar counter appeared in the middle of the room), f_wave (the
  platform was drawn one storey up, not at the top of the pole). Both scenes reworded in plan.py.
- Dec 15, 12:30 am: batch 5 being submitted: b_name f_wave (redos) f_month f_down g_wedding g_nancy g_girl g_baby g_red g_smile g_living g_house e_doctor e_hospital e_patch e_bow. New token FMX = the man with moustache, clothes said in the scene. Next to submit after this: e_yard onward.
- Dec 15, 12:40 am: PATCH wording is now 'black eye patch over his own left eye as on the cast sheet' (the picture-side wording breaks in profile). New token FPX = moustache + patch, clothes said in the scene (overcoat, shirt sleeves). CHECK THE PATCH SIDE IN EVERY DRAWING: his own left eye.
- Dec 15, 12:50 am: batch 5 viewed. Good: b_name f_wave f_month f_down g_nancy g_girl g_baby g_red g_smile g_living e_doctor
  e_hospital (e_patch not back yet). Rejected: g_wedding (a blonde woman in a yellow dress, i.e. Mary Lou from the cast sheet, was
  drawn among the guests at his second wedding), g_house (he was walking away from the house, so it read as leaving), e_bow (a
  grandmother and a boy were invented in the doorway). Object-only scenes in plan.py now end "no people at all".
  LESSON: when cast sheet B1 is a reference, say that the other women on it are NOT present.
- Dec 15, 1:00 am: batch 6 submitted (redos g_wedding g_house e_bow + e_patch e_yard e_train q_hall q_stand q_man q_face q_back q_suzanne q_notice q_close q_walkup q_pardon). Next to submit: q_uncle onward. 60 drawings are done and accepted so far; 113 to go including this batch.
- Dec 15, 1:10 am: batch 7 submitted (q_uncle q_laugh q_wrong q_phone q_plane q_stare q_brothers q_strangers q_stay q_navyfile q_sure q_station q_ink q_fbi q_match l_photo). Batches 6 and 7 not yet pulled or viewed. Next to submit: l_akron onward.
- Dec 15, 1:30 am: batches 6 and 7 viewed, faces enlarged to check the patch. Good: g_wedding g_house e_bow e_yard e_train q_hall
  q_man q_phone q_plane q_brothers q_strangers q_navyfile q_ink q_station q_fbi q_match. Rejected (15): q_face q_close q_wrong
  (drawn outdoors, not at the show), q_uncle q_sure (outdoors + a Mary Lou look-alike behind), q_notice q_walkup q_pardon q_laugh
  (Mary Lou and Nancy look-alikes in the crowd: the whole cast sheet was the reference), q_suzanne q_back (squiggle writing on
  signs), l_photo (a whole family in a living room), e_patch q_stand q_stare (patch on the wrong eye).
  FIX: references are now ONE PERSON PER IMAGE (art/ref/marylou57, marylou65, nancy, suzanne, akron, brothers, betty, owner,
  crew, man-face, man-jacket, man-suit, man-barman, man-patch-face, man-checked, man-grey, man-polo), so nobody else can leak in
  and the patch reference shows only the correct eye. Scenes at the show now say "at SHOWX" / "indoors".
  PATCH CHECK: after every pull, enlarge his face in each patch drawing; the patch must be on the right-hand side of the picture
  when he faces us (his own left eye).
- Dec 15, 1:40 am: batch 8 submitted, all redos with the one-person references: e_patch q_stand q_face q_back q_suzanne q_notice q_close q_walkup q_pardon q_uncle q_laugh q_wrong q_stare q_stay q_sure l_photo. Not yet pulled. Next to submit after this: l_akron onward (66 drawings left after this batch).
- Dec 15, 1:55 am: batch 8 viewed with faces enlarged (faces.py name:x:y ...). With one-person references the patch came out on
  the correct eye in all but one. Good: l_photo q_sure q_stare q_wrong q_laugh q_uncle q_close q_walkup q_face q_suzanne e_patch
  q_stand q_back. Rejected: q_pardon (he faced right, so the patch showed on the wrong eye: now he stands on the right facing
  left), q_notice (the niece was already up on the platform before the shot where she walks up to him). q_stay has not come back.
  NOTE: read the patch side from an enlarged crop, never from the contact sheet; at sheet size it is easy to misjudge.
- Dec 15, 2:05 am: batch 9 submitted: masters jetty (01a27810-b9f5-74b2-83a0-4469209b4456) and kitchen
  (01a27810-b9f5-7a73-ad32-fd52cbbd6bd2) to be saved as art/ref/jetty.png and kitchen.png; redos q_notice q_pardon q_stay; and
  l_akron l_navy l_college l_wedding l_cookware l_family l_archer l_court l_search. New tokens: JETTYX, KITX, BEACHX (=
  art/ref/beach.png, a copy of o_beached), HOUSEX (= art/ref/house.png, a copy of g_house), ML1X (Mary Lou 1957, clothes said in
  the scene). Next to submit once the masters are pushed: l_kitchen l_door l_livery l_prop onward.
- Dec 15, 2:25 am: batch 9 viewed. Accepted q_notice, q_pardon, q_stay (patch side confirmed by enlarged crops; q_stay had to be
  fetched by request id because pull2 did not match it), l_akron l_navy l_college l_wedding l_cookware l_family l_archer l_court
  l_search. Masters jetty.png and kitchen.png saved and pushed. plan: m_baby now ML1X in a white hospital nightgown (not the yellow
  dress in a hospital bed); l_prop now aground at BEACHX. Batch 10 submitted: l_kitchen l_door l_livery l_prop d_lawyer d_room
  d_team d_test d_report d_blank d_shock d_door m_house m_shore m_baby m_window.
- Dec 15, 2:45 am: batch 10 viewed. Accepted l_kitchen l_door l_livery l_prop d_room d_team d_report d_blank d_shock d_door m_house
  m_window. Rejected: d_lawyer (patch on his right eye when he faces right; lettered book spines), m_shore (land across the lake:
  must be open water to the horizon), m_baby (modern wall unit and monitors), d_test (model returned no image). All four reworded
  in plan.py (patch man placed on the right, turned left). pull2 now skips failed jobs. sheet.py makes contact sheets by name.
  Batch 11 submitted: those four plus m_court m_cheque m_ring m_life m_date m_call m_paper m_church m_no m_dress m_reporter m_kids.
- Dec 15, 3:00 am: batch 11 viewed. Accepted d_lawyer (v2) d_test (v2) m_shore (v2) m_baby (v2) m_court m_cheque m_ring m_life
  m_date m_church m_no m_reporter m_kids. Rejected: m_call (pay phone and strangers in her hall), m_paper (printed "Daily News"
  lettering), m_dress (left third of the picture blank). All three reworded in plan.py. Batch 12 submitted: those three plus n_frame
  n_nancy n_apart n_out n_fired n_other n_letters n_insure n_barman n_post n_ymca w_board w_bills.
- Dec 15, 3:15 am: batch 12 viewed (all patch faces checked on crops: correct). Accepted m_call (v2) m_paper (v2) m_dress (v2)
  n_frame n_nancy n_apart n_out n_fired n_other n_barman n_post n_ymca w_bills. Rejected: n_letters (the word "official" readable
  on an envelope), n_insure (one insurance man looked like the cast-sheet man), w_board (a stray portrait of an old man, scribble
  signature). Reworded in plan.py. w_board2 must be drawn from the accepted w_board as its reference so the board matches.
- Lesson: search_request_history must be called with limit 40 so the reply is saved to a file; with limit 18 it came back inline
  (very heavy). Batch 13 (n_letters n_insure w_board w_tax w_policy w_maybe w_cleveland w_cash w_owner w_lights w_push w_walk
  w_case w_jacket w_gas w_owner2) was downloaded by hand from that reply.
- Dec 15, 3:35 am: batch 13 viewed. Accepted n_letters (v2) n_insure (v2) w_board (v2) w_tax w_policy w_maybe w_cash w_owner w_push
  w_walk w_case w_jacket w_gas w_owner2. Rejected: w_cleveland (lettered newspaper stand), w_lights (hand on the motor, not the
  lamp; two extra men). Reworded. New references: lawyer.png (left half of d_lawyer), board.png (= w_board); parlour.png and
  porch.png to be made from z_room and z_town once accepted (tokens LAWX, BOARDX, PARLX, PORCHX). Closing scenes reworded so the
  patch man sits on the right turned left.
- Dec 15, 3:45 am: batch 14 submitted: w_cleveland (v2) w_lights (v2) w_map w_board2 w_away y_split y_sold y_same y_lawyer z_town
  z_room z_alone z_bed z_leaves z_cemetery z_stone. Left after that: z_youngest z_talk (need parlour.png from z_room), z_hope
  (needs porch.png from z_town), c_two.
- Dec 15, 4:00 am: batch 14 viewed. Accepted w_cleveland (v2) w_lights (v2) w_map w_board2 w_away y_sold y_same y_lawyer z_room
  z_alone z_bed z_leaves z_cemetery z_stone. Rejected: y_split and z_town (both drew him facing right with the patch on the near,
  wrong, eye). Reworded: y_split both men face the left edge; z_town he is seen only from behind. parlour.png = z_room.
  video.py and shots.py created for 002 (one slow move per shot, no punch-in; `ends a b` shows first and last frame of each shot).
- Dec 15, 4:15 am: accepted y_split (v2: both men face right; enlarged crop shows the patch on his far, LEFT eye, which is right. I
  wrongly mirrored it from a thumbnail reading and put it back: never judge or "fix" the patch without the enlarged crop), z_town
  (v2, seen from behind), z_youngest, z_talk, c_two. porch.png = z_town. Only z_hope left.
- Dec 15, 4:50 am: ALL ART DONE (173 plan drawings + g_studio, a copy of the empty studio master). z_hope accepted; m_cheque redone
  (v1 read as a handwritten letter; v2 is a proper green cheque with blank lines).
  Camera: FOCUS set for every drawing from gridded sheets (focus_sheets.py). `video.py ends a b` sheets viewed for all 227 shots:
  every move is one slow drift toward (in) or away from (out) the subject, 1.2% of the picture a second.
  Long shots split: f_radio and m_church get a straight cut to a closer view half-way (CUTIN); g_studio added at "Then television
  came calling"; d_room reused at "He was still in that hospital". Shots under 2.3 s are joined by straight cuts (the quick
  "He lost Nancy / his job / his home" list). l_akron now starts at "in Akron, Ohio" so the Larry Bader name tag stays up.
  Next: render, contact sheets of the render, loudness, transcript of the mix, captions, posting sheet.
- Dec 15, 5:35 am: RENDERED v1: "Twistories 002 The Man Who Vanished Into the Storm v1.mp4", 19:27 (1166.6 s), 1920x1080, 334 MB,
  -15.7 LUFS. Checked on five contact sheets cut from the finished file (one frame every 5 s): right drawings in the right order,
  tags readable, title and end card in place. captions-en.srt (277 captions) and youtube-post.md written. Sent to Nick in chat.
  Not done: Spanish captions; a machine transcript of the final mix (the 18 voice pieces were each transcribed and matched the
  script before the build); Shorts.
- Dec 15, v2 after Nick's notes on v1 (12:43 am): "too many different boat scenes that show him sitting in to many different
  directions"; "All of the bar scenes are very very very inconsistent. The bar is in different places, the people are in different
  places"; more pause before the radio part; f_cars "shows two flag poles"; "bow" said like a ship's bow; "twisteries"; a customer
  "missing most of his head" at 14:06; "He can't push off in the boat and then walk down to it after".
  Fixes: every storm boat drawing is now an EDIT of o_rain (same side view, motor at the left); o_eyes is an edit of o_thanks;
  l_prop an edit of o_beached; o_nobody and w_lights mirrored. Every 1957 bar drawing is an EDIT of one bar picture (b_regulars:
  bald bartender in an apron, two regulars on stools 3 and 4) so the room, seats and people stay put; the camera frames the part
  that matters (WIDE in shots.py). b_debonair dropped (b_hi reused). n_barman and y_same are one 1965 bar. f_cars redrawn from the
  platform (shoes, no pole). Voice: s06 s07a s13 re-recorded with "bow" spelled "beau" for Bill (timing text put back to "bow");
  s02 re-recorded as "Twist Stories" (Bill turns "Twistories" into "Twisteries" however it is spelled); s12a re-recorded with the
  suitcase before "he pushed off". s04 split at "In 1959" (s04a/s04b) with a 0.8 s pause.
  LESSON: for a run of shots in one place, make ONE picture and edit it for each shot. Separate generations from a master drift.
- Dec 15, v3 after Nick's notes on v2 (1:46 am): two intro shots had him on a side bench that is in no other drawing; the two
  empty-boat drawings did not match; three legs in g_girl; a boat near the end with its front cut off; a hidden "Waldo".
  Fixes: o_eyes and o_thanks are now edits of o_rain (same seat, same view). The top-down o_nobody and the close w_jacket are
  dropped: those shots are straight cuts to a closer view of the ONE o_beached drawing (cutin tuples in plan.py). l_prop is an
  edit of o_beached with the whole boat in frame. w_case mirrored (motor on the left). g_girl legs fixed. Easter egg: Charles
  (Nick's own host; Waldo is someone else's character) hidden by the jukebox in b_crowd.
  Note: check sheets must be made with `video.py ends`; my one-off inline renderer gave wrong frames.
- Dec 15, v4 after Nick's note on v3 (10:53 am): he must sit on the MIDDLE seat in every boat shot; in the wind shot he sat on
  air between the seats. o_boat and o_wind are now edits of o_rain; o_along and o_stay edited to move him to the middle seat.
- Dec 15: captions-es.srt made (es_text.py = one Spanish line per narrated sentence, captions_es.py times them to the English voice;
  335 cues, lines rebalanced when over 42 characters). youtube-post.md: chapter times, ad slots and end card redone from the v4
  timings (voice ends 19:19, end card 19:20 to 19:32); Spanish title and description added.
- Dec 15, Shorts and TikTok: short.py (from 001) + narration_tiktok.py. `python3 short.py <1|2|3|full> [tiktok|sheet]`.
  1 "the storm" 85 s = s01a + s01b, no hook. 2 "the question" 89 s = hook_short2 + s07a from "At the edge of that crowd".
  3 "that Wednesday" 108 s = hook_short3 + s12a from "In May 1957" + s12b up to the gas line. Each has a " TikTok.mp4" copy
  (end card "Twistories on YouTube"). full = "Twistories 002 full story TikTok.mp4", 5:43, 12 new chunks k01-k12 (868 words,
  every sentence taken or shortened from the locked script; recorded "Twist Stories", timing text patched to "Twistories").
  Camera: the window sits on each drawing's focus and drifts at 9 px a second at most (PAN); no sweeps. SFOC = Shorts-only
  focus points; SFIT shows o_beached at 90% so the whole boat fits. Checks: wizper transcripts of all 14 new recordings match;
  one frame per shot viewed for the condensed cut, 24 frames for each Short, stills from the finished files; -15.4 to -16.0 LUFS.
