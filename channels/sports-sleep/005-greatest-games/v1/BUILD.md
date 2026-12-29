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

## Take 2, first 49 minutes (Dec 27, night)
- Nick's picks: Unitas "Younightus", Ameche "Ameechee" (whisper hears "Amici", same every time), Marchetti real spelling; Mutscheller "Mutcheller". Intro: "and that game is likely coming up in one of the next videos in this series"; "We won't be going through any Super Bowls"; no comma in "subscribe so". Video starts after 1.0 s, not 4 s.
- Remade pieces 0 and 2-9 (voice_pieces.json changed only for those; voice_pieces_take1.json = what the kept pieces were made from). Each remade mid-story piece was made with the last sentence or two of the piece before read first, then cut at its 1.6 s marker pause. Intro: 3 takes, kept p600 (fewest pauses inside sentences). About $4 for take 2 so far.
- Found: the voice puts real pauses in the middle of sentences, 10-20 per piece (checked by ear-substitute: clips cut around them transcribe as "Johnny." / "was a skinny kid."). tools/shape_pauses.py now lines pauses up with the script in order (dynamic programming over whisper word times, which drift a word or two) and sets: mid-sentence max 0.12 s, comma max 0.45 s, sentence end +0.2 s, paragraph untouched.
- Found: pitch jumps at joins are not a useful test. Inside one take, 37% of paragraph changes start more than 5 Hz higher (median +1.9, p90 +15). So no retakes on that rule. What did stand out at the old joins: silence of about 1.5 s against 0.9 s inside a piece, and loudness steps of 2.4-3.9 dB. audio2.py: join = 0.95 s, start of each piece eased to the level the last one ended on over 20 s, then a slow dynaudnorm. Steps now within about 1 dB (normal inside a piece: -1.4 to +2.4).
- audio2.py builds any range of pieces: python3 audio2.py OUT.m4a first last [voice.f32]. take2_pick.json says which take each piece uses.
- Sent: "005 Video 1 take 2 - minutes 0 to 23" and "minutes 23 to 49" (pieces 0-9).
- Left: remake piece 35 (the close has Unitas and Ameche, about $0.25), word timings for kept pieces 10-34 (pennies), then build the whole video. Wait for Nick's OK on these 49 minutes first.
- Dec 27, later: Nick: "offense" came out "aw... fence" (hyphen respelling). Test of 3 spellings, he picked "awfence" (no hyphen); pronounce.json now offense -> awfence, offensive -> awfensive. The 10 sentences in video 1 that had it were remade alone (each with the sentence before it read first, then cut) and swapped in by audio2.py from offense_fix.json; shape_pauses.py now reports where each sentence's pauses land so the swap cuts at the right place. Checked by transcript: pieces 1, 3 and 9 read complete with the new sentences.
- Nick: slow it down about 2 words a minute overall, not by adding pauses: audio2.py stretches the whole voice by rubberband tempo 0.986 (pitch kept). 147 -> about 145 words a minute.
- Note: whisper with chunk_level "none" drops lines on 5-minute files; use "segment" for checks.

## Final audio (Dec 28)
- Nick approved take 2's first 50 minutes and asked for the whole video at 142 words a minute.
- Remade the close (p435: Unitas, Ameche; read-in "Thirteen seconds."). Word timings made for every kept piece (w410-w434). audio2.py now streams each piece to disk (the in-memory build of 3 hours was killed for memory) and works out the slow-down itself: 144.5 wpm before -> rubberband tempo 0.9827 -> 142 wpm.
- final_audio.m4a: 192.0 minutes (not committed). Game files cut at the game starts (parts_cuts.json; mid-piece games 3, 4, 7 cut in the middle of the 2 s pause, checked: each file opens with "Number three/four/seven").
- Checked by transcript: all 10 "awfence" sentences read as "offense" in place (pieces 1, 3, 9 x2, 12, 19, 22, 23, 26, 27) and every checked piece matches the script (0.967-0.997). Four extra lines the checker printed (p19 x2, p23, p27) sit in pauses, 0.1-1 s long, and neither of two earlier transcripts of the same audio has them: checker noise, not the voice.
- Spent on take 2 in all: about $5 (9 remade pieces, the close, 10 sentences, tests) plus transcripts.
- Next: art for video 1 for Nick's review.

