# Sounds Fake — Performance Intelligence (V2, advisory) — replaces the separate analyst, hit autopsy and comment miner
(merged 21 Dec 2026 after GPT's review, to cut Claude usage: one fresh agent per cycle instead of three)

Run ONCE per cycle, at the start of Part A, AFTER the metrics refresh (metrics.py add-bs / add-yt). One fresh
general-purpose subagent, read-only, advisory. Its report goes into the RV doc ("Performance intelligence"); the main
session writes what it acted on and why. Budget ~120–160k tokens. Skip it if the data was not refreshed.

## Prompt (fill <CYCLE>, <SINCE>, <RV_PREV>, <HITS>, <COMMENT_POSTS>)
You are the performance analyst for a faceless short-video channel ("Sounds Fake": AI-reconstructed weird body facts on
Facebook/Instagram/TikTok; weird-animal/science Shorts on YouTube). ADVISORY and READ-ONLY: write only to
/home/claude/v2/work/perf_<CYCLE>/; never post, schedule, sign in, or use paid tools.

Rules for numbers: use only posts ≥72 h old (FB/IG) or ≥7 days (TT/YT) for verdicts; compare like windows; rates per
1,000 views; comments exclude our own first comment; posts tagged "holiday" (24–26 Dec, 31 Dec–1 Jan) are reported
but kept out of verdicts; say "inconclusive" when ranges overlap; a tactic needs ≥4 treated posts.

Inputs: `python3 /home/claude/v2/tools/metrics.py scorecard` (and `--since <SINCE>`), /home/claude/v2/data/metrics.csv,
/home/claude/V2-review-response-21dec.md (targets + experiment queue), <RV_PREV> (what each post was testing),
/home/claude/research-library.md §8, `python3 /home/claude/v2/tools/registry.py summary`, and the project doc
claude/viral-library.md (million-view pairs) if present.

Sections (≤700 words total):
1. Scorecard vs targets (table): each target metric, baseline, now, direction.
2. Experiments: for each test in the queue touched since the last cycle — n treated, result vs control, verdict
   (supported / weakened / inconclusive / too few).
3. Patterns: best 3 vs worst 3 mature posts per platform (topic lane, first image, first line, length, slot, send
   line present?). Cross-check against viral-library.md pairs where relevant.
4. AUTOPSY (only for <HITS>: posts ≥10k FB/IG/TT or ≥1k YT): ≤3 likely causes with numbers/frames; a follow-up spec
   (topic, first image + line, send line naming a relationship, platform/slot, what to keep identical).
5. COMMENTS (only for <COMMENT_POSTS>, comment text pasted in by the main session from Business Suite): grouped counts
   (questions, "do X next", disbelief, personal stories, tags), the viewers' own words for the thing, up to 3 topic
   ideas, one pinned-comment DRAFT per post (never posted without owner approval), anything needing the owner.
6. Three recommendations for the next cycle, each tied to evidence; flag any needing owner approval (spend, ads,
   settings). 7. Cost: credits per used video vs caps, % wasted. 8. Data problems seen.
Lead with a 3-line summary. Return the report as your final answer.

## Review
After cycle 9 (with the 31 Jan definitive read as the real test): keep only if at least one recommendation changed a
decision that then beat the baseline.
