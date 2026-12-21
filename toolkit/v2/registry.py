#!/usr/bin/env python3
"""Prompt + credit registry for Sounds Fake (V2 Phase 1).

Every paid generation gets one row, so each cycle can see what it cost, what was
wasted, which prompts got blocked, and which prompt wording worked.

usage:
  registry.py add <cycle> <video> <kind> <model> <credits> <outcome> "<prompt>" [note]
      kind     image | video | voice | sfx | edit
      outcome  used | rejected | blocked | unused
      (blocked generations are not charged: log credits 0)
  registry.py balance <used> <limit> [reset_date]     # snapshot from account_get_usage
  registry.py summary [--cycle N]                     # spend, waste %, blocked prompts
  registry.py blocked                                 # every blocked prompt, to avoid repeats
"""
import csv, os, sys, datetime as dt

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
LOG = os.path.join(D, 'credits.csv')
BAL = os.path.join(D, 'balance.csv')
F = ['when', 'cycle', 'video', 'kind', 'model', 'credits', 'outcome', 'prompt', 'note']
KINDS = {'image', 'video', 'voice', 'sfx', 'edit'}
OUTS = {'used', 'rejected', 'blocked', 'unused'}


def rows():
    if not os.path.exists(LOG):
        return []
    return list(csv.DictReader(open(LOG, newline='', encoding='utf-8')))


def add(a):
    if len(a) < 7:
        sys.exit(__doc__)
    cyc, vid, kind, model, cr, out, prompt = a[:7]
    note = a[7] if len(a) > 7 else ''
    if kind not in KINDS or out not in OUTS:
        sys.exit(f'kind must be {sorted(KINDS)}, outcome {sorted(OUTS)}')
    cr = float(cr)
    if out == 'blocked' and cr:
        print('note: blocked generations are not charged; logging 0')
        cr = 0.0
    new = not os.path.exists(LOG)
    os.makedirs(D, exist_ok=True)
    with open(LOG, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, F)
        if new:
            w.writeheader()
        w.writerow(dict(when=dt.datetime.now().strftime('%Y-%m-%d %H:%M'), cycle=cyc, video=vid, kind=kind,
                        model=model, credits=f'{cr:.0f}', outcome=out, prompt=prompt, note=note))
    print('logged', vid, kind, out, int(cr))


def balance(a):
    used, limit = int(a[0]), int(a[1])
    reset = a[2] if len(a) > 2 else ''
    new = not os.path.exists(BAL)
    with open(BAL, 'a', newline='') as f:
        w = csv.writer(f)
        if new:
            w.writerow(['when', 'used', 'limit', 'left', 'reset'])
        w.writerow([dt.datetime.now().strftime('%Y-%m-%d %H:%M'), used, limit, limit - used, reset])
    print(f'left {limit - used:,} of {limit:,}')


def summary(a):
    R = rows()
    if '--cycle' in a:
        c = a[a.index('--cycle') + 1]
        R = [r for r in R if r['cycle'] == c]
    if not R:
        print('no rows'); return
    tot = sum(float(r['credits']) for r in R)
    waste = sum(float(r['credits']) for r in R if r['outcome'] in ('rejected', 'unused'))
    print(f'{len(R)} generations, {tot:,.0f} credits, wasted {waste:,.0f} ({100 * waste / tot if tot else 0:.0f}%)')
    by = {}
    for r in R:
        k = (r['video'])
        by.setdefault(k, [0, 0, 0])
        by[k][0] += float(r['credits']); by[k][1] += 1
        by[k][2] += r['outcome'] in ('rejected', 'blocked', 'unused')
    for k, (c, n, bad) in sorted(by.items()):
        print(f'  {k:10s} {c:8,.0f} credits  {n} gens  {bad} not used/blocked')
    if os.path.exists(BAL):
        last = list(csv.DictReader(open(BAL)))[-1]
        print(f"balance {last['when']}: {int(last['left']):,} left of {int(last['limit']):,} (reset {last['reset']})")


def blocked(_):
    for r in rows():
        if r['outcome'] == 'blocked':
            print(f"{r['when']} {r['video']} {r['model']}: {r['prompt'][:160]}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    {'add': add, 'balance': balance, 'summary': summary, 'blocked': blocked}.get(sys.argv[1], lambda a: sys.exit(__doc__))(sys.argv[2:])
