# Sounds Fake: MASTER HANDOVER (start here)

Written 29 Nov 2026, 15:00 UK, when production moved to a new chat. Read this first, then the docs in §2 in priority order. Nothing from earlier chats is needed beyond this doc, the project docs, the project memory file and the GitHub toolkit.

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

1. **`claude/production-v8.3.md`**: the current spec.
   - §0 process;
   - §2 v8.3 changes: photoreal, the "inside your body" strand, YouTube-safe opening, Facebook short caption, sport = YouTube engine, 12k cap;
   - **§4 posting checklist (every episode, every time)**;
   - **§5 video models, costs and Ep 21 lessons.**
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
7. GPT notes: `claude/gpt-note-v8.3-production.md`, `claude/gpt-note-025-corrections.md`.
8. Older docs (hook-checklist, gpt-brief, strategy-v*, video-kits/*): history only, where newer docs don't cover something.

**Project memory** (`/projects/…/areas/sounds-fake-channel.md`) holds the owner's standing preferences. They're repeated in §3.

---

## 3. Owner's standing rules (all still in force)

1. **Video check before posting:** the owner ALWAYS checks the finished video before it is scheduled or posted. If anything got queued early, set it to `draft: true` until approved.
2. **No re-asking once the build is approved:** don't ask permission during production once the owner has sent the handoff ("Build this") or signed off. Re-takes and fixes within the cap need no OK; just report them.
3. **Budget:** **up to 12,000 credits per video** when it adds value. Don't spend it if it isn't needed. Make new footage; reuse footage only as a last resort. Ask only if a build would go over 12k.
4. **Files:** never ask the owner to fetch or send files. Build everything yourself; redraw figures in code where sites are blocked.
5. **Credentials:** never enter credentials. Don't change account settings unasked.
6. **"Post it":** usually means **schedule for the normal slot** (16:00 UK), not publish now. Exception: if they say "post it now", schedule about 4 minutes ahead.
7. **Schedule:**
   - **one episode a day at 16:00 UK**;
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
    - the cover is the last 0.4 s and the custom thumbnail.
12. **Graphic or medical topics:** a separate **YouTube-safe cut** (clean first second, shorter graphic close-up, clean YouTube cover).
13. **Commits to the media repo:**
    - commit as `git -c user.name="Sounds Fake" -c user.email="noreply@soundsfake.invalid"`;
    - push with `git -c push.negotiate=true push`;
    - attribution lines:
      `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
      `Claude-Session: https://claude.ai/code/session_014kXSnM8eJFv1zYQ97BUfUv`
      (or whatever session line the new chat's system gives).
14. **VPN:** if ElevenLabs says a model is "not available in your region", ask the owner to check their VPN before switching models (29 Nov).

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
   - Use Veo 3.1 Fast (2,424 / 4 s) for the opener or payoff, Veo 3.1 Lite (1,212) for simple motion. Kling is the default when it's listed (§5).
   - Use start+end frames when the end state matters (`creative_connect_flow_nodes` with `target_port: "end_frame"`).
8. **QC every clip and still:**
   - contact sheet with `ffmpeg -vf "fps=4,scale=180:320,tile=16x1"`;
   - look for intruding objects, morphs, extra limbs and stray text;
   - crop hands to count fingers.
9. **Build:**
   - Copy `eptl/build.py` and adapt the shots to the word indices. **Print the word list with indices first, because off-by-one mistakes happen.**
   - Render the main cut, then `YT=1` for the YouTube cut. Make covers with `make_cover.py` (two lines, each under about 16 characters; `EP=N`).
   - Append the covers and check loudness: about -14 LUFS, peak under -1 dBFS.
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
- **Video:**
  - **Kling 2.5 Turbo** (2,121 / 5 s) and **Kling 3 Pro** (3,393 / 5 s, start+end frames) are the defaults when ElevenLabs lists them. They disappeared on 29 Nov because of the owner's VPN; check again.
  - **Veo 3.1 Fast**: 2,424 / 4 s, 1080p, start+end frames, `negative_prompt`. **Veo 3.1 Lite**: 1,212 / 4 s.
  - **Seedance 2.5: never** (16.8k–37.6k per clip).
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

**Known quirk:** YouTube custom thumbnails sometimes fail ("Could not upload video thumbnail"; channel not verified). The 0.4 s cover end frame is the fallback.

---

## 7. Where things stand (29 Nov 2026, 15:00)

| Ep | Title | Status |
|---|---|---|
| 18 | Belly Button Stone | Published 26 Nov. Tags added by hand in YouTube Studio 28 Nov. A YouTube **re-upload went out 29 Nov 06:00** (scheduled 05:09 outside this chat; it has tags; the owner hasn't said whether it was theirs) |
| 19 | The F1 Driver Ordered to Crash (SPORT) | Published 27 Nov; YouTube tags added 28 Nov |
| 20 | Fifteen Fish in One Sea Cucumber | Published 28 Nov; YouTube tags added 28 Nov |
| **21** | **Tongue-Eating Parasite: A Fish's New Tongue** | **Published 29 Nov 08:55** on all four (YouTube `lIgbyfnNsMg`, Instagram `DgUcxH1hYdY`, TikTok `7713514418633510177`, Facebook `1802666107704121`) |
| **22** | **Tonsil Stones: What Falls Out** | **Scheduled 29 Nov 16:00**: Metricool 446204538 (IG/TikTok), 446204604 (YouTube, 10 tags), 446204629 (Facebook) |
| **23** | **next build: Mon 30 Nov = SPORT** | Waiting for GPT handoff 027 |

Full table: `production-v7.md` §0.

---

## 8. Open items / calendar

- **~5 Dec: judge v8.3** against Eps 17–19 (targets in v8.3 §3). Also compare YouTube search traffic for Eps 18–20 (untagged until 28 Nov) against Ep 21+ (tagged from upload), and the Facebook short-caption test.
- **Kling:** check whether it's listed again at the next build.
- **Ep 18 06:00 re-upload:** ask the owner if it was theirs, if it matters.
- **~8 Dec:** credits reset.
- **YouTube Studio fixes:** tags on Eps 18–20 were done 28 Nov through Claude in Chrome with the owner's OK. Any future change to published videos needs the owner's OK first.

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
13. **Competitor videos:** YouTube and TikTok can't be opened from here; say so instead of guessing.
14. **Journal sites** (PLOS, PMC, figshare) are blocked: redraw figures as labelled ILLUSTRATION.

---

## 10. Browsers and the owner's computer

- **YouTube Studio edits:**
  - the built-in browser was offline on 28 Nov;
  - Claude in Chrome worked (the owner's Chrome, already signed in);
  - in Studio: Details → "Show advanced settings" → Tags textbox → type the tags comma-separated → Save at about (1043, 80).
- **Owner approval:** always get it before changing published videos.
