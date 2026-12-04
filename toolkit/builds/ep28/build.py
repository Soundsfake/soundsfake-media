"""Ep 28: That Black Dot Isn't Dirt (giant blackhead / dilated pore of Winer). For Sat 5 Dec 2026 06:00.

0     - S(13)  C1: macro push-in on the black plug (src 1.7-6.0; the first 1.6 s of the take jumps). Ring at 0.7 s.
S(13) - S(27)  C2: cross-section, camera glides down the packed pocket (src 0-3.0, before the fat warps).
S(27) - S(37)  i2pale -> i2 crossfade on "oxidises": the top turns black. Push in on the top.
S(37) - S(48)  i1 still push: DILATED PORE OF WINER = GIANT BLACKHEAD.
S(48) - S(55)  i2 still + ruler down the pocket: OVER 1 CM DEEP.
S(55) - end    C3: extractor pulls the plug out in one long piece (src 1.3-4.6, before the take snaps back).
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep28/assets/'
OUT = '/home/claude/remake/ep28/out/'
EP = int(os.environ.get('EP', '28'))
FR = OUT + os.environ.get('FRDIR', 'frames')
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL, RED, WHITE, GREEN = E.YELLOW, (226, 38, 38), (255, 255, 255), (34, 170, 80)

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 69, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={8: 0.18, 13: 0.2, 37: 0.2, 55: 0.2, 62: 0.18})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(68) + 0.5
print('dur', round(DUR, 2))
for i in (8, 13, 21, 27, 33, 37, 45, 48, 55, 62, 68):
    print(i, W2[i]['text'], round(S(i), 2))


def fit(path):
    return Image.open(path).convert('RGB').resize((E.W, E.H), Image.LANCZOS)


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


class Ring:
    """Yellow ring that draws itself round the plug on the hook clip (scales with the clip zoom)."""
    def __init__(self, t0, t1, clip, cx, cy, r):
        self.t0, self.t1, self.clip, self.cx, self.cy, self.r = t0, t1, clip, cx, cy, r

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = (t - self.clip.t0) / max(1e-6, self.clip.t1 - self.clip.t0)
        z = self.clip.zoom + (self.clip.zoom_end - self.clip.zoom) * E.ease(u)
        x = E.W / 2 + (self.cx - E.W / 2) * z; y = E.H / 2 + (self.cy - E.H / 2) * z; r = self.r * z
        p = E.ease(min(1, (t - self.t0) / 0.3))
        d = ImageDraw.Draw(canvas)
        d.arc((x - r, y - r, x + r, y + r), -90, -90 + 360 * p, fill=(0, 0, 0, 170), width=20)
        d.arc((x - r, y - r, x + r, y + r), -90, -90 + 360 * p, fill=YEL, width=12)


class Ruler:
    """Vertical ruler drawn down the side of the pocket on a still, then a big figure."""
    def __init__(self, t0, t1, shot, px, py0, py1, label='1 CM+'):
        self.t0, self.t1, self.shot, self.px, self.py0, self.py1 = t0, t1, shot, px, py0, py1
        self.f = E.font(E.F_ANTON, 120)
        self.label = label

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        x, y0, _ = self.shot.map(self.px, self.py0)
        _, y1, _ = self.shot.map(self.px, self.py1)
        p = E.ease(min(1, (t - self.t0) / 0.7))
        ye = y0 + (y1 - y0) * p
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((x - 26, y0 - 8, x + 26, ye + 8), radius=8, fill=(*YEL, 250), outline=(0, 0, 0, 255), width=4)
        n = 10
        for i in range(n + 1):
            yy = y0 + (y1 - y0) * i / n
            if yy > ye:
                break
            L = 34 if i in (0, n) else (24 if i == 5 else 14)
            d.line((x - 26, yy, x - 26 + L, yy), fill=(0, 0, 0, 255), width=3)
        if p >= 1:
            d.text((x - 46, (y0 + y1) / 2), self.label, font=self.f, fill=YEL, anchor='rm', stroke_width=10, stroke_fill=(0, 0, 0))


C1, C2, C3 = A + 'c1.mp4', A + 'c2.mp4', A + 'c3.mp4'
c1 = E.ClipShot(C1, 0.0, S(13), src_in=2.0, src_out=6.0, zoom=1.18, zoom_end=1.42, punch=False)
c2 = E.ClipShot(C2, S(13), S(27), src_in=0.0, src_out=3.0, zoom=1.0, zoom_end=1.06)
C3_IN, C3_OUT = f('C3_IN', '1.3'), f('C3_OUT', '4.6')
c3 = E.ClipShot(C3, S(55), DUR + 0.1, src_in=C3_IN, src_out=C3_OUT, zoom=1.06, zoom_end=1.12)
shots = [c1, c2,
         E.StillShot(A + 'i2.png', S(27), S(55), s0=1.0, s1=1.0, punch=False),   # covered by Xfades
         c3]

ox = Xfade(S(27), S(37), 'i2pale.png', 'i2.png', S(33) - 0.1, fade=0.9, k0=1.25, k1=1.55, c0=(0.51, 0.3), ctr=(0.51, 0.2))
winer = Xfade(S(37), S(48), 'i1.png', None, 99, k0=1.05, k1=1.3, c0=(0.5, 0.48), ctr=(0.5, 0.47))
deep = Xfade(S(48), S(55), 'i2.png', None, 99, k0=1.02, k1=1.06, c0=(0.5, 0.45), ctr=(0.5, 0.45))
ovs = [ox, winer, deep,
       Ring(0.7, S(13), c1, f('RX', '540'), f('RY', '868'), f('RR', '150')),
       Ruler(S(48) + 0.2, S(55), deep, f('RUX', '0.34'), f('RU0', '0.10'), f('RU1', '0.74'))]

E.GLUE |= {('black', 'dot'), ('isn\'t', 'dirt...'), ('the', 'top.'), ('dead', 'skin'), ('and', 'oil.'), ('turns', 'black.'),
           ('dilated', 'pore'), ('of', 'winer:'), ('giant', 'blackhead.'), ('centimetre', 'deep.'), ('one', 'piece.')}
emph = {'dirt...', 'top.', 'pocket,', 'dead', 'skin', 'oil.', 'oxidises', 'black.', 'winer:', 'giant', 'blackhead.',
        'centimetre', 'deep.', 'one', 'piece.'}
caps = E.caption_overlays(W2, emph, y=1450)
caps[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
pill = lambda text, bg=YEL, fg=(0, 0, 0), size=58: E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)
ovs += caps
ovs += [
    O(pill("IT'S NOT DIRT", bg=RED, fg=WHITE, size=64), 0.0, S(8) - 0.03, 300, pop=False),
    O(pill('...IT\'S ONLY THE TOP'), S(8), S(13) - 0.03, 300),
    O(pill('ONE STRETCHED PORE'), S(13) + 0.05, S(21) - 0.03, 300),
    O(pill('DEAD SKIN + OIL'), S(21), S(27) - 0.03, 300),
    O(pill('AIR HITS THE TOP'), S(27) + 0.05, S(33) - 0.03, 300),
    O(pill('OXIDISED = BLACK', bg=(20, 20, 20), fg=YEL), S(33), S(37) - 0.03, 300),
    O(pill('DILATED PORE OF WINER'), S(37) + 0.05, S(45) - 0.03, 300),
    O(pill('= A GIANT BLACKHEAD', bg=RED, fg=WHITE), S(45), S(48) - 0.03, 300),
    O(pill('OVER 1 CM DEEP', bg=RED, fg=WHITE), S(48) + 0.05, S(55) - 0.03, 300),
    O(pill('PUSHED OUT...'), S(55) + 0.05, S(62) - 0.03, 300),
    O(pill('IN ONE PIECE', bg=GREEN, fg=WHITE, size=64), S(62), DUR + 1, 300),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1640, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 170, pop=True, fade=0.12))
card = E.source_card(['Cleveland Clinic · dilated pore of Winer', "RECONSTRUCTION · don't squeeze it yourself"], pill_text='REAL CONDITION')
ovs.append(E.Overlay(card, S(62), DUR + 1, E.W / 2, 1620, pop=True, fade=0))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(64), DUR + 1, E.W / 2, 1790, pop=True, fade=0.1))

music = E.decode('/home/claude/remake/shared/music.mp3')
pop_t = S(55) + (f('POP_SRC', '2.1') - C3_IN) / c3.speed
sfx = [
    (A + 'sfx_whoosh.mp3', S(13) - 0.15, f('WH_DB', '-14')),
    (A + 'sfx_pop.mp3', pop_t, f('POP_DB', '-8')),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.5, 3.0, S(13) + 0.3, S(17), S(21) + 0.3, S(27) + 0.3, S(33) + 0.6, S(37) + 0.3,
       S(45) + 0.3, S(48) + 0.3, S(48) + 1.2, S(50), S(55) + 0.3, S(57), S(59), S(62) + 0.3, S(64) + 0.5, DUR - 0.05]
E.render(OUT + f'ep{EP}_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
