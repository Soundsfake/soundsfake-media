# Sounds Fake: production v8.3 (from 28 Nov 2026)

Owner-approved on 28 Nov at 07:07. It builds on RV6 / v8.2 (the rollback format), which stays in force except where this changes it. **Rollback point:** if v8.3 underperforms, go back to claude/RV6-rollback-24nov.md plus claude/gpt-handoff-v8.2-rollback.md exactly as they stood on 24 Nov. Evidence for every change: claude/RV7-week-review-28nov.md. **Posting: follow §4 on every episode.**

**29 Nov updates (owner):**
- daily slot **15:30 UK from Mon 30 Nov** (§1, §4.1);
- "use the right models that you need" (§5).

## 0. Process (owner, 28 Nov; corrected 08:06)

- **Production:** once the owner signs off a video's plan and credits, Claude builds it without asking permission again: image and clip generation, fixes and re-takes within the cap, QC, captions and cover. (Owner, 28 Nov 07:52: "You don't need to keep asking permission, I authorised you to make the video.") Sending the day's handoff is the go-ahead to build.
- **Posting: the owner ALWAYS checks the finished video before it is posted.** (Owner, 28 Nov 08:06: "the video must always be checked before posting but you don't need to keep asking authority during production once it's signed off.") Claude sends the finished draft with the proposed captions and schedules it only after the owner approves the cut. If a post has been queued before approval, it is set to draft in Metricool until the owner says it's fine.
- During production Claude still stops and asks only when one of these comes up:
  - a fact can't be verified;
  - the cost would go over the 12,000-credit cap;
  - something would be deleted or made public outside the agreed plan.

## 1. Unchanged from RV6 / v8.2 / v8.1

- **Opening:**
  - Frame one is a moving paid clip of the most visceral or absurd moment, with only the first caption line on screen.
  - No title card or cover text in the video.
  - ~~The cover goes in as the last 0.4 s~~ **Dropped 30 Nov (owner: it hurts retention).** The cover is only the custom thumbnail (`videoThumbnailUrl`).
  - "DETAILS IN CAPTION ↓" pill at 0.25–6 s.
- **Topic rule:**
  - At least one of: gross, an extreme number or record, or about the viewer's own body/home.
  - The payoff must be visible on screen.
  - Sport: extreme numbers or one-line absurd acts only.
- **Script (v8.1):**
  - 70–90 words, timed at 3.4 words a second;
  - two problems before any explanation;
  - no caveat in the last spoken line;
  - no filler lines;
  - the right source-card pill;
  - EP tag (plus SPORT on sport days);
  - RECONSTRUCTION / ILLUSTRATION on the end source card and in the caption only;
  - at most one graph or meter per video.
- **Schedule:** one new episode a day at **15:30 UK from Mon 30 Nov** (owner, 29 Nov 15:41; 16:00 until then). Sport Mon/Wed/Fri, science Tue/Thu/Sat/Sun.

## 2. Changes in v8.3

