# Twistories 001: build notes

How this video is built (read this first if you are picking the build up part-way):
- script.md is LOCKED. narration.py = the 23 voice chunks. audio/<chunk>.mp3 + .json = Bill, eleven-v4, stability 0.35, timestamps
  (job ids in audio/jobs.txt). check_audio.py: text matches for all 23, total voice 1291.7 s. A speech-to-text pass (fal-ai/wizper on
  audio/_voice_all.mp3) matched the script sentence for sentence; "Twistories" is heard as "twist stories", "Neele" as "Neal".
- plan.py = one line per shot: chunk, cue phrase, drawing name, scene, notes (paper tags), options. shots.py and prompts.py read it.
  312 shots, 294 drawings to generate, about 22.2 minutes. `python3 video.py check` lists bad cues and short/long shots.
- Character tokens in scenes (W1 W2 W3 AR RO PE CH MA BJ SX NA CL CAR CZ) are expanded by prompts.py and pick the reference images:
  art/ref/cast-a.png, cast-b.png, car.png (raw GitHub URLs) and the Charles sheet.
- Drawing loop: `python3 prompts.py batch 16 [skip] [base index]` prints names + requests; submit to fal (google/nano-banana-2.1/edit);
  wait_for_jobs with 32 jobs at once so the result is saved to a file; `python3 get_art.py @<file> name1 ...` downloads them
  (job index i -> i-th name) and makes /tmp/art_sheet.jpg. View every sheet; redo anything wrong (move the bad one to art/rejected/).
- art/c_lights, c_coat, c_gone come from the approved sample (sample-open/art).
- Engine changes from 008: push-in only on shots with a 'focus' option; drawings trimmed 4% at the edges; pauses in PAUSE.
- Still to make in code: art/title_card.png (title on a drawn background). end_card is a drawing (Charles at the left).
- Rules for the art: nothing before chunk s14a shows a book being written, a typewriter or anything that says she is a writer
  (the lending-library books are fine). Never draw Poirot or Miss Marple. No likeness of the real people: generic cartoon faces.
- Nick's sign-off conditions (Dec 12, 11:56 pm): "the art all makes sense without any abnormalities, the panning and zooms make
  sense in the right spots, the sound is at the right levels, and the voice has no issues."

## Log
- Dec 13, 12:00 am: voice done and checked. Cast sheets drawn and viewed (jobs 01a26dfe-9961-7711-8e89-f29cac690673,
  01a26dfe-9963-7343-a4bb-eaaade50c9b5). plan.py written. Drawings: none yet.
- Dec 13, 12:20 am: drawing loop changed. Submit batches of 16 by hand (short prompts in the same wording as plan.py scenes), then call
  fal search_request_history (endpoint google/nano-banana-2.1/edit, limit 40-100, include_payloads true): the result is saved to a file,
  and `python3 pull.py <file>` downloads every finished drawing, matches it to its plan name by prompt wording, logs job ids in
  art/jobs.txt and writes /tmp/art_sheet_<n>.jpg. Doubtful matches are printed; force them with name=request_id.
  Batches 1-2 (cold open, Charles shoutout, start of "the car") downloaded and viewed. Rejected and resubmitted: o_grip, o_letgo
  (fur sleeves on her arms: she is not wearing the coat), o_turn, o_hill, o_edge (a hatted driver was drawn). Lesson: say "bare
  forearms, no coat" for her hands, and "nobody visible in the car" or name the woman whenever the car is shown from outside.
- Dec 13, 12:30 am: plan trimmed to 265 shots / 247 drawings (average shot 5.0 s) by dropping 47 very short shots.
  Submitted so far (names in submit order): batch 3 = o_grip o_letgo o_turn o_hill o_edge o_crash (redos) o_door o_legs o_sway o_away
  c_servants c_upstairs c_dog c_dogwait n_note n_read; batch 4 = n_thanks n_man n_dark n_crank n_thin n_strange n_frost n_where
  t_town t_taxi t_step t_look t_bags t_lounge t_front t_baths. Not yet pulled or viewed. Next to submit: t_empty onward
  (`python3 prompts.py missing` shows what has no file yet; anything listed here may simply be waiting to be pulled).
  Prompt prefix in use: "Same style as the reference (pencil and coloured pencil cartoon on cream paper, full frame, no border),
  1920s England, no text. Scene: ..." with the cast sheet(s) and/or car reference as image_urls.
- Dec 13, 12:40 am: batches 3-4 pulled and viewed. Rejected: o_crash twice (a driver in a hat and fur coat; resubmitted naming the
  woman), o_legs (she was drawn kneeling at the front of the car), n_strange (drawn in a town street), t_bags (two cut-off hands
  floating on blank paper). Batch 5 submitted = those four redos + t_empty t_desk t_cape t_register t_sign t_stairs s_chief s_map
  s_lines s_hounds s_pool s_ghost. Next to submit: s_drag onward.
