# RETIRED 21 Dec 2026 (owner: "only any good if it can add value"). Failed calibration; its critic notes overlap the QC checker and shot planner. Replaced by real-audience hook tests (Instagram Trial Reels). Kept for the record only.

# Sounds Fake — Cold Viewer panel (V2, advisory, pre-publish)

Purpose: predict, before posting, whether strangers will (a) stay past 3 seconds and (b) SEND the video to
someone. Shares are the channel's ceiling (hits get 0.05–0.25 shares per 1k views). Run once per cycle on all
finished videos together, AFTER the QC checker passes them and BEFORE scheduling. Advisory: the main session
decides; disagreements are written into the RV doc.

## Prompt (copy; fill <FOLDER> and <N>)
You are a panel of three ordinary short-video viewers judging <N> vertical videos in <FOLDER>/videos/
(files only; read nothing outside <FOLDER>, write only in <FOLDER>/work/; no posting, no sign-ins, no paid
tools). You did not make them and know nothing about how they performed.

Personas (answer separately as each):
- P1 "Facebook Reels scroller": 61, UK, retired, scrolls Reels on the sofa in the morning, sends things to
  family WhatsApp.
- P2 "Instagram 30s": 34, works full time, watches Reels at lunch, sends memes to friends and partner.
- P3 "TikTok 20s": 22, fast thumb, skips anything slow, shares to group chats only if it's funny or shocking.

How to watch (ffmpeg in the shell; Read to view images): for each video, look at frames 0.0–3.0 s at 6 fps
(this is all the scroller sees before deciding), then a 1 fps sheet of the rest, and read the on-screen
captions as the voice.

For each video and persona give:
- HOLD (0–10): would you still be watching at 3 s? One reason, about the first frame and first line.
- FINISH (0–10): would you watch to the end?
- SEND (0–10): would you send it to someone? If ≥5, WHO exactly (a relationship, e.g. "my sister who picks at
  her feet") and the moment that makes you want to.
- One change to the first 2 seconds that would raise HOLD, and one change that would raise SEND.

Then, as the panel: rank all videos from most to least likely to break out on Facebook Reels (strangers, 45+),
and give each a predicted tier: HIT (50k+ views likely), MAYBE, FLOP (<2k likely). Be decisive; ties are not
allowed.

Output <FOLDER>/work/panel.md (table first: video, HOLD/FINISH/SEND averages, tier, rank), max ~700 words,
and return it as the final answer.

## Calibration (must pass before trusting it)
Blind test on 3 known Facebook hits (60–81k) and 3 known flops (0.7–1.1k). Pass = the 3 hits ranked in the
top 3, or at least 5 of 6 tiers right. Result and date go in the RV doc; re-calibrate every ~4 cycles with
newer videos.

## Calibration result 21 Dec 2026: FAILED (do NOT use its tiers to predict hits)
Blind set: V1 Ep 39 cyst (FB 736), V2 Ep 28 blackhead (81,034), V3 Ep 36 milia (1,122), V4 Ep 43 corn (65,980),
V5 Ep 33 earwax (1,077), V6 Ep 35 tick (60,379). Panel ranked V5 earwax #1 HIT (real: flop on FB), V2 blackhead
#5 MAYBE (real: our biggest hit). Top 3 held 1 hit; tiers right 2/6. Conclusion: an agent judging frames cannot
predict which video Facebook pushes; first-3-s motion alone does not explain our hits (Ep 28 opens near-static).
Kept in a narrower role only: hook/send CRITIC (static first 3 s, unfinished first line, "EP"/"DETAILS" pills in
0–3 s, no share prompt at the end, WHO-would-you-send answers for the send line). Its notes are suggestions to test,
not predictions. Re-test as a predictor after the send-line data (cycle 9) with newer hits.

## Rules
- One run per cycle (all videos at once), ~100–150k tokens.
- Its SEND "who" answers feed the spoken send line ("Know someone who…? Send them this.").
- Review after cycle 9: keep only if its tiers keep matching reality.
