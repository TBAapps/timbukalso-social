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
