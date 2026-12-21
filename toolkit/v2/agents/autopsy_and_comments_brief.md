# SUPERSEDED 21 Dec 2026 by performance_intelligence_brief.md (merged after GPT review to cut usage). Kept for the record.

# Sounds Fake — Hit Autopsy + Comment Miner (V2, advisory)

Both run inside a build cycle (Part A), only when their trigger condition is met. Read-only, no posting, no
sign-ins; comment replies are DRAFTS for the owner/main session — nothing is posted as the owner without approval.

## A. Hit Autopsy — trigger: any post ≥10k views (FB/IG/TT) or ≥1k (YT) since the last cycle
Inputs: the hit's row(s) in /home/claude/v2/data/metrics.csv plus 3 recent non-hits of the same lane, the video
files (remake/<cycle>/<ep>/out/), the RV doc entry for what each video was testing.
Prompt core: "Compare this hit with the 3 non-hits. Using rates (3-s hold, avg watch, shares/1k, follows/1k,
slot, platform) and the first 3 s of each video at 6 fps, say what most likely made the difference (≤3
causes, each with the numbers/frames that support it, and 'not enough data' where true). Then design a FOLLOW-UP
while the audience is warm: (1) a part 2 or close relative topic, (2) its first-second image + hook line, (3) a
send line naming a relationship, (4) which platform and slot, (5) what to keep identical so the comparison is
clean." Output ≤400 words → RV doc "Autopsy" section; the follow-up goes on the next cycle's build list.

## B. Comment Miner — trigger: any post with ≥20 comments since the last cycle
Inputs: comments read in Meta Business Suite (Claude in Chrome, owner already signed in; never sign in or enter
credentials — if a sign-in is asked, stop), TikTok/YouTube comments where visible without signing in.
Prompt core: "Group the comments into: questions, 'do X next' requests, arguments/disbelief ('that's fake'),
personal stories ('I had this'), and tags/sends (@mentions). Count each group. From them give: (1) up to 3 topic
ideas with the comment evidence, (2) the exact wording people use for the thing (for hooks/captions/search),
(3) one pinned-comment DRAFT per post that invites more replies (a yes/no or 'tag the person who…'), (4) any
comment that needs the owner's attention (complaints, medical worries, abuse)." Output ≤400 words → RV doc.
Replies/pins are posted only after the owner approves the drafts.

## Review
After cycle 9: keep each only if it produced at least one follow-up/topic that beat the baseline.
