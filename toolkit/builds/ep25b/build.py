"""Ep 25: Kidney Stone Bigger Than the Kidney (2 Dec 2026).

0 - S(20)   Clip A: stone grows inside the cutaway kidney. Starts zoomed on the stone (big at 0.0 s), pulls back to the
            whole kidney as the stone fills it. Ring at 1.0 s.
S(20)-S(33) K2 still: size bars (kidney 11.8 cm vs stone 13.4 cm), 800 g counter, five baseballs.
S(33)-S(44) K2 push toward the exit tube: ring + NO WAY OUT label.
S(44)-S(50) S1h: surgeons' hands, Sri Lanka Army Hospital 2023.
S(50)-S(56) Clip C: the stone held up. GUINNESS WORLD RECORD.
S(56)-end   K2 -> K4 crossfade: the empty, healthy kidney. Payoff last.
"""
import json, math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep25b/assets/'
OUT = '/home/claude/remake/ep25b/out/'
EP = int(os.environ.get('EP', '25'))
FR = OUT + 'frames'
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL, RED, WHITE = E.YELLOW, (226, 38, 38), (255, 255, 255)

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 64, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={56: 0.18, 60: 0.30})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(63) + 0.5
print('dur', round(DUR, 2))
for i in (6, 15, 20, 24, 27, 33, 44, 50, 53, 56, 60, 63):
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
    """Pixel-aligned stills crossfading at tb, with a slow push toward ctr."""
    def __init__(self, t0, t1, a, b, tb, fade=0.5, k0=1.0, k1=1.08, ctr=(0.5, 0.5)):
        self.t0, self.t1, self.tb, self.fade, self.k0, self.k1, self.ctr = t0, t1, tb, fade, k0, k1, ctr
        self.a = fit(A + a); self.b = fit(A + b) if b else None

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        img = self.a
        if self.b is not None and t >= self.tb:
            img = Image.blend(self.a, self.b, E.ease(min(1, (t - self.tb) / self.fade)))
        u = E.ease((t - self.t0) / (self.t1 - self.t0))
        k = self.k0 + (self.k1 - self.k0) * u
        cx = E.W * (0.5 + (self.ctr[0] - 0.5) * u); cy = E.H * (0.5 + (self.ctr[1] - 0.5) * u)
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


class Bars:
    """Two horizontal bars growing from the left: KIDNEY 11.8 CM vs STONE 13.4 CM."""
    def __init__(self, t0, t1, y=330):
        self.t0, self.t1, self.y = t0, t1, y
        self.fl = E.font(E.F_MONT, 46, 850)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        d = ImageDraw.Draw(canvas)
        rows = [('KIDNEY', 11.8, (235, 120, 120)), ('STONE', 13.37, YEL)]
        x0, full = 90, 900 / 13.37
        d.rounded_rectangle((60, self.y - 30, E.W - 60, self.y + 230), radius=30, fill=(10, 10, 20, 200))
        for i, (name, cm, col) in enumerate(rows):
            u = E.ease(min(1, max(0, (t - self.t0 - 0.25 * i) / 0.6)))
            yy = self.y + i * 110
            w = full * cm * u
            d.rounded_rectangle((x0, yy + 50, x0 + max(8, w), yy + 92), radius=14, fill=col)
            d.text((x0, yy - 6), f'{name}  {cm * u:.1f} CM', font=self.fl, fill=WHITE)


class Counter:
    """800 G counter, then five baseballs popping in."""
    def __init__(self, t0, t1, t_balls, y=360):
        self.t0, self.t1, self.tb, self.y = t0, t1, t_balls, y
        self.f = E.font(E.F_MONT, 150, 900); self.fs = E.font(E.F_MONT, 46, 850)

    def ball(self, d, cx, cy, r):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(246, 244, 236), outline=(60, 60, 60), width=3)
        for side in (-1, 1):
            box = (cx + side * r * 0.35 - r, cy - r * 0.9, cx + side * r * 0.35 + r, cy + r * 0.9)
            d.arc(box, 120 if side < 0 else -60, 240 if side < 0 else 60, fill=(200, 40, 40), width=4)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((90, self.y - 40, E.W - 90, self.y + 330), radius=30, fill=(10, 10, 20, 200))
        n = int(800 * E.ease(min(1, (t - self.t0) / 0.7)))
        txt = f'{n} G'
        w = self.f.getlength(txt)
        d.text(((E.W - w) / 2, self.y - 20), txt, font=self.f, fill=YEL)
        if t >= self.tb:
            for i in range(5):
                u = min(1, max(0, (t - self.tb - 0.12 * i) / 0.18))
                if u > 0:
                    self.ball(d, 250 + i * 145, self.y + 235, 55 * (0.6 + 0.4 * u))


shots = []
CA, CC = A + 'cA.mp4', A + 'cC.mp4'
clipA = ZoomClip(CA, 0.0, S(20), src_in=f('A_IN', '0.0'), src_out=f('A_OUT', '4.4'), zoom=2.1, zoom_end=1.0,
                 c0=(0.44, 0.45), c1=(0.5, 0.5), punch=False)
