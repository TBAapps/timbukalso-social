# Sports sleep channel: narration voice (locked Dec 20 2026)

Nick's pick: "Voice I, option A" (Gemini Charon with shortened pauses), about 132 words a minute.

## How to make it
- Model: `google/gemini-3.8-flash-tts` (fal), voice `Charon`.
- style_instructions (use word for word on every piece):
  "A deep, low, warm American man with no accent, telling a bedtime story. Speak slowly and softly, relaxed and unhurried, with gentle pauses between sentences. Calm, comforting, never dramatic."
- Text goes in `prompt`. Keep each piece to roughly 120-160 words while testing; the model limit is 8,192 tokens of input, but shorter pieces are easier to redo.
- Pause trim after generation (voice and pitch untouched):
  `ffmpeg -i in.wav -af "silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-35dB:stop_silence=0.4" out.wav`
- Join pieces with 0.8 s of silence between them.

## Rules
- No accents (Nick, Dec 20). No pitch shifting, ever (rejected for the cat voice too).
- The style prompt does not change the pace much; pace is controlled by the pause trim.
- Pieces drift in pitch from take to take (seam test: 95, 100 and 84 Hz median). Measure each piece's median pitch and redo outliers so a whole video stays in one band; Nick to confirm by ear whether the drift is noticeable.

## Rejected voices (for the record)
ElevenLabs Brian, Bill, Eric, Roger, Chris, Adam (Adam was the fallback pick), River; George (British accent);
Gemini Algenib, Gacrux; MiniMax designed "grandfather" and "radio host". Test files: Voice A-M.
