#!/usr/bin/env python3
"""Sounds Fake pre-publish rule check (V2, advisory).

Usage:
  python3 check_post.py schedule.json            # a getScheduledPosts export ({"data":[...]})
  python3 check_post.py post.json --single        # one createScheduledPost "info" payload (+ "date")
Prints PASS/FAIL per post with reasons. Exit code 1 if any FAIL.
Read-only: never calls Metricool, never changes anything.
"""
import json, re, sys
from collections import Counter
from datetime import datetime

SLOTS = {  # (weekday_ok_times, weekend_ok_times)
    'facebook': ({'06:30'}, {'05:50', '09:30'}),     # 09:30 = weekend second-reel test (cycle 7)
    'instagram': ({'16:00', '21:00'}, {'16:00', '21:00'}),  # 21:00 = H20 timing test
    'youtube': ({'16:00'}, {'16:00'}),
    'tiktok': ({'19:30'}, {'19:30'}),
}
BANNED_TAGS = {'#fyp', '#foryou', '#soundsfake'}
EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF]')


def hashtags(text):
    return re.findall(r'#\w+', text or '')


def check(p):
    errs, warns = [], []
    nets = [x['network'] for x in p.get('providers', [])]
    if len(nets) != 1:
        errs.append(f'expected one network per post, got {nets}')
    net = nets[0] if nets else '?'
    text = p.get('text') or ''
    dt = datetime.fromisoformat(p['publicationDate']['dateTime'])
    hhmm = dt.strftime('%H:%M')
    wk, we = SLOTS.get(net, (set(), set()))
    if hhmm not in (we if dt.weekday() >= 5 else wk):
        errs.append(f'slot {hhmm} on {dt:%a} not allowed for {net}')
    if p.get('timezone', p['publicationDate'].get('timezone')) != 'Europe/London':
        errs.append('timezone is not Europe/London')
    if not p.get('media'):
        errs.append('no media')
    if p.get('draft'):
        warns.append('post is a draft (will not publish)')
    if not (p.get('firstCommentText') or '').strip():
        warns.append('no first comment')
    tags = hashtags(text)
    low = {t.lower() for t in tags}
    if net in ('instagram', 'tiktok'):
        if len(tags) != 4:
            errs.append(f'{len(tags)} hashtags (must be exactly 4)')
        if '#weird' not in low:
            errs.append('#weird missing')
    if low & BANNED_TAGS:
        errs.append(f'banned hashtag {sorted(low & BANNED_TAGS)}')
    if net == 'instagram':
        ig = p.get('instagramData') or {}
        if ig.get('type') != 'REEL':
            errs.append(f"instagram type {ig.get('type')} (must be REEL)")
        if ig.get('isAiGenerated') is not True:
            errs.append('instagram AI label off')
    if net == 'tiktok':
        tt = p.get('tiktokData') or {}
        if tt.get('isAigc') is not True:
            errs.append('tiktok AI label off')
        if not tt.get('title'):
            errs.append('tiktok title missing')
    if net == 'facebook':
        fb = p.get('facebookData') or {}
        n = len(text)
        if not 120 <= n <= 190:
            errs.append(f'facebook caption {n} chars (must be 120-190)')
        if 'AI reconstruction.' not in text:
            errs.append('facebook caption lacks "AI reconstruction."')
        if fb.get('type') != 'REEL':
            errs.append(f"facebook type {fb.get('type')} (must be REEL)")
        if not fb.get('title'):
            warns.append('facebook title missing')
        if re.search(r'\b(like|share) if\b', text, re.I):
            errs.append('engagement bait ("like/share if")')
        warns.append('XMP AI tag cannot be checked from Metricool; confirm the uploaded file was the _fb XMP copy')
    if net == 'youtube':
        yt = p.get('youtubeData') or {}
        title = yt.get('title') or ''
        if not re.search(r' \| YT\d+$', title):
            errs.append('youtube title must end " | YT<N>"')
        if EMOJI.search(title):
            errs.append('emoji in youtube title')
        if yt.get('type') != 'short':
            errs.append('youtube type must be short')
        if yt.get('madeForKids') is not False:
            errs.append('madeForKids must be false')
        if yt.get('isAiGeneratedContent') is not True:
            errs.append('youtube AI disclosure off')
        if yt.get('privacy') != 'public':
            errs.append(f"youtube privacy {yt.get('privacy')}")
        after = text.split('#shorts', 1)[1] if '#shorts' in text else ''
        if '#shorts' not in text:
            errs.append('#shorts missing')
        elif len(hashtags(after)) != 3:
            warns.append(f'{len(hashtags(after))} hashtags after #shorts (rule: 3)')
        ntags = len(yt.get('tags') or [])
        if not 8 <= ntags <= 10:
            warns.append(f'{ntags} youtube tags (rule: 8-10)')
        if re.search(r'\b(kill|dead|death|blood|gore|eaten alive)\b', title, re.I):
            errs.append('violent word in youtube title')
    return net, dt, errs, warns


def main():
    data = json.load(open(sys.argv[1]))
    posts = [data] if '--single' in sys.argv else data['data']
    fails = 0
    tt_days = Counter()
    rows = []
    for p in posts:
        net, dt, errs, warns = check(p)
        if net == 'tiktok':
            tt_days[dt.date()] += 1
        rows.append((dt, net, p, errs, warns))
    for d, n in tt_days.items():
        if n > 1:
            for r in rows:
                if r[1] == 'tiktok' and r[0].date() == d:
                    r[3].append(f'{n} TikTok posts on {d} (max 1)')
    for dt, net, p, errs, warns in sorted(rows, key=lambda r: r[0]):
        label = ((p.get('youtubeData') or {}).get('title') or (p.get('facebookData') or {}).get('title')
                 or (p.get('tiktokData') or {}).get('title') or (p.get('text') or '')[:50]).replace('\n', ' ')
        status = 'FAIL' if errs else 'PASS'
        fails += bool(errs)
        print(f'{status} {dt:%a %d %b %H:%M} {net:9} id={p.get("id")} {label[:60]}')
        for e in errs:
            print('   ERROR:', e)
        for w in warns:
            if not w.startswith('XMP'):
                print('   warn :', w)
    print(f'\n{len(rows)} posts checked, {fails} FAIL. Facebook XMP tag must be confirmed at upload (not visible in Metricool).')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
