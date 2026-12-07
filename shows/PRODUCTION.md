# Pritters cartoon shorts: production bible

Owner: the Video Producer (video-producer skill). Nick is the director and approves every stage.
Read PLAYBOOK.md first (rule 0: viewer-first; promise, deliver in 1 to 3 s, exceed, end abruptly or loop).

## The bar (Nick, Dec 7 2026)
- It must look like a real TV cartoon (Looney Tunes, Pokemon, Disney TV), never "AI slop". It's a show, not gameplay.
- Every frame is a real drawing. Motion comes from swapping drawings, holds, smears and camera moves on painted
  backgrounds. Never AI frame interpolation or image-to-video morphing.
- New art for every show: model sheets so Pritters can be drawn from any angle, and new backgrounds designed for
  the story. Don't reuse the game's pond scene or the game art.
- Staging must make sense in the world: characters face what they want (e.g. contestants face the cornucopia,
  not the camera), and the set must sell the premise at a glance.
- 30 to 60 s for a full episode. Quality over speed.

## Characters must match their game art (Nick, Dec 7: "none of the characters match their actual pritter art")
- The game art (pritters repo, branch v2, assets/pritters/Base/<Name>.png) IS the model. Draw every new view or pose
  by editing the game art itself, with only that one image as input: "redraw THIS EXACT character ... only the angle
  / pose changes", naming the proportions that make it recognizable (Croaket's long cricket legs, Thuddie's giant tail,
  Capybarga's long low body and deck). Never restyle to another character's sheet; never force a shared pose.
- Before a drawing goes into a shot, put it side by side with the game art (contact sheet) and check silhouette,
  proportions, colors, line weight and texture. If it drifts, redraw it.

## How things move: the 90s TV-cartoon standard (Nick, Dec 7: "excellent hand drawn animation not the usual AI video")
- 24 fps, every drawing held at least 2 frames (on 2s). Uneven timing: fast moves (2 to 4 frames), long holds.
- Big moves go anticipation -> smear -> overshoot -> settle. Draw each of those as its own drawing.
- Squash and stretch on every action (licks, landings, laughs). Reactions are extreme takes (eyes bulge, hair up) for
  2 to 8 frames, then snap back.
- Impact frames on hits and sound stings (a 1-2 frame flash or silhouette) and 2-4 frame camera shakes.
- Holds are never dead: line boil (3 slight redraw wobbles cycling every 2 frames, see cut_v2.py boil()).
- No smooth digital zooms or pans. Cut to a new framing, or step the camera on 2s.
- A pose that ends above the page bottom (squash) gets sat back down (cutout anchor_bottom) so it never floats.

## Pipeline (Nick approves each gate before the next stage)
1. Premise and hook: one line, plus what the first 1 to 3 seconds show.
2. Script: beats, dialogue, gags. GATE.
3. Set design: what the world looks like and why it fits the idea (layout map of the set, where everyone faces). GATE.
4. Storyboard: one panel per shot (camera, who faces where, action). Show as a contact sheet. GATE.
5. Animatic: storyboard panels timed to the voice and sound, as a rough video. GATE.
6. Model sheets for every character in it (turnaround and expressions), then backgrounds per shot (layouts).
7. Key poses per shot, drawn on the same page so they register (edit chained from the previous drawing),
   then in-betweens as real drawings where needed. Timing on 2s and 3s, holds, 2-frame takes.
8. Ink and paint check (on-model, consistent colors), then compositing, camera moves, sound. Test cut. GATE.
9. Final render, caption, then the Social Media Manager schedules it (Nick approves).

## Tools
- Drawings: fal google/nano-banana-2.1/edit with the model sheet as reference. Ask for plain white backgrounds;
  cut out with tools/rig.py cutout_alpha, keeping the largest component.
- Voices: Harry is locked (tools/characters/README.md). Pritter voices: fal google/gemini-3.8-flash-tts,
  isAiGenerated true. Never fake Nick's voice.
- Sound effects: fal elevenlabs/sound-effects/v3 (note: "slurp/lick" prompts got blocked once; reword).
- Compositing: PIL frames piped to ffmpeg, 1080x1920, 24 fps for cartoon shows, safe area y 230 to 1470, x 60 to 900.
  Center text on the safe area (x = 480), not the frame, and keep gestures that matter left of x 900 (Shorts buttons).
- Game-art style draws a soft shadow under characters: drop it and add a contact shadow where they touch the ground,
  or they look like they hover.
- Watching reference videos: extract frames with ffmpeg (e.g. 4 fps contact sheets) and view them, and transcribe
  the audio with fal-ai/elevenlabs/speech-to-text/scribe-v2.

## Shows
- shows/hungry-games/: The Hungry Games (Plotter is starving). See its NOTES.md.

## Hand-off
When Nick approves a final cut, put it at `shows/<show>/final/<name>.mp4`, write the caption and "APPROVED by Nick
<date>" in NOTES.md, commit and push. The Social Media Manager schedules it from there. The producer never posts.
