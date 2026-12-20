# Twistories: the 3 million views a month model

Written Dec 20 2026, after Nick said INCOME-PLAN.md was surface level and asked for the math and a real way to work the
algorithm out. Figures marked (estimate) or (hypothesis) are mine and are there to be tested, not believed.

## 1. The pure math

3,000,000 views a month, if every video landed on one level:

| Average views per video | Videos a month | Videos a week |
|---|---|---|
| 10,000 | 300 | 69 |
| 30,000 | 100 | 23 |
| 100,000 | 30 | 7 |
| 300,000 | 10 | 2 to 3 |

Half of that (1.5 million, roughly the $5K level) needs half the videos on each row.

## 2. Two things that make the math real

### Videos do not land on one level. A few hits carry the month.
The 22 Cold Case Redemption videos we recorded on Dec 19 (thousands of views):
313, 193, 169, 156, 127, 115, 114, 109, 85, 85, 85, 42, 39, 33, 25, 22, 20, 20, 14, 11, 7.9, 5.6

- Average 81K. Middle video 63K.
- The top 3 videos made 38% of all the views.
- The bottom half (11 videos) made 13%.

So the job is not "make every video get 100K". It is "raise how often a hit happens". At that channel's spread, 3 million
a month takes about 36 videos a month. They make about 10 a month and get about 0.9 million.

One way 20 videos a month reaches 3 million: 10 at 20K, 6 at 100K, 3 at 300K, and 1 at 1.3 million. Without the top four
videos that month is 0.8 million.

### Old videos keep earning.
Monthly views = this month's new videos + everything already published.
On Cold Case Redemption, the videos that were five months old had a middle value of 109K. The ones three weeks old had a
middle value of 20K. Either videos keep growing about five times over after their first weeks, or the channel's newer
videos are weaker. We cannot tell which from one snapshot. If it is growth, a library of 60 videos earns a large share of
the month before anything new is posted, and the number of new videos needed drops a lot. Investigation A below settles it.

## 3. What actually sets a video's level

Views = how many people would want this video (the pool) x how much of that pool YouTube reaches.

Reach comes down to one number. Google's own 2016 paper on the system says ranking is "a simple function of expected watch
time per impression". YouTube's thumbnail test tool picks its winner the same way, on watch time, because watch time
contains both the click and the staying. Satisfaction signals were layered on later.

Minutes watched per impression = click rate x minutes watched per view.

Ours, from Suggested (the viewers YouTube chose):

| Video | Click rate | Minutes per view | Seconds earned per impression |
|---|---|---|---|
| 1 | 2.2% | 6.6 | 8.7 |
| 2 | 1.6% | 4.8 | 4.6 |
| A competitive long video (estimate): | 6% | 15 | 54 |

Every time YouTube gave one of our videos a slot, the slot earned 5 to 9 seconds of viewing. A strong video in the same
slot earns something like 50. That is why YouTube stopped at about 2,000 impressions. It is a 6 to 10 times gap, and it
splits into two fixable parts:

- Click rate 2% to 6% = 3 times. (Topic, title, thumbnail.)
- Minutes per view 6.6 to 15 = 2.3 times. (A 45-minute video held at 33%, instead of a 22-minute one held at 30%.)

The pool is the ceiling. A perfect video on a case nobody is looking for cannot reach 300K. So topic choice sets the
ceiling and seconds per impression decides how close we get to it.

## 4. The four levels (hypothesis, to be tested by Investigation A)

- 10K: a case with steady search interest and few videos. Reached mostly through search. This is the floor we can build
  on purpose.
- 30K: a proven lane, proven title pattern, normal execution. The middle video of the new channels.
- 100K: a wide pool plus a package that earns top-tier seconds per impression.
- 300K and up: all of that plus timing: a documentary, a trial, an arrest, a newly solved case, or a giant channel
  covering the same case that week.

## 5. How we work it out: seven investigations

A. The outlier database. Every video from about ten new channels in our lane, roughly 500 videos: views, age, length,
   title, topic. Score each video against its own channel's middle value. Then read off what the 5-times outliers share
   and what the duds share. Also settles the "old videos keep earning" question. Needs either a free YouTube Data API key
   or the desktop app open so I can read the channel pages. (YouTube blocks the other route I tried tonight.)

B. Our scoreboard. Seconds per impression for every video, split by source, tracked weekly. One number that says whether
   a change worked.

C. Retention autopsies. Find the exact second viewers leave in each video and turn each drop into a writing rule.

D. Test before building. Three titles and three thumbnails on every upload (YouTube now tests titles too). And Shorts as
   cheap demand probes: five candidate cases, one 40-second hook each; the case whose Short holds viewers best gets the
   45-minute video.

E. The demand calendar. Known dates when a case's audience spikes. January so far: Jan 6 "The Body at the Mansion"
   (our video 4), Jan 14 "Cold Case Files" season 4, Jan 22 "The Great Tinder Revenge" (six women conned by the same man
   who found each other: a twist story). Publish two to three days before each.

F. The speed lane. When a cold case is solved, interest appears overnight and there are no long videos on it yet. Human
   channels need weeks. Our pipeline could publish in 48 hours. This is the one place being AI-built is an advantage.

G. Drafting. When a giant channel covers a case and it takes off, be the deeper video YouTube suggests next.

## 6. The capacity question this raises

