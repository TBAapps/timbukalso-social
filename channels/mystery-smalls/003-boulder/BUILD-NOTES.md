# Twistories 003: build notes (read this first if you are picking the build up part-way)

Nick, Dec 18 12:58 pm: "do it as bill still, go ahead and create the video and then I'll watch and send notes. Make sure you do
the art well, no abnormal unnatural imagery, I need you to ensure all art is free of issues and errors. We will look at
optimizing the thumbnail after the video is down". So: Bill narrates, still drawings with slow moves, thumbnail waits.

- Script: script-long-draft3.md (APPROVED). narration.py = 20 voice chunks s00..s16 (built by script from the draft).
- VOICE: Bill, eleven-v4, stability 0.35, timestamps. Text sent to the voice is tts/<chunk>.txt: "JonBenét" is spelled
  "John Benay" (tested: the transcript comes back "JonBenet"; "JonBenét"/"JonBenay" came back "Jean Benet"), "Twistories" is spelled as it is, ONE word (Nick, Dec 19: "Twist Stories" sounded like two words). Was:
  "Twist Stories". Long texts are sent as files: text = "sha256:<hash>:<absolute path>" (needs 2,000+ characters), so short
  chunks are MERGED for recording (tts/merge.json: m0 = s00+s01+s02, m1 = s05b+s06, m2 = s08+s09, m3 = s10+s15+s16) and
  split_audio.py cuts them at the quietest point between parts and restores the script spellings in the timings.
  Raw recordings: audio/raw/. Job ids: audio/jobs.txt. check_audio.py: timing text matches the script for all 20 chunks;
  it flags "SILENT WORDS" on a few short words at sentence ends (timing runs into the pause); transcripts are the real check.
  Voice total 2,247 s (37.5 min).
- s02 holds "[TIME]" (where viewers who know the case can jump to). It was recorded once as "the nine minute mark" to measure;
  it must be RE-RECORDED with the real time of section 5 (s05a) once the timeline is fixed: edit TIMEWORDS, re-record m0.
- ART: google/nano-banana-2.1/edit, 16:9, 2K. One-person references in art/ref/ (cut from cast sheets): jr John, pr Patsy,
  fw Fleet White, la Det. Arndt, rf Officer French, st Steve Thomas, ls Lou Smit, pp Pete Peterson, am Amy's mom (day),
  amn Amy's mom (nightgown), af Amy's father, ch police chief, br Burke (use sparingly), sc Santa, jro John in his 80s,
  afo Amy's father in his 70s. Place masters (no people): rhouse, stair, base (basement corridor + latched door), window
  (basement window + suitcase), ahouse, ahall, abed, dance, kitchen, boulder, lab.
  NEITHER GIRL'S FACE IS EVER DRAWN (from behind or not at all). The intruder is a featureless black silhouette.
- FETCHING: every submit's job ids go into art/pending.txt (name id). Then fal search_request_history (endpoint
  google/nano-banana-2.1/edit, limit 40, include_payloads true) saves a file; `python3 pull.py <file>` downloads by id into
  new/ and writes /tmp/n_<k>.jpg sheets. Look at every sheet; accepted drawings move to art/, rejects to art/rejected/.
- A submit_jobs call echoes every prompt back (about 1,000 tokens a drawing): keep prompts short. Do NOT add submission keys
  to image batches (they make the reply longer without getting it saved to a file).
- Some drawings come back as a vignette with a cream margin: the engine trims margins automatically (see video.py).

