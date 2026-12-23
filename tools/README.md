**Read ../PLAYBOOK.md first (Nick, Dec 7): every video must promise something crazy in the first frame, deliver it in 1-3 seconds, then exceed it. Characters and voices: characters/README.md.**

# Pritters clip tools

Used by the Social Media Manager (and Claude) to make the Pritters shorts. Formats approved by Nick on Dec 2, 2026.

**Cartoon shorts belong to the Video Producer (Nick, Dec 7).** The Social Media Manager does not make them. They
live in `../shows/<show>/` (rules: `../shows/PRODUCTION.md`). Schedule one only when its NOTES.md says Nick approved
the final cut, using the video and caption named there.

## Setup (cloud session)
1. Clone `TBAapps/Pritters` branch `v2` to `/home/claude/pritters-v2` (or set `PRITTERS_DIR`). `npm ci` (npm needs the proxy: `npm_config_noproxy=localhost NO_PROXY=localhost no_proxy=localhost npm ci`).
2. Web dev build: `npm_config_noproxy='*' NO_PROXY='*' no_proxy='*' CI=1 EXPO_NO_TELEMETRY=1 ./node_modules/.bin/expo export --platform web --dev --output-dir <scratch>/web`
3. Serve it: `python3 serve2.py <scratch>/web 8767` (run detached with setsid).