At the lane's normal spread, 3 million a month is about 36 videos a month. We make about one every three days at best.
Two ways to close that:
- Beat the lane's hit rate (A to G are how).
- Ship more. The channels doing 5 to 7 a week build mostly from real photos and documents, which need far less checking
  than drawings.
Probably both. Decide after Investigation A shows what the hits are made of.

## Sources
- Covington, Adams, Sargin, "Deep Neural Networks for YouTube Recommendations" (Google, 2016): ranking by expected watch time per impression.
- YouTube Help, A/B test titles and thumbnails: https://support.google.com/youtube/answer/16391400
- YouTube Blog, Rene's top five (why the test uses watch time): https://blog.youtube/creator-and-artist-stories/renes-top-five-june-14-2024/
- What's on Netflix, January 2027 documentaries: https://www.whats-on-netflix.com/coming-soon/new-documentaries-january-2027/
- Our own numbers and the Cold Case Redemption counts: GROWTH-RESEARCH-2.md

## 7. Reach: where impressions come from (added Dec 20, 11:20 am)

Nick's point: a good click rate on 62 impressions is nothing; 7K views needs about 100K impressions. So reach has to be
solved first.

What our own numbers show:
- Video 1 was given 2,150 Suggested impressions while the channel had 4 subscribers. So YouTube does hand a new channel a
  first batch. It earned 8.7 seconds per impression and the batches stopped.
- Video 3 (JonBenet) got 33 impressions in its first 11 hours, a smaller first batch than video 1.
Reading (inference, nobody outside YouTube can see the rule): impressions come in batches. Each batch is a test. Pass it
and the next batch is bigger. The size of the first batch depends on how many other videos are competing for the same
viewers. (Corrected Dec 20: I first added "and on how the channel's earlier videos did". YouTube's Creator Liaison said
on Nov 24 2026 that the system keeps no channel-wide score, so that part is withdrawn.)

YouTube search check, Dec 20 (first page of results, long videos only, rough):
- "JonBenet Ramsey", this month: 15 long videos on page one, middle one 141K views, new uploads within the last day from
  Joe Navarro, Brian Entin and The Lore Lodge. Every slot is held by a channel with a track record.
- "cold case solved", this month: 17 long videos, middle one 86K. A whole cluster of similar videos that viewers binge.
- "Rebecca Zahau" / "Spreckels Mansion": small channels are already posting ahead of Netflix (The Dark Newsroom 2 days
  ago, Crime Case Chronicles 5 days ago). Most have almost no views yet.
- "Lawrence Bader": another channel posted "Declared Dead in 1960. Then His Niece Asked..." 5 days ago.
- "Agatha Christie disappearance": few long videos, almost no views on any. Low competition and low demand.

Five levers for reach, in order:
1. Pass the test we are given: seconds per impression (new thumbnails, 50 to 60 minute videos, stronger first 30 seconds).
2. Sit inside a cluster YouTube already understands, in that cluster's own title language, so it knows whose viewers to
   test us on.
3. Pick cases by demand against supply. Score every candidate on YouTube search before making it.
4. Pull the first viewers ourselves, and make them the right ones: search-shaped titles, Shorts, and true crime
   communities. Viewers who stay 15 minutes help; viewers who leave in 20 seconds hurt.
5. Keep the signal clean: no views from Nick's other channels, no paid click-throughs.

Measure per video: impressions at 24 hours, 48 hours and 7 days, split by source.

## 8. Who has explained this publicly (added Dec 20, 11:55 am)

Inside YouTube:
- Todd Beaupre, senior director of growth and discovery; has run the Home feed and recommendations since 2014. Interview
  on YouTube's Creator Insider channel, Sept 1 2026, "YouTube Algorithm 2026 - What Creators Need to Know". As reported
  (PPC Land and OutlierKit write-ups, not the transcript):
  - Videos are not pushed out at upload. Recommendations are pulled for each viewer when they open the app.
  - A new channel with no history is matched to viewers by topic, from what the video is understood to be about. If no
    interested audience shows up, impressions stop.
  - A slow first hour does not kill a video. It keeps being tested for weeks; some videos get most of their audience a
    month or more later.
  - No single metric decides. Click rate drops as a video reaches beyond core fans. Watch time is checked against surveys.
  - Long videos do well because people watching on TVs choose them, and series work on TV.
  - Subscribing is weak: under 10% of subscribers click even a best video.
- Rene Ritchie, creator liaison, with Kyle Monahan, head of content strategy: Creator Insider, Nov 24 2026. No channel-wide
  score; each new subject means building a new audience.
- Cristos Goodrow, VP of engineering: 2021 blog post "On YouTube's recommendation system" (valued watch time: only views a
  surveyed viewer rates 4 or 5 stars count) and a 2020 Lex Fridman interview.
- The 2016 Google paper by Covington, Adams and Sargin.

Outside YouTube, closer to our kind of video than MrBeast:
- Paddy Galloway, strategist. "YouTube is a click and watch platform." Colin and Samir, "The New Rules of YouTube"
  (2025), includes a section on hooks that confirm the click, give context and flow into the story.
- George Blackman, scriptwriter. Setup, tension, payoff inside every segment, and using it to read a retention graph.
- MrBallen (John Allen), the storyteller Nick already models: picks stories with a straight-line plot and a great ending
  and plants small details that build to the reveal. Interviews: Diary of a CEO (Sept 2024), The Why Files (The Basement).

What this changes for us: topic matching is how our first impressions are chosen, so the title, description and the
opening words must say plainly what kind of story it is and for whom. And a video is not dead after two days.
