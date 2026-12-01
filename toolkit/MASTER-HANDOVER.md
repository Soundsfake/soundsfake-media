# Sounds Fake: MASTER HANDOVER (start here)

Written 29 Nov 2026, 15:00 UK, when production moved to a new chat. Read this first, then the docs in §2 in priority order. Nothing from earlier chats is needed beyond this doc, the project docs, the project memory file and the GitHub toolkit.

**Updated 29 Nov, ~16:10 UK (second chat):**
- the daily slot moves to **15:30 UK from Mon 30 Nov** (§3);
- the owner said "use the right models that you need": no Kling or VPN gate (§3 rule 14, §5);
- the engine's caption-emphasis bug is fixed in `toolkit/` (§9 lesson 15);
- the Ep 18 re-upload's YouTube details were fixed (§7).

**Updated 1 Dec, 19:00 UK: slot back to 16:00 UK from Wed 2 Dec (owner).**

**Updated 1 Dec, ~19:00 UK: READ `claude/RV9-restore-what-worked-1dec.md` FIRST.** Person-first openers (30 Nov–1 Dec) failed: Ep 24 got 12.5% YouTube stayed-to-watch. The restored rules (object-first frame one, a "your" line 1, one cut for all platforms) override anything below that conflicts.

**Updated 30 Nov, ~20:00 UK:**
- the YouTube analysis of Ep 18/22 is in `claude/RV8-youtube-body-topics-30nov.md`;
- a YouTube+TikTok-only tonsil remake ("This Came Out of His Throat") went out at 19:53/19:57 (§7);
- judge it at 24 h and 72 h (§8).

---

## 0. Starter message for a new chat (owner pastes this)

> You're taking over production of my faceless channel Sounds Fake from a previous chat. Read `claude/MASTER-HANDOVER.md` in this project first, then the docs it lists in priority order. Restore the build workspace from GitHub (Soundsfake/soundsfake-media, `toolkit/`, run `bash toolkit/setup.sh`). Confirm back to me in a few lines: current episode number and schedule, the standing rules, and anything open. Then wait for today's handoff.

---

## 1. The setup at a glance

- **Channel:** "Sounds Fake": weird-but-true facts and stories, faceless, AI-built.
  - Platforms: TikTok, Instagram, YouTube Shorts, Facebook Reels.
  - Handle: @soundsfakestudio.
  - The brand email is private: never print it.
- **Roles:**
  - GPT writes a handoff `.docx` each day: topic, script, shot plan, sources and the posting block.
  - Claude (you) fact-checks it, builds the video end to end, sends it for the owner's check, then schedules it.
  - When a handoff conflicts with the current rules and would weaken the video, Claude ignores those parts and gives the owner a correction note to pass to GPT.
- **ElevenLabs** (connector) produces everything:
  - voice: **Will**, `voice_id XZgCP7SDPjTJVTavedju`, model `eleven_v4`;
  - images: `gpt-image-2.5-sunburst` `{quality: high, aspect_ratio: 9:16, resolution: 1K}`;
  - video: see §5;
  - transcription: `eleven_scribe_v1`;
  - SFX: `eleven_text_to_sound_v2`.
  - Current flow: **"Ep 21 Tonsil Stones" `i1jIN18aHVCeZC9V0Ter`** (holds Ep 21 and 22 nodes). Any flow works; one per episode is tidy.
- **Metricool** (connector) schedules everything: **blogId `7957436`**, timezone `Europe/London`.
- **GitHub `Soundsfake/soundsfake-media`:**
  - temporary public hosting of finished files, so Metricool can fetch them;
  - **plus the permanent `toolkit/`**: render engine, fonts, music bed, every build script, `setup.sh`.
  - Attach it with push access in a new chat.
- **Render engine:** `/home/claude/remake/engine/sf_engine.py` (Python + Pillow + numpy + ffmpeg). Restore it with `bash toolkit/setup.sh`. The newest template is `builds/eptl/build.py`.

---

## 2. Project docs: what governs what (highest first)

0. **`claude/RV9-restore-what-worked-1dec.md`**: the restored rules (1 Dec). These override v8.3 where they conflict.
1. **`claude/production-v8.3.md`**: the current spec.
   - §0 process;
   - §2 v8.3 changes: photoreal, the "inside your body" strand, YouTube-safe opening, Facebook short caption, sport = YouTube engine, 12k cap;
   - **§4 posting checklist (every episode, every time)**;
   - **§5 video models (Claude picks per shot), costs and the Ep 21–22 lessons.**
   - **§6 retention rules (every build).**
