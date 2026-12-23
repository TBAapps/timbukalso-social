# Twistories 004: build notes (read this first if you are picking the build up part-way)

- Script: script.md, draft 6d. Content settled by Nick Dec 22 2026, 10:00 pm. The cold open is Nick's own; do not change it.
- VOICE: Bill, fal-ai/elevenlabs/tts/eleven-v4, stability 0.35, timestamps on. narration.py packs whole paragraphs into
  20 chunks (tts/c00.txt .. c19.txt, 2,000 to 2,900 characters; tts/chunks.json says which sections each holds). Text is
  sent as a file: text = "sha256:<hash>:<absolute path>". Voice spellings: "7am" -> "7 a.m.", "988" -> "nine eight eight".
  "Langlais" is spelled as written (Nick picked it from a four-way test, Dec 22).
- Recorded Dec 22, 10:10 pm: audio/raw/c00.mp3 .. c19.mp3, 57.0 minutes of voice. Job ids in audio/jobs.json, file links in
  audio/urls.json (links expire). c07 was DECLINED by the voice model's content checker on the first try (the paragraph that
  listed, step by step, what the sheriff believes Rebecca did). The paragraph was reworded in the script (no sequence, same
  facts) and c07 recorded again; its full result with timings is audio/raw/c07.result.txt.
- TIMINGS for the other 19 chunks have NOT been saved yet: read each job with wait_for_jobs (read_mode result, one job at a
  time, saved to file) before building the picture timeline.
- Review copy sent to Nick: "Twistories 004 full narration v1.mp3" (chunks joined with 0.7 s gaps, 57.2 min), kept in
  /home/claude/v4audio, not in the repo.
- Names for Nick to check by ear: Zahau, Shacknai, Spreckels, Wecht, Bacal, Nalepa, Loehner, Medicis, Albright.
- PICTURES: real photos from the sheriff are in photos/ (see photos/README.md). Drawings not started.
- Thumbnails: thumbnails/thumb-solved-door-{cork,paper}-1920x1080.jpg (final).
- ART, first test batch (Dec 22, 10:35 pm, $1.12): google/nano-banana-2.1/edit, 16:9, 2K, style references from
  003-boulder/art/ref/. In new/ (not in the repo), ids in new/batch1.json. Cast sheets (front and back view): c_lang
  (Officer Langlais), c_jonah, c_adam, c_mary, c_nina (also Dina, her twin: same face, different clothes), c_gore, c_greer,
  c_webb, c_rebecca_back (seen ONLY from behind: long black hair, white top, jeans). Places: m_court, m_front, m_bed,
  m_stair, m_courtroom, m_press, m_hosp. Sent to Nick as two sheets for a look before the big batches.
  To fix before use: m_bed (wallpaper, quilt and suitcase are wrong: the real room has plain walls, pale carpet, a bed with
  a white wooden frame; redo from photo 06/12); c_webb (white-haired man in a suit reads a little like a known politician:
  redraw with a different head); m_hosp (vending machine shows product shapes: make the panels plain); m_court and others
  have a cream margin (video engine trims it).
  RULES for this video: Rebecca is never drawn with a face (from behind or far away); Max is never drawn with a face; nothing
  from the scene itself is drawn (the real evidence photos carry that); real people get ordinary cartoon faces, not likenesses.
- ART PIPELINE (Dec 22, late): `getart.py reg <submit reply file> names...` records request ids in new/pending.json;
  fal search_request_history (endpoint google/nano-banana-2.1/edit, limit 40-60, include_payloads true, saved to file) then
  `getart.py pull <file>` downloads only OUR ids into new/ and keeps the prompts in art-prompts.json; `getart.py sheet names`
  makes 8-up check sheets in /tmp. Single-person references are in art/ref/ (lang jonah adam mary nina gore greer webb judge
  wecht serg det reb max) and place references m_*.png; they are used through raw.githubusercontent URLs.
  Batches so far: 1 (cast, places), 2 (more cast, fixed bedroom and hospital), A (cold open, house history, family life),
  B (Monday and Tuesday). Planned next: C Tuesday night and Wednesday; D seven weeks and the press conference; E sister,
  statement, letter, second autopsy; F other family, lawsuit, three names, trial opens; G experts, defence, verdict;
  H after the verdict, review, judge, settlement; I later years and the ending. About 144 scene drawings in all.
- Review log (Dec 22-23): batches 1, 2, A, B looked at on sheets. Accepted so far: all of batch 2, A, B except x_clinic v1
  (her profile showed) and x_ambulance v1 (a covered shape on a stretcher read as a body): both redrawn in batch D.
  Batch C (Tuesday night, Wednesday) and D (seven weeks, press conference, lab) submitted, not yet reviewed.
  Still to submit: E sister/statement/letter/second autopsy; F other family, lawsuit, three names, trial opens; G experts,
  defence, verdict; H after the verdict, review, judge, settlement; I later years and the ending (scene lists were planned
  in the session; rebuild them from the script sections if this is picked up cold).

