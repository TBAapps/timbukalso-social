# 005 video 1 (numbers 1-7) - build notes

## Narration (Dec 27)
- Script: ../script-video-1.md. Split with split_voice.py into 36 pieces (voice_pieces.json): piece 0 is the intro, 35 the close; games start at pieces 1, 9, 23, 26 and mid-piece in 13, 19, 30 (2.0 s pause before and after "Number X.").
- Voice: fal-ai/minimax/speech-02-hd, cloned voice (see ../../VOICE.md). About 155,800 characters, about $15.60, plus one retake and whisper.
- Text sent was checked against voice_pieces.json for every piece (vjobs.py save: all TEXT OK).
- Fix during the run: capital "Defensive" was not respelled; added Defensive, Offensive, Defenses to ../pronounce.json (piece 19).
- Checks (check_voice.py): every piece -24.5 to -25.0 LUFS, median 85.6-88.4 Hz, 130-157 wpm.
  Paragraph-start test (2,037 starts: median 87.7 Hz, 95th percentile 99.4): odd starts were p01 101.7, p09 101.1 (both game openings, kept) and p26 108.0 (remade; retake starts 80.7 Hz, kept; first take saved as p26-take1.mp3).
- Whisper (fal-ai/whisper, transcripts in /home/claude/sports-sleep/005v1-tx): only spelling and number differences. Three odd spots checked against the silences in the audio and found to be whisper mistakes, not the voice: p31 ("he was a great player"), p21 (second "Touchdown"), p18 ("said").
- audio.py -> final_audio.m4a: 191.5 minutes, -24.8 LUFS, same mix as 004 (4 s lead-in, 1.0 s gaps, 2.0 s before a game piece, fire under everything, 20% lower in the stories, embers from the close).
- Review parts (64k AAC, one per game, cut in the pauses; parts_cuts.json) sent to Nick and saved to Desktop\SportsStoriesForSleep\005 Greatest NFL Games.

## Next
- Nick reviews the audio. Then art for video 1 for review.

## Nick's notes on the first cut (Dec 27, 34 min in): rejected
- Intro: odd pause in "Sports Stories ... for Sleep"; "Not any Super Bowls" had an odd lift -> now "We won't be going through any Super Bowls."
- Wants about 0.2 s more breath at every period -> tools/breath.py breathe() adds 0.2 s to pauses of 0.45-0.72 s (done after the voice, every piece the same).
- Unitas ("You-nye-tus"), Ameche ("Uh-mee-chee") and sometimes Marchetti were wrong, slow and different every time. Cause: hyphenated respellings make the voice sound names out syllable by syllable.
  Test (tests_dec27.json, 3 takes each, whisper): the real spellings Unitas, Ameche, Marchetti were heard as those names in every take. Nick to pick from 3 options in "005 Video 1 audio fix test.m4a" (1 real spelling, 2 Younightus/Ahmeechee/Markettee, 3 Unite-us/Ah-meechee/Mar-ketty).
  Other names from the same test: real spelling works for Mahomes, Mercein, Stenerud, Coryell, Buoniconti, Benirschke, Ewbank, Yepremian; use Greesee for Griese, Mutcheller for Mutscheller; keep Poe-doe-lack.
- Joins felt off in many places. Found: every join was about 1.5 s of silence (trailing + 1.0 s + leading) against about 0.9 s for a paragraph pause inside a piece, and several mid-story joins started 5-7 Hz higher (01-02, 03-04, 04-05) that I let through.
  Fix: trim each piece's edge silence and set the join to 0.95 s; make each piece with the end of the previous paragraph in front of it (cut off after a 1.6 s marker) so the voice is already mid-flow; mid-story joins must be within 3 Hz, otherwise retake and keep the closest.

## Nick's picks and the cheaper plan (Dec 27, later)
- Unitas = option 2 "Younightus". Marchetti = option 1 (real spelling). Ameche must be "a-mee-chee": none of the first 3 right; new options in "fix test 2" (1 Ameechee, 2 Uhmeechee, 3 Ameechy, 4 A-meechee).
- Intro gap "the right place to be ... for anyone" and the disjointed subscribe line: the voice itself puts pauses inside sentences, and breath.py made them longer. New tools/shape_pauses.py uses a word-timed whisper transcript to set every pause by the script: middle of a sentence max 0.12 s, comma max 0.30 s, sentence end +0.20 s, paragraph left alone. Subscribe line comma removed.
- Nick can't afford another $25 miss. Plan: remake only pieces 0, 2-9, 35 (names) and 16, 17, 25, 33 (start >3 Hz above the last piece), about $6-8 with retakes; every other piece is kept and fixed for free (pauses, join gap 0.95 s). Small tests before any spend.