## Formats
**"Which Pritter is that?"** (cast + silhouette): record a cast once per run, then:
```
python3 compose.py which --pritter Shrimpington [--yesterday Thuddie] --out out.mp4
# the cast intro is drawn by castanim.py (a port of the game's rod) on the full pond scene: no recording,
# no web build and no --intro needed (Nick, Dec 3: no zoomed screen recording, no cast button or marker)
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
Secret forms work: write "Auroral Platypal" or "Underworld Skimeow" in --ranks (Nick, Dec 6). Elder Harry narrates: each Pritter wiggles about 2 s while he thinks, then he calls the tier (his lines are picked automatically). Reveal order jumps around and changes every week: never opens with S, never the same tier twice in a row, an S last. 6 to 8 Pritters (about 30 to 35 s). Names always show. Nick (Dec 2): a Pritter named in a tier list can still be the subject of a later guessing video. Topic ideas: by cuteness, as a pet, who'd win in a fight, coolest design, best name,
scariest, best swimmer, best friend. Never repeat a topic within 8 weeks.
Topics used so far: by cuteness (Sat Dec 5), as a pet (Sun Dec 6, an extra one Nick asked for).
The guessing video the day after a tier list uses `--yesterday-label "Last time's Pritter was"` with the last guessed Pritter.

**STOPPED (Nick, Dec 7: people don't like them). Do not make or post color-ins.** The notes below are kept only for reference.
**"Relax And Color With Pritters"** (color-in, Nick Dec 3: the cozy, hyper-satisfying one, about 34 s):
a big wiggling "RELAX AND COLOR" for the first second (stops the scroll), then a white page with a black-and-white Pritter under the fun title "Relax And Color With Pritters"; a brush colors it in with diagonal strokes, one area at a
time, inside the lines (25 s). At 12 s a "Pritter lore" card (card lore from pritters.json, the Pritter's own name hidden
as ???) appears under it. When done, the pond scene pops in behind, the name pops ("FLIPPLE!"), then "Who should we
color next? Comment a Pritter!", then the follow + logo ending. Pond scene music with the squeaky highs filtered out,
no game sound effects. Pick colorful Pritters (pale ones like Mistwisp look flat). Never dark ones (Nick, Dec 6: Sloopire and Lemunk came out as black blobs): render.py now refuses any Pritter that is more than 35% solid dark (Sloopire 95%, Lemunk 54%, Snaipple 39%; Flipple, Gupgulp, Sareva and Eruptile were 17-30% and looked great). Secret forms work great here.
```
python3 compose.py color --pritter Flipple --out out.mp4
python3 compose.py color --pritter Sareva --art Events/Launch/sareva --display Sareva --line "<her lore>" --out out.mp4
python3 compose.py color --pritter Peartle --art auroral/A_Peartle --display "Auroral Peartle" --out out.mp4
```
Optional voiceover from Nick: `--voice file.m4a [--voice-at 0.6] [--seconds N]` (music drops under it).

Built but not in the lineup (Nick didn't pick them): `versus` ("Underworld or Auroral?") and `lore` ("Did you know?").

## Daily lineup (Nick, Dec 3)
- 12:00 PM (open slot: no color-in, Nick Dec 7) · 6:00 PM "Which Pritter is that?" · 8:00 PM "Can you name this Pritter?"
- Saturday adds the tier list at 11:00 AM.
- Guessing videos: two a day, never the same Pritter twice. Pond base forms first, then the other areas' base forms
  (secret forms mostly share their base's outline, so they're a poor guess; use them in the color-in instead).
- Each guessing type answers YESTERDAY's video of the SAME type (Nick, Dec 3): the "which" end screen shows yesterday's
  "which" Pritter (--yesterday), the "name" end screen yesterday's "name" Pritter. The video itself never says the day's
  name; the caption says to come back tomorrow for it. Tier lists and color-ins don't take part.

## Rules Nick set
- Backgrounds show the WHOLE pond scene, never zoomed in (Nick, Dec 3). Titles at the smaller size render.py uses.
- **Safe area (Dec 2, both TikTok and YouTube Shorts):** the apps cover the top ~220 px (search bar), the right ~180 px
  from y 860 down (like/comment/share) and everything below y ~1480 (caption, buttons). render.py keeps every title, prompt,
  timer, board, Harry and end card inside y 230-1470 and x 60-900 (`SAFE_*` constants). Never move anything outside it.
  Before scheduling, save stills (`--still`) and check them against those zones.
- No answer choices and never the name of today's Pritter. Prompt: "Know its name? Comment it! Or what would YOU name it?"
- Yesterday's answer only on the end screen (`--yesterday`), never at the start. Only when the posts are on back-to-back days.
- The cast is just a natural cast (pull back, whip, splash); no cast bar, no NICE/PERFECT, no waiting for the bite.
- End: "FOLLOW + SUBSCRIBE FOR DAILY PRITTERS!" + logo + "Play free on the App Store". Captions: "Follow for a new Pritter every day!" on TikTok, "Subscribe for a new Pritter every day!" on YouTube.
- Pond (1.0) Pritters until 2.0 is live. Never the Guardians or the story ending. No giveaways (on hold).

## DOS Horse Racing: "Pick your horse!" (STOPPED; kept for reference)
**DOS IS TIKTOK ONLY (Nick, Dec 23): nothing goes to the DOS YouTube channel. The DOS TikTok gets 2 rankings a day,
1:00 PM and 6:00 PM Central, and no races (TikTok kept flagging them, Nick Dec 19). Don't make or post races unless Nick
says so. The highest race ID ever made is 73 (use it for newlists.py --last-race).**
Old lineup (Dec 3 to Dec 22): 11:00 AM Race 1 · 1:00 PM ranking · 3:00 PM Race 2 · 6:00 PM ranking · 8:00 PM Race 3.
```
python3 dos.py --race 13 --label 1 --out dos-race-13-r1.mp4   # DOS_DIR = a clone of TBAapps/dos-horses (assets + horse names)
```
About 24 s (Nick, Dec 3: 8 s on the race card, 5 s on the winners circle, horses at 80% size, names stay beside their horses after the finish,
results ask "DID YOU PICK THE WINNER TODAY?"): race card with names (no odds shown; a small green FAVORITE under the race favorite, Nick Dec 3) + "GATE OPENS IN 5" + "COMMENT YOUR HORSE #!", the race (the game's own
sprites, colors, VT323 font, CRT scanlines, and a port of its race engine), results top 3 + "DID YOU PICK THE WINNER TODAY?",
then "SUBSCRIBE FOR A RACE EVERY DAY!" + icon + "Play free on the App Store"
Each day's races are named Race 1, Race 2, Race 3, Race 4 (Nick, Dec 3): --label is that number, shown on screen and used
in the title and caption ("Race 1", no #). --race is a hidden running ID that picks the field and winner; it counts up
forever and is never reused (Dec 3 = 1-4, Dec 4 = 5-8, Dec 5 = 9-12, Dec 6 starts at 13). File name dos-race-<id>-r<label>.mp4.
Races are named Race 1, Race 2, Race 3 each day (through Sat Dec 5 there were 4 a day).
JOCKEY FALL (Nick, Dec 3): exactly ONE race each day gets --fall (a random one of the day's races, so viewers can't predict it).
It works like the game's rare DNF: a non-winner's jockey falls partway down the track ("OH NO! #3 JACKKNIFE HAS FALLEN!",
the game's riderless sprite with the jockey on the ground, a red DNF), and the results show "#3 JACKKNIFE: DNF".
The fall never changes the winner. Captions may tease it lightly ("Watch out for a fall!") but never name the faller.
Never imply real-money gambling or winnings. App Store: https://apps.apple.com/us/app/dos-horse-racing/id6797715297

## TikTok covers (Nick, Dec 3)
TikTok uses the first frame as the profile-grid cover unless told otherwise, and our first frames are blank or bare.
Every TikTok post sets assets[].video.metadata.thumbnailOffset (ms) to a frame that shows the format and never gives
away a guessing answer:
- which: 5500 (full silhouette on the pond, title, prompt, countdown)
- name: 8000 (the whole silhouette built from tiles, before the color pops)
- color: 17000 (the Pritter colored in under "Relax And Color With Pritters")
- tier: video length minus 4000 (the finished tier board)
Check the frame before scheduling (ffmpeg -ss <s> -i clip.mp4 -frames:v 1 cover.png). YouTube ignores this field.

## DOS "Rank these horse names!" (dosrank.py; Nick approved Dec 3; 2 a day, 1:00 PM and 6:00 PM, DOS TikTok only)
python3 dosrank.py --names "<Nick's ranking, best first>" --seed <list id> --out clips/<date>/dos-rank-<list id>.mp4
About 30 s: hook, 10 s to read the 5 names, they drop to a tray, the board pops up, #5/#4/#3 fly up one at a time,
#1 and #2 fly up together, then the header turns into a flashing cyan "WHERE DID WE GO WRONG?" with a boxed
"ARE THERE ANY OTHER GOOD RACE HORSE NAMES WE SHOULD ADD TO THE GAME?", then the ending.
THE ORDER ALWAYS COMES FROM NICK. The lists live in tools/dos-rankings.json: only lists with a "ranking" can be made;
set "used" to the post date when you schedule one. If there aren't enough ranked lists for a slot, leave that slot
empty and tell Nick (never invent a ranking, never post a race instead). Keep at least 20 unranked lists waiting: make them with
python3 newlists.py --count <n> --last-race <highest race ID made> and list them in Needs Nick so he can rank them.
Names can be reused (Nick, Dec 5), but never next to a name they were already shown with in a ranking list or a race;
newlists.py checks that (past races are recorded in "race_fields") and skips the names in "skip_names" (only Ornery Gypsy, Nick Dec 5; only Nick adds names there).
Title: "Rank These Horse Names! DOS Horse Racing". Caption line 1: "Ranking 5 horse names from DOS Horse Racing. Where did
we go wrong? Are there any other good race horse names we should add to the game?" (vary a little).

## DOS gameplay label (Nick, Dec 3, after TikTok flagged a race as "misinformation")
dos.py now opens every race with a 1.5 s card: the DOS icon, "DOS HORSE RACING", a big "GAMEPLAY", "A retro horse racing
game for iPhone" (no disclaimer lines, Nick Dec 3), and shows a small "DOS HORSE RACING GAMEPLAY" tag at
the bottom of the safe area until the ending card. Race videos are now about 26 s; the TikTok cover for a race is 5500 ms
(the race card). Race captions on both DOS channels open with "Gameplay from DOS Horse Racing, our retro iPhone game."
