import json, math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep13/assets/'
OUT = '/home/claude/remake/ep13/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 90, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={79: 0.32})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
END_SPEECH = W2[89]['end']
DUR = END_SPEECH + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW
RED, BLUE, GREEN, GREY = (220, 45, 45), (40, 105, 230), (30, 150, 70), (40, 40, 40)


def pill(text, bg=YEL, fg=(0, 0, 0), size=58, arrow=False):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850, arrow=arrow)


# ---------- scoreboard ----------
class Board:
    """Dark scoreboard: [TEAM A  n] - [n  TEAM B]. score(t) -> (a, b). Optional 'bump' when the score changes."""
    def __init__(self, t0, t1, y, left, right, score, title=None, scale=1.0, x=E.W / 2):
        self.t0, self.t1, self.y, self.x = t0, t1, y, x
        self.left, self.right, self.score, self.title, self.k = left, right, score, title, scale
        self.cache = {}
        self.last, self.changed = None, -9

    def img(self, a, b):
        key = (a, b)
        if key in self.cache:
            return self.cache[key]
        k = self.k
        fn = E.font(E.F_MONT, int(44 * k), 850)
        fs = E.font(E.F_ANTON, int(118 * k))
        ft = E.font(E.F_MONT, int(30 * k), 800)
        (ln, lc), (rn, rc) = self.left, self.right
        chip_w = int(max(fn.getlength(ln), fn.getlength(rn)) + 50 * k)
        num_w = int(fs.getlength('888') + 20 * k)
        dash_w = int(60 * k)
        h = int(150 * k)
        th = int(46 * k) if self.title else 0
        w = 2 * chip_w + 2 * num_w + dash_w + int(40 * k)
        im = Image.new('RGBA', (w, h + th), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if self.title:
            tw = ft.getlength(self.title)
            d.rounded_rectangle(((w - tw) / 2 - 18 * k, 0, (w + tw) / 2 + 18 * k, th + 10 * k), radius=int(12 * k), fill=(*YEL, 255))
            d.text((w / 2, th / 2 + 2 * k), self.title, font=ft, fill=(0, 0, 0), anchor='mm')
        y0 = th
        d.rounded_rectangle((0, y0, w - 1, y0 + h - 1), radius=int(26 * k), fill=(12, 12, 14, 235), outline=(255, 255, 255, 60), width=max(2, int(3 * k)))
        pad = int(20 * k)
        # left chip
        d.rounded_rectangle((pad, y0 + pad, pad + chip_w, y0 + h - pad), radius=int(16 * k), fill=(*lc, 255))
        d.text((pad + chip_w / 2, y0 + h / 2), ln, font=fn, fill=(255, 255, 255), anchor='mm')
        mid0, mid1 = pad + chip_w, pad + chip_w + 2 * num_w + dash_w
        la, lb = fs.getlength(str(a)), fs.getlength(str(b))
        gap = 18 * k
        dw = fs.getlength('–')
        tot = la + lb + dw + 2 * gap
        cx0 = (mid0 + mid1) / 2 - tot / 2
        cy = y0 + h / 2 + 4 * k
        d.text((cx0, cy), str(a), font=fs, fill=(255, 255, 255), anchor='lm')
        d.text((cx0 + la + gap, cy - 2 * k), '–', font=fs, fill=(200, 200, 200), anchor='lm')
        d.text((cx0 + la + gap + dw + gap, cy), str(b), font=fs, fill=(255, 255, 255), anchor='lm')
        x = mid1
        d.rounded_rectangle((x, y0 + pad, x + chip_w, y0 + h - pad), radius=int(16 * k), fill=(*rc, 255))
        d.text((x + chip_w / 2, y0 + h / 2), rn, font=fn, fill=(255, 255, 255), anchor='mm')
        self.cache[key] = im
        return im

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        sc = self.score(t)
        if sc != self.last:
            if self.last is not None:
                self.changed = t
            self.last = sc
        im = self.img(*sc)
        dt = t - self.t0
        s = 1.0
        if dt < 0.12:
            s = 0.8 + 0.2 * E.ease(dt / 0.12)
        bump = t - self.changed
        if 0 <= bump < 0.12:
            s *= 1 + 0.06 * (1 - bump / 0.12)
        if s != 1.0:
            im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(self.x - im.width / 2), int(self.y - im.height / 2)))


