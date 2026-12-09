# Channel styles (style test v1, Dec 8 2026)

Nick's brief: three faceless channels, 8-15 min videos, 3-5 a week eventually, no character animation. Styles must
be our own: "It can be a known style but I want to make sure the look of our videos are unique enough to not be
copying others and not be what other claude users would get as output". The trades channel should look different.

Rule: the image model only makes the illustration plates. Everything that identifies the channel is built in code
(style-test/frames.py): typography, frame devices, colour rules, paper, recurring segments. So the look can't be
reproduced by prompting.

## Stoicism (true stories of Stoics and famous people living it)
- Plates: two-block relief woodcut. Black carved line + ONE extra colour, oxblood red (122,28,30), slightly
  mis-registered. Warm rag paper.
- Type: Cinzel (inscription caps) for titles/chapters, Cormorant for quotes.
- Devices: the vertical oxblood rule beside every title; roman-numeral chapter bars; quote cards in a double
  carved frame with source + translation credit (public-domain translations only, e.g. Carter 1758).

## Small histories (niche, little-known stories)
- Plates: 19th-century naturalist atlas. Copperplate engraving + hand-tinted watercolour, cream laid paper.
- Type: IM Fell English (roman + italic).
- Devices: every video is a numbered "Plate No."; objects get "Fig." specimen label cards; chapters open on an
  oval vignette "Chapter the first ...". Accent teal (46,112,112), ink sepia.

## Trades business (real numbers)
- Plates: mid-century shop manual / screen print. Three inks only: charcoal, safety orange, off-white on kraft,
  halftone, offset registration.
- Type: Archivo Black for heads, Courier Prime for numbers and notes.
- Devices: the JOB TICKET numbers card (recurring segment), "02 PRICING" chapter bars with hazard stripe,
  receipt tape motif.

Fonts are OFL from google/fonts (channels/fonts).

## Sketch direction (2026-12-08, test sent, awaiting Nick)
Nick preferred a sketch/whiteboard-explainer look over the atlas style, with "our own spin": yellowish-greyish off-white paper, grey art.
- Paper RGB about (231,225,205) with fibre noise; graphite grey (62,62,66) pencil drawings; ONE rust pencil (168,74,40) for circles, arrows, underlines, key words.
- Drawings draw themselves on (outlines first, shading just behind) with a small code-drawn pencil, no stock hand. Handwritten labels in Architects Daughter.
- One long sheet; the camera slides between stations. Soft pencil-scratch sound while drawing.
- Test: channels/small-histories/001-moon-smell/sketch/sketch_test.py -> "Moon sketch test.mp4" (first 25 s, voice C).
- v2 after Nick's notes: NO sound effects; no tracing pencil. Each drawing appears whole as a faint first pass and is "gone over" in under a second, finishing as the narrator says the word; then a slow push-in while we look. Rust marks still draw on. Helmet scene redrawn from behind (head in comm cap, no face). Scans normalised so no box shows on the paper. File: "Moon sketch test v2.mp4".
- Nick approved sketch v2 ("Great! thats great"). Full 89 s opening built: sketch/opening_sketch.py -> "Moon opening sketch v1.mp4" (10 stations on one sheet). Awaiting his review. Still to do: check the transcript quote against the Apollo Lunar Surface Journal, check lander/vault drawings against real photos, captions.
- Nick's notes on opening v1 (Dec 8): rust squiggles overused and off-style ("a little tacky"). Keep them ONLY for the lander-closet comparison and the air filling the cabin; never as a stand-in illustration of what the script describes. Highlight circles must be centred on the thing they mark. Opening v2 rendered with both fixed.
- Dec 8 late: full Moon video v1 built in the sketch style. channels/small-histories/001-moon-smell/video.py (36 pages, timed per narration section from audio/full/s1-7.json), narration.py is the text of record, script-full.md has sources and open fact checks. Output "Moon smell full v1.mp4", 8:27. Music: one 8-minute ElevenLabs track looped under at low volume. Awaiting Nick's notes.
- Dec 9: Moon video v2 after Nick's notes. 55 pages (pages.py), art on arrival on every page, holds cut to ~15 s max with 12 new drawings, gunpowder line re-voiced ("no guns, no fireworks, and nothing has ever been burned"), voiced mid-video call to action after the "why would broken glass smell like a gunshot?" question (3:49), silent 12 s end card. Output "Moon smell full v2.mp4", 8:50.
- Dec 9: channel name chosen by Nick: "Small Histories". Added to the end card; output "Moon smell full v3.mp4". Buffer cannot schedule long-form YouTube (Shorts only), so long videos are scheduled in YouTube Studio by Nick. Next: Nick picks 5 topics, then scripts for approval.
- Dec 9 (night): scripts drafted for 002 purple, 003 Roman concrete, 004 Box Brown, 005 Great Stink, 006 buried ships (each folder has script.md with sources and a "still to settle" list). Moon posting sheet (youtube-post.md) and three thumbnails in 001-moon-smell/thumbnails. YouTube ad threshold rises to 8,000 watch hours on Feb 1 2027. Plan: 3 videos/week, launch with 3.
- Dec 9: channel renamed to History Smalls (Nick; handle available). Moon video v4 has the new name on the end card. Brand files in channels/small-histories/brand (banner-history-smalls-2560x1440.png, logo-*-named.png).

## 002 purple (Dec 9 2026)
- Built with the 001 engine (002-purple/video.py imports 001's sketch_test). One extra pencil: PURPLE (112,24,84),
  used only for the dye itself (stain drawing, words about the colour). Rust stays the emphasis colour.
- New drawings are flat-fielded once after download (grey scan backgrounds left faint rectangles otherwise).
- tools/captions.py builds captions-en.srt from the narration timestamps for any video folder.
- s5 timestamps are interpolated between phrase anchors (the per-character data came back inline, not as a file).
- Nick has not yet heard this narration: check how the voice says Nouira, Melqart and Porphyrogenitus.
- v2 (Nick's notes, Dec 9): in the purple video only, purple replaces rust for all accents; other videos keep rust.
  Drawings get purple colouring where the script talks about it: nano-banana-2.1/edit colours the part, the
  saturated area becomes a "<name>-pu.png" layer, and pages.skw() washes it in under the pencil lines at a cue.
- Do not show a picture before the narrator reaches it (fish appeared while he was still on snails).
- Avoid lines that promise harm the video does not deliver ("what that is about to cost him" became "the journey he
  is about to take").
- Thumbnails must be readable by someone who knows nothing: ordinary-looking snails, not an accurate murex shell.