- Dec 13, 12:45 am: batch 6 submitted = s_drag s_press s_frontpage s_photo s_reward s_desc s_bob s_nobody l_breakfast l_better l_shop
  l_parcels l_library l_billiards l_russian l_music. Next to submit: l_piano onward (run `python3 prompts.py missing` after pulling).
- Dec 13, 12:50 am: batches 5-6 pulled and viewed. Good: the o_crash, o_legs, n_strange redos and all the rest except three, now
  rejected: t_cape (the clerk came out as a different young man), s_frontpage (a gibberish masthead and date), s_drag (summer
  foliage in December). t_bags redo pulled, not yet viewed. Lessons: pass cast sheet B whenever the clerk is in the scene; for
  newspapers say "no masthead, no headline, only the picture and scribbled columns"; say "bare winter trees" for outdoor scenes.
- Dec 13, 1:00 am: t_bags redo viewed, good. Batches 7-8 submitted = redos t_cape s_drag s_frontpage + l_piano through l_she,
  h_stares through h_ash, r_post. Next to submit: r_brother onward.
- Dec 13, 1:10 am: batches 9-10 submitted = r_brother through g_stand, g_face through b_outside. Next to submit: w_grave onward.
- Dec 13, 1:25 am: batches 7-10 pulled and viewed (64 drawings). Rejected: r_hotels (shop and hotel signs with made-up words),
  m_name (register with readable month names and headings), l_charleston and l_worth (a second red-haired woman in the scene),
  h_interview (the reporter came out as a boy). Everything else good. Lessons: say "she is the only red-haired person"; for streets
  say "no signs, no awnings with writing"; say the age of extras.
- Dec 13, 1:35 am: batches 11-13 submitted = redos r_hotels m_name l_charleston l_worth h_interview + w_grave through w_cake,
  w_told through x_guests, x_half through p_slippers. Next to submit: p_doctors onward (57 left).
- Dec 13, 1:45 am: batches 14-15 submitted = p_doctors through q_court, q_wed through v_home. Left to submit: v_silent, z_*, y_*,
  e_*, end_card (25).
- Dec 13, 2:00 am: batches 11-15 pulled and viewed (80 drawings; documents and the slippers checked enlarged). Redos of r_hotels,
  m_name, l_charleston, l_worth, h_interview all good. Rejected: x_look (drawn out in the street, not in the hotel), a_truth (her face
  came out half-realistic), v_door (a coloured realistic blonde head, not a plain outline).
- Dec 13, 2:05 am: batches 16-17 submitted = redos x_look a_truth v_door + v_silent, all z_*, y_*, e_*, end_card. That is every drawing in the plan.
- Dec 13, 2:40 am: ALL 247 DRAWINGS DONE AND VIEWED. Last batches: z_room rejected once (a bald man from behind read as Poirot; now a
  brown-haired man in tweed). Then every drawing with a newspaper, sign or document was viewed larger: g_plain, s_press, s_photo,
  l_papers, l_talk, l_shop had made-up headlines or shop names and were redrawn clean ("Absolutely no letters, words or numbers
  anywhere" works). tesseract was tried as an automatic check and is useless on hand-drawn lettering; look instead.
- Title card: art/ref/title_bg.png (drawn cork board, blank sheet) + make_title.py. It says "The Eleven Days / a true story", not the
  upload title, so the title can still change. End card: no "watch next" box (first video on the channel, nothing to point at);
  Charles (cut from art/ref/end_card_raw.png) + two notes "subscribe / for the next Twistory", 9 s.
- Push-ins: shots.py FOCUS gives the subject position per drawing, set after viewing; frames at every note and every push-in were
  rendered and viewed (7 sheets). Two notes were sitting on Charles's face (ch_wave, ch_twist) and were moved.
- Dec 13, about 3:30 am: RENDERED. `python3 video.py render` took about 22 minutes on two cores (ffmpeg is the slow part). Then the
  limiter was lowered to 0.80 and only the audio was rebuilt and swapped in (audio changes need no video re-render: run
  video.audio() and remux the old picture with -c copy). Final: 22:08, -15.7 LUFS, peak -1.1 dB. Transcript of the mix
  (audio/_mix.mp3, removed from the repo after the check) matches narration.py. Captions: captions.py, captions_es.py.
- Dec 13 v3 (clothes): 22 drawings replaced by hand with one-off prompts, not through prompts.py; the scene text in plan.py for
  o_kiss, c_upstairs, c_dog, t_*, l_shop, l_parcels, a_wander, v_plan still says W1 and is out of date. If any of these is ever
  regenerated from plan.py, change W1 to W2 first. Output name is now '... v3.mp4'.