class Stamp:
    """Rubber-stamp text that slams in with a slight rotation."""
    def __init__(self, t0, t1, x, y, lines, col=RED, size=120, rot=-8):
        self.t0, self.t1, self.x, self.y = t0, t1, x, y
        f = E.font(E.F_ANTON, size)
        lh = int(size * 1.08)
        w = int(max(f.getlength(l) for l in lines) + size * 0.7)
        h = lh * len(lines) + int(size * 0.45)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((6, 6, w - 7, h - 7), radius=18, fill=(255, 255, 255, 215), outline=(*col, 255), width=12)
        for i, l in enumerate(lines):
            d.text((w / 2, int(size * 0.22) + lh * i + lh / 2), l, font=f, fill=(*col, 255), anchor='mm')
        self.img = im.rotate(rot, expand=True, resample=Image.BICUBIC)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        s = 1.0 if dt >= 0.14 else 1.6 - 0.6 * E.ease(dt / 0.14)
        im = self.img if s == 1.0 else self.img.resize((int(self.img.width * s), int(self.img.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(self.x - im.width / 2), int(self.y - im.height / 2)))


class Arrow:
    """Thick yellow arrow that draws itself from p0 to p1 (quadratic bend via ctrl)."""
    def __init__(self, t0, t1, p0, ctrl, p1, grow=0.3):
        self.t0, self.t1, self.p0, self.c, self.p1, self.grow = t0, t1, p0, ctrl, p1, grow

    def pt(self, u):
        (x0, y0), (cx, cy), (x1, y1) = self.p0, self.c, self.p1
        return ((1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y1)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u1 = min(1.0, (t - self.t0) / self.grow)
        pts = [self.pt(u1 * i / 30) for i in range(31)]
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.line(pts, fill=(0, 0, 0, 255), width=34, joint='curve')
        d.line(pts, fill=(*YEL, 255), width=20, joint='curve')
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        ang = math.atan2(yb - ya, xb - xa)
        head = [(xb + 46 * math.cos(ang), yb + 46 * math.sin(ang)),
                (xb + 40 * math.cos(ang + 2.4), yb + 40 * math.sin(ang + 2.4)),
                (xb + 40 * math.cos(ang - 2.4), yb + 40 * math.sin(ang - 2.4))]
        d.polygon(head, fill=(*YEL, 255), outline=(0, 0, 0, 255), width=6)
        canvas.alpha_composite(L)


# ---------- shots ----------
V1 = A + 'v1_goal.mp4'; V2 = A + 'v2_kickoff.mp4'; V3 = A + 'v3_coach.mp4'
V1_IN, V1_OUT = float(os.environ.get('V1_IN', '0')), float(os.environ.get('V1_OUT', '4.6'))
V2_IN, V2_OUT = float(os.environ.get('V2_IN', '0.5')), float(os.environ.get('V2_OUT', '4.3'))
V3_IN, V3_OUT = float(os.environ.get('V3_IN', '0.5')), float(os.environ.get('V3_OUT', '4.3'))
shots = [
    E.ClipShot(V1, 0.0, 1.0, src_in=0.0, src_out=0.95, punch=False),                                    # hook: ball goes past the red keeper
    E.ClipShot(V1, 1.0, S(13), src_in=1.3, src_out=5.0, punch=False),                                   # (skip the AI double-ball frames ~1.0-1.25 s)
    E.StillShot(A + 'i4.png', S(13), S(27), s0=1.0, s1=1.1, c0=(0.5, 0.5), c1=(0.45, 0.42)),             # previous match penalty
    E.StillShot(A + 'i2.png', S(27), S(39), s0=1.08, s1=1.0, c0=(0.5, 0.45), c1=(0.5, 0.5)),             # the protest: kick-off
    E.ClipShot(V2, S(39), S(49), src_in=V2_IN, src_out=V2_OUT, punch=False),                             # kick-off, backwards
    E.StillShot(A + 'i5.png', S(49), S(62), s0=1.0, s1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.36)),             # opposition bored
    E.StillShot(A + 'i1.png', S(62), S(68), s0=1.12, s1=1.0, c0=(0.5, 0.4), c1=(0.5, 0.5)),             # 149-0
    E.ClipShot(V3, S(68), S(79), src_in=V3_IN, src_out=V3_OUT, punch=False),                             # coach banned
    E.StillShot(A + 'i1.png', S(79), DUR + 0.1, s0=1.0, s1=1.1, c0=(0.5, 0.5), c1=(0.6, 0.55)),          # finding the net
]

E.GLUE |= {('own', 'goals.'), ('on', 'purpose.'), ('own', 'net.'), ('three', 'years.'), ('the', 'net.'), ('to', 'nil.')}
emph = {'forty-nine', 'own', 'goals.', 'purpose.', 'penalty', 'protest', 'net.', 'again.', 'nil.', 'banned', 'years.', 'ridiculous'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)


def count(t):
    """Escalation counter: own goals 1, 2, 3 on the words, then a racing climb that lands on 149 at 'forty-nine'."""
    if t < S(46): return (1, 0)
    if t < S(48): return (2, 0)
    if t < S(55): return (3, 0)
    t0, t1 = S(55), S(65)
    if t >= t1: return (149, 0)
    u = (t - t0) / (t1 - t0)
    return (3 + int(146 * u ** 1.6), 0)


ADEMA, SOE, DSA = ('ADEMA', BLUE), ('SOE', RED), ('DSA', GREEN)
BOARD_Y = 420
ovs[:0] = [
    # hook board: final score straight away
    Board(0.15, S(13), BOARD_Y, ADEMA, SOE, lambda t: (149, 0), title='ALL OWN GOALS', scale=0.85, x=470),
    # previous match: 2-1 then the late penalty makes it 2-2
    Board(S(14), S(27), BOARD_Y, SOE, DSA, lambda t: (2, 1) if t < S(23) else (2, 2), title='PREVIOUS MATCH'),
    # the own goals start
    Board(S(44), S(62), BOARD_Y, ADEMA, SOE, count),
    Board(S(62), S(68), 800, ADEMA, SOE, lambda t: (149, 0), title='FULL TIME', scale=1.15),
    Arrow(S(40), S(49), (540, 1150), (540, 1150), (540, 1180), grow=0.01),
    Stamp(S(75), S(79), 540, 780, ['3-YEAR', 'BAN'], size=130),
]
ovs = [o for o in ovs if not isinstance(o, Arrow)]  # placeholder arrow removed; see pills below
ovs += [
    O(pill('149 OWN GOALS', bg=RED, fg=(255, 255, 255)), 0.25, S(10) - 0.03, 1460),
    O(pill('ON PURPOSE'), S(10), S(13) - 0.03, 1460),
    O(E.label_img('MADAGASCAR · 2002', size=44), S(13), S(17), 1460),
    O(pill('LATE PENALTY', bg=RED, fg=(255, 255, 255)), S(17), S(27) - 0.03, 1460),
    O(pill('THE PROTEST'), S(32), S(39) - 0.03, 1460),
    O(pill('INTO HIS OWN NET', bg=RED, fg=(255, 255, 255), arrow=True), S(40), S(49) - 0.03, 1460),
    O(pill('ADEMA: BARELY MOVED', bg=BLUE, fg=(255, 255, 255)), S(50), S(62) - 0.03, 1460),
    O(pill('BACKFIRED', bg=GREY, fg=(255, 255, 255)), S(70), S(75) - 0.03, 1460),
]
EP = int(os.environ.get('EP', '13'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), S(17), S(27) - 0.03, E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
rec = E.pill_img('HISTORICAL RECONSTRUCTION', size=26, fg=(255, 255, 255), bg=(0, 0, 0, 170), pad=(16, 8), weight=750)
ovs.append(E.Overlay(rec, 0.25, DUR + 1, E.W - 50 - rec.width / 2, 250, pop=False, fade=0))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(81), DUR + 1, E.W / 2, 1650, pop=True, fade=0.1))
card = E.source_card(['Madagascar, 31 Oct 2002 · AS Adema 149–0 SOE', 'Guinness World Records · The Guardian'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(81), DUR + 1, E.W / 2, 1460, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'crowd.mp3', 0.0, -20.0),
    (A + 'net.mp3', float(os.environ.get('NET1', '0.75')), -8.0),
    (A + 'whistle.mp3', S(16), -12.0),
    (A + 'crowd.mp3', S(27), -21.0),
    (A + 'whistle.mp3', S(39) - 0.05, -12.0),
    (A + 'net.mp3', Se(44) - 0.25, -9.0),
    (A + 'net.mp3', Se(46) - 0.25, -10.0),
    (A + 'net.mp3', Se(48) - 0.25, -10.0),
    (A + 'crowd.mp3', S(55), -22.0),
    (A + 'whistle.mp3', S(66), -13.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.8, 2.0, S(15), S(24), S(30), S(40), S(44), S(47), S(52), S(58), S(63), S(66), S(70), S(76), S(80), S(84), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
