"""Ep 27: X-Ray Found His AirPod. He Had to Poop It Out (for Fri 4 Dec 2026).

0      - S(14)  Clip A: X-ray, earbud in stomach pulsing (beep rings drawn in code from 0.3 s).
S(14)  - S(17)  b0 bedroom still: TAIWAN · 2019.
S(17)  - S(23)  Clip B: earbud slips out of his ear onto the pillow.
S(23)  - S(28)  c0 case with one empty slot: WOKE UP WITH ONE.
S(28)  - S(37)  w0 X-ray-window torso, beep rings from his belly: PLAY SOUND -> IT WAS INSIDE HIM.
S(37)  - S(46)  l0 laxative: LAXATIVE, then PLAN B: SURGERY.
S(46)  - S(51)  Clip C: earbud sliding through the gut.
S(51)  - S(54)  t0 train-station toilet.
S(54)  - S(60)  Clip D: rinsing it under the tap. HE DUG IT OUT.
S(60)  - end    e0 clean earbud + battery 41%. Payoff last.
"""
import json, os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep27/assets/'
OUT = '/home/claude/remake/ep27/out/'
EP = int(os.environ.get('EP', '27'))
FR = OUT + 'frames'
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL, RED, WHITE, GREEN, CYAN = E.YELLOW, (226, 38, 38), (255, 255, 255), (34, 170, 80), (120, 230, 255)

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 65, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={12: 0.2, 60: 0.25, 62: 0.2})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(64) + 0.5
print('dur', round(DUR, 2))
for i in (8, 12, 15, 21, 26, 29, 37, 42, 46, 51, 54, 58, 60, 62, 64):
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


class PathClip(ZoomClip):
    """ZoomClip whose centre follows keyframes [(src_t, x, y), ...] in source-clip time."""
    def __init__(self, *a, path=(), **k):
        super().__init__(*a, **k)
        self.kpath = list(path)

    def frame(self, t):
        st = self.src_in + (t - self.t0) * self.speed
        P = self.kpath
        if st <= P[0][0]:
            x, y = P[0][1], P[0][2]
        elif st >= P[-1][0]:
            x, y = P[-1][1], P[-1][2]
        else:
            for (a, ax, ay), (b, bx, by) in zip(P, P[1:]):
                if a <= st <= b:
                    u = (st - a) / (b - a); x, y = ax + (bx - ax) * u, ay + (by - ay) * u
                    break
        self.c0 = self.c1 = (x, y)
        return super().frame(t)


class Xfade:
    """Pixel-aligned stills crossfading at tb, with a slow push from k0 to k1 toward ctr."""
    def __init__(self, t0, t1, a, b, tb, fade=0.5, k0=1.0, k1=1.08, ctr=(0.5, 0.5), c0=(0.5, 0.5)):
        self.t0, self.t1, self.tb, self.fade, self.k0, self.k1, self.ctr, self.c0 = t0, t1, tb, fade, k0, k1, ctr, c0
        self.a = fit(A + a); self.b = fit(A + b) if b else None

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


class Pulse:
    """Beep rings: circles expanding from a point on a shot, one every `period` seconds."""
    def __init__(self, t0, t1, shot, px, py, r0=30, r1=230, period=0.62, col=CYAN):
        self.t0, self.t1, self.shot, self.px, self.py = t0, t1, shot, px, py
        self.r0, self.r1, self.period, self.col = r0, r1, period, col

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1) or not hasattr(self.shot, 'box'):
            return
        x, y, s = self.shot.map(self.px, self.py)
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for k in range(3):
            ph = ((t - self.t0) / self.period - k / 3.0) % 1.0
            if t - self.t0 < k * self.period / 3.0:
                continue
            r = (self.r0 + (self.r1 - self.r0) * ph) * min(s, 2.2)
            a = int(235 * (1 - ph) ** 1.3)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(*self.col, a), width=9)
        canvas.alpha_composite(lay)


class Follow:
    """Thin ring that follows a PathClip's keyframed subject (source-time path), so a tiny object stays easy to track."""
    def __init__(self, t0, t1, clip, r=46, col=YEL):
        self.t0, self.t1, self.clip, self.r, self.col = t0, t1, clip, r, col

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1) or not hasattr(self.clip, 'box'):
            return
        x, y = self.clip.c0
        X, Y, sc = self.clip.map(x, y)
        u = E.ease(min(1.0, (t - self.t0) / 0.3))
        r = self.r * (1.6 - 0.6 * u)
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([X - r, Y - r, X + r, Y + r], outline=(*self.col, int(230 * u)), width=7)
        canvas.alpha_composite(lay)


