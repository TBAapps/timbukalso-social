# Characters for the Pritters show videos (Nick, Dec 7, 2026)

## Elder Harry's voice (LOCKED, Nick picked it Dec 7)
Make every Harry line with the fal connector, exactly these settings. Never change the voice or the style text.
- endpoint: google/gemini-3.8-flash-tts
- voice: Gacrux
- style_instructions: "A jolly, beaming old grandpa with a gravelly, slightly raspy voice and a light Southern drawl, like a cheerful storyteller who can barely hold back his laughter. Big warm smile in every word, giggles and hearty belly laughs, playful teasing about the boot, pure childlike excitement at the Pritter."
  (Drop "about the boot" and "at the Pritter" when the line isn't about those; keep everything else word for word.)
- prompt: the line itself. <laugh> and <sigh> work inline.
- Harry is ALWAYS joyful: smiling, laughing, having fun. Even bad luck (a boot, junk) makes him laugh. Never grumpy or mean.
- harry-voice-reference.mp3 is the approved sample. Compare new lines to it.
- Posts that use this voice: set isAiGenerated true (TikTok and YouTube metadata).

## Nick's avatar (LOCKED, Nick picked it Dec 7)
nick-avatar.png: flannel shirt, gray tee, backwards cap, thumbs up, Pritters art style. Nick narrates the explainer series in his own recorded voice; never fake Nick's voice.

## Talking videos (talk.py)
1. Make the line with Harry's locked voice (above) and save the wav.
2. Get word timings: fal-ai/elevenlabs/speech-to-text/scribe-v2 on the wav (language_code en, diarize false, tag_audio_events true); save the result's "words" list as words.json.
3. python3 talk.py --rig characters/harry --audio line.wav --words words.json --out out.mp4
   The mouth follows the audio, he blinks, laughs (eyes shut, bouncing) on [laughs], bobs gently, and big captions
   highlight each word in gold. The rig frames (closed/half/wide/blink/laugh.png) are built from src_*.png with
   python3 rig.py build characters/harry (mouth and eye boxes in rig.json).

## Nick's notes on the first test (Dec 7)
- The mouth and blinks felt too fast and unnatural: talk.py now smooths the audio, holds each mouth shape at least
  4 frames and blinks every 4 to 6.5 seconds. Check every new video for this before using it.
- A talking character on its own is NOT content. Every real video needs a hook in the first second, a reason to keep
  watching (a question, a setup, a mystery) and a payoff. The Dec 7 test is only a rig example; never post it.
