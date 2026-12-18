# Twistories 003: build notes (read this first if you are picking the build up part-way)

Nick, Dec 18 12:58 pm: "do it as bill still, go ahead and create the video and then I'll watch and send notes. Make sure you do
the art well, no abnormal unnatural imagery, I need you to ensure all art is free of issues and errors. We will look at
optimizing the thumbnail after the video is down". So: Bill narrates, still drawings with slow moves, thumbnail waits.

- Script: script-long-draft3.md (APPROVED). narration.py = 20 voice chunks s00..s16 (built by script from the draft).
- VOICE: Bill, eleven-v4, stability 0.35, timestamps. Text sent to the voice is tts/<chunk>.txt: "JonBenét" is spelled
  "John Benay" (tested: the transcript comes back "JonBenet"; "JonBenét"/"JonBenay" came back "Jean Benet"), "Twistories" is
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
