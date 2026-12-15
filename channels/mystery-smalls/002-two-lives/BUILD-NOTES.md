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