class Battery:
    """Battery icon filling to pct, with the number beside it."""
    def __init__(self, t0, t1, pct, y, roll=0.7):
        self.t0, self.t1, self.pct, self.y, self.roll = t0, t1, pct, y, roll
        self.f = E.font(E.F_MONT, 150, 900)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        d = ImageDraw.Draw(canvas)
        n = int(round(self.pct * E.ease(min(1, (t - self.t0) / self.roll))))
        txt = f'{n}%'
        bw, bh = 230, 120
        tw = self.f.getlength(f'{self.pct}%')
        tot = bw + 24 + 40 + tw
        x = (E.W - tot) / 2; y = self.y
        d.rounded_rectangle((x - 40, y - 30, x + tot + 40, y + bh + 30), radius=34, fill=(10, 10, 20, 210))
        d.rounded_rectangle((x, y, x + bw, y + bh), radius=18, outline=WHITE, width=10)
        d.rounded_rectangle((x + bw, y + 35, x + bw + 18, y + bh - 35), radius=5, fill=WHITE)
        fw = (bw - 28) * n / 100
        if fw > 2:
            d.rounded_rectangle((x + 14, y + 14, x + 14 + fw, y + bh - 14), radius=8, fill=YEL)
        d.text((x + bw + 64, y + bh / 2), txt, font=self.f, fill=YEL, anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))


XY_A = (f('AX', '0.6'), f('AY', '0.46'))        # earbud position in clip A's source frame
XY_W = (f('WX', '0.52'), f('WY', '0.45'))       # earbud in w0

shots, ovs = [], []
# 0 - S(12): HOOK. Fingers pull the earbud out of the murky toilet water, dripping.
T_PATH = [(0.2, 0.4, 0.52), (1.0, 0.44, 0.52), (1.5, 0.52, 0.47), (1.75, 0.48, 0.45), (2.0, 0.48, 0.36), (2.5, 0.48, 0.30), (4.0, 0.48, 0.30)]
clipT = PathClip(A + 'cT.mp4', 0.0, S(12), src_in=0.2, src_out=4.0, zoom=f('TZ0', '1.9'), zoom_end=f('TZ1', '1.5'), path=T_PATH, punch=False)
shots.append(clipT)
# S(12) - S(21): asleep on his side, earbud slides down his face into his open mouth
clipS = ZoomClip(A + 'cS.mp4', S(12), S(17), src_in=f('S_IN', '0.3'), src_out=f('S_OUT', '2.1'), zoom=1.25, zoom_end=1.6, c0=(0.36, 0.36), c1=(0.44, 0.45))
shots.append(clipS)
# S(17) - S(29): X-ray swallow, tiny earbud travelling INSIDE the food pipe into the stomach (pinned start/end frames)
X_PATH = [(0.0, 0.45, 0.21), (0.67, 0.475, 0.25), (1.0, 0.51, 0.31), (1.67, 0.525, 0.44), (2.33, 0.545, 0.565),
          (3.0, 0.535, 0.69), (3.3, 0.525, 0.735)]
clipX = PathClip(A + 'cX.mp4', S(17), S(29), src_in=0.0, src_out=f('X_OUT', '3.3'), zoom=f('XZ0', '1.6'), zoom_end=f('XZ1', '1.45'),
                 path=X_PATH, punch=True)
shots.append(clipX)
ovs.append(Follow(S(17) + 0.15, S(29) - 0.05, clipX))
# S(29) - S(37): front X-ray, earbud beeping in the stomach
clipA = ZoomClip(A + 'cA.mp4', S(29), S(37), src_in=f('A_IN', '1.0'), src_out=f('A_OUT', '4.5'), zoom=1.7, zoom_end=1.45,
                 c0=(XY_A[0], XY_A[1]), c1=(XY_A[0] - 0.02, XY_A[1] - 0.02))
shots.append(clipA)
ovs.append(Pulse(S(29) + 0.05, S(37) - 0.05, clipA, *XY_A))
lax = Xfade(S(37), S(42), 'l0.png', None, 99, k0=1.1, k1=1.35, c0=(0.6, 0.5), ctr=(0.75, 0.38))
shots.append(E.StillShot(A + 'l0.png', S(37), S(42), s0=1.0, s1=1.0, punch=False))
H_PATH = [(0.0, 0.48, 0.24), (2.0, 0.56, 0.38), (3.75, 0.44, 0.62)]
clipH = PathClip(A + 'cH.mp4', S(42), S(51), src_in=0.0, src_out=3.75, zoom=1.5, zoom_end=1.6, path=H_PATH)
shots.append(clipH)
loo = Xfade(S(51), S(54), 't0.png', None, 99, k0=1.0, k1=1.2, c0=(0.5, 0.55), ctr=(0.5, 0.68))
shots.append(E.StillShot(A + 't0.png', S(51), S(54), s0=1.0, s1=1.0, punch=False))
clipD = ZoomClip(A + 'cD.mp4', S(54), S(60), src_in=0.0, src_out=f('D_OUT', '2.2'), zoom=1.25, zoom_end=1.45, c0=(0.45, 0.45), c1=(0.47, 0.45))
shots.append(clipD)
end = Xfade(S(60), DUR + 0.1, 'e0.png', None, 99, k0=1.0, k1=1.06, c0=(0.5, 0.5), ctr=(0.5, 0.5))
shots.append(E.StillShot(A + 'e0.png', S(60), DUR + 0.1, s0=1.0, s1=1.0, punch=False))
ovs += [lax, loo, end]

