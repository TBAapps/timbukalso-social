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
