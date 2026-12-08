# The Hungry Games (Plotter)

Premise (Nick, Dec 7): a Hunger Games parody where Plotter is just super hungry. The center is the
Snackucopia (a cornucopia of snacks). Ending line, said by Plotter with his mouth full, also the caption:
"May the snacks be ever in your flavor."

## Assets here
- model/plotter-model-sheet.png: Plotter turnaround (front, 3/4, side, 3/4 back, back) and 6 expressions.
  Approved as the reference so far.
- keys/plotter-k0..k5.png: drawn keys on one 2048 page, registered to the pixel (k0-k4):
  k0 relaxed look, k1 eye take, k2 lick left, k3 lick right, k4 drooling grin with paws clutched,
  k5 crouch before pouncing (different position). NOTE these face 3/4 toward the camera; per Nick's notes the
  contestants should face the Snackucopia, so most shots need keys from behind or in profile.
- audio/: harry-welcome.wav ("Welcome to the Hungry Games!"), v_plotter.wav (snacks line, mouth full),
  s_pop, s_growl, s_fanfare, s_whoosh, s_chomp, s_burp.
- tests/test1-opening.mp4 and test1_opening.py: first show-quality test (5 s). Its backgrounds are not kept.

## Nick's notes
- v1 puppet version (Dec 7): concept great, animation not good enough. Wants real cartoon production.
- Test 1 (Dec 7): "getting better but still a long ways to go."
  - Background doesn't make sense: don't reuse the pond scene from the game. Design a new scene that fits the idea.
  - The Pritters wouldn't face the camera; they'd face the cornucopia.
  - The idea is right; it needs a better-designed execution.

## Set design proposal (Dec 7, waiting on Nick)
- set/layout-map.png (code: set/layout_map.py): round meadow clearing walled in by forest. The Snackucopia, a gold horn
  on a red checkered picnic blanket, sits in the center with its mouth opening south, toward Plotter. Six contestants
  stand on giant white dinner plates (the launch pads) in a ring, every one of them facing the horn. Plotter has the
  south plate, nearest the camera. A countdown board stands behind the horn and a dinner gong is in the northeast.
- Cameras: A is the wide high shot from the south, B is over Plotter's shoulder, C looks from the horn's mouth back
  at Plotter's face (that's how we see his face while he faces the horn), and D runs along the ring to show rivals in profile.
- Script was never locked, so a beat outline went to Nick with the set (see the chat of Dec 7; not yet approved).