shots.append(clipA)
shots.append(E.StillShot(A + 'k2.png', S(20), S(24), s0=1.0, s1=1.0, punch=False))            # (covered by Xfade)
TB = S(27) + 0.4
clipB = E.ClipShot(A + 'cB.mp4', S(24), TB, src_in=f('B_IN', '0.2'), src_out=f('B_OUT', '1.4'), zoom=1.04, zoom_end=1.07, punch=False)
shots.append(clipB)
shots.append(E.StillShot(A + 'b1.png', TB, S(33), s0=1.07, s1=1.14, c0=(0.5, 0.45), c1=(0.6, 0.42), punch=False))
clipD = ZoomClip(A + 'cD.mp4', S(33), S(44), src_in=f('D_IN', '0.0'), src_out=f('D_OUT', '4.0'), zoom=1.15, zoom_end=1.6,
                 c0=(0.4, 0.55), c1=(0.25, 0.62), punch=False)
shots.append(clipD)
shots.append(E.StillShot(A + 's1h.png', S(44), S(50), s0=1.02, s1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.42), punch=False))
shots.append(ZoomClip(CC, S(50), S(56), src_in=f('C_IN', '0.0'), src_out=f('C_OUT', '4.0'), zoom=1.05, zoom_end=1.16,
                      c0=(0.5, 0.3), c1=(0.5, 0.3), punch=False))
shots.append(E.StillShot(A + 'k4.png', S(56), DUR + 0.1, s0=1.0, s1=1.0, punch=False))         # (covered by Xfade)

k2a = Xfade(S(20), S(22), 'k2.png', None, 99, k0=1.0, k1=1.1)
k2c = Xfade(S(22), S(24), 'k2.png', None, 99, k0=1.6, k1=1.8, ctr=(0.47, 0.45))
end = Xfade(S(56), DUR + 0.1, 'k2.png', 'k4.png', S(60) - 0.15, fade=0.6, k0=1.0, k1=1.07)

E.GLUE |= {('a', 'stone.'), ('the', 'kidney'), ('kidney', 'itself.'), ('thirteen', 'centimetres'), ('eight', 'hundred'),
           ('five', 'baseballs.'), ('on', 'its'), ('its', 'own.'), ('sri', 'lanka'), ('world', 'record.'),
           ('still', 'works.'), ('strangest', 'part?')}
emph = {'stone.', 'bigger', 'itself.', 'thirteen', 'centimetres', 'eight', 'hundred', 'grams.', 'baseballs.', 'no', 'way',
        'record.', 'strangest', 'still', 'works.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
pill = lambda text, bg=YEL, fg=(0, 0, 0), size=56: E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)

ovs[:0] = [k2a, k2c, end]
ovs += [
    Ring(1.0, S(6), clipA, 0.465, 0.43, 66),
    O(pill('KIDNEY STONE'), 1.0, S(6) - 0.03, 430),
    O(pill('WAIT TILL YOU SEE IT OUT', bg=(20, 20, 20), fg=YEL), S(6), S(20) - 0.03, 430),
    Bars(S(20), S(24) - 0.02),
    O(pill('800 G'), S(24), S(27) - 0.03, 430),
    O(pill('= 5 BASEBALLS'), S(27), S(33) - 0.03, 430),
    Ring(S(33) + 0.15, S(44), clipD, 0.2, 0.6, 70, col=RED),
    O(pill('THE ONLY WAY OUT', bg=RED, fg=WHITE), S(34), S(44) - 0.03, 430),
    O(E.label_img('SRI LANKA ARMY HOSPITAL, 2023', size=50), S(45), S(50) - 0.03, 380),
    O(pill('GUINNESS WORLD RECORD'), S(53), S(56) - 0.03, 1010),
    O(E.label_img('13.37 CM  ·  800 G', size=56), S(53) + 0.15, S(56) - 0.03, 1120),
    O(pill('STILL WORKING', bg=(34, 170, 80), fg=WHITE), S(62), DUR + 1, 430),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
card = E.source_card(['Guinness World Records · Colombo, 1 Jun 2023', 'RECONSTRUCTION · not real footage'], pill_text='WORLD RECORD')
ovs.append(E.Overlay(card, S(56), DUR + 1, E.W / 2, 1470, pop=True, fade=0))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(60), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))

music = E.decode(A + 'music.mp3')
import numpy as np
cr = E.decode(A + 'sfx_crystal.mp3'); L = len(cr); xf = int(0.3 * 48000)
loop = cr.copy()
while len(loop) < int(S(20) * 48000) + L:
    a = loop[:-xf].copy(); b = cr.copy()
    ramp = np.linspace(0, 1, xf)[:, None]
    mid = loop[-xf:] * (1 - ramp) + b[:xf] * ramp
    loop = np.concatenate([a, mid, b[xf:]])
loop = loop[:int(S(20) * 48000)]
fo = int(0.5 * 48000); loop[-fo:] *= np.linspace(1, 0, fo)[:, None]
fi = int(0.05 * 48000); loop[:fi] *= np.linspace(0, 1, fi)[:, None]
DROPS = [float(x) for x in os.environ.get('DROPS', '0.5,0.75,0.95,1.15,1.35').split(',')]
sfx = [(loop, 0.0, f('CR_DB', '-9'))] + [(A + 'sfx_clunk.mp3', S(24) + (d - f('B_IN', '0.2')) / clipB.speed, f('CL_DB', '-6')) for d in DROPS]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, S(20) + 0.2, S(22) + 0.3, S(24) + 0.3, S(25), S(26), S(27) + 0.6, S(31), S(33) + 0.4,
       S(36), S(38), S(41), S(44) + 0.2, S(48), S(50) + 0.2, S(53) + 0.3, S(55), S(56) + 0.2, S(60) + 0.3, S(62) + 0.2, DUR - 0.05]
E.render(OUT + f'ep{EP}_v2.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
