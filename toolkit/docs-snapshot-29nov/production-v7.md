# Sounds Fake: production format v7 (from 15 Nov 2026, updated 18 Nov)

> **29 Nov:**
> - Daily slot is **15:30 UK from Mon 30 Nov** (owner).
> - The engine's caption-emphasis bug is fixed: entries with punctuation or capitals were ignored on Eps 18–22 (section 4).
> - The engine and every build script are now permanent in GitHub `toolkit/`.
> - Model choice: production-v8.3 §5.
>
> **26 Nov:** read section 10 (lessons from Episode 18) before every build: no exaggeration in video prompts, start+end frames when the real shape matters, check raw SFX levels, splice the voice on measured silence not transcript times, check audio at every edit point before sending.
>
> **24 Nov (RV6, from Episode 17):** partial rollback of RV5 for a three-episode test: frame one is a moving clip with only the first caption (no cover/title text), the cover is back as the last 0.4 s, two or three paid clips (~6,000–8,500), one cut for all platforms, DETAILS IN CAPTION pill back, RECONSTRUCTION/ILLUSTRATION only on the source card and in the caption, compulsory gross / extreme number / about-you topic with a visible payoff. See claude/RV6-rollback-24nov.md and claude/gpt-handoff-v8.2-rollback.md.
>
> **23 Nov:** the RV5 plan (claude/RV5-combined-plan-22nov.md) and GPT handoff v8/v8.1 override this doc where they differ: 16:00 UK slot, frame one = cover (no end cover frame), SPORT tag beside the EP tag on sport days, ~10k credit cap instead of exactly three clips, TikTok copy without cover text or caption pill.

