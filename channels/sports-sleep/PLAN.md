# Sports sleep channel: launch plan

Working name: Sports Stories for Sleep (Nick's idea). Check the handle is free in YouTube Studio before renaming the History Smalls channel.

## Launch lineup (Nick, Dec 20 2026)

Football first (5 videos), then 4 baseball, then 1 of each per week or every 2 weeks.

1. The story of the Super Bowl. Must be live well before Super Bowl LXI, Sun Feb 14 2027 (SoFi Stadium). Target: up by mid January so it can build search traffic through the playoffs.
2. The history of every NFL team, one video. 32 teams in about 3 hours is about 5 to 6 minutes each.
3. The 1972 Miami Dolphins perfect season.
4. The 1985 Chicago Bears.
5. Knute Rockne and Notre Dame (Four Horsemen, 1924).

## Updated lineup (Nick, Dec 22 2026)

Results after launch: Super Bowl video 93 views (26 the night before), every-team video 47 after its first night. Nick expects most views at night and will track them over the next few weeks.

- Length: longer does better, so new videos run 3 to 5 hours (about 26,000 to 43,000 spoken words at the 002 pace of about 144 words a minute).
- 003 Tom Brady: draft 2 done (about 2h31m), shelved and kept ready for later.
- Next two football videos, to reach 4:
  - 004 History of college football: one chronological story, 1869 to today. Rockne gets a section but is kept light, so a Rockne video still works later.
  - 005 Greatest NFL playoff moments: playoff games before the Super Bowl only (Ice Bowl, Immaculate Reception, The Catch, The Drive, Music City Miracle, Minneapolis Miracle, 13 Seconds and more). No Super Bowls, so no overlap with 001.
- The Dolphins, Bears and Rockne ideas below are still on the list for later.

## Avoid repeating ourselves across 1 to 4

- Super Bowl video: tells the games. Keep VII (Dolphins) and XX (Bears) short and point ahead to their own videos.
- Team history video: founding, moves, names, eras. One line on each title, no game retelling.
- Dolphins and Bears videos: the full season, week by week, people and places.

## Images

- 1 and 2 cover modern eras: mostly drawings. Wide scenes, no close-up faces of real players, no team logos or wordmarks, team colors only.
- 2 has real free photos for the oldest teams (pre-1931 founding years, e.g. Packers, Bears/Staleys, Cardinals). Source log per image.
- 5 is mostly real photos (1920s, public domain).
- Every drawing goes on a contact sheet for Nick before it goes in the video.

## Change (Nick, Dec 22 2026 afternoon)

- 004 college football: posted and scheduled.
- 005 is now "The 20 Greatest NFL Games Ever" instead of playoff moments. 20 games, no Super Bowls (001 tells those), told in
  order from 1958 to 2022. Each game runs as long as its story needs (Nick: don't force 10 to 15 minutes if it can go 20 to 25);
  5 hours or more is fine.
- Drawing rule learned on 004: any play on the field is drawn from behind the play (yard lines across the picture, each team on
  its own side of the ball).
- 005 script draft 1 done Dec 22: 20 games plus fireplace intro and "Back by the fire" close, about 26,300 spoken words
  (about 3 h 15 min at 004's pace), 214 drawing cues, no real photos. Games checked against pro-football-reference box
  scores and the Wikipedia game articles; unverified details cut or marked "the story goes". New names added to pronounce.json.

## Change (Nick, Dec 23 2026)

- Every video from 005 on has a like-and-subscribe line in the fireplace intro, after the "what this video is about" part and
  just before "So get comfortable": "And if you like to fall asleep to these videos, or you just enjoy listening to them,
  please like and subscribe, so I can keep researching and bringing you more relaxing sports stories."
- (Dec 26) And a quieter second ask in the "Back by the fire" close, just before "Thank you for sitting by the fire": "And if
  you're still awake, and you enjoyed tonight's stories, please like and subscribe, so there'll be more of them waiting by
  the fire next time." Nick already has the YouTube subscribe watermark on.

## Change (Nick, Dec 27 2026)

- Nick on draft 1: too summary-like; wants A+++ storytelling, informative and interesting, length no object. Full rewrite
  under way, game by game, with fresh research for each.
- 005 splits into two videos: Part 1 = games 1-10 (1958-1982), Part 2 = games 11-20 (1987-2022).
- Dec 27: games 6-10 got the deeper research pass, and games 11-20 were researched and rewritten the same way (several sources per game, every added detail checked). Part 2 files moved to 005-greatest-games/parts2/. build_script.py now builds script-part1.md (intro, games 1-10, Part 1 close pointing ahead to Part 2) and script-part2.md (Part 2 intro pointing back to Part 1 and to the Super Bowl video, games 11-20, close). Art cues renumber per part; past 26 cues in a game they run on as za, zb. Part 1 is about 4h25m, Part 2 about 2h36m at 004 pace.
- Dec 27 (later): Nick asked to write all 28 games first, then decide how to split them into videos once the total is known. Added 8 games (1965 Packers-Colts, The Fumble, Music City Miracle, 4th and 26, 2007 Colts-Patriots, Mile High Miracle, Rams 54 Chiefs 51, Jaguars 27-0 comeback). All 28 now live in 005-greatest-games/games/NN-name.md in date order; intros and closes in frame/ (written for the old 10/10 split, to be redone once the split is chosen). build_script.py builds script-all-28-games.md and numbers art cues by game number. Total about 8h10m of games.
- Dec 27 (latest): Nick chose a ranked countdown of 33 games over 3 videos. Added No Three-Peat (1990 NFC title), Ghost to the Post (1977), Dolphins over the '85 Bears, the Heidi Game and the Miracle at the Meadowlands. Order follows the NFL 100 Greatest Games list (2019), with Nick's changes: Thirteen Seconds at 6, the Longest Game at 7 so Part Two opens with the Drive and the Immaculate Reception; games not on that list (Hail Mary 19, Sixteen and Oh 31, Jaguars 32, 1965 Packers-Colts 33) fitted in. games/NN-name.md is now NN = rank. Every "later tonight" / "you heard" style callback was rewritten so each game stands alone in any video. Each game opens with a spoken "Number eight." and a 2-second pause (added by build_script.py).
- The split: Video 1 = numbers 1-7 (about 3h12m), Video 2 = 8-19 (about 3h03m), Video 3 = 20-33 (about 3h02m). Intros and closes are frame/v1-v3; each points to the other parts and to the Super Bowl video. Next: narration (paid, ask Nick first), then drawings.
- Dec 27 (night): all 33 games deepened and fact-checked. Video 1 narration made (36 pieces, one retake, whisper-checked), mixed with the fire: 005-greatest-games/v1/final_audio.m4a, 3h11m. Sent to Nick as 7 review parts, one per game (v1/BUILD.md). Next: Nick's audio notes, then video 1 art for review.

## Next video after 005 (Nick, Dec 27 2026)

- NBA: Michael Jordan vs LeBron James. Both backstories and full careers, compared at each point in their careers, a full side-by-side comparison. Start after the three 005 videos are finished and posted.
