#!/usr/bin/env python3
"""Sounds Fake performance dataset (V2, advisory, read-only).

Adds one snapshot of platform exports to data/metrics.csv (long format, one row per post per snapshot),
with the post's age at pull time, a fixed-window tag and per-1,000-view rates. Then prints a
"vs baseline" scorecard.

Usage:
  python3 metrics.py add-bs  <business_suite.csv> "<YYYY-MM-DD HH:MM>"   # Meta Business Suite export (FB + IG)
  python3 metrics.py add-yt  <youtube_studio.csv> "<YYYY-MM-DD HH:MM>"   # YouTube Studio content list
  python3 metrics.py scorecard [--since YYYY-MM-DD]                     # latest value per post vs baseline
Windows (judge tests here): IG 24 h, YT 48 h, FB 72 h and 7 d, TT 72 h (±25% tolerance).
"""
import csv, os, sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data', 'metrics.csv')
FIELDS = ['snapshot', 'platform', 'title', 'published', 'age_h', 'window', 'views', 'viewers', 'reach',
          'reactions', 'comments', 'shares', 'saves', 'follows', 'views_3s', 'avg_play_s',
          'shares_per_1k', 'saves_per_1k', 'follows_per_1k', 'pct_3s']
WINDOWS = {'instagram': [24], 'youtube': [48], 'facebook': [72, 168], 'tiktok': [72]}
BASELINE = {  # from claude/V2-baseline-21dec.md (21 Dec 2026 19:00)
    'facebook_hit_rate': 6 / 38, 'facebook_hit_shares_per_1k': (0.05, 0.25), 'facebook_hit_pct_3s': (46, 54),
    'instagram_5k_rate': 5 / 26, 'instagram_hit_shares_per_1k': (0.0, 0.13),
}


def num(x):
    try:
        return float(str(x).replace(',', '').strip())
    except ValueError:
        return None


def secs(x):
    x = (x or '').strip()
    return num(x[:-1]) if x.endswith('s') and x[:-1].replace('.', '').isdigit() else None


def window(platform, age):
    for w in WINDOWS.get(platform, []):
        if abs(age - w) <= 0.25 * w:
            return f'{w}h'
    return 'other'


def rate(a, v):
    return round(1000 * a / v, 3) if a is not None and v else ''


def read_rows(path):
    with open(path) as f:
        return list(csv.DictReader(l for l in f if not l.startswith('#')))


def write(rows):
    new = not os.path.exists(DATA)
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    with open(DATA, 'a', newline='') as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        w.writerows(rows)
    print(f'added {len(rows)} rows to {os.path.relpath(DATA)}')


def add_bs(path, snap):
    s = datetime.strptime(snap, '%Y-%m-%d %H:%M')
    out = []
    for r in read_rows(path):
        if r['type'] not in ('Reel', 'Video'):
            continue
        pub = datetime.strptime(f"{r['published']} {s.year}", '%a %b %d %I:%M%p %Y')
        if pub > s:  # a December pull that sees last year's posts
            pub = pub.replace(year=s.year - 1)
        age = (s - pub).total_seconds() / 3600
        v = num(r['views'])
        out.append({'snapshot': snap, 'platform': r['platform'], 'title': r['title'],
                    'published': pub.strftime('%Y-%m-%d %H:%M'), 'age_h': round(age, 1),
                    'window': window(r['platform'], age), 'views': v, 'viewers': num(r['viewers']),
                    'reach': num(r['reach']), 'reactions': num(r['reactions']), 'comments': num(r['comments']),
                    'shares': num(r['shares']), 'saves': num(r['saves']), 'follows': num(r['follows']),
                    'views_3s': num(r['views_3s']), 'avg_play_s': secs(r['avg_play']),
                    'shares_per_1k': rate(num(r['shares']), v), 'saves_per_1k': rate(num(r['saves']), v),
                    'follows_per_1k': rate(num(r['follows']), v),
                    'pct_3s': round(100 * num(r['views_3s']) / v, 1) if num(r['views_3s']) and v else ''})
    write(out)


def add_yt(path, snap):
    s = datetime.strptime(snap, '%Y-%m-%d %H:%M')
    out = []
    for r in read_rows(path):
        pub = datetime.strptime(r['date'] + ' 16:00', '%Y-%m-%d %H:%M')
        age = (s - pub).total_seconds() / 3600
        out.append({'snapshot': snap, 'platform': 'youtube', 'title': r['title'],
                    'published': pub.strftime('%Y-%m-%d %H:%M'), 'age_h': round(age, 1),
                    'window': window('youtube', age), 'views': num(r['views'])})
    write(out)


def scorecard(since=None):
    rows = read_rows(DATA)
    latest = {}
    for r in rows:
        if since and r['published'] < since:
            continue
        k = (r['platform'], r['title'])
        if k not in latest or r['snapshot'] > latest[k]['snapshot']:
            latest[k] = r
    print(f"# vs baseline scorecard ({len(latest)} posts{' since ' + since if since else ''})")
    for plat, hit in (('facebook', 10000), ('instagram', 5000)):
        ps = [r for (p, _), r in latest.items() if p == plat]
        if not ps:
            continue
        hits = [r for r in ps if num(r['views']) and num(r['views']) >= hit]
        print(f"\n## {plat}: {len(ps)} reels, {len(hits)} at ≥{hit:,} views ({100 * len(hits) / len(ps):.0f}%; "
              f"baseline {100 * BASELINE[plat + ('_hit_rate' if plat == 'facebook' else '_5k_rate')]:.0f}%)")
        for r in sorted(ps, key=lambda r: r['published']):
            print(f"- {r['published'][:10]} {r['title'][:48]:48} views {int(num(r['views']) or 0):>7,} "
                  f"age {float(r['age_h']):>6.0f} h [{r['window']}] shares/1k {r['shares_per_1k'] or '-'} "
                  f"follows/1k {r['follows_per_1k'] or '-'} 3s% {r['pct_3s'] or '-'}")
    print('\nBaseline ranges: FB hit shares/1k 0.05–0.25, 3-s views 46–54%; IG hit shares/1k 0–0.13.')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'add-bs':
        add_bs(sys.argv[2], sys.argv[3])
    elif cmd == 'add-yt':
        add_yt(sys.argv[2], sys.argv[3])
    elif cmd == 'scorecard':
        scorecard(sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == '--since' else None)
    else:
        print(__doc__)