## Names test (Dec 28, later)
- Nick: games 1-2 good, but many names later sound slow and sounded out. Cause: pronounce.json still fed 33 video-1 names as hyphenated respellings (Mer-seen, Muh-homes, Gree-see, Poe-doe-lack...). The Dec 27 fix only changed Unitas, Ameche, Mutscheller.
- Test (names_test_dec28.json, $0.40): each name in a short sentence, 1 = real spelling, 2 = one-word respelling with no hyphen. Measured by transcript: both versions say every name at normal speed (0.3-0.8 s), so dropping the hyphens fixes the slowness. By ear still to pick: the transcript heard the real spelling of Griese as "Grease" and Macek as "Matchick" (respellings better there), and Andrie's respelling as "Andre" (real spelling better there).
- Video 1 has 142 sentences with a hyphenated name (pieces 2-35). Plan: remake those sentences alone with a read-in, swap them in like the offense lines; about $3.
- Nick's picks (Dec 28): respelling for Staubach, Mercein, Kosar, Griese, Ewbank, Lambeau, Levy, Buoniconti, Lanier, Macek, Modzelewski; real spelling for the rest (Coryell and Benirschke sound the same either way). pronounce.json updated. Neither version right for Andrie (ANN-dree), Odomes (OH-dums), Karilivacz (kair-ih-LIV-ik): test 2 sent with Anndree/Anndry/Andry, Ohdums/Oadums/Odums, Karrilivick/Kairilivick/Carelivick ($0.06).
- Nick's last picks: Andrie -> Anndree, Odomes -> Odums, Karilivacz -> Carelivick. pronounce.json now has no hyphenated name in video 1 (dee-fence kept).
- Name fix (name_fix.json, nfjobs.py): 142 sentences remade alone with the sentence before read first, $2.38; each new sentence checked by transcript (all whole, nothing left over from the read-in). Two of them also carried "awfence" and replace those offense entries.
- audio2.py swap fixes: read-in cut at the longest pause that isn't at the very end (a short sentence after a long read-in put the pause past 70%); a sentence that opens a piece starts at 0; a sentence that closes a piece runs to its end (first build left "tried a fifty-two-yarder" doubled at the end of piece 32, caught by transcript and fixed); shape_pauses.py keeps an estimated time for every boundary as a fallback.
- Rebuilt: 192.0 min at 142 wpm, 150 sentences swapped. Whole build transcribed in 6 chunks against the script; the only differences at swaps were names, numbers and whisper slips (rechecked on short clips). Game files re-cut 1 s before each "Number N" (parts_cuts.json).

## Drawings (Dec 28)
- arts.py: same coloured-pencil wrap as 004 (google/nano-banana-2.1, 2K, 16:9), no yard numbers. a00/e01 reused from 004.
- Nick: t01j and t01r changed the field position and stadium layout. A stadium only stays the same when the camera does, so each
  stadium gets one master view (high behind one end zone) and a closer master cropped from it (far half, redrawn sharp). Every
  play is an edit of a master that keeps the camera and stadium and changes only players, light and sky (--keep). Field-level
  shots (sideline, bench) use the master as a look reference (--ref). Yankee Stadium: yank_master, yank_zoom.
- Test spend about $1.30 (14 images incl. redos).
- Dec 28 evening, Nick: t01b (first round) was the right Yankee Stadium: a ballpark with the football field across the outfield.
  yank_master/yank_zoom (a symmetrical bowl) and the plays made from them are dropped. Nick also says his eye is the check:
  match every stadium to the real layout and to the drawing he approved, before showing anything.
- New look (Nick): fire-only got almost no views, so keep some pictures, but dark (no bright screen in a dark room) and with
  captions burned in. Sample: 005 dark captions sample.mp4 (captions from the script words timed by whisper, Lora 62, warm
  cream, soft dark band at the bottom). About 5 to 6 drawings per game (about 40 in all), each held a few minutes with a slow drift.
- yank_dark: t01b made dark (dusk, lights on, charcoal paper), layout unchanged. Waiting on Nick's OK before any other game 1 drawing.
- Nick approved yank_dark and the sample; wants captions wider. tools/captions.py: script words timed by whisper, lines up
  to 68 characters (break at sentence ends, or at a comma past 40), Lora 60, margins 90.
- Game 1 drawings (dark, arts.py --dark): t01a, yank_dark (=t01b), t01f, t01i, t01n, t01r, t01z, t01ze. t01r and t01z are
  --keep edits of yank_dark, same camera. Faint yard numbers inherited from t01b were removed from all three (fix edits).
  In the video each picture is leveled to a mean brightness of about 46/255 at most. Spend tonight about $0.75.