1. **Photoreal by default.** Every still and clip is realistic: a documentary, clinical or sports-photo look. No 3D cartoon or "Pixar" style. Clean 3D cutaways are allowed only for inside-the-body cross-sections (like Ep 18's navel section). *Why:* realistic episodes got a median of ~700 Instagram views against ~180 for cartoon ones, and 4 of the 5 Instagram hits were realistic.

2. **"What's inside your body" strand (science days, 1–2 a week).**
   - Gross, about the viewer's own body, with a visible extraction or reveal as the payoff.
   - Examples: tonsil stones, earwax plugs, ingrown hairs.
   - Factual and doctor- or case-report-sourced. Never DIY removal instructions: the caption says "see a doctor" where relevant.
   - *Why:* Ep 18 (belly button stone) got 67.5k Facebook views from 50k people, with 90 follows, 43 saves and 14 comments. 73% of the audience was aged 35–64, mostly women.

3. **Graphic or medical topics get a YouTube-safe opening.**
   - The YouTube upload opens on the clean body part, with the gross detail revealed about 1 s later and a shorter extraction shot.
   - Facebook, Instagram and TikTok keep the full-impact cut.
   - This is the only case where YouTube gets its own cut.
   - *Why:* Ep 18 got 14 YouTube views and 1 Shorts-feed impression in 38 h, with no notices on the video, while Ep 17 got 4.5k and Ep 19 979 in 14 h. Likely quiet limiting of graphic content (unconfirmed).

4. **Short caption on Facebook (one-week test).**
   - Facebook gets 100–200 characters: the hook, one factual line, and the spoken question.
   - Instagram, TikTok and YouTube keep the full factual caption.
   - The first comment is unchanged.
   - In Metricool this means separate posts at the same time (see §4.1). First used on Ep 20.
   - *Why:* Facebook's own tip on the Ep 18 post said posts with 100–200 characters see 95% more views. Ours run 500–700.

5. **Sport is the YouTube engine.** Keep three sport days a week, realistic only.
   - YouTube views: Ep 17 4.5k, Barbados 3.9k, Ep 13 3.1k, Ep 19 979 at 14 h.
   - Science on YouTube peaks around 1–1.8k (Ep 10 repost 3.6k).

6. **Spend the clip budget on the payoff.**
   - Two or three clips (unchanged).
   - For the payoff clip, when a hand or tool touches a body or object and realism matters (Ep 18's extraction), use a model that takes start + end frames: Kling 3 Pro when listed, otherwise Veo 3.1 Fast (§5).
   - **Budget (owner, 28 Nov 07:26): up to 12,000 credits per video if it adds value to the production, but don't spend it if it isn't needed. Make new footage; reuse footage only as a last resort.**

7. **Stopped:**
   - **Carousels:** 33 Instagram views and 171 on TikTok.
   - **TikTok-specific work:** still flat at 200–300 whatever we change. Keep cross-posting the same cut.
   - **Routine YouTube reposts:** re-edit only a video that's clearly stuck (under ~100 views at about 60 h), as with Ep 18.

## 3. Judging v8.3

After 7 episodes (by ~5 Dec), compare against Eps 17–19:

| Measure | Target |
|---|---|
| Instagram median views | ~700 or more |
| Facebook median views | ~220 or more, and at least one more 10k+ |
| Facebook follows from videos | Keep growing |
| YouTube views (sport) | 1,000+ each at 72 h |
| Facebook short captions | Higher views than the long-caption median |

If Instagram drops back below ~200 median or Facebook goes flat, roll back to RV6 / v8.2. The YouTube read also compares search traffic before and after tags were restored (Eps 18–20 untagged; Ep 21 onwards tagged).

**Timing caveat:** the slot moves from 16:00 to 15:30 from Ep 23 (owner, 29 Nov), so posting time is a small second variable in this read.

## 4. Posting checklist: every episode, every time (owner, 28 Nov 16:31)

> "Make sure all videos get posted as optimised as possible in line with your most recent analyse each time and never forget steps that are working."

**Audit, 28 Nov.**
- Eps 8–17 went out with 6–7 YouTube tags each and a topic category.
- **Eps 18, 19 and 20 went out with no YouTube tags.**
- Ep 18's YouTube title was lower case, and its TikTok title had no "| Ep. 18".
- Ep 14 had Instagram alt text and a Facebook video title. No episode since has had either.
- **#weird** (owner's rule, 11 Nov, platform-rules.md) has been missing from every caption except Ep 8.

**Cause:** these steps lived in old chats and case kits, not in the current production doc. **This section is now the single source for posting.** It overrides the hashtag lines in brand.md (8–10 Nov) and in the GPT caption template (17 Nov / v8). Claude rewrites GPT's hashtags to match.

### 4.1 Metricool: three posts at 15:30 UK (from 30 Nov; 16:00 before)

| Post | Networks | Why separate |
|---|---|---|
| A | Instagram + TikTok | Full caption |
| B | YouTube | Its own keyword-first description and #shorts. Carries the YouTube-safe cut when §2.3 applies |
| C | Facebook | Short caption (§2.4) |

**Every post:**
- **media:** the final mp4 on the temporary GitHub URL. Check the md5 first, then `git rm` after scheduling.
- **videoThumbnailUrl:** the cover jpg. If YouTube warns "Could not upload video thumbnail" (as on Eps 12 and 16), the 0.4 s cover end frame is the fallback. No action needed.
- **firstCommentText:** the spoken question, matching the caption's closing question.
- **AI labels on:**
  - Instagram: `isAiGenerated: true`;
  - TikTok: `isAigc: true`;
  - YouTube: `isAiGeneratedContent: true`.
- **draft:** stays true until the owner has approved the cut.

### 4.2 YouTube (post B)

- **Title:**
  - keyword-first, Title Case, 60 characters or fewer, ending " | Ep. N";
  - the main search term goes in the first 40 characters;
  - example: "Belly Button Stone (Omphalolith) | Ep. 18".
- **Tags: required, 8–10.** Include:
  - `weird`;
  - the main keyword;
  - the proper or scientific name;
  - 2–3 variants people actually type;
  - the strand word (science / football / f1);
  - `true story`;
  - `sounds fake`.
  - *Why:* 71% of Ep 18's YouTube views came from search ("belly button stone", "omphalolith").
- **Category:**
  - SCIENCE_TECHNOLOGY for science and body topics;
  - SPORTS for sport;
  - PETS_ANIMALS for animal-behaviour stories.
- **Description (the post text):**
  1. a keyword sentence;
  2. the 2–4 sentence factual summary;
  3. a "Sources:" line;
  4. the closing question;
  5. hashtags: `#shorts #weird #<category> #<topic>` (4 in total).
- **Other fields:** `type: short`, `privacy: public`, `madeForKids: false`.

### 4.3 Instagram + TikTok (post A)

- **Caption:** v8.2 format, ending on the question, then "Follow for Episode N+1."
- **Hashtags: exactly 4,** following the 11 Nov rule:
  - `#weird`;
  - a broad tag: #science / #football / #f1 / #animals;
  - a format tag: #truestory / #didyouknow;
  - one topic tag.
  - No #SoundsFake and no #fyp.
- **tiktokData:** `title` is the same as the YouTube title (with "| Ep. N"); `isAigc: true`.
- **instagramData:** `type: REEL`, `showReelOnFeed: true`, `isAiGenerated: true`.
- **mediaAltText:** one sentence describing what's on screen, plus the topic keyword (as on Ep 14).

### 4.4 Facebook (post C)

- **Text:** 100–200 characters: the hook, one fact, the question.
- **Hashtags:** 1–2, `#weird` plus a topic tag.
- **facebookData:** `type: REEL`, `title` set to the YouTube title (as on Ep 14).

### 4.5 Proof line in every approval message

Before scheduling, Claude's message to the owner ends with this filled-in line:

`YT title ✓ · YT tags (n) ✓ · category ✓ · YT description + #shorts ✓ · #weird all posts ✓ · TT title Ep ✓ · IG alt text ✓ · FB title + short caption ✓ · AI labels ✓ · cover ✓ · first comment ✓`

After scheduling, Claude re-reads the posts with getScheduledPosts and checks that `youtubeData.tags` is present before reporting done.

### 4.6 Fixes for published videos (Metricool can't edit them)

**Done 28 Nov, 16:58:** Claude added these in YouTube Studio (Details → Show advanced settings → Tags) and saved each one. Ep 20 already had a "Weird" tag from upload; the other nine were added.

| Episode | Tags |
|---|---|
| Ep 18 (VLTBWyMnCLI) | weird, belly button stone, omphalolith, navel stone, belly button, belly button lint, human body, science, true story, sounds fake |
| Ep 19 (HhEu4c2Xknk) | weird, crashgate, f1 crashgate, singapore 2008, nelson piquet jr, fernando alonso, renault f1, formula 1, f1 history, sounds fake |
| Ep 20 (IKc_yIGFXS8) | weird, pearlfish, sea cucumber, fish inside sea cucumber, pearlfish sea cucumber, weird animals, marine biology, ocean science, true story, sounds fake |

**Done 29 Nov, ~15:50:** Ep 18's 06:00 re-upload (`wAxCd3bhgS8`), in the built-in browser with the owner's OK:
- category: Entertainment → Science & Technology;
- tags: 7 → 10 (added navel stone, belly button, true story);
- description hashtags: `#SoundsFake #Science #HumanBody` → `#shorts #weird #science #bellybuttonstone`.

## 5. Video models and costs (from 29 Nov 2026)

**Owner, 29 Nov 15:41: "Use the right models that you need."**
- Claude picks the model for each shot from what ElevenLabs lists, prices it with `estimate_only` first, and stays under the 12k cap.
- Builds don't wait for Kling, and the owner isn't asked about the VPN. This replaces the morning's "check the VPN first" rule.

**Kling 2.5 Turbo / 3 Pro:**
- They have not been listed since the morning of 29 Nov (the Eps 21–22 builds). The first message was "not available in your region", while the owner's VPN was on.
- They were still missing at 15:15 with the VPN off. The model list now shows US variants such as `bytedance-seedance-v2.5-us`.
- Use them again if they reappear.

**Working defaults:** Veo 3.1 Fast for payoffs and known end states, Veo 3.1 Lite for openers (table below).

**Listed but untried:**
- video: Veo 3.1 (full), Runway Gen-4.5, MiniMax H3 / H3 Max, FLUX 3 video, Gemini Omni Flash;
- stills: `gpt-image-2.6-sunburst`;
- SFX: `eleven_text_to_sound_v3`.

Try one when a shot needs it, priced first. The proven models stay the defaults until then.

Proven models (priced with `estimate_only` before every run):

| Model | 4 s clip | Use |
|---|---|---|
| **Veo 3.1 Fast** | 2,424 | Payoff clips. Takes start + end frames (`end_frame` port), like Kling 3 Pro. Ep 22's stone-falls-out clip (Tonsil Stones) landed first time. |
| **Veo 3.1 Lite** | 1,212 | Openers and simple motion. 1080p, 9:16, 4/6/8 s. |
| Seedance 2.5 | 16,800 at 720p, 37,600 at 1080p | **Never.** Over the per-video cap on its own. |

Settings: `generate_audio: false`, and a `negative_prompt` listing what must not appear.

**Lessons from the Tonsil Stones build (built as Ep 21, aired as Ep 22):**
1. **Positive prompts must not mention objects that shouldn't appear.** "Penlight… no hands, no instruments" produced a black object sweeping through the frame (2,424 wasted). The retake that only described the mouth was clean. Put exclusions in `negative_prompt` only.
2. **Scribe word timing can lag after a "…" pause.** On the tonsil build it put "this" 0.3 s late, so `keep_before` missed the gap. Measure the quiet run in the tightened voice and insert the pause there; never anchor on Scribe's time.
3. **Match framing across a still→clip cut.** The still should end at the clip's zoom, otherwise the cut jumps.

Tonsil Stones (Ep 22) spend: **9,841 credits**:
- voice: 476;
- 6 stills: 1,140;
- 5 edits: 2,165;
- Veo Fast opener (unused, artifact): 2,424;
- Veo Fast payoff: 2,424;
- Veo Lite opener: 1,212.

## 6. Retention: build for watch-to-the-end (owner, 29 Nov 21:27)

> "Keep working on retention for the shorts, the higher the % that watch to the end, the more views."

**Evidence: Facebook retention curves, 29 Nov 21:24.**

| | Ep 18 Belly Button (3 days) | Ep 22 Tonsil Stones (5 h) |
|---|---|---|
| Still watching at ~0:04 | ~65% | ~25–30% |
| Still watching at the end | **37%** at 0:24 | ~15% |
| After 0:05 | slow, steady decline | flat |

- Ep 22 loses most viewers between 0:02 and 0:04. Anyone still there at 0:05 stays to the end, so the middle and the ending are fine. **The problem is the first four seconds.**
- In the Ep 22 build, the moving opener (the stone on the tonsil) lasts only the first 7 words, about 2.5 s. It then cuts to slow-zoom stills of the "you" set-up: brushing, breath check, throat.
- Ep 18 stayed on the moving hook clip (the plug in the navel, zooming in) for the first 24 words, about 8 s, and only then went to the cross-section and the extraction.
- So the early drop matches the moment the hook subject leaves the screen and stills replace motion.

**Rules from Ep 23:**
1. **Hold the hook for the first 6–8 s.** CLIP 1 shows the hook subject moving for the whole first sentence, about 6–8 s, using a longer clip or a slow push-in. The "you" set-up comes after.
2. **No still without motion in the first 10 s.** After that, a still runs for at most 2 s unless something animates on it (a code animation, a crossfade between stage edits, a label landing).
3. **Line 1 opens a loop.** It states the shocking thing and promises the payoff: "…and wait till you see what comes out." The payoff lands only in the last 3 s.
4. **Stay short.** Aim for 20–24 s (65–80 words), and cut any line that doesn't move the story towards the payoff.
5. **The payoff is the last thing on screen.** End within 0.5 s of it. **No cover frame at the end** (owner, 30 Nov: it hurts retention). The cover goes only as the custom thumbnail. If YouTube refuses it ("Could not upload video thumbnail"), pick a frame in Studio with the owner's OK.
6. **Measure every episode.**
   - The owner's Facebook retention screenshots: % still watching at 0:03, 0:05 and the end.
   - Instagram skip rate and average watch from Metricool.
   - Targets: **≥60% at 0:05 and ≥35% at the end** (Ep 18's curve).
   - Log the numbers in the episode table notes and compare in the ~5 Dec review.

### 6.1 Review of the two Facebook hits (30 Nov)

Both are past 60k on Facebook. Frames are from the committed finals, 0–8 s at 4 fps.

| | Ep 18 Belly Button | Ep 22 Tonsil Stones |
|---|---|---|
| Frame one | The stone, big and centred (about 30% of the frame); it reads instantly as "what is that?" | The mouth fills the frame, but the stone is a small white speck to one side |
| First 6 s | Stays on the stone throughout. Each line escalates the same mystery: "can grow a stone" → "sit there for years" → "the black dot is **only the top**". The cross-section reveal lands at 6.2 s | Cuts at **2.5 s** to a man brushing his teeth, then a woman touching her throat. These are generic lifestyle stills, and the mirror shows a second man |
| Line 2 | Raises a new question about the same object | Switches to "imagine…" set-up, which closes the hook |
| Avg watch (Metricool) | 17 s of 24 s | 11 s of 24 s |
| Retention at about 4 s | about 65% | about 25–30% |

**Why people left early:**
- **Ep 22:** the hook object was small, and at 2.5 s the video swapped it for relatable stock-style stills. To a scroller that looks like a different, duller video, and the curve falls exactly there.
- **Ep 18:** it still lost about 40% by 5 s. Its first 4.5 s are one near-static image with a slow zoom. The yellow ring didn't arrive until 4.75 s and the reveal until 6.2 s.

**New rules (add to §6, from Ep 23):**
7. **Frame one:** the hook object is big (about 30% of the frame or more), centred and readable in under a second. No small specks.
8. **Change by 1 s, then every 1.5 s until 6 s, on the same subject.** For example, a punch-in at about 0.6 s, the highlight ring at about 1 s, a label, then the reveal. Ep 18's ring belongs at 1 s, not 4.75 s.
9. **Line 2 escalates the same mystery** ("…but that's only the top"). No "imagine…"/lifestyle set-up stills in the first 8 s. Relatable symptoms go after the reveal, or in the caption.
10. **Pull the reveal earlier:** the first big visual change (cross-section, extraction, swish) lands by 3–4 s, not 6 s.
