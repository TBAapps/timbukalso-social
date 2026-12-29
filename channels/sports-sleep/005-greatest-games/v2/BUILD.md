# 005 video 2 (numbers 8-19) - build notes

## Names test (Dec 29, just after midnight)
- Nick posted video 1 and wants Part 2 posted on the evening of Dec 29.
- names_test.py -> names_test_v2.json: 44 names. For 27 of them, 1 = the real spelling and 2 = a one-word respelling with no hyphen
  (pronounce.json still has hyphenated respellings for all 27). The other 17 are new names, real spelling only. Cost about $0.55 plus transcripts.
- "005 Video 2 names test.m4a" (8.2 min, start times in names_test_times.txt) sent to Nick and saved to the Desktop. He'll listen and send picks.
- Before narration: put his picks into pronounce.json (no hyphens), then rerun split_voice.py.

## Plan Nick approved / held (Dec 29)
- Narration is ON HOLD. Nick said "Wait" to about $17 (160,252 characters in 37 pieces, from split_voice.py). Don't spend anything until he says go.
- Art: fewer pictures, about 6 per game (about 72 in all, about $6-7 with fixes). Orange Bowl (oran_dark) and Candlestick (cand_dark) come from video 1.
  Stadiums still to draw: Mile High (games 8 and 12), Three Rivers, Foxboro Stadium, RCA Dome, Oakland Coliseum, U.S. Bank Stadium,
  Adelphia Coliseum, Baltimore Memorial Stadium, Metropolitan Stadium. Show the stadiums to Nick before any play.
  Every kick picture uses a field_guide.py plan. The posts stand on the goal line before 1974 and on the end line after that.
- Render: open on fire_a00.mp4, go back to fire_e26.mp4 at "And if you're still awake", and hold it through the end screen (the step that was missed in video 1).
- Both subscribe lines are checked against the standard and match.

## Nick's name picks (Dec 29, 1:24 pm)
- Respelling (2) for Vinatieri (Vinnateery), Irsay (Ursay), Gerela (Jerrella) and Fritsch (Fritch).
- Real spelling (1) for Fuqua, Karlis, Biekert, Keenum, Kamara, Belichick, Sewell, Stabler, Myron, Jonckowski, Minnifield, Moseley,
  Kubiak, Janikowski, Forbath, Morstead, Lamonica, Hostetler, Bavaro, Seifert, Marchibroda, Castille, Byner and Krause.
  Their hyphenated entries are removed from pronounce.json. All 13 names with one version are good.
- Neither version worked for Biletnikoff ("Bilitnikoff") or Puzzuoli ("puh-ZOO-lee"). Test 2 ($0.02) has 1 Bilitnikoff,
  2 Billitnikoff, 3 Bilittnickoff, then 1 Puhzoolee, 2 Puzoolee, 3 Pazoolee.
- Nick's last picks: Biletnikoff -> Bilitnikoff (1), Puzzuoli -> Pazoolee (3). pronounce.json and voice_pieces.json updated (159,915 characters). The voice text has no hyphenated names left (only dee-fence and ordinary words).
- Nick asked to review the script before the narration; sent script-video-2.md (the narration is still on hold).

## Script rewrite for flow (Dec 29, afternoon)
- Nick: the scripts were too "and" happy and made of super short, quick sentences. He wants them conversational, like his own fix to the game 8
  line ("and the Browns kept coming, then they were able to tie it to send it to overtime, and then after battling for two overtimes the Browns
  were able to take home the victory."), without being extra long or padded. His line is in the script word for word ("2" spelled out).
- Part 2 rewritten game by game (rewrite/sections.py splits the script with the art cues shortened to [[id]] and puts it back together, checking
  that every art cue and pause marker is still there in order). Facts are unchanged. Narrator asides were taken out too ("by the way", "here's the
  funny part", "here's how it worked", "yes, those Bills again", "if you've seen our Super Bowl video").
- Spoken text before -> after: 27,937 -> 28,279 words; 2,320 -> 1,329 sentences; median 10 -> 21 words; under 8 words 786 -> 173; sentences
  starting with "And" 373 -> 15. All 189 art cues and every 2-second pause are in place. No digits, no "St.", no "49ers".
- Voice text: 160,516 characters in 37 pieces (about $16). The narration is still on hold for Nick's review of the new script.
- Next: rewrite Part 3 the same way. It also needs its 4 "here's the thing" asides and its channel-callback lines taken out.
- Part 3 rewritten the same way (Dec 29): spoken text 26,608 -> 26,750 words; 2,122 -> 1,151 sentences; median 11 -> 22 words; under 8
  words 669 -> 121; starting with "And" 397 -> 6. Took out the asides ("here's the thing" x4 and other "here's" lines, "if you've seen
  our video" x3, "every time you watch...", "next time you see...", a moral addressed to the listener at the end of Number 32). Also fixed
  "St. Johns River" to "Saint Johns River" (it would have been read as "Street"). All art cues and pauses are in place.
- Part 3 still needs a names test before its narration: 23 names still have hyphenated respellings in pronounce.json (Testaverde,
  Zendejas, Tomczak, Chrebet, Hauschka, Fiedler, Laveranues, Coughlin, Meachem, Gilliam, Reichenbach, Lundquist, Maroney, Vrabel,
  Gleason, Pisarcik, Ridlehuber, Vermeil, Bratkowski, Papale, Jaworski, Ebukam, Etienne).