- Nick approved game 1's 8 drawings. Stadium masters for games 2-7 made dark, each written to the real layout (Candlestick
  enclosed after 1971, checked; Lambeau single-tier bowl; Orange Bowl horseshoe open at one end; Rich Stadium single tier dug
  into the ground; Arrowhead three tiers with the wavy rim; Municipal Stadium a roofed ballpark grandstand). Fixed: Arrowhead
  yard numbers, mountains behind Kansas City (there are none), lettering on the Lambeau press box. Waiting on Nick's OK.
- Nick OK'd the six stadiums ("looks good"). picks.py now lists every picture per game (D = new drawing from the script cue,
  K = same-camera edit of the stadium master, with scene text written for that camera). arts.py batch GAME builds the requests;
  sheet.py makes the darkened contact sheet. Game 2 made (7 + 1 remake): t02s first came out as an open one-level bowl that
  didn't match Candlestick, remade as an edit of t02a (same outside view, after the game). About $0.55. Sheet sent; waiting on Nick.
- Dec 28 evening: Nick OK'd game 2 but wanted pictures 5 and 6 (t02d, t02m) darker. look.py now holds the video's dark look
  (used by sheets and the render): level to mean 46, pull the brightest 1% down to 105, DIM per picture (t02d 28, t02m 32),
  and trim flat paper borders when all four edges are flat. Free.
- Made every remaining picture (games 3-7 + close e02): 33 drawings. Team colours checked: Oilers wore white on the road
  (fixed t05n), Dolphins wore white at Kansas City (fixed t07k, t07p). New stadium edits are told to stay as dim as the master.
