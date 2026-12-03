# Pritters clip tools

Used by the Social Media Manager (and Claude) to make the Pritters shorts. Formats approved by Nick on Dec 2, 2026.

## Setup (cloud session)
1. Clone `TBAapps/Pritters` branch `v2` to `/home/claude/pritters-v2` (or set `PRITTERS_DIR`). `npm ci` (npm needs the proxy: `npm_config_noproxy=localhost NO_PROXY=localhost no_proxy=localhost npm ci`).
2. Web dev build: `npm_config_noproxy='*' NO_PROXY='*' no_proxy='*' CI=1 EXPO_NO_TELEMETRY=1 ./node_modules/.bin/expo export --platform web --dev --output-dir <scratch>/web`
3. Serve it: `python3 serve2.py <scratch>/web 8767` (run detached with setsid).

## Formats
**"Which Pritter is that?"** (cast + silhouette): record a cast once per run, then:
```
cd tools && NODE_PATH=$(npm root -g) node realrec.js <scratch>/rec      # retries until the 3 STOPs land; ~1 min
python3 compose.py which --pritter Shrimpington --intro <scratch>/rec [--yesterday Thuddie] --out out.mp4
```
**"Can you name this Pritter?"** (tiles flip to a silhouette, color pops 1 s later):
```
python3 render.py tiles --pritter Thuddie --out x.mp4 --grid grid.png   # look at grid.png: tiles numbered 0-8
python3 compose.py tiles --pritter Thuddie --order 2157634 [--yesterday Shrimpington] --out out.mp4
```
`--order`: tiles to flip in order, most telling (the face) last; tiles left out are near-empty and flip first.

**Weekly tier list** (once a week, Saturdays; a new topic every week):
```
python3 compose.py tier --topic "by cuteness" --ranks "S:Peartle,Squecho;A:Mistwisp,Flipple;B:Gupgulp,Gillzard;C:Deweaver,Haibyss" --out out.mp4
```
Elder Harry narrates: each Pritter wiggles about 2 s while he thinks, then he calls the tier (his lines are picked automatically). Reveal order jumps around and changes every week: never opens with S, never the same tier twice in a row, an S last. 6 to 8 Pritters (about 30 to 35 s). Names always show. Nick (Dec 2): a Pritter named in a tier list can still be the subject of a later guessing video. Topic ideas: by cuteness, as a pet, who'd win in a fight, coolest design, best name,
scariest, best swimmer, best friend. Never repeat a topic within 8 weeks.
The guessing video the day after a tier list uses `--yesterday-label "Last time's Pritter was"` with the last guessed Pritter.

**"Underworld or Auroral?"** (8 PM slot): the base form, then its two secret forms side by side; comments pick one.
```
python3 compose.py versus --pritter Peartle --out out.mp4
```
**"Did you know?" lore** (12 PM slot): the Pritter wiggles while Elder Harry tells true facts from its card/lore (creatures.json
description, constants/eventArt.ts EVENT_LORE). 2 lines, about 15 to 18 s. Sareva (the Launch Party horse, until Jan 1):
```
python3 compose.py lore --pritter Haibyss --tag UNCOMMON --line "..." --line "..." --out out.mp4
python3 compose.py lore --pritter Sareva --art Events/Launch/sareva --heading "MEET SAREVA,|HARRY'S HORSE!" --tag "LAUNCH PARTY: UNTIL JAN 1" --line "..." --out out.mp4
```
`--art` takes any art under assets/pritters (e.g. `underworld/UW_Peartle`, `auroral/A_Peartle`), so lore and guessing
videos can use secret forms too. Use only Pritters already revealed in a post for versus and lore (they show the name).

## Daily lineup (3 a day, Nick Dec 3)
- 12:00 PM lore ("Did you know?", Sareva and event Pritters too) · 6:00 PM guessing (which / tiles alternating) · 8:00 PM Underworld or Auroral?
- Saturday: tier list at 11:00 AM, lore at 6:00 PM, versus at 8:00 PM.
- Pond Pritters first (what new players see); then secret forms and the four new areas (Nick: fine to use them).

## Rules Nick set
- **Safe area (Dec 2, both TikTok and YouTube Shorts):** the apps cover the top ~220 px (search bar), the right ~180 px
  from y 860 down (like/comment/share) and everything below y ~1480 (caption, buttons). render.py keeps every title, prompt,
  timer, board, Harry and end card inside y 230-1470 and x 60-900 (`SAFE_*` constants). Never move anything outside it.
  Before scheduling, save stills (`--still`) and check them against those zones.
- No answer choices and never the name of today's Pritter. Prompt: "Know its name? Comment it! Or what would YOU name it?"
- Yesterday's answer only on the end screen (`--yesterday`), never at the start. Only when the posts are on back-to-back days.
- The cast is just a natural cast (pull back, whip, splash); no cast bar, no NICE/PERFECT, no waiting for the bite.
- End: "FOLLOW + SUBSCRIBE FOR DAILY PRITTERS!" + logo + "Play free on the App Store". Captions: "Follow for a new Pritter every day!" on TikTok, "Subscribe for a new Pritter every day!" on YouTube.
- Pond (1.0) Pritters until 2.0 is live. Never the Guardians or the story ending. No giveaways (on hold).