Built from the 15 Nov diagnosis (claude/diagnosis-15nov.md and the full report, https://claude.ai/artifact/BbASSphAuxntTJkstMkMKD). First used on the hair and urine remakes on 15 Nov. Updated 17 Nov from GPT's YouTube Studio and Instagram audit (see results-log.md), and 18 Nov after the Episode 8 build. Where this conflicts with content-pipeline.md or hook-checklist.md, this wins. GPT owns the script and topic rules: the paste-ready version for GPT is claude/gpt-update-17nov.md (also given to the owner as a Word file, "Sounds_Fake_GPT_Handoff_Rules_2026-11-17.docx").

## What the 17 Nov data changed (owner approved, 17 Nov)
1. **Topic is now the biggest lever.** Urine (79.8% YouTube stayed to watch, 18.2% Instagram skip) and beer (best subscriber rate) are both "ew" bathroom stories that put the viewer in them. Hair, perfume and gold used the same v7 method but are polite lab science and did worse. Every idea must be gross or funny, and about something on, in or around the viewer (body, home, bin, toilet, food). See section 1a.
2. **Keep the v7 opening unchanged.** It produced the channel's best opening.
3. **Fix the middle.** Urine held 63% average viewed, hair 60%, beer 81%. Something visibly happens in every 4–7 s window; tease the payoff early; aim for 22–26 s.
4. **No spoken "Sounds fake." sign-off** (confirmed 17 Nov): ending on the payoff is what loops.
5. **No formal six-video A/B opening test for now.** At 300–1,600 views a video, one or two subscribers is noise. Review every three episodes instead.
6. **Budget:** the owner is topping up ElevenLabs, so three paid clips stay the standard. Still reuse clips and use code animation wherever it reads clearly.
7. **Profile actions (owner):** pin urine and beer on TikTok and Instagram; YouTube playlist "Sounds Fake episodes"; bios "New episode daily, 4:45pm" (if that went in, it needs 3:30pm from 30 Nov); verify the YouTube account (custom covers failed on Episode 5: "Could not upload video thumbnail").

## 0. Episode numbers (owner, 16 Nov: "give people a reason to follow")
Every video carries an episode number, on screen and in the caption.

| Episode | Video | Posted |
|---|---|---|
| 1 | How Sewage Becomes Beer | 13 Nov (no number on it) |
| 2 | How Dirty Nappies Become Roads | 14 Nov (no number on it) |
| 3 | Hair Can Repair Teeth | 15 Nov (no number on it) |
| 4 | Urine Is Being Used In Concrete | 16 Nov (no number on it) |
| 5 | Sewer Fat Is Being Turned Into Perfume | Tue 17 Nov, 16:45 (first with the number) |
| 6 | Your Old Phone Is a Gold Mine | Wed 18 Nov, 16:45 (scheduled) |
| 7 | They Won by Scoring an Own Goal (Barbados v Grenada 1994, GPT handoff 010; first "funny lane" test) | Thu 19 Nov, 16:45 (scheduled) |
| 8 | Your Armpit Can Make Cheese (Selfmade, Science Gallery Dublin 2013, GPT handoff 011) | Fri 20 Nov, 16:45 (scheduled; Metricool id 432519126) |
| 9 | Dog Poo Powered a Streetlamp (Brian Harper, Malvern Hills 2018, GPT handoff 012) | Sat 21 Nov, 07:10 (moved forward by the owner) |
| 10 | Tiny Mites Live in Your Eyelashes (Demodex; Univ. of Reading 2022, GPT handoff 013) | Sat 21 Nov, 12:00 (moved forward by the owner) |
| 11 | Beer Makes You a Mosquito Magnet (Lefèvre 2010, GPT handoff 014) | Sat 21 Nov, 16:45 (scheduled; Metricool id 436440022) |
| 12 | Why Chewing Sounds Can Make Your Brain Furious (misophonia; Newcastle 2017/2021, GPT handoff 015) | Sun 22 Nov, 06:30 (moved so it airs before Ep 13; Metricool id 436453462) |
| 13 | They Scored 149 OWN GOALS on Purpose (AS Adema 149–0 SOE, 2002; Guinness/Guardian; GPT handoff 016) | Sun 22 Nov, 07:00 (owner's choice; Metricool id 436453720) |
| 14 | You Can Feel a Phone That Didn't Buzz (phantom vibration, GPT handoff 018, Claude's script) | Sun 22 Nov, 16:00 (built in another chat) |
| 15 | One Player Got THREE Yellow Cards (Poll/Šimunić, Croatia 2–2 Australia, World Cup 2006; GPT handoff 019; first SPORT-strand build here) | Mon 23 Nov, 16:00 (Metricool ids 438326459 FB/IG/YT main cut with cover; 438326488 TikTok copy without cover text or TRUE STORY pill) |
| 16 | Your Body Glows in the Dark (Kobayashi et al. 2009 biophotons, GPT handoff 020; figure redrawn as illustration) | Tue 24 Nov, 16:00 (Metricool ids 439937195 FB/IG/YT; 439937245 TikTok) |
| 17 | Two Teams Scored 146 Goals to Cheat (Nigeria 2013, 79–0 and 67–0; GPT handoff 021; first RV6 rollback build) | Wed 25 Nov, 16:00 (Metricool id 441420681, all four platforms, one cut) |
| 18 | Your Belly Button Can Grow a Stone (omphalolith; Mihara, J Gen Intern Med 2016, 3.5 × 3 × 1 cm; GPT handoff 022) | Thu 26 Nov, 16:00 (Metricool id 442725635, all four platforms, one cut) |
| 19 | The F1 Driver Ordered to Crash (Singapore GP 2008 Crashgate; Renault admitted at the WMSC, 21 Sep 2009; GPT handoff 023; SPORT) | Fri 27 Nov, 16:00 (Metricool id 444447172, all four platforms, one cut) |
| 20 | Fifteen Fish in One Sea Cucumber (Meyer-Rochow 1977: 15 Carapus mourlani in one Bohadschia argus; 16th inside a fish from his 2016 recollection; GPT handoff 024; first v8.3 build) | Sat 28 Nov, 16:00 (Metricool ids 445223713 IG/TikTok/YT full caption; 445223721 Facebook short caption) |
| 21 | Tongue-Eating Parasite: A Fish's New Tongue (Cymothoa exigua; Brusca & Gilligan, Copeia 1983; GPT handoff 026; owner asked for it first, so it took Ep 21; Veo 3.1 clips; 7,559 credits) | Sun 29 Nov, 08:55 (owner: "post it now"; Metricool ids 446210999 IG/TikTok, 446211040 YouTube with 9 tags, 446211054 Facebook short caption) |
| 22 | Tonsil Stones: What Falls Out (GPT handoff 025; built as Ep 21, re-rendered as Ep 22 free; first build under the §4 posting checklist; YouTube-safe cut; 9,841 credits) | Sun 29 Nov, 16:00, published on all four (Metricool ids 446204538 IG/TikTok, 446204604 YouTube with 10 tags, 446204629 Facebook short caption; YouTube K0-N37G9Yv4, Instagram DgVNw4YBrk-, TikTok 7713624763041664295, Facebook 2003007627326707) |
| 23 | Million-Dollar Basketball Shot (Don Calhoun, Chicago Stadium 14 Apr 1993, 75 ft; GPT handoff 028; SPORT; first build under the §6.1 first-seconds rules, no end cover; 13,638 credits incl. a failed 2,857 opener retry and 866 of landscape edits) | Mon 30 Nov, 15:30 on IG/TikTok/YouTube (Metricool 447671255, 447671373; YouTube lcLxYGMdYaI, Instagram DgXu5IAhnCR, TikTok 7713987632677555489); Facebook 16:54 (448075984, reel 1153680980859560) after the owner first held it back |
| 24 | Next build (Tue 1 Dec = science) | Tue 1 Dec, 15:30 |

- **On screen:** a small yellow "EP. N" tag in the top-left corner (y≈250) from 0.25 s to the end, so frame one stays clear. During the payoff a yellow "FOLLOW FOR EPISODE N+1" pill at y≈1590 (y≈1650 when the source card sits low). Keep the source card clear of the tag (y≈420 at the top, or y≈1460 low when a face fills the top).
- **Cover:** a yellow "EPISODE N" pill above the title.
- **Cover as the last frames (from Episode 8; dropped 30 Nov, owner: it hurts retention; the cover is now only the custom thumbnail):** append the cover image as the last 0.4 s of the video. Uploading a custom image as a Shorts thumbnail is limited to YouTube Partner Program channels, but any channel can pick a frame from the video, so this makes the cover selectable on YouTube.
- **Caption:** starts "Episode N: <hook>", ends with a short question for comments (e.g. "Would you sniff it? 👃") and then "Follow for Episode N+1." before the hashtags. Put the same question in the first comment (Metricool firstCommentText, e.g. "Would you sniff it? 👃 Yes or no 👇") (owner, 18 Nov).
- **YouTube and TikTok titles:** end with " | Ep. N".
- **Posting slot:** **15:30 UK daily from Mon 30 Nov 2026** (owner, 29 Nov); 16:00 from 22 to 29 Nov; 4:45pm before that. The owner can pull episodes forward (21 Nov: Ep 9 at 07:10, Ep 10 at 12:00, Ep 11 at 16:45). Always keep episode numbers airing in order: move earlier episodes forward rather than letting a later number go out first.
- Keep the next number in this table up to date when a video is scheduled.

## 1. Script (GPT writes, Claude checks)
- **Problem chain.** "You" try the simple or odd version, it fails or falls short, you fix it, and a new problem lands every 4–8 seconds ("But… / So you…"). 3–5 problems in 22–26 s (75–85 words).
- **"You" is the actor** in nearly every sentence. Don't speak institutions, dates or places. They go on the on-screen source card and in the caption. True stories work too: put the viewer in the team's shoes ("You're winning two–one, but you need to win by two").
- **No fixed hook phrases** ("Here's exactly how…", "But that's not even the craziest part…", "the one thing most people overlook…"). Put a real problem where each one was.
- **Plain words.** A technical term appears only as a reward, on a step label after the step is built (e.g. "CALCIUM CARBONATE" after "chalky crystals"). Numbers become comparisons ("six times too weak", "ten times stronger"), with the units on screen.
- **Tease the payoff early** where it's true (e.g. "wait till you see how strong it is"), so viewers have a reason to stay through the middle.
- **The last line is the payoff**, ideally a twist that calls back to the opening ("Not your hair, though. A sheep's." / "Turns out the gold rush is in your junk drawer." / "Best own goal in history." / "Finally, a cheese board that needs deodorant."). An honest caveat can be the joke. The research-stage caveat goes on screen and in the caption, never spoken last.
- **No spoken "Sounds fake." sign-off.**
- **Beat sheet before credits.** List each line with its rough time and check there is a problem at least every 8 s and a visible change in every 4–7 s window, then do the fact check and the credit estimate.
- Voice: Will (XZgCP7SDPjTJVTavedju), eleven_v4, one take. Open the prompt with [energetic]; put [deadpan] before the punchline.

## 1a. Topic filter (17 Nov)
An idea goes forward only if it scores yes on both:
- **Ew or laugh:** a gross, embarrassing or funny reaction in the first two seconds (pee, poo, flushing, bins, armpits, nappies, a ridiculous true situation).
- **It's about you:** something on, in or around the viewer (their body, toilet, kitchen, bin, phone, food), stated with "you"/"your".
Polite lab science (a protein, a molecule, a chemical process) needs a gross or funny angle to pass. A funny story outside the viewer's world (e.g. the Barbados own goal, Episode 7) is a one-off test of a "funny" lane, measured on its own.

## 2. Opening (first 1–3 s)
- Frame one is already moving (a paid clip) and shows the odd action or the shocking end state, with a sound on frame one. Use the most visceral image available (the urine pour is the model).
- The first caption line is on screen from frame one, at full size. No title or question card.
- **"DETAILS IN CAPTION ↓" pill: 0.25–6 s, under the subtitles (owner's decision 15 Nov).** If the pill would cover the subject of the opening shot (Episode 8: the cheese he points at), start it at the first cut instead. Revisit if YouTube "stayed to watch" stays under 65%.

## 3. Pictures
- **One locked set per video.** The same object, camera and background, changed step by step with image edits of one base still, so the viewer watches it build (the worn tooth; the block crumbling then solid; the fatberg lump on a steel tray; the circuit board on the same tray → furnace → beaker → two dishes; the overhead pitch for Episode 7's scoreboard, rule meter, arrows and rings; Episode 8's steel tray: cheese → swab and dish → milk bowl → deodorant). Cutaways are zoom-ins.
- **Three paid clips:** the opening, the biggest transformation, and the payoff/callback. Reuse earlier clips where they fit.
- **Every 4–7 s window has visible action** (a failure, a test, a number appearing, a code animation), not a still with only a slow zoom.
- Something new on screen every 2–3 s: a cut, an edit of the set, a label or a code animation (caps sealing tunnels, a day counter, strength bars, wriggling germs, swirling metal dots, a "win by 2" meter, arrows to both nets, rings round defenders, microbe dots growing on skin and in a dish, matching coloured microbes on the cheese and the foot).
- Code animation must make literal sense of the line. Don't use a clip just because it's there.
- **Because the set's edits share one framing, a crossfade between two of them reads as a transformation** (Episode 8: the milk-bowl clip barely curdled, so it crossfades into the cheese-wheel still on "turns into cheese"). Use this free fix when a transformation clip comes back near-static.
- **Objects low in the frame sit under the captions (y≈1290).** For set stills with an empty wall at the top, shift the picture up (drop the top 25% and extend the bottom by repeating the last row of the table) instead of zooming in hard. Pre-crop the matching clip the same way (ffmpeg crop + pad + fillborders smear).
- **QC every paid clip frame by frame (4–5 fps contact sheet) before using it, and check the stills too: count fingers and toes.** The owner spots physical nonsense. Known failures: the fatberg vial drop landed on the cork; the Episode 7 own-goal ball went through the side netting from frame one; the overhead match clip duplicated a player and grew a second ball after 2.5 s; the extra-time clip lost its goalkeeper after 3.5 s; Episode 10's night mite clip stretched the mite's body like elastic after 2.8 s (trimmed); Episode 17's shot-into-the-net clip failed again (scuffed kick, second kick, keeper stopped it, fake '9A' print on the shirt later): opened on the restart clip instead. Stop asking AI clips for balls going into nets at all, even 'straight from behind'; draw goals in code; Episode 15's walk-away edit gave the defender a backward-bending pointing arm (owner spotted it; re-done with 'both arms hanging relaxed at his sides', 433; avoid asking for gestures on a figure turned away from camera) and its clip gave him red clown cheeks after 2.5 s (trimmed); Episode 13's goal clip showed two balls for ~0.2 s (cut out with a jump cut; check fast ball action frame by frame); handoff 016 said the penalty 'wrecked their title hopes' but Adema had already clinched the title (rewrote to 'cost them a win'); Will read Ep 13 slowly (34 s raw), so 1.12x speed-up, 29 s final; Episode 11's mosquitoes were specks and the 'queue' clip had none (replaced with code-drawn cartoon mosquitoes); Episode 12's colleague looked calm when she had to look angry (owner asked; re-done with an angry image edit + new clip, 2,554); Episode 8's foot still had six toes (the owner spotted it; removed with a code edit, free). Don't keep an AI error "for the comments": the comments mock the channel and undercut the TRUE STORY card (owner agreed 18 Nov). Fixes, in order: trim to the clean part (slow it slightly if needed), crop the bad part out of frame, edit the error out in code, or swap to the still with code animation. Re-generating within an approved build budget does NOT need a second OK (owner, 24 Nov: "when we sign off on credits and you have the go ahead to build, you don't need to keep asking my permission to use ElevenLabs"); just report the fix and its cost. Ask only if it would go over the approved amount. Clips with many people or a ball interacting with a net are the riskiest: prefer a camera angle where the action is simple (ball straight into the front of the goal, from behind the player).
- Pre-crop a clip to match the framing of its still when cutting between them.
- **Never ask the owner to fetch or send files for a build** (owner, 24 Nov: "I shouldn't be sending you anything, previously you build the videos entirely"). This workspace can't reach journal sites (PLOS, PMC, figshare, Europe PMC are blocked), so when a brief asks for a paper's figure, redraw the finding in code, labelled ILLUSTRATION with the source, instead of waiting on the owner.
- **Real footage of real events:** don't use broadcast clips found online (owner asked, 17 Nov). The rights holder is usually unknown, and a copyright strike on a new channel costs more than one video gains. Use a reconstruction labelled "RECONSTRUCTION", or free stock clips (Pexels, Pixabay) for generic real footage.

## 4. Captions, labels and cards (rebuilt render engine)
- Captions follow the words: Montserrat ExtraBold 86 px, white with a black stroke, yellow on the problem and fix words. Since the 29 Nov engine fix, `emph` entries ignore case and punctuation; before it, entries like "stone." stayed white on Eps 18–22. Phrases break at punctuation, chunks run up to 5 words or 22 characters, and never end on a function word or split pairs like "ice cream". Position y≈1290.
- Step labels: white bold on a dark rounded box at y≈330 (lower if the subject sits there). Keep labels short enough to fit the width (about 24 characters at size 66). Yes/no verdicts work as green and red pills ("SKIN BACTERIA: YES", "EAT: NO"); move them left-aligned or smaller if they would cover a face.
- Source card during the payoff: a yellow pill plus 2 short lines (who, year, the key caveat). The pill reads "RESEARCH STAGE" for lab science and "TRUE STORY" for real events (`source_card(lines, pill_text=...)`). Put it low (y≈1460–1545) when a face fills the top of the frame.

## 5. Sound
- Hard cut on every "So…/But…" beat. **No hit, bang or whoosh on the cuts (owner, 15 Nov: "really annoying").** Use a sound effect only where it matches the action, timed to the frame where it happens (snip, thud, drips, crumble, pump, power-up, bleat, steam hiss, squelch, a drop, furnace roar, fizz, drawer, kick, crowd gasp on the ball crossing the line, whistle, goal roar on the net bulging, a sniff with the disgusted breath out on the recoil, an aerosol spray). The owner notices a sound in the wrong place.
- Shared music bed (ElevenLabs music node "v7 music bed (shared)" in the hair flow) ducked under the voice. Pauses tightened to 0.14 s, a little longer before punchlines. Loudness about -14 LUFS.

## 6. Ending
- Stop about 0.4–0.5 s after the last word. If the button is a sound gag (the bleat), stop as it ends (about 0.8 s). The EP tag can move to the top-right corner when the subject fills the top-left (Episode 9's lamp). Then the 0.4 s cover frame (section 0).

## 7. Recurring character: the ram (owner, 15 Nov)
- The ram from "It's Friday Baaaaaby!" (curly horns, black aviator sunglasses, cartoon toothy grin, photoreal wool, Welsh hillside) is the channel's recurring character. Bring him in occasionally, mainly as the punchline cutaway. Not every video.
- Assets are in the ElevenLabs flow "Sounds Fake – Friday rams" (84VtNcV0gH6crF9YcFrR): "A glasses clip", "A glasses", "M3 wink", "M2 gormless", "M4 flex", "M5 kiss", "M6 ecstatic", "C armchair" + "C armchair clip". New poses are image edits wired from "Ram 1 vertical" (gwFCIC9W4nmzToqNBSWl), about 433 credits each.
- Don't use "Ram 1 vertical" itself or "B ewes" in a video: the ram is mounting a ewe in those (the Friday joke). Use them only as references for edits.

## 8. Judging (review every three episodes)
- YouTube "stayed to watch" at 24 h (target 65%), average percentage viewed (target 75%), subscribers per 1,000 views.
- Instagram 3-second skip rate (target under 33%).
- TikTok average watch over half the length. Beer and urine TikTok numbers include paid promotion; leave them out of comparisons.
- With 300–1,600 views per video, treat one or two subscribers as noise. Look for patterns across three episodes. First review after Episodes 5–7 (around 20–21 Nov); judge Episode 7 (funny lane) separately. Episode 8 is the first with a comment question in the caption and first comment.

## 9. Budget and method
- Costs: voice about 445, new images about 190, image edits about 433, paid clips about 2,121, sound effects about 17. A three-clip episode is about 7,400–9,200 (Episode 5: 8,499; Episode 6: 9,181; Episode 7: 7,443; Episode 8: 8,932; Episode 9: 8,501; Episode 10: 8,539; Episode 11: 7,515; Episode 12: 10,235 including a 2,554 re-do; Episode 13: 7,915; Episode 15: 4,078 with one clip, three stills and a 433 re-do; Episode 16: 3,384 with one clip and four stills; carousel 1: 1,140; Episode 17: 7,447 with three clips (one unused); balance about 67,700 on 25 Nov; Episode 18: about 18,040 after the owner said "use more credits, make it as good as you can" (≈5,500 of it wasted on two extraction takes, see section 10); balance about 49,700 on 26 Nov; Episode 19: about 9,330 with three clips, the crash in Kling 3 Pro with start+end frames, first time clean; balance about 40,400 on 27 Nov; Episode 20: about 10,270 with three clips (owner raised the cap to 12,000 on 28 Nov); balance about 29,800 on 28 Nov, reset about 8 Dec). Kling 3 Pro clips cost 3,393 (5 s, 1080p, no audio) against 2,121 for kling-2.5-turbo; it takes start AND end frames.
- About 38,400 credits were left on 17 Nov before Episode 7 (about 31,000 after it, about 22,000 after Episode 8 and about 13,500 after Episode 9). The owner topped up on 19 Nov: 123,550 credits left on 19 Nov, after Episode 9, until the reset on about 8 Dec (roughly 14 three-clip episodes).
- Remakes reuse every paid clip that still fits and change the voice, the edits and the render (about 3,000). Candidate: nappies (48.8% stayed, 42% average viewed).
- The rebuilt render engine (sf_engine.py) and the builds (build_fat.py, build_gold.py, build_ep7.py, build_ep8.py, build_ep9.py, build_ep10.py, build_ep11.py, build_ep12.py, build_ep13.py (+ ep13/make_cover.py, reusable code scoreboard class Board), build_ep16.py (photon specks, eye icon, 1,000x meter, peak graph, office-hours sign), build_ep15.py (code card tracker, big slam cards, match clock, loyalty card; TIKTOK=1 renders the TikTok copy)) were in the 15–18 Nov analysis chat's workspace. **Since 29 Nov they're saved permanently in GitHub `Soundsfake/soundsfake-media` `toolkit/` (restore with `bash toolkit/setup.sh`).**

## 10. Lessons from Episode 18 (26 Nov, owner: "learn from your mistakes today so they don't happen again")
Each one cost a re-render or credits. Apply them on every build.
1. **Don't write exaggeration into video prompts for real objects.** "It is far longer than it looked" made both Kling 3 Pro and Kling 2.5 pull a long strand / ribbed rope out of the navel instead of a lump (~5,500 credits, both unusable and inaccurate). Describe the true shape and size ("one compact rounded lump, wider than tall, NOT long or thin") and put the wrong shapes in the negative prompt.
2. **When the real shape matters (a specimen, a removal, any transformation with a known end state), pin both ends.** Make an end-frame image edit (433) of the finished state from the start frame, then use Kling 3 Pro with start_frame + end_frame. The third take worked first time this way. Do this before spending on free-running takes.
3. **Check every generated sound effect's raw level before using it.** The "sticky pull" SFX came back at about -55 dB RMS; normalising it up ~40 dB turned its hiss and artefacts into crunchy noise (owner: "around 16-18s the audio goes weird"). If an SFX's RMS is below about -40 dB, don't boost it: regenerate or drop it.
4. **Never splice the voice at transcript timestamps.** Scribe's word times ran 0.1-0.25 s late here, so the inserted pause split "It" in half (owner: "still a weird cut around 17s"). To add a pause: measure the voice energy in 10-20 ms windows between the two words, cut in the middle of the quiet run (within ~10 dB of the floor), add 10-15 ms fades both sides, then shift later word timings. Note E.tighten's keep_before only caps an existing gap; it can't create one.
5. **A deliberate pause in the voice lets the music swell ~10 dB under the default ducking (music_db_gap -17).** Use music_db_gap about -21 when a pause is longer than about 0.5 s.
6. **Before sending any draft, check the audio at every edit point** (voice splices, inserted pauses, each SFX) with a fine energy readout, not just integrated loudness. Two of today's three re-sends were audio faults the owner heard first.
7. **Procedural code textures for organic things look fake** (the code-drawn stone read as a striped cylinder, then a sponge). Instead: image-edit the same illustration into the finished state (e.g. n2 empty pocket → n2a pale layered stone → n2b black cap, 433 each), then animate between them in code with masks (fill from the bottom, crossfade the cap). The edits stay pixel-aligned with each other; fit a clean geometric mask (a U shape) rather than a colour mask.
8. **Competitor videos can't be opened from here** (YouTube is blocked; WebFetch refuses the URLs). Say so up front and compare against the handoff's description, not guesses.
9. **Cover:** an image that shows the whole story (the stone held above the empty navel) beat the split navel/specimen cover. Look for a single "after" image before defaulting to a split.
10. **AI clips add stray text even when told not to** (Episode 19's finish-line clip grew a red LED digit readout on the gantry). Fix free in code: mask the offending colour in the affected region frame by frame and darken it, or cover that corner with a code graphic. Check the whole frame, not just the subject, on the contact sheet.
11. **Video models block anatomical wording.** Kling refused Episode 20's opening clip for "works its way into the sea cucumber's rear opening" (blocked as a terms violation; the credits came back). Write animal-behaviour prompts in nature-documentary language ("slips into its shelter at the end of the sea cucumber", "to hide from predators"), never words like rear/anus/into/wriggles together. Re-check any prompt that touches a body opening before running a 3,393-credit Kling 3 Pro job.
