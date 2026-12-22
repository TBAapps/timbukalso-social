# 004 The History of College Football: build notes (Dec 22 2026)

- Narration: 44 pieces, cloned Charon voice (fal minimax speech-02-hd), every piece checked for pitch, loudness, speed and
  misreads (whisper). Remade: 19, 22, 25, 38 (high starting pitch), 41 ("Ugas" -> Uggas), 42 ("Vol Navy" -> Vawl Navy).
  Nick listened to the first 50 minutes and approved the audio.
- Audio: audio.py -> final_audio.m4a (3:22:16, fire under the whole video, embers at e01). Video file uses AAC 72k mono.
- Picture: 175 drawings + 45 framed Wikimedia photos, still with 2 s dissolves. Timing: align.py -> cue_times.json.
- Render: render.py (CRF 26, veryfast, stillimage, keyint 14400) in 44 chunks, concat -c copy, mux with audio72.
- Drawing lessons from Nick's review: football plays must be drawn from behind the play (yard lines across the picture,
  each team on its own side of the ball); "seen from the sideline" prompts gave lineups running side to side and mixed teams.
  Redone after review: t08a, t28a, t30b, t31b, t32a, t43b, t43c, t47d, t52a, t53b, t66b, t68b, t77a, t77b, t83b.
- Thumbnails: A bed on the hill above a college stadium, B asleep in the chair by the fire (thumb004, Nick picks).
