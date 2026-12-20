# Sports sleep channel: narration voice (locked Dec 20 2026)

Nick approved the **cloned voice** ("Seam test 4": one consistent man, joins smooth).

## The voice
- Cloned with `fal-ai/minimax/voice-clone` (model speech-02-hd) from the Gemini "Charon" take Nick picked ("Voice I").
  That reference recording is saved here as `voice-reference-charon.flac`, so the voice can be cloned again if the ID is ever lost.
- custom voice ID: `voice_01a2927d9e7a720099bfe590ca272e3f_301f5fd48e44da85_876d5a135dd69b5b4516919b34e12235`
  (MiniMax deletes a cloned voice not used within 7 days of cloning; it was used on Dec 20 2026, which keeps it.)
- Speak with `fal-ai/minimax/speech-02-hd`:
  `{"text": ..., "output_format": "url", "language_boost": "English",
    "voice_setting": {"voice_id": <ID above>, "speed": 0.85, "english_normalization": true}}`
- Pace: use speed 0.85 (changed Dec 20 2026; 0.90 measured 141 wpm, too fast). At 0.85 the intro ran 130 wpm and long story
  pieces 115-127 wpm including the paragraph pauses (video 001 averaged about 121).
- Pitch: median about 86-89 Hz across every piece of video 001 (deep, steady).

## Building a long narration
- Up to 5,000 characters per piece (about 5 minutes). A 2.5-3 hour video = about 25-35 pieces.
- Split only at natural breaks (new section or paragraph), never mid-paragraph.
- Paragraph pauses: replace each blank line with ` <#1.2#> ` (MiniMax pause marker, 1.2 s, not spoken; checked with whisper).
- Join with 1.0 s of silence (pieces already carry about 0.2-0.4 s of silence at each end).
- Join check (Nick heard a "skipped record" when a piece started higher than the last one ended):
  measure median pitch of the last 4 s of each piece and the first 4 s of the next; if the next starts more than about 5 Hz higher,
  make that piece again and keep the closest take. Better test (used on video 001): compare a piece's first 4 s with the
  first 4 s after each paragraph pause inside the pieces (median about 88 Hz, 95th percentile about 102 Hz);
  only a start above that range is an odd one out (001: pieces 3 and 23). Loudness was already even (about -24.5 LUFS on 001); keep checking it.
- Also check each piece's words against the script (speech-to-text), as in the History Smalls check_audio.py.

## Rules
- Write the TTS text so it can't be misread (found on video 001): spell out every number ("1972" mid-sentence
  came out "one thousand nine hundred seventy-two"); "Saint Louis", never "St." (read "Street"); "Forty-Niners", not "49ers";
  no hyphen between numbers ("two-three" was read "two to three").
- No accents. No pitch shifting, ever.
- Fire crackle only in the 1-3 minute fireplace-lounge opening, then it fades out (Nick asked for no sound effects competing with the voice; offer the all-night crackle as a test only if he asks).

## History of the choice
- Gemini Charon itself was rejected for long videos: it re-imagines the voice on every request, so pieces sounded like different men (95/100/84 Hz).
- Rejected: ElevenLabs Brian, Bill, Eric, Roger, Chris, Adam (fallback), River, George (British); Gemini Algenib, Gacrux; MiniMax designed voices.