2. `claude/RV6-rollback-24nov.md` + `claude/gpt-handoff-v8.2-rollback.md`: the base format v8.3 builds on. Also the rollback point if v8.3 underperforms.
3. **`claude/production-v7.md`**:
   - §0 **episode table**: keep it updated; the next number comes from here;
   - §3 picture QC and the known AI failures;
   - §5 sound rules;
   - §9 costs;
   - **§10 lessons 1–11.**
4. `claude/platform-rules.md`: TikTok For You feed (FYF) never-include list; **owner's hashtag rule (11 Nov)**.
5. `claude/brand.md`: palette, fonts, logo. Its hashtag line is **superseded** by v8.3 §4.
6. `claude/RV7-week-review-28nov.md`: the analysis behind v8.3 (realistic beats cartoon; Ep 18 Facebook breakout; YouTube search traffic).
7. GPT notes: `claude/gpt-note-v8.3-production.md`, `claude/gpt-note-025-corrections.md`, `claude/gpt-note-027-slot-and-models.md` (15:30 slot; mark the payoff clip "PAYOFF: start + end frames" instead of "KLING 3 PRO").
8. Older docs (hook-checklist, gpt-brief, strategy-v*, video-kits/*): history only, where newer docs don't cover something.

**Project memory** (`/projects/…/areas/sounds-fake-channel.md`) holds the owner's standing preferences. They're repeated in §3.

---

## 3. Owner's standing rules (all still in force)

1. **Video check before posting:** the owner ALWAYS checks the finished video before it is scheduled or posted. If anything got queued early, set it to `draft: true` until approved.
2. **No re-asking once the build is approved:** don't ask permission during production once the owner has sent the handoff ("Build this") or signed off. Re-takes and fixes within the cap need no OK; just report them.
3. **Budget:** **up to 12,000 credits per video** when it adds value. Don't spend it if it isn't needed. Make new footage; reuse footage only as a last resort. Ask only if a build would go over 12k.
4. **Files:** never ask the owner to fetch or send files. Build everything yourself; redraw figures in code where sites are blocked.
5. **Credentials:** never enter credentials. Don't change account settings unasked.
6. **"Post it":** usually means **schedule for the normal slot** (**16:00 UK from 2 Dec**; 15:30 on 30 Nov–1 Dec), not publish now. Exception: if they say "post it now", schedule about 4 minutes ahead.
7. **Schedule:**
   - **one episode a day at 16:00 UK from Wed 2 Dec** (owner, 1 Dec 18:59: "Go back to posting at 4pm". It was 15:30 on 30 Nov–1 Dec, 16:00 from 22 to 29 Nov);
   - **sport Mon/Wed/Fri, science Tue/Thu/Sat/Sun**;
   - **episode numbers must air in order**: if the owner wants a later one sooner, swap the numbers (free re-render with `EP=N`) and update the queued posts.
8. **Every post fully optimised** per v8.3 §4. Never drop a step that works.
   - YouTube tags (8–10, incl. "weird", "true story", "sounds fake"); topic category; YouTube description with sources + `#shorts #weird #<cat> #<topic>`.
   - **Exactly 4 hashtags on Instagram/TikTok: `#weird` + broad + format + topic. No #SoundsFake, no #fyp.**
   - Facebook short caption (100–200 characters) with 1–2 hashtags + a video title.
   - Instagram alt text, TikTok title "… | Ep. N", AI labels on, cover, first comment = the closing question.
9. **Sound:** no hit, bang or whoosh SFX on cuts; SFX only where the action happens. No spoken "Sounds fake." sign-off; end within about 0.5 s of the payoff.
10. **Pictures:** count fingers and toes in every image, and never keep an AI error "for the comments". No AI ball-into-net clips; draw goals in code.
11. **Style:**
    - photoreal by default;
    - "DETAILS IN CAPTION ↓" pill at 0.25–6 s;
    - EP tag top-left;
    - "FOLLOW FOR EPISODE N+1" pill on the payoff;
    - source card with RECONSTRUCTION/ILLUSTRATION;
    - the cover is **only** the custom thumbnail: no end cover frame (owner, 30 Nov: it hurts retention).
12. **One cut for all four platforms** (RV9, 1 Dec). No YouTube-safe cuts and no YouTube-only remakes: they gained nothing (Ep 22's YouTube cut got 52 views, the remake 27).
13. **Commits to the media repo:**
    - commit as `git -c user.name="Sounds Fake" -c user.email="noreply@soundsfake.invalid"`;
    - push with `git -c push.negotiate=true push`;
    - attribution lines:
      `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
      `Claude-Session: https://claude.ai/code/session_014kXSnM8eJFv1zYQ97BUfUv`
      (or whatever session line the new chat's system gives).
14. **Models:** "Use the right models that you need" (owner, 29 Nov 15:41).
    - Pick the best listed model for each shot and price it with `estimate_only` first, staying under the 12k cap.
    - Don't hold a build for Kling or ask about the VPN. This replaces the morning's VPN rule.

---

## 4. Per-episode workflow (what happened on Ep 21/22, in order)

1. **Read the handoff** `.docx` (pandoc or python-docx).
2. **Compare it to v8.3.** Override anything that weakens it, and write a GPT correction note to `claude/gpt-note-0NN-corrections.md` (example: 025). Handoff 026 came back already aligned.
3. **Gate A, fact check:** WebSearch/WebFetch every claim against the primary source. Fix or flag any unsupported line before spending.
4. **Tell the owner** in two lines: facts OK, any overrides, the estimated credits. Start building straight away; don't wait.
5. **Voice:**
   - TTS node (Will, `eleven_v4`, script as written; `...` for a pause); run with `generations_count: 1`.
   - Add a speech-to-text node `connect_from` the TTS node and run it (free). **Get the word timings from `creative_get_flow_run_status`** (the `transcripts[].words_download_url`), not from `get_generations`.
   - Speed up with `ffmpeg atempo` (1.10–1.12) and divide the word times by the same factor.
6. **Stills and edits:**
   - New images cost 190 each; edits cost 433 each (`connect_from` the base image).
   - Build **pixel-aligned stage edits** from one base for cutaways (empty → debris → stone; tongue → louse on tongue → louse replaces tongue), then crossfade them in code.
   - For the YouTube cut, make a **clean edit of the opener still** (object removed).
7. **Clips:**
   - **Run `estimate_only` first.**
   - Pick the model per shot (§5): Veo 3.1 Fast (2,424 / 4 s) for the opener or payoff, Veo 3.1 Lite (1,212) for simple motion, Kling if it's listed again.
   - Use start+end frames when the end state matters (`creative_connect_flow_nodes` with `target_port: "end_frame"`).
8. **QC every clip and still:**
   - contact sheet with `ffmpeg -vf "fps=4,scale=180:320,tile=16x1"`;
   - look for intruding objects, morphs, extra limbs and stray text;
   - crop hands to count fingers.
9. **Build:**
   - Copy `eptl/build.py` and adapt the shots to the word indices. **Print the word list with indices first, because off-by-one mistakes happen.**
   - Render the main cut, then `YT=1` for the YouTube cut. Make covers with `make_cover.py` (two lines, each under about 16 characters; `EP=N`).
   - Don't append the cover (dropped 30 Nov). Check loudness: about -14 LUFS, peak under -1 dBFS.
10. **Audio check:**
    - every voice join must sit below -40 dB;
    - **measure** any intended pause in the tightened voice (§9 lesson 2);
    - check every SFX's raw level.
11. **Send for the owner's check:** both cuts plus a `posting.md` covering all three posts and ending with the §4.5 proof line. Use `SendUserFile`.
12. **On approval, host the files:**
    - copy the finals and covers into the repo, commit and push;
    - download each one from raw.githubusercontent.com and **check md5 = local**.
13. **Schedule three Metricool posts** (A: IG+TikTok, B: YouTube, C: Facebook); shapes in §6.
    - Re-read them with `getScheduledPosts` and check **`youtubeData.tags` is present**.
    - Then `git rm` the media, commit and push.
14. **Record it:**
    - update the episode table in `production-v7.md` §0 (title, handoff no., credits, slot, Metricool ids);
    - add cost or lesson notes to v8.3 §5 if anything new was learned.

---

## 5. Models, costs, balance

- **Balance:** 133,449 credits on 29 Nov 15:00; resets about 8 Dec. Ep 21 (parasite) cost 7,559; Ep 22 (tonsils) 9,841.
- **Image costs:** new image 190 · edit 433 · voice ~460 · transcription 0.
- **Video** (owner, 29 Nov 15:41: "use the right models that you need"):
  - **Working defaults:**
    - **Veo 3.1 Fast** (2,424 / 4 s, 1080p, start+end frames, `negative_prompt`) for payoffs and known end states;
    - **Veo 3.1 Lite** (1,212 / 4 s) for openers and simple motion.
  - **Kling 2.5 Turbo** (2,121 / 5 s) and **Kling 3 Pro** (3,393 / 5 s, start+end frames):
    - use them if ElevenLabs lists them again;
    - not listed since the morning of 29 Nov, and still missing at 15:15 with the VPN off;
    - the model list now shows US variants such as `bytedance-seedance-v2.5-us`;
    - don't hold a build or ask about the VPN.
  - **Listed but untried:** Veo 3.1 (full), Runway Gen-4.5, MiniMax H3 / H3 Max, FLUX 3 video, Gemini Omni Flash. Price with `estimate_only` and use one only when a shot needs something Veo can't do.
  - **Seedance: never** (16.8k–37.6k per clip).
- **Newer non-video models listed, untested:** `gpt-image-2.6-sunburst` (stills) and `eleven_text_to_sound_v3` (SFX). The proven ones stay the defaults until one is tried on a build.
- **Prompts:**
  - Describe only what *should* be in frame. Never write "no hands / no instruments / penlight" in the positive prompt: Veo then adds black objects. Put exclusions in `negative_prompt`.
  - Use nature-documentary wording for anything near a body opening; Kling blocks anatomical words.
- **Settings:** `generate_audio: false` always; add music and SFX in the mix.

---

## 6. Metricool post shapes (copy these)

Common fields for every post:

```
autoPublish: true, draft: false, publicationDate {dateTime "YYYY-MM-DDTHH:MM:SS", timezone "Europe/London"},
media [raw github mp4], videoThumbnailUrl [raw github jpg], firstCommentText "<question> 👀👇",
shortener false, smartLinkData {ids: []}, descendants [], hasNotReadNotes false
```

- **A · instagram + tiktok:**
  - `text` = full caption ending in the 4 hashtags;
  - `mediaAltText: ["…"]`;
  - `instagramData {type: REEL, showReelOnFeed: true, isAiGenerated: true}`;
  - `tiktokData {privacyOption: PUBLIC_TO_EVERYONE, title: "<Title> | Ep. N", isAigc: true}`.
- **B · youtube** (YouTube-safe cut + clean cover):
  - `text` = YouTube description;
  - `youtubeData {title, type: short, privacy: public, tags: [8–10], category: SCIENCE_TECHNOLOGY|SPORTS|PETS_ANIMALS, madeForKids: false, isAiGeneratedContent: true}`.
- **C · facebook:**
  - `text` = short caption (100–200 characters);
  - `facebookData {type: REEL, title: "<Title> | Ep. N"}`.

`updateScheduledPost` needs the full `info` plus `id` and `uuid`. It returns a **new id**; the uuid stays the same.

**Known quirk:** YouTube custom thumbnails sometimes fail ("Could not upload video thumbnail"; channel not verified). The end-frame fallback was dropped on 30 Nov, so if the upload fails, pick a frame in Studio (with the owner's OK).

---

## 7. Where things stand (29 Nov 2026, updated ~16:10)

| Ep | Title | Status |
|---|---|---|
| 18 | Belly Button Stone | Published 26 Nov. Tags added by hand in YouTube Studio 28 Nov. A YouTube **re-upload went out 29 Nov 06:00** (`wAxCd3bhgS8`, scheduled 05:09 outside these chats). Fixed in Studio on 29 Nov with the owner's OK: category Entertainment → Science & Technology, tags 7 → 10, description hashtags → `#shorts #weird #science #bellybuttonstone` |
| 19 | The F1 Driver Ordered to Crash (SPORT) | Published 27 Nov; YouTube tags added 28 Nov |
| 20 | Fifteen Fish in One Sea Cucumber | Published 28 Nov; YouTube tags added 28 Nov |
| **21** | **Tongue-Eating Parasite: A Fish's New Tongue** | **Published 29 Nov 08:55** on all four (YouTube `lIgbyfnNsMg`, Instagram `DgUcxH1hYdY`, TikTok `7713514418633510177`, Facebook `1802666107704121`) |
| **22** | **Tonsil Stones: What Falls Out** | **Published 29 Nov 16:00** on all four (YouTube `K0-N37G9Yv4`, Instagram `DgVNw4YBrk-`, TikTok `7713624763041664295`, Facebook `2003007627326707`); Metricool 446204538 / 446204604 / 446204629 |
| **23** | **Million-Dollar Basketball Shot** | **Published Mon 30 Nov 15:30** on Instagram (`DgXu5IAhnCR`), TikTok (`7713987632677555489`) and YouTube (`lcLxYGMdYaI`); **Facebook at 16:54** (`1153680980859560`, owner held it back, then said "post it now"). Metricool 447671255 / 447671373 / 448075984. 13,638 credits |
| 22 remake | **This Came Out of His Throat (Tonsil Stone) 😳** (no Ep number; RV8 test) | **YouTube Mon 30 Nov 19:53** (`gQajGOoGA3k`) and **TikTok 19:57** (`7714056124760132897`); Metricool 448342999 / 448347774. Not on Instagram/Facebook. Cough → stone in palm → sniff/recoil opener, modelled on the big YouTube tonsil Shorts. About 10.5k credits including the rejected v2. Build `/home/claude/remake/ep22yt3/` |
| **24** | **Tooth Growing Inside a Nose** (handoff 029) | **Scheduled Tue 1 Dec 15:30** on all four, one cut (nothing graphic). Metricool 448964445 (IG+TT) / 448964460 (YT) / 448964481 (FB). About 6,900 credits. Opens on a person + X-ray scan reveal. Build `toolkit/builds/ep24/` |
| crows test | **Crows Keep a List of Faces 😳** (no Ep number; stock-footage TikTok test) | **Posted Tue 1 Dec 20:04** on all four. Metricool 449992542 (IG+TT) / 449992577 (YT) / 449992618 (FB). Real Pixabay crow footage only (clips downloaded via the built-in browser to the owner's Downloads, then staged), Will VO, AI tense score. Revenge framing (Gene Carter, Shiva Kewat, UW 17 years) after the owner called the plain 'crows remember faces' cut bland. About 2,500 credits. Build `toolkit/builds/crows/` |
| **25** | **They Won 2–1 With a Shot That Missed** (handoff 030, phantom goal) | **NOT POSTED.** Built twice on 1 Dec (code-drawn ball over a still + stock, then Veo/AI stills); the owner rejected both ("awful"). Lesson 24. About 6,850 credits. Wed 2 Dec 16:00 slot left open: decide on 2 Dec after the crows test results. Build `toolkit/builds/ep25/` |

Full table: `production-v7.md` §0.

---

## 8. Open items / calendar

- **Tonsil remake (RV8): failed** (27 YouTube views at 23 h, 45.8% stayed). Person-led openers are dropped (RV9). Owner, 1 Dec: no Ep 24 rebuild; GPT is working on new topics after its own review.
- **~5 Dec: judge v8.3** against Eps 17–19 (targets in v8.3 §3).
  - Also compare YouTube search traffic for Eps 18–20 (untagged until 28 Nov) against Ep 21+ (tagged from upload), and the Facebook short-caption test.
  - **Caveat:** from Ep 23 the slot is 15:30, so posting time is a small second variable.
- **Kling:** use it if it's listed again; otherwise Veo (§5). No VPN question.
- **Ep 18 06:00 re-upload:** fixed in Studio on 29 Nov (§7). The owner hasn't said whether they scheduled it.
- **Profile bios:** if any bio states a posting time (the 17 Nov plan was "New episode daily, 4:45pm"), it now needs 3:30pm. Profile settings are the owner's to change.
- **~8 Dec:** credits reset (Tue 8 Dec, about 10:06 UK).
- **YouTube Studio fixes:**
  - tags on Eps 18–20 were done on 28 Nov through Claude in Chrome with the owner's OK;
  - the Ep 18 re-upload was fixed on 29 Nov through the built-in browser, which is signed in to the channel;
  - any future change to published videos needs the owner's OK first.

---

## 9. Hard-won lessons (apply every build)

Fuller versions are in `production-v7.md` §10 and v8.3 §5.

1. **Video prompts:** no exaggeration ("far longer than it looked" gave a rope). Describe the true shape and size.
2. **Pauses:** Scribe timings run late around pauses. To add a pause, **measure** the quiet run in the tightened voice (10 ms RMS < -45 dB), insert silence there, then shift the later words. `keep_before` can't create a gap.
3. **Known end states:** pin start and end frames (an end-frame edit at 433 + a model that takes `end_frame`).
4. **SFX levels:** below -40 dB RMS raw, don't boost it; regenerate or drop it.
5. **Draft audio:** check it at every edit point before sending; the owner hears faults first.
6. **Organic objects:** use painted image edits plus code crossfades, not procedural textures.
7. **Stray AI text** (LED digits etc.): mask it in code frame by frame.
8. **Word indices:** print them before wiring shots; an off-by-one happened on Ep 21.
9. **Still→clip cuts:** match the framing (zoom) or the cut jumps.
10. **Positive prompts:** never mention things that shouldn't appear (hands, tools, lights).
11. **Dates:** check the actual date and weekday before naming the slot ("tomorrow" was wrong on 29 Nov).
12. **Covers:** a single "story" image beats a split. Two lines, the stronger one in yellow.
13. **Competitor videos:** the built-in browser can open YouTube Shorts. Pause the `<video>` element by JS, set `currentTime`, then zoom-screenshot the player to see any second. Search with `/results?search_query=…&sp=EgIYAQ%253D%253D` and get views by `fetch('/watch?v=ID')` + regex `viewCount`. Check what the top videos on a topic actually show before redesigning one (RV8).
14. **Journal sites** (PLOS, PMC, figshare) are blocked: redraw figures as labelled ILLUSTRATION.
15. **Caption emphasis:**
    - before 29 Nov, `emph` and `GLUE` entries written with punctuation or capitals ("stone.", "Carapus") never matched;
    - so Eps 18–22 lost 5–7 yellow words each, and some word pairs split across captions;
    - the engine now ignores case and punctuation on both sides;
    - after any engine change, render a test frame and look at it.
18. **Image edits default to 16:9:** set `aspect_ratio: 9:16` on every edit node *before* running it (add the node with `model_parameters`, then run). Two edits were wasted on 30 Nov.
19. **Throws and other athletic actions:** a start frame taken *after* the release gives a limp follow-through. A wind-up start frame alone let Veo invent a two-handed jump shot and a second hoop. Pin both ends: a wind-up start + a follow-through end frame.
20. **Check every person against the real one** (skin tone, age, build) in every shot, including small figures in wide shots. Ep 23's wide shot drew Calhoun as a white man; the owner spotted it.
21. **Logos in AI stills:** generated arenas add NBA and team logos, banners and scoreboards. Blur them with a feathered mask, never dark boxes.
17. **First seconds (30 Nov review of the 60k Facebook posts):** the hook object is big and centred in frame one, something changes by 1 s, line 2 escalates the same mystery, and there are no lifestyle set-up stills before 8 s. See v8.3 §6.1.
22. **Frame one is the object, never a person (RV9, 1 Dec; replaces the 30 Nov "lead with a person" idea).** Person-first openers gave YouTube stayed 45.8% (tonsil remake) and 12.5% (Ep 24). The winners opened on the weird thing itself, big and moving: the mite on the eyelash (70%), the fish tail in the sea cucumber (67%), the plug in the navel (Facebook 37% to the end). Big doctor channels can lead with a face because viewers know them; an unknown AI man reads as an ad. Keep the visceral payoff (the thing coming out) at the end, and don't make diagram-only videos either.
23. **Line 1 speaks to the viewer** ("Your belly button can grow a stone") or gives an absurd number. Never "This man…" or "He…".
24. **Famous filmed moments don't work as AI reconstructions (1 Dec, Ep 25).** If the real footage is the reason people know the story (a famous goal, a viral clip), an AI copy looks like a cheap knock-off of something viewers can watch for real; generic AI players make it worse. Pick sport/story topics nobody filmed, or where the visual is impossible to film; use free real stock only where the subject is generic (any crow works).
16. **Retention (owner, 29 Nov):** watch-to-the-end drives views. Hold the moving hook for the first 6–8 s, no static stills in the first 10 s, and open a loop in line 1 with the payoff in the last 3 s. Full rules and the Ep 18 vs Ep 22 evidence are in v8.3 §6.

---

## 10. Browsers and the owner's computer

- **YouTube Studio edits:**
  - the built-in browser (the owner's preferred browser) is signed in to the channel's Studio and worked on 29 Nov;
  - it was offline on 28 Nov, so Claude in Chrome (the owner's Chrome, signed in) was used that day;
  - in Studio:
    1. open Details → "Show more";
    2. in the Tags textbox, type the tags comma-separated, **then press Enter** (in the built-in browser the commas alone didn't turn them into tags);
    3. set the Category dropdown;
    4. click Save, top right (find it by name, because the pane is narrow);
    5. reload the page and re-read the values to confirm.
- **Owner approval:** always get it before changing published videos.
