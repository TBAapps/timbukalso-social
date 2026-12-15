# Mystery Smalls: start here

Written Dec 12 2026 by the History Smalls producer session, for the Mystery Smalls Video Producer.
Mystery Smalls is Nick's second faceless YouTube channel: true crime and mysteries, made the same way as
History Smalls. This file is everything learned on History Smalls that carries over. Keep it current.

## Read first, in this order
1. `channels/RULES.md` (production rules for all long-form channels)
2. `channels/small-histories/brand/STYLE.md` (Nick's standing style rules; they apply here unless he says otherwise)
3. `channels/small-histories/008-christmas/BUILD-NOTES.md` (a full video from idea to Shorts, with every mistake and fix)
4. This folder's `NOTES.md` once it exists (decisions and Nick's feedback for this channel)

## Not decided yet (ask Nick; do not assume)
- The first case. Nick suggested JonBenet Ramsey; the History Smalls producer advised against it as a first video
  (child victim limits ads, active investigation with no ending, living people never charged, tone). Offered
  instead: the Somerton Man, the Gardner Museum heist, D.B. Cooper. Nick has not picked.
  Dec 12: Nick asked for a list of ten; see `case-shortlist.md`.
  DECIDED Dec 12: video 1 is the 1926 disappearance of Agatha Christie, folder `001-eleven-days/`.
- The shoutout wording: DECIDED Dec 12, written by Nick; full text in NOTES.md (10:02 pm) and 001-eleven-days/script.md section 2. The silly phrase changes each video (001: "peanut butters your jelly"). Sign-off into the story: "Now, let's twist and shout!"
- The channel: created and phone-verified by Nick Dec 12 (long videos and custom thumbnails allowed). Logo and
  banner are in `brand/`. Not connected to Buffer yet.
- Schedule. Nick wants to test one video first and see how production goes.

Decided Dec 12 2026 (Nick): the host and narrator is Charles alone, same as History Smalls, voice Bill, same
sketchbook cartoon look. A cat mascot, Beans, was designed and then shelved the same evening ("we can add beans in
the future if we decide to"); details are in NOTES.md. The channel is called Twistories (Nick, Dec 12; the
working folder is still mystery-smalls). Handle: @WatchTwistories (to be confirmed by Nick; plain
@Twistories belongs to a small unrelated channel). Every upload is set Not made for kids.

## What Nick expects (standing rules)
- He is the director and approves each stage. Nothing is posted for him unless he asks for that specific post.
  He uploads long videos and thumbnails himself in YouTube Studio; he gives the publish time and the producer
  schedules the Shorts in Buffer.
- Never fake his voice. No emojis. No sound effects. Direct, practical answers.
- Ask before big batches of paid generation, but cost must never limit quality or length.
- Show small tests early. Read files before changing them.
- After each session: update the notes, commit as Claude, push.

## The process, stage by stage (stop for his approval at each)
1. Research notes with sources; mark where sources disagree.
2. Plain chronological baseline of the story.
3. Twist layout: the beats, what is held back, when viewers may guess.
4. Title and thumbnail.
5. Full script, past tense, with a sources table and a list of invented small details at the bottom.
6. Build: voice, drawings, video, checks.
7. Captions (English and Spanish), posting sheet with chapters, three Shorts each with its own spoken hook.

## Story rules that carry over
- MrBallen structure: 30-second cold open, host shoutout and title card, then the story from the beginning,
  with the key fact held until the end. The title never names the thing held back.
- Dramatised scenes (Nick, Dec 14): a scene of something nobody witnessed may be shown when it is what the authorities concluded
  at the time (a man lost in a storm), and the same video later says in plain words that this was the belief, and gives the other
  reading. Never use it to settle a question the record leaves open, and never put a name or words on screen that are not true.
- Lanes Nick wants in the plan (Dec 13): open true crime told as where it stands; nameless people (the Sligo man); people who
  vanish in the woods or have strange experiences there; and wild true stories of any kind (a cure, an invention, a survival),
  like the woman with Lyme disease and the bees. Lists for each are at the bottom of case-list-100.md.
