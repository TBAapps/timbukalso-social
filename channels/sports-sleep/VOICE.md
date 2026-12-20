# Sports sleep channel: narration voice (locked Dec 20 2026)

Nick approved the **cloned voice** ("Seam test 4": one consistent man, joins smooth).

## The voice
- Cloned with `fal-ai/minimax/voice-clone` (model speech-02-hd) from the Gemini "Charon" take Nick picked ("Voice I").
  That reference recording is saved here as `voice-reference-charon.flac`, so the voice can be cloned again if the ID is ever lost.
- custom voice ID: `voice_01a2927d9e7a720099bfe590ca272e3f_301f5fd48e44da85_876d5a135dd69b5b4516919b34e12235`
  (MiniMax deletes a cloned voice not used within 7 days of cloning; it was used on Dec 20 2026, which keeps it.)
- Speak with `fal-ai/minimax/speech-02-hd`:
  `{"text": ..., "output_format": "url", "language_boost": "English",
    "voice_setting": {"voice_id": <ID above>, "speed": 0.90, "english_normalization": true}}`
- Pace: speed 0.95 measured about 139 words a minute; Nick prefers about 132, so use 0.90 (check the first piece of each video).
- Pitch: median about 80 Hz across pieces (deep, steady).

## Building a long narration
- Up to 5,000 characters per piece (about 5 minutes). A 2.5-3 hour video = about 25-35 pieces.
- Split only at natural breaks (new section or paragraph), never mid-paragraph.
- Join with 1.0 s of silence (pieces already carry about 0.2-0.4 s of silence at each end).
- Join check (Nick heard a "skipped record" when a piece started higher than the last one ended):
  measure median pitch of the last 4 s of each piece and the first 4 s of the next; if the next starts more than about 5 Hz higher,
  make that piece again and keep the closest take. Loudness was already even (about -24.9 LUFS); keep checking it.
- Also check each piece's words against the script (speech-to-text), as in the History Smalls check_audio.py.

## Rules
- No accents. No pitch shifting, ever.
- Fire crackle only in the 1-3 minute fireplace-lounge opening, then it fades out (Nick asked for no sound effects competing with the voice; offer the all-night crackle as a test only if he asks).

## History of the choice
- Gemini Charon itself was rejected for long videos: it re-imagines the voice on every request, so pieces sounded like different men (95/100/84 Hz).
- Rejected: ElevenLabs Brian, Bill, Eric, Roger, Chris, Adam (fallback), River, George (British); Gemini Algenib, Gacrux; MiniMax designed voices.