## Script (LOCKED by Nick, Dec 7)
Hook text: "Pritters: The Hungry Games". Hook visual (Nick's idea): extreme close-up, Plotter slowly raises the
three-finger salute, dead serious; the fingers are orange with cheese-puff dust; he licks them in bliss (music cut by a
record scratch). Smash cut to his dinner plate rising in the arena. Then: stomach growl sounds like the gong, the rivals
charge early, the horn is already empty (Plotter inside it, board slams to 10,000 snacks), he bites the gold horn
(10,001), turns to the rivals and they flee (last one standing wins), "May the snacks be ever in your flavor" with his mouth
full, burp, his stomach growls again, he looks at the camera and licks his lips: loop to frame 1. About 35 to 40 s.
- Nick: hook should parody the Hunger Games; "quality is better than length", but he likes longer Shorts when the story holds.
- Nick: "I need excellent hand drawn animation not the usual AI video creation."
- Rule for the series: parody the situations, never copy the films' artwork, logo or pin.

## Shot 1 test (Dec 7, waiting on Nick)
shots/s01-salute/: h1..h7 drawings (h3 is the master; the others are edits of it, so they register), s01_salute.py,
s01-salute-test.mp4 (4.3 s). Timing: h1 12f, h2 4f, h3 hold 32f with a slow push-in, h4 eye take 16f, scratch, lick
cycle h5/h6 on 8s, h7 grin 34f with a 2-frame take. Background painted in code: dark spotlight, snaps to a cheese-orange
sunburst at the scratch. Sound: s_salute_swell (whistle + strings), s_scratch, s_pop on each lick.
- The lip-smack sound prompt got blocked again by the SFX filter: pops stand in for now.
- Keys first came out with two paws in the lick (salute still up while the other paw got licked); redrawn as one paw.

## Cut v2 (Dec 7, waiting on Nick): tests/test2-cut-v2.mp4, 11.3 s, built by cut_v2.py
Nick on test 1 of shot 1: liked it, agreed it moved like a motion comic, not a 90s cartoon. Asked to fix the motion
"to meet the goal we have set out for" and do the next 5 to 10 seconds.
- Shot 1 redone: dip, smear, overshoot, extreme take with shake, impact frame on the scratch, lick on uneven squash /
  stretch drawings, grin stretch-squash-settle, line boil, all on 2s at 24 fps. New drawings: h0-dip, h2s-smear,
  h3o-over, h4x-take, l1-squash, l2-stretch, g1-stretch, g2-squash.
- Shot 2 (shots/s02-rise): set/bg-a-wide.png (wide from behind Plotter, rivals on plates, board, gong). Plate shoots up:
  b2-stretch x2, overshoot, b3-squash landing + shake, settle. Harry "Welcome to the Hungry Games!" with caption.
  Board digits repainted in code (10 -> 9).
- Shot 3: set/bg-c-reverse.png (from inside the horn, snacks in the foreground), keys k0-k4 reused: stare, eye take,
  lick lick, drooling grin. Countdown beeps.
- Shot 4 (shots/s04-growl): r1-left / r2-right belly rumbles alternating on 2s with shakes, giant rumble sound.
- Rivals are painted into bg-a for now; they need their own drawings before the charge beat.
- Audio: s_plate_rise, s_big_rumble, s_arena_amb added.

## Cut v3 (Dec 7, waiting on Nick): tests/test3-cut-v3.mp4, 9.4 s, built by cut_v3.py
Nick on v2: "much better", but:
- "I don't like the overexaggerated scary face he makes when he notices his fingers have cheetoh dust, its too much"
  -> the extreme take (h4x-take) is cut; he just glances at the dust (h4-notice) and the scratch hits.
- "we spend too much time on Plotter after licking them... it should immediately cut to the game view while hes
  licking his fingers" -> shot 1 ends mid-lick (no grin); shot 2 opens on his plate rising while he keeps licking
  (new back-view lick drawings b4-lick1 / b5-lick2).
- "the rivals... arent even real pritters, they are too close to the snackacopia and plotter looks like hes up a hill
  far away from them" -> rivals are now Croaket, Thuddie, Mossquack, Snaipple, Capybarga (Nick's pick). New flat arena
  set/bg-a2-wide.png with the 5 plates on a ring; Plotter's plate is the 6th spot on the same ring (front). Each rival
  uses the right turnaround view so it faces the horn.
- Model sheets: model/<name>-model-sheet.png for the 5 rivals; views cut into rivals/<name>-v0..v4.png
  (v0 front, v1 3/4 front, v2 side, v3 3/4 back, v4 back; all face left, flip for right).
- To fix: Snaipple's expression row came out as a pink bunny (redo before any Snaipple close-up). Rivals are
  held drawings for now (they need idle and charge drawings next). Reverse shot uses set/bg-c2-reverse.png (no plates).

## Nick on cut v3 (Dec 7): "tbh none of the characters match their actual pritter art"
- Cause: the model sheets were made by restyling each Pritter to Plotter's show sheet in one shared sitting pose, so
  they all became the same chubby template. Plotter's shot 1 close-ups also stretched him into a tall otter.
- Fix tested: views drawn straight from the game art alone (rivals/fidelity/, compare.png): Croaket, Thuddie,
  Capybarga side and 3/4 back all match. The model/<rival>-model-sheet.png files and rivals/<name>-v*.png are retired.
- Rule added to PRODUCTION.md: game art is the model; side-by-side check before use.

## Cut v4 (Dec 7, waiting on Nick): tests/test4-cut-v4.mp4, 9.4 s, built by cut_v4.py
Nick: "they look much better redone. Make sure you do not stop doing things until they look completely right please."
- Every drawing is now drawn from game art and checked side by side:
  - rivals/fidelity/: croaket-side, thuddie-back34, capybarga-back34, snaipple-front, mossquack-side (+ unused views).
  - plotter2/: hook close-ups (h1-ready, h0-dip, h2s-smear, h3o-over, h3-salute master, h4-notice, l1-squash, h5-lick1,
    l2-stretch, h6-lick2), back view on plate (b1-back-plate master, b2-stretch, b3-squash, b4-lick1, b5-lick2),
    seated (k0-stare master, k1-surprise, k2/k3-lick, k4-drool), belly rumble (r1-left, r2-right).
  - Old drawings in shots/s01..s04, keys/, model/*rival sheets and rivals/*-v*.png are retired (kept for history).
- Fixes found in checking: Plotter hovered over the plate in the reverse shots (the drawn game-art shadow) -> shadow
  dropped, body seated, contact shadow added; salute hand sat under the Shorts buttons -> character moved left;
  title and captions centered on the safe area; Mossquack pulled in from the frame edge.
- Snaipple only has her front view so far (no close-ups needed yet).

## Nick on cut v4 (Dec 7): "it just look sooooo much like low quality AI video and not like high quality cartoon production"
Diagnosis: every frame was a separately generated picture (lines, whiskers, shading shift frame to frame), AI-style
rendering (gradients, gloss), generic AI backgrounds, nothing alive between drawing swaps.
Nick chose Option 1 (build it like a real rigged TV production); "if we run into a big wall, then I'll look for a human
animator". Target look (my pick, Nick didn't name one): clean modern TV 2D like Bluey / new Looney Tunes.

## Rig test, shot 1 (Dec 7, waiting on Nick): tests/test5-rig-shot1.mp4, 3.4 s, built by rig/s01_rig.py
- rig/inkpaint.py: ink-and-paint in code: flat palette fills (one shadow tone), colors under lines inpainted first,
  even ink lines. Deterministic, so parts from one page stay identical.
- rig/plotter_rig.py: Plotter drawn once (plotter2/h1-ready flattened, face cleared) + the salute arm cut from h3
  (same page) + eyes / lids / pupils / brows / mouths / drool / blush drawn live in code in the same ink and colors.
  The lick is one special pose drawing (h5-lick1, flattened) bobbed with squash/stretch + crumbs.
- Acting: breathing, a blink, squash anticipation, the arm rises from below with speed copies and overshoots,
  solemn lid drop and chin lift, pupils slide to the dust, brow lifts, drool grows, impact frames, lick bob.
- No line boil in this style (clean TV look).
- Nick on the rig test: "ok good but I don't want the drool and I liked him being suprised just not weird face suprised"
  -> drool removed; new surprise beat: pupils slide to the dust, then eyes pop wide, brows up, small 'o' mouth,
  quick stretch, held ~0.5 s before the scratch (shot is 3.6 s).
- Nick: "why did his chin look like it has a hole in it when he is suprised?" -> the 'o' was drawn on the chin dash.
  His real mouth is where the muzzle lines meet under the nose (rig MUZZLE = 774, 997); open mouths now drop from
  there, with a bit of tongue. Rule for all rigs: find the character's real mouth on the game art before placing
  mouth shapes.

## Shots 1+2 on the new pipeline (Dec 7, waiting on Nick): tests/test6-rig-shots1-2.mp4, 6.7 s
Nick on the fixed shot 1: "ok thats good, on to the next 3-5 seconds".
- Shot 2 (rig/s02_rig.py): arena background flattened (inkpaint.flatten_bg_soft: mean-shift, keeps every color);
  rivals and Plotter back views ink-and-painted with their own k-means palettes (inkpaint.flatten_auto).
  Plotter's plate shoots up from the hole (stretch drawing), lands (squash + shake), then one lick pose bobs on 3s
  with crumbs. Rivals breathe (phase-offset) and do a startled hop when the plate clunks. Harry line + caption, board.
- Cached flat assets in rig/cache/ (rebuild by deleting them).

## Studio-quality proof segment (Dec 7, waiting on Nick): tests/test7-proof-segment.mp4, 13.0 s
Nick: "hmm it still feels not smooth. It feels like things aren't meshing quite right. The knock on AI is that videos
and images don't look right, they always have some sort of issue with all aspects meshing together in a cohesive way.
How do we get past that?" then "can you prove it on a video segment of like 10-15 seconds? Make sure to make it
literally as high quality of what i'm asking for as possible. Make it look like its truly animation studio quality"
- Answer = one finishing system every frame goes through (rig/finish.py, the style bible is its docstring):
  re-ink after scaling so every character in a shot has the same line weight (close-up 7-8 px, wide 3.5 px);
  one locked palette per character (rig/build_cels.py: rivals painted in colors taken from their game art,
  Plotter always inkpaint.PALETTE); one sun upper left with contact + cast shadows; flattened, hazed, softer
  backgrounds so characters sit on top; one grade (warm + vignette); motion on 2s.
- Rivals redrawn at the arena camera angle, idle + ready-to-sprint (rivals/cam/), each from its game art and
  checked side by side. Capybarga needed a second try (first came out side-on).
- Seated Plotter rig (rig/seated_rig.py): k0-stare with face cleared (drool and open mouth painted out), live eyes,
  brows, mouth and a lip-lick tongue in code. Drawn grey ground shadow removed; contact shadow added.
- Segment: S1 hook (rig, re-inked/graded) > S2 arena wide, plate pops up, Harry welcome, board 10>9 >
  S3 reverse from inside the horn: he spots the snacks, eyes pop, licks his lips > S4 medium: stomach growls,
  rumble lines, shake > S5 arena wide: the growl rings out (gong sound), every rival drops into a sprint crouch
  with a '!' pop and dust, slow push in. Script: rig/proof.py (stills: python3 proof.py s3 4 20 30).
- Arena camera pulled back (ZOOM 1.2) so all five rivals are fully in frame; two stray painted leaves in the bottom
  grass replaced.

## Direction change: simple flat limited animation (Dec 7 late)
Nick on the proof segment: "ok yeah that was not good. I think i need to just give up on it." Then shared a reference:
Weird Pumpkins Studios, "When the Hot Dog Cart Has an Insane Secret Menu - Make Some Noise Animated" (YouTube
4vOlIpyo034): "I'd love to make it as simple as this even. We can redraw it in this art style even because its not
about the art style, its about the characters being consistent and recognizable".
- What the reference does: limited animation. Held poses; faces, arm poses and mouth flaps swap; thick even
  outlines, flat muted colors, one shadow tone, plain backgrounds; cutting between shots carries the action;
  audio carries the comedy.
- Our approach: each character drawn ONCE in the flat style from its game art (master), then every expression,
  mouth and pose made as an edit of that master. Measured: face-only edits leave the body 100% unchanged
  (pixel diff 0 below the face), so swapping them can never go off-model.
- flat/: plotter-a.png = Plotter master (flat redraw of the game art; plotter-b drifted to standing, rejected),
  harry-b.png = Harry master (closed smile). p-* Plotter faces/poses/views, h-* Harry mouths/poses.
  model-sheet-v1.png sent to Nick for approval.
- Nick: "yes except does pritter need to be holding a snack in some or not?" -> only in the payoff inside the horn.
  Nick: "yeah probably should be empty hands". plotter-master.png = empty paws on belly (only the paws changed,
  head identical above y 760); m-* faces = the face edits moved onto it in code (no new generations, so they match
  exactly). plotter-a (with snack) kept for the payoff.
- Rival masters from game art: snaipple, thuddie, capybarga first try; croaket redone to keep its bright greens;
  mossquack redone because the first flat version lost the moss (plain green duck).
- model-sheet-v2.png sent to Nick.
- Nick: "ok looks good" (model sheet v2). Flat backgrounds made from bg-a2 (flat/bg-arena.png, same layout incl. the
  hatch Plotter pops out of) and a new announcer podium (flat/bg-booth.png; podium + mic traced as a foreground layer).
- tests/test8-flat-opening.mp4 (11.1 s, flat/flat_test.py): close-up neutral + title > salute pops in > he sees the
  dust (surprised face moved onto the salute drawing in code) > record scratch, paw lick on the orange burst >
  arena wide, hatch opens, he pops up on his plate, rivals hop > Harry at the podium, mouth swaps (neutral/half/wide)
  driven by the locked voice line's loudness, each held at least 3 frames > back to the wide.
  Characters are never warped: only drawing swaps, cuts, small pops and holds, like the reference.

## Next
Start at pipeline step 3 (set design): design an arena built for this premise, with a layout map of where the
Snackucopia and the contestants are and which way everyone faces. Then the storyboard. Get Nick's OK at each gate.