- Scrub caught 9, all redone: t03a, t04a, t05a (outside shots that didn't match the approved stadium; redone with the master
  as reference), t03d (drip coffee maker in 1967), t03t and t04r (modern jets; now 1960s propeller plane and three-engine
  jet), t05s (people on the empty field, snow too bright), t07s (snow, when Christmas 1971 had none), e02 (high-school field;
  the close is about Lambeau still standing, now a big modern stadium). First tries in before_fix/*_r1.png.
- Intro a00 and close e01 reused from 004. Sheets for all of video 1 sent (intro and close, games 1-7). About $3.45 tonight.
- Dec 28 night, Nick's review of the full set: players too big in the stadium-wide play shots (t03i, t03q, t04c, t04m, t06l),
  wrong sneak formation (t03q), Chiefs looked like 49ers (gold trim; Chiefs are red with white, red helmets, no gold),
  t07k and t07p field goals going the wrong way, and most pictures the same high stadium view. He wants more variety, maybe
  double the pictures, and suggested using real photos as inspiration. I don't feed press photos of real players into the
  generator; instead I research how each moment really looked (formation, end zone, uniforms, weather) and write it in.
- New approach, tested on game 3 (now 15 pictures): new viewpoints drawn with the stadium master as reference (field level,
  in the stands among fans, sideline, end zone), plus every script cue that isn't a play. Prompts state true scale (a player
  about two yards tall against the field) and full uniforms. Real-life facts used: Starr's sneak went into the south end zone
  behind Bowman and Kramer on Jethro Pugh; Cowboys in white, silver pants, silver helmets.
- Game 3 test: 9 new + 3 fixes (Starr's and Landry's faces turned away, numbers removed) + sneak redone 3 more times (field level
  kept mixing the teams; high behind the end zone worked, then one stray football removed). About $1.10.
- Nick liked the game 3 test ("those are great, now do the same for all other games"). more_art.py: 47 new pictures for games
  1, 2, 4, 5, 6, 7 (new viewpoints with each stadium master as reference, true scale, full uniforms written in). Uniforms
  checked: Dolphins wore aqua for night home games (Epic in Miami was at night), Chiefs are red helmets/red jerseys/white pants.
  Field goals now drawn from directly behind the kicker and holder so the direction can't be wrong.
- Scrub caught 14, all fixed first try: jersey numbers (t02l, t02o, t05h, t06d, t07c), mixed teams on one sideline (t02i, t05m),
  a second football (t04c, t05p), tacklers ahead of the returner (t04f), an extra goal post (t04l), 2010s cars in 1993 (t05l),
  Allen facing the wrong way (t06d), goal post far too close on the 31-yard miss (t07k), Stram's face (t07c), modern jet in
  1971 (t07r). Pre-fix copies in before_fix/*_pre.png.
- order.py now holds the full picture order for video 1: 105 pictures (14-15 per game + intro + close). About $4.20 tonight.
- Dec 28 night, Nick's review of the full set (18 flagged): fix2.py redrew 14 (exact yards from research: The Catch from the 6, Davis 19 yd,
  Stenerud 31 from the 24, Yepremian 37 from the 30, Christie 32 from the 15, Butker 49 from the 31, Benirschke 29 from the 12; every kick
  drawn from behind the kicker; posts on the goal line in 1971, at the back of the end zone from 1981 on) and made 4 small fixes.
- My scrub of fix2 found more, so fix3.py (3 redraws + 9 fixes) and fix4.py (6 fixes) followed: kicking teams on the wrong side, extra
  footballs (in holders' hands, at a kicker's foot, in a receiver's arms), yard numbers and jersey numbers, Chargers bolt and Cowboys star
  helmet logos, a QB and a center facing the wrong way, a painted mark on the Arrowhead grass. Rule for kicks now: say in the prompt that only
  the kicking team is on our side with backs to us, the rushing team faces us, and the holder's hands are empty once the ball is in the air.
  About $2.45 for the three rounds. Old versions are in before_fix/ as {key}_x{n}.png.
- t06f (tailgating) left as is: the script puts it in the Bills backstory, not game day in Kansas City.
- Dec 28 late, Nick's third review: the kicks still came out 70-100 yards away because the drawing tool guesses distance.
  New method: field_guide.py draws an exact-to-scale plan (real yard lines, goal post on the goal line in 1971 / end line from
  1981 on, players at the line of scrimmage, holder 7 yards back) and plans005.py makes one per picture (saved in plans/). The
  drawing tool gets the plan as the first image and the stadium master as the second. Redrawn this way: t07k, t07p, t06q, t05p,
  t04o, t04l, t06h, t02l, t02m. Follow-up edits (fix6/fix7) removed a doubled holder (t07k, t05p), an extra goal post (t04l),
  a second Bills receiver (t06h), a player among the photographers (t02m). t05f now has the QB holding the snap, t05g white pants
  and white helmets. Nick's three frames of The Catch were used as my layout guide only (not given to the drawing tool): Clark is
  white, the catch is at the back of the end zone, the end zone is dark red, fans and photographers stand right behind the end line.
- t06r (coin toss) left as is: Arrowhead's football-shaped video boards sit above the stands in both end zones (Wikipedia; Chiefs.com).
- About $1.60 for this round.
- Dec 28 night, Nick's fourth review (rest approved): fix8.py removed the two extra Bills behind the line in t05p (now 11),
  took the video board out of the coin toss t06r (the view looks across at the far sideline, not an end zone), and put the
  t06q kicker in full follow-through since the ball is already halfway there.
- fix9.py: t05p center restored (the Bills player a step behind the line moved into the middle gap); 9 on the line + holder + kicker = 11.

## Video 1 render (Dec 28 night)
- Word timings: final_audio.m4a cut at pieces 0/6/12/18/24/29 into 6 mp3s, fal whisper chunk_level word (27,177 words, no gap
  over 8 s). Script words (script-video-1.md, art notes and pauses stripped) matched to them: 96.5%; the rest share the gaps evenly.
- timeline.json: every picture starts at its [art] cue's word time; the stadium masters take the cue of the picture they replaced
  (yank_dark = t01b, lamb_dark = t03g, oran_dark = t04b, rich_dark = t05e, muni_dark = t07b; cand_dark and arro_dark halfway);
  each game's first picture at its game cut. 105 pictures, holds 22 s to 7.6 min, median 88 s.
- caps.ass from tools/captions.py (now: long phrases split into balanced lines, one-word sentences joined to the line before,
  D. D. Lewis kept whole, unmatched words spaced evenly, first line from the 1.0 s lead). 3,509 lines. SRT made from it.
- render005.py: leveled pictures (look.py), 4% slow zoom in/out over each hold, 2 s dissolves, bottom gradient, captions burned
  in, 12 fps, CRF 31 veryfast stillimage; 9 chunks, concat, AAC 72k mono. 3:12:01, 283 MB.
- Bug for next time: the two-worker loop skipped the last chunk because bounds.txt had no final newline.
- Missed in video 1 (Nick, Dec 28): 001-004 opened on the moving-fire clip (fire_a00.mp4) and ended on the moving embers
  (fire_e26.mp4) held to the end; render005.py used still drawings for both, and the last picture (e02, the frozen town) ran
  under "Thank you for sitting by the fire". Video 1 is already uploaded, so it stays. For videos 2 and 3: open on the fire clip,
  and go back to the embers clip at "And if you're still awake" and hold it through the end screen.
