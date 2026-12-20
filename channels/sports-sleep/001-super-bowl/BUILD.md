# 001 The Story of the Super Bowl: build notes (Dec 20 2026)

## Narration
- Version 2 (Dec 20 evening): new short intro in Nick's words, speed 1.0, ` <#0.8#> ` pauses, "Forty-Niners" spelled out in all TTS
  text. 31 pieces, total about 2 h 19 min. Pieces 20 and 29 remade for high starting pitch. First version (speed 0.85, 1.2 s
  pauses, 2 h 46 min) was judged too slow; its files are in /home/claude/sports-sleep/001-voice-v1.
- Fire sound (v3, Nick: keep the fire under the whole video, only about 20% quieter behind the voice): six 30 s ElevenLabs
  fire clips (channels/sports-sleep/fire/) chained with 2 s crossfades so it never loops every 30 s, each at -33 LUFS. Full
  level under the opening, 80% from the first story piece on, crossfades to the embers clip at the ending scene, back to full
  after the last words, fades out over the last 8 s. Nick: the self-made crackle was "absolutely terrible".
- Timing (align.py): per piece, paragraph pauses come from either the longest pauses or the pauses nearest each paragraph
  start found in the whisper transcript, whichever gives steadier reading speed.
- Audio files live outside the repo in /home/claude/sports-sleep/001-voice/pNN.mp3; fal URLs are in voice_urls.json.
- Transcript check (fal-ai/whisper, /home/claude/sports-sleep/diff_tx.py) found real misreads, all fixed by remaking the piece:
  - "St. Louis" was read "Street Louis" (pieces 2 and 18): write **Saint Louis** in every script from now on.
  - "1972" in the middle of a sentence was read "one thousand nine hundred seventy-two" (piece 22): **spell every number out**.
  - "two-three jet chip wasp" was read "two to three" (piece 28): a hyphen between numbers is read as "to"; write "two, three".
  - "49ers" sometimes came out odd (pieces 15, 29): those pieces now say **Forty-Niners**; use that spelling in the TTS text.
  - Everything else whisper flagged was its own spelling (numbers, names like Kelce/Kupp).
- Pitch: pieces 3 and 23 started far higher than any paragraph start (122 and 114 Hz); remade. Every piece now starts at 99 Hz or lower.

## Picture
- 127 approved drawings, shown still with 2 s soft dissolves at each art cue (align.py -> cue_times.json: cue times come from
  matching paragraph breaks to the long pauses in each piece, then by characters inside the paragraph).
- Why still and not a slow zoom: the slow zoom made the file about 6 GB (every frame of pencil texture changes); the chat can
  only hand over files under 500 MB. Still drawings with a 10-minute keyframe interval come to about 0.25 Mbps.
- Lounge opening (a00) and ending (e26): fire loops made locally (tools/fire_loop.py): only the flames waver and the
  firelight breathes; the Kling video was rejected because the whole room drifted and darkened.
- Crackle: tools/crackle.py (made from filtered noise, -36 LUFS), under the intro (fades out 6 s after "Let's settle in")
  and back in at the embers scene through a 20 s hold at the end.
- Build: tools/render.py (one chunk per piece, CRF 22, preset veryfast, tune stillimage), tools/audio.py (final file used AAC 72k mono: the chat and the Desktop copy both cap a file at 400 MiB; video+audio came to 385 MiB),
  then concat the chunks with -c copy and mux.
