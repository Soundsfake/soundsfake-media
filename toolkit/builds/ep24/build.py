"""Ep 24: A Tooth Growing Inside Your Nose (handoff 029), one cut for all four platforms.

Opens on a person (30 Nov lesson): man with a tissue at his nose, X-ray scan reveals the tooth at ~0.9 s.
Then dabbing (six months / bled), endoscope view (hard white mass), head cutaway (tooth from the palate),
crust forms (nasal stone), forceps drop the crusted tooth on a tray (removed). No end cover (30 Nov).
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

EP = int(os.environ.get('EP', '24'))
A = '/home/claude/remake/ep24/assets/'
OUT = '/home/claude/remake/ep24/out/'
FR = OUT + 'frames'
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL = E.YELLOW

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 65, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={10: 0.2, 23: 0.2, 33: 0.2, 49: 0.2, 59: 0.2})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(64) + f('TAIL', '0.6')
print('dur', round(DUR, 2))

T_SCAN = S(5)        # "tooth"
T_SIX = S(10)        # "For six months"
T_DOC = S(23)        # "When doctors looked inside"
T_SCAN2 = S(33)      # "A scan revealed a tooth"
T_MIN = S(49)        # "Mineral deposits"
T_REM = S(59)        # "Doctors removed both through his nose"


def load_fit(path):
    return Image.open(path).convert('RGB').resize((E.W, E.H), Image.LANCZOS)


class Push:
    """A still (or crossfade of pixel-aligned stills) with a push-in towards a point; can map points."""
    def __init__(self, t0, t1, imgs, k0=1.0, k1=1.1, ctr=(0.5, 0.5), tb=None, fade=0.8):
        self.t0, self.t1, self.k0, self.k1, self.ctr, self.tb, self.fade = t0, t1, k0, k1, ctr, tb, fade
        self.imgs = [load_fit(A + n) for n in imgs]

    def box(self, t):
        u = E.ease((t - self.t0) / (self.t1 - self.t0))
        k = self.k0 + (self.k1 - self.k0) * u
        cx = E.W * (0.5 + (self.ctr[0] - 0.5) * u)
        cy = E.H * (0.5 + (self.ctr[1] - 0.5) * u)
        hw, hh = E.W / 2 / k, E.H / 2 / k
        cx = min(max(cx, hw), E.W - hw); cy = min(max(cy, hh), E.H - hh)
        return (cx - hw, cy - hh, cx + hw, cy + hh)

    def map(self, t, px, py):
        x0, y0, x1, y1 = self.box(t)
        return (px * E.W - x0) / (x1 - x0) * E.W, (py * E.H - y0) / (y1 - y0) * E.H, E.W / (x1 - x0)

    def image(self, t):
        img = self.imgs[0]
        if self.tb is not None and len(self.imgs) > 1:
            x = min(1, max(0, (t - self.tb) / self.fade))
            if x > 0:
                img = Image.blend(self.imgs[0], self.imgs[1], E.ease(x))
        return img

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        canvas.paste(self.image(t).resize((E.W, E.H), Image.BILINEAR, box=self.box(t)).convert('RGBA'), (0, 0))


class Scan(Push):
    """X-ray reveal: a bright scan line sweeps down, revealing m1x over whatever is underneath."""
    def __init__(self, t0, t1, t_scan, dur_scan=0.45, **kw):
        super().__init__(t0, t1, ['m1x.png'], **kw)
        self.ts, self.ds = t_scan, dur_scan

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1) or t < self.ts:
            return
        img = self.image(t).resize((E.W, E.H), Image.BILINEAR, box=self.box(t)).convert('RGBA')
        u = min(1.0, (t - self.ts) / self.ds)
        y = int(E.ease(u) * E.H)
        if u < 1.0:
            canvas.paste(img.crop((0, 0, E.W, y)), (0, 0))
            d = ImageDraw.Draw(canvas)
            for i, a in enumerate([200, 120, 60]):
                d.rectangle([0, y - 3 - i * 6, E.W, y + 3 + i * 6], outline=None, fill=(120, 200, 255, a // 3))
            d.rectangle([0, y - 2, E.W, y + 2], fill=(200, 240, 255, 255))
        else:
            canvas.paste(img, (0, 0))


class Ring:
    def __init__(self, t0, t1, shot, px, py, rx, ry):
        self.t0, self.t1, self.shot, self.px, self.py, self.rx, self.ry = t0, t1, shot, px, py, rx, ry

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = E.ease(min(1.0, (t - self.t0) / 0.35))
        x, y, s = self.shot.map(t, self.px, self.py)
        rx, ry = self.rx * s, self.ry * s
        ImageDraw.Draw(canvas).arc([x - rx, y - ry, x + rx, y + ry], -90, -90 + 360 * u, fill=YEL, width=12)


V1, V2 = A + 'v1.mp4', A + 'v2.mp4'
T_SCAN_END = T_SCAN + 0.45
scan = Scan(0.0, T_SIX, T_SCAN, k0=1.0, k1=1.10, ctr=(0.45, 0.42))
endo = Push(T_DOC, T_SCAN2, ['e.png'], k0=1.0, k1=1.14, ctr=(0.53, 0.6))
cut = Push(T_SCAN2, T_REM, ['c1.png', 'c2.png'], k0=1.0, k1=1.35, ctr=(0.53, 0.40), tb=S(52), fade=0.9)

V2_IN, V2_OUT = f('V2_IN', '0.6'), f('V2_OUT', '3.0')
shots = [
    E.ClipShot(V1, 0.0, T_SIX, src_in=0.0, src_out=T_SIX, zoom=1.0, zoom_end=1.0, punch=False),   # under the scan
    E.ClipShot(V1, T_SIX, T_SIX + 3.0, src_in=1.0, src_out=4.0, zoom=1.04, zoom_end=1.1, punch=False),
    E.StillShot(A + 'v1_last.png', T_SIX + 3.0, T_DOC, s0=1.1, s1=1.18, c0=(0.5, 0.42), c1=(0.47, 0.38), punch=False),
    E.StillShot(A + 'e.png', T_DOC, T_SCAN2, s0=1.0, s1=1.0, punch=False),          # covered by endo overlay
    E.StillShot(A + 'c1.png', T_SCAN2, T_REM, s0=1.0, s1=1.0, punch=False),         # covered by cut overlay
    E.ClipShot(V2, T_REM, DUR + 0.1, src_in=V2_IN, src_out=V2_OUT, zoom=1.0, zoom_end=1.06, punch=False),
]

E.GLUE |= {('foul-smelling', 'mucus,'), ('hard', 'white'), ('white', 'mass.'), ('nasal', 'cavity.'), ('nasal', 'stone.'),
           ('his', 'nose.'), ('six', 'months,')}
emph = {'tooth', 'nose.', 'six', 'months,', 'foul-smelling', 'bled.', 'hard', 'white', 'mass.', 'roof',
        'mouth', 'mineral', 'stone.', 'removed', 'both'}
CAP_Y = int(f('CAP_Y', '1470'))
ovs = [scan, endo, cut]
ovs += E.caption_overlays(W2, emph, y=CAP_Y)


def pill(text, bg=YEL, fg=(0, 0, 0), size=56):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(30, 14), weight=850)


O = lambda img, t0, t1, y, x=E.W / 2: E.Overlay(img, t0, t1, x, y, pop=True, fade=0.08)
ovs += [
    Ring(T_SCAN_END, T_SIX, scan, 0.43, 0.41, 120, 150),
    Ring(S(30), T_SCAN2, endo, 0.53, 0.63, 230, 200),
    Ring(S(37), S(49), cut, 0.53, 0.38, 110, 170),
    O(pill('TOOTH IN HIS NOSE', size=60), T_SCAN_END, T_SIX - 0.03, 420),
    O(pill('6 MONTHS'), S(11), T_DOC - 0.03, 420),
    O(pill('NASAL ENDOSCOPE', bg=(30, 30, 30), fg=(255, 255, 255), size=46), T_DOC + 0.1, S(30) - 0.03, 420),
    O(pill('HARD WHITE MASS'), S(30), T_SCAN2 - 0.03, 420),
    O(pill('TOOTH'), S(37), S(41) - 0.03, 420),
    O(pill('FROM THE ROOF OF HIS MOUTH', size=48), S(41), T_MIN - 0.03, 420),
    O(pill('NASAL STONE'), S(57), T_REM - 0.03, 420),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, min(6.0, S(17) - 0.03), E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(62), DUR + 1, E.W / 2, 1665, pop=True, fade=0.1))
card = E.source_card(['Radiology Case Reports · Kunwar et al. 2026', 'RECONSTRUCTION · not real footage'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(62), DUR + 1, E.W / 2, 470, pop=True, fade=0))

SR = E.SR


def norm_peak(x, peak_db=-3.0):
    return x * (10 ** (peak_db / 20) / (np.abs(x).max() + 1e-9))


clink = norm_peak(E.decode(A + 'sfx_clink.mp3'))
T_CLINK = T_REM + (f('V2_LAND', '1.65') - V2_IN) * ((DUR + 0.1 - T_REM) / (V2_OUT - V2_IN))
sfx = [(clink, T_CLINK - 0.11, f('CLINK_DB', '-8'))]
music = E.decode('/home/claude/remake/shared/music.mp3')
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.5, T_SCAN + 0.2, T_SCAN_END + 0.2, 2.0, T_SIX + 0.3, T_SIX + 1.5, T_SIX + 3.3, T_DOC + 0.3, S(30) + 0.3,
       T_SCAN2 + 0.3, S(37) + 0.3, S(41) + 0.3, S(52) + 1.0, S(57) + 0.2, T_REM + 0.2, T_CLINK, S(62) + 0.3, DUR - 0.05]
E.render(OUT + f'ep{EP}_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'clink': T_CLINK, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done', round(T_CLINK, 2))