- Choose a case for its ending or its open question. Nick, Dec 13: "we do not need a clean ending, we just need to explain
  truthfully where the case/sitaution stands currently upon research. just like every other creator does". An unsolved or
  still-open case is fine; the video ends on exactly where things stand on the research date, and says that date.
- Small invented details are allowed if too minor to matter, and since Dec 14 that includes short spoken lines (Nick: "get
  rid of that channel rule then. We are allowed to take artistic liberty for small details like what I had for quotes."). An
  invented line is allowed when: the exchange really happened and its substance is on the record (a storm warning, a man asking
  for a job); the speaker is a minor or unnamed figure; and nothing in the story turns on the exact words. Still never invented:
  anything said by a victim, a suspect, a living named person or a family member about the case; any line the story's question
  rests on; numbers, dates, names. Real quotes stay word for word. Every invented line is listed at the bottom of the script.
- No narrator asides that tease what is being held back. Big moments get a scene. Build feeling for the people
  before the loss.
- Target 12 to 20 minutes, longer only if it stays gripping.

## Extra rules for true crime (checked Dec 12 2026)
- Nick, Dec 12: the channel does both strange-ending mysteries and real true crime. Hard cases are in scope
  ("Mr Ballen and others do perfectly fine with true crime... they aren't easy or clean topics. so we can still do
  good work but need to do them well and right"). A case is not ruled out for being dark; it is ruled out only by
  the points below.
- Every fact real and sourced. A fabricated "true crime" channel was terminated by YouTube.
- Never have a victim speak or be recreated realistically. YouTube strikes AI content that realistically
  simulates deceased minors or victims describing their deaths. Real people are drawn as generic cartoon faces.
- Keep it non-graphic: no gore in art, title or thumbnail. Coverage of deaths with little or no violence shown
  can earn ads; mass shootings and terrorist attacks are excluded; a focus on child abuse is not fully monetised.
- Living people never charged are not presented as guilty.
- Cases still in court are allowed (Nick, Dec 13). How to tell them: say what the person is charged with and that they deny it;
  attribute every claim ("prosecutors say", "the indictment alleges", "his lawyer argued"); never say in the narrator's own voice
  that he did it; give the defence's main point; where someone was investigated and not indicted, say exactly that; state the
  research date on screen or in the close; put "as of <date>" in the description and update the description and a pinned comment
  when there is a verdict. Check the court status again on the day of the render.
- Solved cases, old cases, heists, cons, disappearances and mysteries are all in scope. Tone down the silliness when a real victim is involved.
- The channel must not look like a template farm: original script, original art, a real host.
- Test the voice early on the most violent passage; the voice model can refuse content.
- AI-use question on upload: No, as on History Smalls; the description discloses the AI voice and drawings.
  Re-check this against YouTube's current disclosure rules before the first upload.

## Tools and settings
- Voice: fal `fal-ai/elevenlabs/tts/eleven-v4`, input `{text, voice:"Bill", stability:0.35, timestamps:true}`.
  Nick confirmed Bill for this channel (Dec 12 2026). Never pitch-shift a generated voice: Nick found it shaky and
  electronic.
- Drawings: fal `google/nano-banana-2.1/edit` with reference images, `aspect_ratio:"16:9"`, `resolution:"2K"`.
  Prompt lessons: state adult age and proportions for adults; "Only the characters I name come from the sheet";
  do not end a lettering prompt with a full stop. Check every drawing enlarged.
- fal jobs: `submit_jobs` (up to 16), `wait_for_jobs` (up to 32). Large results are saved to a file; parse it.
- Transcript check: `fal-ai/wizper` with a public URL. (`fal-ai/speech-to-text` is gone.)
- Music at low level under the voice. Final mix about -15.6 LUFS: raw voice is about -24, so add
  `volume=8.5dB,alimiter=limit=0.89:attack=4:release=60:level=disabled`.
- Render: crf 23, preset faster, maxrate 3000k keeps an 18-minute video under 400 MB (chat limit 500 MB).
- Thumbnails: export exactly 1920x1080 JPG under 2 MB. Words and the eye-catching part in the top third.
- Buffer: upload by public URL (push clips to `clips/<date>/` and use the raw GitHub link), then create the post
  with YouTube type short, category 24, public, not made for kids.

## The engine
Copy these from `channels/small-histories/008-christmas/` into the new video's folder and adapt them:
`narration.py`, `make_narration.py`, `fetch_audio.py`, `check_audio.py` (voice); `prompts.py`, `get_art.py` (art);
`shots.py`, `video.py` (`python3 video.py check|sheet|render|audio`); `make_title.py`; `captions.py`,
`captions_es.py`, `es_text.py`; `short.py` (vertical Shorts, `python3 short.py <n> [sheet]`).
Trap: `build()` in video.py appends each time it is called; for spot checks call it once and then stub it.
Video files are not committed (gitignored).

## Checks before Nick sees a video
- `video.py check` shows no bad cues; contact sheet stills viewed every 15 to 20 seconds.
- No empty screens, no scene held past about 15 seconds, zooms land on the subject.
- A drawing of a named real place is a real view of that place.
- Transcript of the final mix matches the script; loudness measured.
- Shorts: spoken hook, and the story never starts with "he" when someone else was named last.

## Housekeeping
- Folder per video: `channels/mystery-smalls/001-<slug>/`. Brand files in `channels/mystery-smalls/brand/`.
- Commit: `git -c user.name=Claude -c user.email=noreply@anthropic.com commit`, then
  `git -c user.name=Claude -c user.email=noreply@anthropic.com pull -q --rebase origin main` and
  `git -c push.negotiate=true push -q origin main`.
- Finished files can be saved to Nick's computer when his desktop app is connected; ask which folder.

## Lessons from building 001 (Dec 13)
- Drawing prompts: for anything with paper, signs or a street, write "Absolutely no letters, words or numbers anywhere" and name the
  thing (no mastheads, no shop signs, no headlines); "no text" alone still gives made-up words. Then look at those drawings enlarged.
- In crowd scenes say the main character "is the only red-haired person". Give the age of extras ("a grown man reporter of forty"),
  or young ones come out as children. Say the season ("bare winter trees").
- Never ask for a detective "seen from behind" without saying what he looks like: a bald back of a head reads as Poirot.
- Workflow that keeps the conversation small: submit 16 drawings at a time, then read fal's request history into a file and let
  `pull.py` download and name them (001-eleven-days/pull.py); view them 16 to a sheet.
- A first video has nothing to "watch next": end card = Charles + "subscribe / for the next Twistory". Bring back the drawn box from
  History Smalls 008 once there is a second video.
- Audio: limiter at 0.80 (not 0.89) so the AAC file peaks under -1 dB.
- One location = one master drawing. Draw the place once, get it approved, then make every other view of it with the master as the
  reference image (001: art/o_edge.png for the crash site). Compare all drawings of a place side by side before Nick sees them.
- Clothes: decide what each person wears in each stretch of the story before drawing anything, check it against the script (what
  did she arrive with, what did she buy), and write the outfit in full in every prompt, including what she is NOT wearing ("no hat,
  no cardigan, no coat"). Point-of-view shots need her bare arms and her dress in the lap. View every drawing of a character on one
  sheet in story order.
- Check every drawing for sense, not only for the thing just fixed: is each person lying, sitting or standing the way a real person
  would (head on the pillow at the headboard, feet toward the footboard, sitting ON the chair or bed, not behind it), does furniture
  face the right way, would the pose be comfortable. For beds, chairs, cars and doors, say in the prompt which end is which.
- fal request history is shared with Nick's other sessions on the same account: fetch results by the request ids from the submit
  reply (wait_for_jobs), never by "the latest N in history".
- A background render needs a long time limit (about 25 minutes for a 22 minute video); a short one kills it part-way.