E.GLUE |= {('man\'s', 'butt...'), ('still', 'worked.'), ('twenty', 'nineteen.'), ('both', 'airpods.'), ('with', 'one.'),
           ('his', 'stomach.'), ('plan', 'b.'), ('train', 'station'), ('station', 'toilet.'), ('dug', 'it'),
           ('forty-one', 'percent'), ('percent', 'battery.')}
emph = {'butt...', 'worked.', 'one.', 'beep...', 'stomach.', 'laxative.', 'surgery', 'toilet.', 'dug', 'forty-one', 'percent'}
caps = E.caption_overlays(W2, emph, y=1450)
caps[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
pill = lambda text, bg=YEL, fg=(0, 0, 0), size=58: E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)

ovs += caps
ovs += [
    O(pill('CAME OUT OF HIS BUTT', bg=RED, fg=WHITE), 0.35, S(8) - 0.03, 300),
    O(pill('...AND STILL WORKED', bg=GREEN, fg=WHITE), S(8), S(12) - 0.03, 300),
    O(E.label_img('TAIWAN · 2019', size=56), S(12) + 0.05, S(15) - 0.03, 300),
    O(pill('ASLEEP IN HIS AIRPODS'), S(15), S(17) - 0.03, 300),
    O(pill('SWALLOWED IN HIS SLEEP', bg=RED, fg=WHITE), S(17), S(21) - 0.03, 300),
    O(pill('WOKE UP WITH ONE...', bg=RED, fg=WHITE), S(21) + 0.05, S(26) - 0.03, 300),
    O(pill('"PLAY SOUND"'), S(26) + 0.05, S(29) - 0.03, 300),
    O(pill('THE BEEP WAS INSIDE HIM', bg=RED, fg=WHITE), S(29), S(37) - 0.03, 300),
    O(pill('LAXATIVE'), S(37) + 0.1, S(42) - 0.03, 300),
    O(pill('PLAN B: SURGERY', bg=RED, fg=WHITE), S(42), S(46) - 0.03, 300),
    O(pill('...ON ITS WAY OUT', bg=(20, 20, 20), fg=YEL), S(46) + 0.1, S(51) - 0.03, 300),
    O(E.label_img('TRAIN STATION TOILET', size=56), S(51) + 0.05, S(54) - 0.03, 300),
    O(pill('HE DUG IT OUT', bg=RED, fg=WHITE), S(54) + 0.05, S(58) - 0.03, 300),
    O(pill('WASHED IT'), S(58), S(60) - 0.03, 300),
    O(pill('STILL WORKED', bg=GREEN, fg=WHITE), S(60) + 0.05, DUR + 1, 300),
    Battery(S(62), DUR + 1, 41, 420),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1640, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 170, pop=True, fade=0.12))
card = E.source_card(['Kaohsiung, Taiwan · reported by AsiaWire, 2019', 'RECONSTRUCTION · not real footage'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(60), DUR + 1, E.W / 2, 1620, pop=True, fade=0))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(62), DUR + 1, E.W / 2, 1790, pop=True, fade=0.1))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'sfx_tap.mp3', 0.2, f('TAP_DB', '-16')),                 # drip / water as it's pulled out
    (A + 'sfx_chime.mp3', S(10), f('CH_DB', '-10')),             # "still worked"
    (A + 'sfx_gurgle.mp3', S(17) + 0.1, f('GU_DB', '-9')),        # swallow (X-ray)
    (A + 'sfx_beep.mp3', S(29) - 0.3, f('BEEP_DB', '-11')),
    (A + 'sfx_beep.mp3', S(32), f('BEEP_DB', '-11') - 2),
    (A + 'sfx_gurgle.mp3', S(42) + 0.1, f('GU_DB', '-9')),
    (A + 'sfx_tap.mp3', S(54) + 0.1, f('TAP_DB', '-14')),
    (A + 'sfx_chime.mp3', S(60) + 0.05, f('CH_DB', '-9')),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, S(12) + 0.3, S(15), S(17) + 0.2, S(18), S(19), S(20), S(21), S(22), S(24), S(25),
       S(26) + 0.3, S(29) + 0.3, S(33), S(37) + 0.3, S(42) + 0.3, S(47), S(51) + 0.3, S(54) + 0.3, S(60) + 0.3, S(62) + 0.6, DUR - 0.05]
E.render(OUT + f'ep{EP}_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