## Log
- Dec 18, 1:45 pm: voice recorded and split; cast sheets and 11 masters drawn and accepted (m_office rejected: the 002 cork
  board's boat photo leaked in). Next: plan.py (shot list), prompts.py, then the scene drawings in batches of 16.
- Dec 18, 2:30 pm: plan.py written (172 new drawings, about 230 shots). Batch 1 viewed and accepted: o_car o_movies o_uneasy
  o_lock o_alarm o_wake o_hallway o_listen o_handle map_two x_bike x_party x_dinner x_kids. To fix by edit: o_tidy (the girl's
  jeans are blue; they are dark grey in o_movies and o_lock), x_family (framed family photos on the wall show small faces:
  swap for landscape pictures). Batch 2 submitted (x_carhome .. x_dark). AMY from behind = dark bun, denim jacket, DARK GREY jeans.
  pull.py now matches drawings to scenes by prompt (rows whose references come from 003-boulder/art/ref/), no ids needed.
  Submit replies: a reply over about 60 KB is saved to a file instead of filling the context, so each request carries a
  submission_key plus a long "quality rules" sentence.
- Dec 18, 2:30 to 3:50 pm: ALL DRAWINGS MADE AND CHECKED ONE BY ONE (172 new). How it went, for next time:
  - Sending: prompts must be typed out in the call (a prompt cannot be taken from a file). `python3 nb.py 16` lists the next 16
    scenes in short form; submit with `_save_result_to_file: true` so the reply (which repeats every prompt) stays out of the context.
  - Fetching: `search_request_history` (limit 45 to 70, payloads, saved to file) then `python3 pull.py <file>`; fixes that I sent as
    edits of our own picture are fetched by id: `python3 edits.py <history> $(python3 ids.py <submit reply> name=index ...)`.
    A job that pull.py never finds: read it with wait_for_jobs by its request id (x_open).
  - Looking: `python3 sh.py name ...` makes 6-up sheets at 960x540 each; zoom crops for anything small.
  - What went wrong and how it was fixed (about 1 drawing in 6 needed a fix):
    * lettering sneaks in on certificates, shoulder patches, notice boards, newspapers, magazines, cheques. An edit job
      ("Keep this drawing exactly as it is ... change only: ... becomes a landscape picture / plain patch") fixes signs and
      certificates well; it does NOT reliably remove digits or dense print. For print, redraw the scene so no print can show
      (papers seen edge-on, a rolled newspaper, a blank envelope instead of a cheque).
    * the model draws a child's face even when told "from behind" if she is being carried or hugged. x_carry is now John
      pulling the bedroom door to with Patsy holding the pink coat (no child in the picture). a_hug is in the hallway.
    * "pyjamas + bedroom + hugging a girl" was refused (422). Reworded: hallway, sweatshirt.
    * an old white-haired man with glasses came out looking like a well-known politician (f_john): redrawn from John's own
      reference, older, no glasses. Never use the jro reference again.
    * counts are unreliable (three lit windows took three tries; say where each one is).
    * a parked car appears in front of the Ramsey house unless told "no car".
  - Rejected versions are kept in art/rejected/ (not used).
- video.py written (from 002's): reads plan.py directly; trims cream margins; s05a pinned to 595.0 s (9:55), which needed a pause of
  0.98 s before it; any shot over 12 s is cut at a sentence start to a closer view of the same drawing; music loops; parts + join.
  Cards made in code: title_card ("The Second House / a true story"), card_note (the disclaimer), a_plaque_dark.
- Voice: m0 (s00, s01, s02) re-recorded with "John Benay" and "nine fifty-five", split and checked (text matches).
- Dec 18, about 5 pm: v1 RENDERED. "Twistories 003 The Second House v1.mp4": 38:07 (2287.3 s), 667 MB, 1080p30, -15.8 LUFS, peak -0.9 dB.
  284 shots from 190 drawings, average shot 8.0 s. Section 5 (the theories) starts at exactly 9:55.0. Render: 8 parts, two at a time
  in the background (`for i in 0 1 2 3; do python3 video.py part $i 8 _part$i.mp4; done` and the same for 4 to 7), about 50 minutes,
  then `python3 video.py join 8`. Checked: one frame from every shot on contact sheets (fixed: disclaimer card cut off, "r:" showing
  in three notes, a fraction sign the font draws badly, notes covering the officer's face in a_desc), frames at every part join,
  the new opening recording transcribed (matches; the name comes back as "JonBenet").
  Not checkable by me: how Bill says "JonBenét" (I cannot hear). Title and thumbnail are still to do (Nick: after the video).
- Dec 18, 10 pm: REDOS after Nick's v1 notes (his words are in NOTES.md). 24 drawings redone, waiting for his OK in art/redo/
  (NOT yet in art/ or in the video). New masters, each scene built from them by an "add this person / change this" edit so every
  view of a place matches: m_stair (carpeted spiral stair, pages on a low step), the cellar door open (door hinged left, swung in),
  m_window (bare concrete room, one small two-pane window, right pane broken, blue suitcase under it), s_well (concrete window
  well against the brick wall, two-pane window, grate). get.py fetches a redo by its place in the submit reply; links in art/redo_jobs.txt.
  x_bike is dropped if Nick takes the new Christmas lines. Script changes proposed to him (not recorded yet): disclaimer wording,
  jump line, Christmas party lines, the plaque lines back to the short form, s01 into s02 with no pause.
- Dec 18, 10:40 pm: redo round 2 after Nick's notes on the redos. x_dark redrawn from the door master with "do not move the door"
  (it had flipped the hinge side). Window well master is now well3 (art/redo/s_well.png): two-pane window FLUSH in the wall, broken
  pane on the left seen from outside (right from inside), grate the size of the well. w_grate, w_john, s_enter, w_web all made from it.
  The edit model would not move the grate onto the well ("put it on top" left it on the grass); asking for a fresh drawing of the
  well "CLOSED, grate like a lid, nothing on the grass" worked. w_web is now outside the window (Nick's guess; sources do not say).
  w_climb: a man half through the window never came out right (detached head, then a headless back); it is now Smit standing
  inside just after climbing in, being filmed. Still waiting for Nick's OK; nothing is in art/ or the video yet.
- Dec 18, 11 pm: v2 IN RENDER. Script changes recorded (m0 = s00+s01+s02 with Nick's new cold open, new disclaimer, new jump line;
  s03a Christmas lines; s11 plaque line), split, text checked, transcripts match. s01 runs into s02 with no added pause
  (PAUSE s01 = 0; they are one take, 0.08 s apart). Theories section pinned at 9:35.0 (JUMP = 575; natural start was 577.1, so the
  three pauses before it are each about 0.5 s shorter). Approved redo art copied from art/redo/ into art/ (v1 versions kept as
  art/rejected/v1_*). x_bike and a_watch shots removed with their lines. Encode now maxrate 1250k, preset medium, so the whole
  video fits in one file under 400 MB. To listen for: "Amy was alive" in s11 (the transcript heard "Aini").
- Dec 19, about 12:10 am: v2 rendered and sent to Nick as one file (37:22, 406 MB, -15.9 LUFS, jump time 9:35 exact). Waiting for his notes; then title and thumbnail.
- Dec 19, 12:15 am: v3 rendered and sent (37:22, 406 MB; only parts 0 and 1 re-rendered: o_movies, m_base, x_french, x_fleet swapped in; frames at the joins checked). Next, when Nick says: title and thumbnail, then captions, post text, Shorts and TikToks.

## Dec 19, 1:05 am: v4 (title card only) and packaging
art/title_card.png now reads the chosen title. Only _part0 re-rendered; join gives "Twistories 003 JonBenet And The Other Boulder Girl Case v4.mp4", 2242.43 s, same timings as v3 (9:35 jump unchanged). captions.py / captions_es.py / es_text.py added; youtube-post.md added.

## Dec 19, 1:50 am: v5 (channel name said as one word)
tts/m0.txt, s02.txt, s16.txt now spell "Twistories" / "Twistory" (m3.txt left as recorded; s16 was re-recorded ALONE and copied over audio/s16.* AFTER split_audio.py, which would otherwise re-cut s16 from the old m3 take: redo that copy if split_audio.py is run again; the new take is job 01a28d1d-f7a5-7e50-90b1-c24e3b70a30e). New m0 job 01a28d1d-f76c-7962-bda8-2f1701cafd32. Old clips in audio/old_v4/. ENDCARD = 12.3657 so END stays 2242.43 and parts 3 to 6 could be reused; parts 0, 1, 2, 7 re-rendered. -15.9 LUFS. Transcript check: text matches; the transcriber writes the name "Twist Stories"/"Twistery" either way, so only Nick's ear can judge it.
Do not wait on renders with `ps | grep "video.py part"` inside the same command that mentions video.py: it matches itself. Use pgrep -f "^python3 video.py part".
