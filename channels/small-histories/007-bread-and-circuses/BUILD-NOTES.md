# 007 build notes (Dec 10 2026, overnight build for Nick)
- Script approved (script.md). Voice done: audio/full/<chunk>.mp3/.json for all 16 chunks in narration.py (raw fal timestamp json).
- make_narration.py rebuilds narration.py from script.md; fetch_audio.py <result.json> saves voice results.
- shots.py = one line per page (134 pages). video.py builds pages from it: `python3 video.py check|sheet|render`. Output "Hunger Games full v1.mp4".
- Drawings: 95, names in sketch/names.json (index = position). Generated with fal endpoint google/nano-banana-2.1, aspect 4:3, 1K,
  prompt = "Graphite pencil sketch on pure white paper, grey pencil only, loose confident linework with light hatching, no colour, no text,
  no lettering, no border. <subject>. Subject centred with white space all around."  Batches of 16 via submit_jobs; index in the request = index in names.json.
  Download: `python3 get_sketches.py 0=<url> 1=<url> ...` (flat-fields each).
- Music: audio/full/music.mp3 copied from 002 (looped).
- After render: captions (tools/captions.py needs adapting to chunk names), youtube-post.md, thumbnails, Shorts. Nick reviews voice and imagery in the morning.
- Voice service content filter refused some wording; script was reworded with Nick's OK (see git log).

- Dec 10 ~04:15 CT: v1 rendered (22:49, 395 MB), captions-en.srt and youtube-post.md written. Waiting on Nick to review voice and imagery. Not done yet: thumbnails, Shorts, Spanish captions.

- Dec 10 10:25 CT: Nick wants the 14 cut drawings back. Generated and restored in shots.py (96 drawings). NOT re-rendered yet: waiting for his review notes so one render covers everything.

- Dec 10 11:00 CT: Nick review of v1: previews ran together (fixed: opening cut into open1-4 with 1.4 s pauses, "Story 1/2/3" labels), wants title cards between stories (added, TITLE=2.6 s). Otherwise approved. v2 render started with the 14 extra drawings.

- Dec 10 12:45 CT: v2 rendered (22:59) with busts redrawn, preview pauses, title cards. Spanish captions (es_text.py, captions_es.py), thumbnails A/B/C made. Nick titles: "The Hunger Games Really Happened In More Ways Than One" / "What If I Told You The Hunger Games Were Real?". Still to do: Shorts, after he posts.

## Dec 10, 12:50 pm: Shorts rebuilt (v2)
Nick rejected the first three Shorts: no Hunger Games recognition in second 1. short.py rewritten: each Short = a new spoken hook
(audio/full/hook_<name>.mp3, Bill, same settings) + one or more stretches of the long video's narration + end card.
- reaping (68 s): hook "Suzanne Collins did not invent the reaping in The Hunger Games. She took it from a Greek myth she read when she was eight." -> myth -> ends "She called it the reaping."
- vines (57 s): hook "Katniss Everdeen from The Hunger Games is based on a real person. His name was Spartacus." -> Vesuvius vines -> Collins on Katniss's arc.
- panem (65 s): hook "Panem et circenses. If you know The Hunger Games, you already know the first word. Here is where it comes from." -> Juvenal -> ends "...the name of her country. Panem."
Buffer posts kept, video assets swapped to the v2 files (clips/2026-12-10/*-v2.mp4): 1:00, 3:00, 5:00 pm CT. Titles and descriptions unchanged.
Checked: durations, stills at 2 s and 40 s. Not checked: the audio joins between stretches (cannot listen).

## Dec 10, 1:10 pm: Short 2 v3
Nick: Short 1 works; Short 2 must not name Spartacus at the start. New recording audio/full/vines_new.mp3 (his wording, lightly tidied; vines_new.json
timestamps are rebuilt from phrase anchors, not the raw fal file), then b5 from "When Suzanne Collins was a girl" to "...a whole uprising gathers around"
so the name lands as the reveal (Nick asked for the part from 0:44, "A fighter who is forced..."; the lead-in was added for the name). Buffer 3:00 pm post asset swapped to -v3.

Final Shorts schedule (Nick, Dec 10 1:06 pm): Short 1 live 1:00 pm Dec 10 (youtube.com/shorts/kTasfeFklXs); Short 2 v3 at 5:00 pm Dec 10; Short 3 at 7:00 am Dec 11. Nick approved Short 1 and Short 2 v3.

## Dec 10, 1:20 pm: v2 had no voice from 0:21 to 1:16 (FAULT, fixed in v3)
Nick found the voice stopped in the Story 2 preview after publishing; he deleted the upload. Cause: when the opening was cut into open1-4, open2.mp3 was
silent after 3.8 s and open3/open4 were fully silent. The pre-delivery check was stills + durations only, so it was missed.
Fix: re-cut open1-4 from _open_original.mp3 (17.44 / 38.59 / 61.68 s), rebuilt the sound track with video.audio(), muxed onto the v2 picture -> "Hunger Games full v3.mp4".
Check now run (do this on every video before delivery): mean volume of every 30 s window of the final file; none below -32 dB (silent-voice windows read about -40).
Captions and chapters unchanged. Shorts were not affected (they do not use open1-4).

## Dec 11, 1:23 pm: new thumbnails in the sketchbook style
Nick: the video is getting reach but a low click-through rate, so he wants an exaggerated thumbnail in the new channel style (pencil on cream paper, a little colour, handwriting underlined in red).
Four options in thumbnails/: thumb-sketch-1-real-reaping, -2-it-really-happened, -3-bread-and-circuses, -4-minotaur ("where the hunger games began"). Lettering is generated in the picture; each was checked at full size (spelling, hands, stray marks) and the dark page edge was cropped off 1, 2 and 4. None shows a character from the books or films.
- Dec 11 1:30 pm: Nick likes thumb-sketch-4-minotaur. CORRECTION TO THE THUMBNAIL GUIDELINE (applies to every video): the style is a pencil sketch with an ultra-interesting exaggeration of some aspect of that video's story. The "small shy hero next to a huge villain" was only for the Rudolph video, because that hero really was small and shy; it is NOT a formula. Options 1-3 wrongly repeated it. Three more made with different kinds of exaggeration: thumb-sketch-5-first-arena (a maze that fills the page, red thread, bored Minotaur), -6-vine-ladder (dozens of gladiators tangled on an endless vine ladder above a sleeping camp), -7-votes-for-bread (a loaf the size of a ship paraded past discarded ballots). Checked at full size.
- Dec 11 1:33 pm: Nick chose thumb-sketch-4-minotaur ("where the hunger games began") as the new thumbnail for this video. He uploads it in YouTube Studio. The other six sketches stay in thumbnails/ as spares.
