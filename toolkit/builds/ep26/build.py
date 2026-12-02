"""Ep 26: She Pulled 14 Live Worms Out of Her Own Eye (for Thu 3 Dec 2026).

0      - S(8)   Clip A: worm slithering out across the eye (ring at 1.0 s). Fallback: E0 still with push.
S(8)   - S(11)  Clip A punch-in + tally 1 -> 14.
S(11)  - S(21)  E1 clean eye -> E0 at "eyelash": the "eyelash" is the worm. OREGON, 2016.
S(21)  - S(28)  Clip C: worm wriggling on the fingertip ("She pulled it out. It was moving.").
S(28)  - S(33)  Clip D: cow eye with worms. CATTLE EYE WORM.
S(33)  - S(40)  E0 push to the worm: FIRST HUMAN CASE EVER.
S(40)  - S(47)  Clip B: the fly lands and drinks tears.
S(47)  - S(55)  Clip C again, tighter: treatment = pull them out, ALIVE.
S(55)  - S(59)  E0 with 20 DAYS / 14 WORMS tally.
S(59)  - end    E0 -> E1 crossfade: clear eye. Payoff last.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep26/assets/'
OUT = '/home/claude/remake/ep26/out/'
EP = int(os.environ.get('EP', '26'))
FR = OUT + 'frames'
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL, RED, WHITE, GREEN = E.YELLOW, (226, 38, 38), (255, 255, 255), (34, 170, 80)

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 65, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={55: 0.2, 59: 0.3})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(64) + 0.6
print('dur', round(DUR, 2))
for i in (8, 11, 17, 21, 25, 28, 33, 40, 47, 50, 54, 55, 57, 59, 64):
    print(i, W2[i]['text'], round(S(i), 2))


def fit(path):
    return Image.open(path).convert('RGB').resize((E.W, E.H), Image.LANCZOS)


class ZoomClip(E.ClipShot):
    """ClipShot whose zoom centre moves from c0 to c1 (fractions of the frame)."""
    def __init__(self, *a, c0=(0.5, 0.5), c1=(0.5, 0.5), **k):
        super().__init__(*a, **k)
        self.c0, self.c1 = c0, c1

    def frame(self, t):
        if self.proc is None:
            self._open()
        want = int((t - self.t0) * E.FPS + 1e-6)
        while self.count <= want:
            buf = self.proc.stdout.read(E.W * E.H * 3)
            if len(buf) < E.W * E.H * 3:
                break
            self.last = Image.frombuffer('RGB', (E.W, E.H), buf, 'raw', 'RGB', 0, 1)
            self.count += 1
        u = E.ease((t - self.t0) / max(1e-6, self.t1 - self.t0))
        z = self.zoom + (self.zoom_end - self.zoom) * u
        if self.punch and t - self.t0 < 0.16:
            z *= 1.0 + 0.05 * (1 - (t - self.t0) / 0.16) ** 2
        cx = (self.c0[0] + (self.c1[0] - self.c0[0]) * u) * E.W
        cy = (self.c0[1] + (self.c1[1] - self.c0[1]) * u) * E.H
        vw, vh = E.W / z, E.H / z
        x0 = min(max(cx - vw / 2, 0), E.W - vw); y0 = min(max(cy - vh / 2, 0), E.H - vh)
        self.box = (x0, y0, x0 + vw, y0 + vh)
        return self.last.resize((E.W, E.H), Image.BILINEAR, box=self.box)

    def map(self, px, py):
        x0, y0, x1, y1 = self.box
        return (px * E.W - x0) / (x1 - x0) * E.W, (py * E.H - y0) / (y1 - y0) * E.H, E.W / (x1 - x0)


class Xfade:
    """Pixel-aligned stills crossfading at tb, with a slow push from k0 to k1 toward ctr."""
    def __init__(self, t0, t1, a, b, tb, fade=0.5, k0=1.0, k1=1.08, ctr=(0.5, 0.5), c0=(0.5, 0.5)):
        self.t0, self.t1, self.tb, self.fade, self.k0, self.k1, self.ctr, self.c0 = t0, t1, tb, fade, k0, k1, ctr, c0
        self.a = fit(A + a); self.b = fit(A + b) if b else None
        if self.b is not None and self.b.size != self.a.size:
            self.b = self.b.resize(self.a.size)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        img = self.a
        if self.b is not None and t >= self.tb:
            img = Image.blend(self.a, self.b, E.ease(min(1, (t - self.tb) / self.fade)))
        u = E.ease((t - self.t0) / (self.t1 - self.t0))
        k = self.k0 + (self.k1 - self.k0) * u
        if t - self.t0 < 0.16:
            k *= 1.0 + 0.05 * (1 - (t - self.t0) / 0.16) ** 2
        cx = E.W * (self.c0[0] + (self.ctr[0] - self.c0[0]) * u); cy = E.H * (self.c0[1] + (self.ctr[1] - self.c0[1]) * u)
        hw, hh = E.W / 2 / k, E.H / 2 / k
        cx = min(max(cx, hw), E.W - hw); cy = min(max(cy, hh), E.H - hh)
        self.box = (cx - hw, cy - hh, cx + hw, cy + hh)
        canvas.paste(img.resize((E.W, E.H), Image.BILINEAR, box=self.box).convert('RGBA'), (0, 0))

    def map(self, px, py):
        x0, y0, x1, y1 = self.box
        return (px * E.W - x0) / (x1 - x0) * E.W, (py * E.H - y0) / (y1 - y0) * E.H, E.W / (x1 - x0)


class Ring:
    def __init__(self, t0, t1, shot, px, py, r, col=YEL):
        self.t0, self.t1, self.shot, self.px, self.py, self.r, self.col = t0, t1, shot, px, py, r, col

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1) or not hasattr(self.shot, 'box'):
            return
        u = E.ease(min(1.0, (t - self.t0) / 0.35))
        x, y, s = self.shot.map(self.px, self.py)
        r = self.r * s
        ImageDraw.Draw(canvas).arc([x - r, y - r, x + r, y + r], -90, -90 + 360 * u, fill=self.col, width=12)


class Tally:
    """Big counter: prefix + number rolling from n0 to n1 over roll seconds, with a suffix."""
    def __init__(self, t0, t1, n0, n1, roll, y, suffix='', col=YEL, size=170):
        self.t0, self.t1, self.n0, self.n1, self.roll, self.y, self.suffix, self.col = t0, t1, n0, n1, roll, y, suffix, col
        self.f = E.font(E.F_MONT, size, 900); self.fs = E.font(E.F_MONT, 64, 900)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        d = ImageDraw.Draw(canvas)
        n = int(round(self.n0 + (self.n1 - self.n0) * min(1, (t - self.t0) / self.roll)))
        txt = str(n)
        w = self.f.getlength(txt); ws = self.fs.getlength(self.suffix)
        tot = w + 24 + ws
        x = (E.W - tot) / 2
        d.rounded_rectangle((x - 40, self.y - 10, x + tot + 40, self.y + 205), radius=34, fill=(10, 10, 20, 205))
        d.text((x, self.y), txt, font=self.f, fill=self.col, stroke_width=4, stroke_fill=(0, 0, 0))
        d.text((x + w + 24, self.y + 95), self.suffix, font=self.fs, fill=WHITE)


CA = A + 'cA.mp4' if os.path.exists(A + 'cA.mp4') else None
shots = []
if CA:
    clipA = ZoomClip(CA, 0.0, S(8), src_in=f('A_IN', '0.0'), src_out=f('A_OUT', '1.6'), zoom=1.75, zoom_end=1.5,
                     c0=(0.44, 0.42), c1=(0.46, 0.4), punch=False)
    shots += [clipA, E.StillShot(A + 'e0b.png', S(8), S(11), s0=1.0, s1=1.0, punch=False)]
    ring_shot, ring_xy = clipA, (f('RX', '0.42'), f('RY', '0.45'))
else:
    a0 = Xfade(0.0, S(8), 'e0b.png', None, 99, k0=1.25, k1=1.1, c0=(0.42, 0.42), ctr=(0.45, 0.4))
    a1 = Xfade(S(8), S(11), 'e0b.png', None, 99, k0=1.7, k1=1.9, c0=(0.42, 0.45), ctr=(0.42, 0.46))
    shots.append(E.StillShot(A + 'e0b.png', 0.0, S(11), s0=1.0, s1=1.0, punch=False))     # covered by Xfade
    ring_shot, ring_xy = a0, (0.45, 0.45)

shots.append(E.StillShot(A + 'e1.png', S(11), S(21), s0=1.0, s1=1.0, punch=False))         # covered by Xfade
clipC = ZoomClip(A + 'cC_small.mp4', S(21), S(28), src_in=0.0, src_out=4.0, zoom=1.15, zoom_end=1.35, c0=(0.45, 0.5), c1=(0.46, 0.47))
shots.append(clipC)
clipD = ZoomClip(A + 'cD.mp4', S(28), S(33), src_in=0.0, src_out=2.3, zoom=1.0, zoom_end=1.2, c0=(0.55, 0.38), c1=(0.62, 0.42))
shots.append(clipD)
shots.append(E.StillShot(A + 'e0b.png', S(33), S(40), s0=1.0, s1=1.0, punch=False))         # covered by Xfade
clipB = ZoomClip(A + 'cB.mp4', S(40), S(47), src_in=0.0, src_out=4.0, zoom=1.0, zoom_end=1.2, c0=(0.45, 0.35), c1=(0.4, 0.36))
shots.append(clipB)
clipC2 = ZoomClip(A + 'cC_small.mp4', S(47), S(55), src_in=0.0, src_out=4.0, zoom=1.5, zoom_end=1.7, c0=(0.47, 0.47), c1=(0.47, 0.45))
shots.append(clipC2)
shots.append(E.StillShot(A + 'e0b.png', S(55), DUR + 0.1, s0=1.0, s1=1.0, punch=False))     # covered by Xfade

ovs = []
if CA:
    ovs.append(Xfade(S(8), S(11), 'e0b.png', None, 99, k0=1.9, k1=2.1, c0=(0.44, 0.46), ctr=(0.44, 0.47)))
if not CA:
    ovs += [a0, a1]
eyelash = Xfade(S(11), S(21), 'e1.png', 'e0b.png', S(17), fade=0.35, k0=1.15, k1=1.45, c0=(0.5, 0.36), ctr=(0.42, 0.42))
first = Xfade(S(33), S(40), 'e0b.png', None, 99, k0=1.3, k1=1.6, c0=(0.45, 0.38), ctr=(0.42, 0.44))
tally = Xfade(S(55), S(59), 'e0b.png', None, 99, k0=1.0, k1=1.08, c0=(0.5, 0.4), ctr=(0.5, 0.38))
end = Xfade(S(59), DUR + 0.1, 'e0b.png', 'e1.png', S(61) - 0.1, fade=0.6, k0=1.0, k1=1.07, c0=(0.5, 0.38), ctr=(0.5, 0.36))
ovs += [eyelash, first, tally, end]

E.GLUE |= {('live', 'worms'), ('her', 'eye.'), ('twenty', 'sixteen,'), ('an', 'eyelash'), ('cow', 'eye'), ('eye', 'worms.'),
           ('drink', 'tears.'), ('doctors\'', 'plan?'), ('twenty', 'days.'), ('fourteen', 'worms.'), ('finally', 'clear.')}
emph = {'live', 'worms', 'fourteen', 'eyelash', 'moving.', 'cow', 'no', 'human', 'flies', 'tears.', 'alive.', 'twenty', 'days.',
        'worms.', 'clear.'}
caps = E.caption_overlays(W2, emph, y=1450)
caps[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
pill = lambda text, bg=YEL, fg=(0, 0, 0), size=58: E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)

ovs += caps
ovs += [
    O(pill('LIVE WORMS', bg=RED, fg=WHITE), 1.0, S(8) - 0.03, 300),
    Tally(S(8), S(11) - 0.03, 1, 14, 0.9, 240, suffix='WORMS'),
    O(E.label_img('OREGON, USA · 2016', size=52), S(11) + 0.1, S(17) - 0.03, 300),
    O(pill('"AN EYELASH"'), S(17), S(21) - 0.03, 300),
    O(pill('IT WAS MOVING', bg=RED, fg=WHITE), S(25), S(28) - 0.03, 300),
    O(pill('CATTLE EYE WORM'), S(28), S(33) - 0.03, 300),
    O(pill('FIRST HUMAN CASE EVER', bg=RED, fg=WHITE), S(33) + 0.1, S(40) - 0.03, 300),
    O(pill('FACE FLY · DRINKS TEARS', bg=(20, 20, 20), fg=YEL), S(41), S(47) - 0.03, 300),
    O(pill('TREATMENT: PULL THEM OUT'), S(48), S(54) - 0.03, 300),
    O(pill('ALIVE', bg=RED, fg=WHITE, size=80), S(54), S(55) - 0.03, 300),
    Tally(S(55), S(57) - 0.03, 20, 20, 0.01, 240, suffix='DAYS'),
    Tally(S(57), S(59) - 0.03, 14, 14, 0.01, 240, suffix='WORMS'),
    O(pill('ALL CLEAR', bg=GREEN, fg=WHITE), S(61), DUR + 1, 300),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1640, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 170, pop=True, fade=0.12))
card = E.source_card(['CDC case report · Am J Trop Med Hyg, 2018', 'RECONSTRUCTION · not real footage'], pill_text='TRUE CASE')
ovs.append(E.Overlay(card, S(59), DUR + 1, E.W / 2, 1620, pop=True, fade=0))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(61), DUR + 1, E.W / 2, 1790, pop=True, fade=0.1))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'sfx_wriggle.mp3', 0.0, f('WR_DB', '-12')),
    (A + 'sfx_squelch.mp3', S(22), f('SQ_DB', '-5')),
    (A + 'sfx_wriggle.mp3', S(25), f('WR_DB', '-12')),
    (A + 'sfx_fly.mp3', S(40) - 0.2, f('FLY_DB', '-9')),
    (A + 'sfx_squelch.mp3', S(51), f('SQ_DB', '-5') - 3),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0, S(8) + 0.2, S(8) + 0.8, S(11) + 0.3, S(17) + 0.4, S(21) + 0.3, S(25) + 0.2, S(28) + 0.3,
       S(31), S(33) + 0.3, S(37), S(40) + 0.3, S(42), S(45), S(48) + 0.3, S(54) + 0.1, S(55) + 0.2, S(57) + 0.2, S(59) + 0.3,
       S(61) + 0.5, DUR - 0.05]
E.render(OUT + f'ep{EP}_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