## Drawings: full set made and checked (Dec 22, late)
- 140 scene drawings, accepted copies in art/scenes/*.jpg (2K, jpg q93). Story order is the ORDER list in sheets.py;
  `python3 sheets.py <folder>` rebuilds the 18 contact sheets Nick was sent. Prompts are in art-prompts.json.
- Faults found in my own review and fixed before Nick saw anything (first versions in art/rejected/):
  x_clinic (her profile showed), x_ambulance (covered shape on a stretcher), x_witness (too many lit windows),
  x_phone_reb (black and white), x_gloves (stains that could read as blood), x_lab_paint (muddled), x_maxroom (looked like
  the balcony bedroom), x_wecht_xray (skull film, replaced by x_wecht_read), x_three_board (all smiling), x_mary_bench
  (empty courtroom), x_judge_bench (no colour), x_insurer and x_examiner (looked like the sheriff), x_booktable (Mary as the
  shopper), x_mary_signing (no colour), x_review_team (photos on the table), and eleven courtroom drawings where the bench
  was empty or the judge was a man (corrected by an edit pass that changed only the judge; inputs in art/fix/).
- Checked: Rebecca, Max and Xena only ever from behind; nothing from the scene drawn (balcony always empty, door only
  wrapped or from its blank side); no readable lettering; x_dinner has four people because the script says "and a friend".
- Not yet done: Nick's review of the sheets; shot plan against the script (some scenes may still be missing once the
  timeline is laid out); Charles drawings for the shoutout and the ending.

## Courtroom rule after Nick's review (Dec 22, 11:09 pm)
- Nick: "soooo many courtroom images are very inconsistent and some are terribly unnatural"; "12 jurors not 10"; "make sure all
  jurors are consistent never changing in gender, color, clothes".
- Fix: art/ref/m_trial.jpg is now the ONE trial master (judge, twelve fixed jurors, lawyers, spectators). Every wide courtroom
  drawing is an edit of it ("keep the first image exactly... add only..."). art/ref/jury.jpg is the close-up of the same
  twelve; use it for any jury close-up or the jury room. Never generate a courtroom from text again.
- The twelve, back row L-R: grey-haired man tan cardigan; Black woman curly hair mustard blouse; young blond man blue shirt;
  woman long dark hair red top; bald Black man glasses grey jacket; woman blonde bob cream sweater. Front row L-R: Asian man
  glasses green sweater; white-haired woman lilac cardigan; man black hair moustache checked shirt; young Black woman braids
  orange top; bearded man denim shirt; Asian woman ponytail teal blouse.
- Also redone: 29 x_airport_nina (car was wrong), 52 x_police (people too big), 96 x_knot_close (now a clove hitch, which is
  what the script says; the old drawing was not).
- Dec 22, 11:25 pm, Nick: "90, 102, 103 all have the person talking standing behind the gate in the court not infront of the judge".
  Redone with the lawyer on the open floor in front of the bench, between the two tables, turned to the jury. When adding a
  speaking lawyer to the master, always say: middle of the open floor in front of the judge's bench, far forward of the railing.

## The build (Dec 22-23)
- Nick, Dec 22 11:47 pm: "Ok these are fine. Go ahead and make the whole video now and then we will work on thumbnails".
- Timings: every chunk's character times saved in audio/raw/cNN.json (read from the fal jobs by request id). prep_audio.py makes
  the clips the video uses (c00a note, c00b cold open + Charles, c01..c19).
- plan.py = the shot list (391 shots, 165 pictures, average 8.8 s). video.py = the 003 engine with: picture lookup in several
  folders, the sheriff's photographs shown as prints on the paper (PHOTOS), a 2.5 s pause after the note, notes at 'r'/'l' and
  hand-placed notes ('xy', used for the three names). make_title.py = the title card. sheets_video.py = contact sheets, one
  frame per shot. captions.py = captions-en.srt. posting.md = titles, description with chapters, settings.
- Checked on ten contact sheets before rendering. Fixed from that check: shots of 1 to 2 s lengthened; the faint line diagram
  (p13) swapped for the sheriff's bedroom slide (p12); the three name notes were stacked over the middle portrait, now one
  under each; a third use of the newsroom drawing swapped out.
- Render: `seq 0 5 | xargs -P 2 -I{} python3 video.py part {} 6 _part{}.mp4`, then `python3 video.py join 6`. About 45 minutes.
- The narration says the Netflix series arrives "just two weeks from now" (Jan 6): if the video posts after about Dec 30,
  that line needs a re-record of c19.
- Dec 23: files sent in chat or saved to Nick's computer are capped at 400 MB each. The first render (veryfast, 1250k, 580 MB)
  was too big, so the upload file is a second render: `VRATE=760k VPRESET=medium` on the same parts command, audio at 128k,
  387 MB. Compared side by side with the first render: no visible difference. Saved to
  C:\Users\nickn\Desktop\Twistories\ with the captions file. Use these settings from the start for any video over 45 minutes.
