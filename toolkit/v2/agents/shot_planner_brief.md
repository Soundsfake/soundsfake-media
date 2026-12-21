# Sounds Fake — Shot Planner (V2, pre-generation)

Purpose: stop the build/QC loop BEFORE credits are spent. Turns a script into a shot list where every line has a
clip that can actually be made, flags shots likely to be blocked by the generators or failed by the QC checker,
and proposes a safer shot or a reworded line. Run once per video (all videos of a cycle in one run), after the
script is final and before any image/video generation. Advisory; the main session decides and logs it.

## Known failure modes (feed these in every run; append new ones from each cycle's QC reports)
Generators:
- Image/video filters block: incisions, scalp/skin "openings", wounds, blood, "parasite", "maggot", "realistic"
  in body edits. Veo refused image-to-video from a forceps + scalp-opening frame; Kling 2.6 Pro accepted it.
- Veo drifts in the last ~2 s (objects morph, swap, duplicate); LTX makes objects grow; models add second
  hands/tools (two hairbrushes, a third hand), duplicate objects (two gum pieces), wrong sizes (mites 10× too big).
- Extraction clips: the thing must exit through the skin opening, not slide through intact skin; "slides out"
  lines need the motion actually on screen; open retracted cavities and stretching strands read as graphic.
- Objects travelling inside bodies must stay inside the organ/tube (through-wall = fail).
QC checker fails seen:
- Pills/labels revealing the twist before it is spoken; label wording contradicting footage ("REAL TREATMENT"
  over a diagram).
- Same clip reused 3+ times in ~20 s; hook frame that gives away the payoff the voice saves for later.
- Visual not matching the line (woman shot on a "brush their hair" line with no brush; "peeled grape" that isn't
  peeled); hand-drawn overlays that look pasted on; cyst/size jumps between cuts.
- First frame = the payoff image, big and clear, first line finished by ~1.5 s (motion in the first 10 s is a DEFAULT, not mandatory, since 21 Dec: no link found between opening motion and FB hold/views, n=15); realistic object sizes; no drip/gore.
- Code-drawn extraction diagrams (a flat block "channel" with the sac rising) looked pasted-on and failed QC
  (21 Dec). A cut/extraction beat needs either clean generated footage or a line that doesn't promise one.

## Blind test 21 Dec 2026: PASSED (kept)
Given only the pilar cyst script and failure modes known before 21 Dec, it rated the real surgical extraction RED
(blocked/graphic: correct, both happened), the squeeze-with-hands beat RED, flagged that the hook line gives away
the payoff (correct, QC flagged it) and rated the hairbrush shot AMBER for hands (the brush later vanished in QC).
Its fix for the cut beat (a code diagram rising through a slit) is the one that failed in practice, now added above.
Caveat: its safe plan drops the real-looking extraction, which is what our Facebook hits are; the main session
must weigh safety against hook strength, not just accept the safest plan.

## Prompt (copy; fill <SCRIPTS> and <OUT>)
You are a shot planner for a faceless short-video channel (AI-generated vertical videos, 15–27 s, a new shot
every ~2–3 s, first 10 s must be moving clips). Read the scripts in <SCRIPTS> and the "Known failure modes"
section of /home/claude/v2/agents/shot_planner_brief.md. Do not generate anything, do not use paid tools, do not
post; write only to <OUT>.

For each script:
1. Split the voice into beats (~2–3 s each) and give each beat ONE planned shot: clip or still, what is on
   screen, the motion, and the exact on-screen label (if any) — labels may only state what has already been said.
2. Rate each shot GREEN (safe), AMBER (needs care: say the exact prompt wording/negative prompt and which seconds
   to use) or RED (likely blocked, graphic, or a known QC fail).
3. For every RED shot give a fix: a safer shot that still shows what the line says, OR a reworded line that fits
   footage we can make cleanly. Prefer rewording the line over hoping a model behaves.
4. Count reuse: no clip more than twice; the hook shot must not show the payoff the voice saves for later unless
   the hook is deliberately payoff-first.
5. List the minimum generations needed (images, video clips) and an estimated credit cost (image 190, Veo 6 s
   1,091, Kling 5 s 2,121).
6. CLAIM CHECK (before any credit is spent): list every number, cause, risk and treatment claim in the script and
   on-screen labels. Verify each with web search against 2 reputable sources (NHS, AAD, DermNet, Mayo, CDC,
   peer-reviewed papers, museum/university pages for animals). Mark each VERIFIED (with the 2 sources), OVERSTATED
   (give the accurate wording) or UNSUPPORTED (RED: cut or replace). Contentious claims block the build until fixed.
7. Verdict per script: BUILD AS IS / BUILD WITH FIXES / REWRITE (if a core line has no makeable clean shot or a core
   claim fails).

Output <OUT>/plan.md, max ~500 words per script, and return it.
