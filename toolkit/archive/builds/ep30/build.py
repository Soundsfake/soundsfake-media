"""Ep 30: Look at the Sky. Those Squiggles Are INSIDE Your Eye (floaters, participatory hook). For Sun 6 Dec 2026 06:00.

0     - S(15)  s1 bright sky, slow drift + code-drawn floaters drifting (the viewer's own view). Eye-movement swing at ~2.6 s.
S(15) - S(23)  CE: macro eye glancing around, push toward the pupil: NOT ON YOUR EYE -> INSIDE IT.
S(23) - S(49)  CX: cutaway eyeball, strands drifting in the jelly, shadows on the retina.
S(49) - S(53)  sky + floaters again: MOST PEOPLE HAVE THEM.
S(53) - end    sky: sudden shower of dots + flashes at the edge: URGENT EYE CHECK. Payoff = the warning.
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
sys.path.insert(0, '/home/claude/remake/ep30')
import sf_engine as E
from floaters import Floaters, Flashes

A = '/home/claude/remake/ep30/assets/'
OUT = '/home/claude/remake/ep30/out/'
EP = int(os.environ.get('EP', '30'))
FR = OUT + os.environ.get('FRDIR', 'frames')
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL, RED, WHITE, GREEN = E.YELLOW, (226, 38, 38), (255, 255, 255), (34, 170, 80)

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 71, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={9: 0.25, 15: 0.2, 23: 0.15, 49: 0.15, 53: 0.18, 66: 0.2})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(70) + 0.55
print('dur', round(DUR, 2))
for i in (9, 15, 20, 23, 30, 40, 49, 53, 63, 66, 70):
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



CE, CX = A + 'ce.mp4', A + 'cx.mp4'
ce = E.ClipShot(CE, S(15), S(23), src_in=f('CE_IN', '0.0'), src_out=f('CE_OUT', '5.5'), zoom=1.0, zoom_end=1.25)
cx = E.ClipShot(CX, S(23), S(49), src_in=0.0, src_out=f('CX_OUT', '6.0'), zoom=1.0, zoom_end=1.1)
shots = [E.StillShot(A + 's1.png', 0.0, S(15), s0=1.08, s1=1.18, c0=(0.48, 0.5), c1=(0.53, 0.47), punch=False), ce, cx,
         E.StillShot(A + 's1.png', S(49), DUR + 0.1, s0=1.12, s1=1.2, c0=(0.52, 0.48), c1=(0.47, 0.52))]
fl1 = Floaters(0.0, S(15), E.W, E.H, n=7, seed=3, dots=6, jerk=[0.45, f('JERK', '2.6')], fadein=0)
fl2 = Floaters(S(49), DUR + 0.2, E.W, E.H, n=7, seed=3, dots=6, shower_t=S(56) - 0.1, shower_n=90)
fx = Flashes([S(63), S(63) + 0.55, S(65) + 0.2], E.W, E.H)
ovs = [fl1, fl2, fx]

E.GLUE |= {('bright', 'sky'), ('white', 'wall.'), ('your', 'eye...'), ('inside', 'it.'), ('clear', 'jelly.'), ('of', 'protein'),
           ('clump', 'together...'), ('cast', 'shadows'), ('your', 'eye.'), ('have', 'them.'), ('new', 'ones,'),
           ('of', 'light...'), ('urgent', 'eye'), ('eye', 'check.')}
emph = {'sky', 'squiggles', 'not', 'inside', 'it.', 'jelly.', 'protein', 'clump', 'shadows', 'most', 'suddenly', 'lots',
        'flashes', 'urgent', 'check.'}
caps = E.caption_overlays(W2, emph, y=1450)
caps[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
pill = lambda text, bg=YEL, fg=(0, 0, 0), size=58: E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)
ovs += caps
ovs += [
    O(pill('LOOK AT THE SKY', bg=(20, 20, 20), fg=YEL, size=64), 0.0, S(9) - 0.03, 300, pop=False),
    O(pill('SEE THE SQUIGGLES?', bg=RED, fg=WHITE, size=64), S(9), S(15) - 0.03, 300),
    O(pill('NOT ON YOUR EYE...'), S(15) + 0.05, S(20) - 0.03, 300),
    O(pill('...INSIDE IT', bg=RED, fg=WHITE, size=64), S(20), S(23) - 0.03, 300),
    O(pill('CLEAR JELLY'), S(23) + 0.05, S(30) - 0.03, 300),
    O(pill('PROTEIN STRANDS CLUMP'), S(30), S(40) - 0.03, 300),
    O(pill('= SHADOWS ON YOUR RETINA', bg=(20, 20, 20), fg=YEL), S(40), S(49) - 0.03, 300),
    O(pill('MOST PEOPLE HAVE THEM', bg=GREEN, fg=WHITE), S(49) + 0.05, S(53) - 0.03, 300),
    O(pill('SUDDEN SHOWER OF NEW ONES?', bg=RED, fg=WHITE, size=54), S(53), S(63) - 0.03, 300),
    O(pill('OR FLASHES OF LIGHT?', bg=RED, fg=WHITE), S(63), S(66) - 0.03, 300),
    O(pill('URGENT EYE CHECK', bg=RED, fg=WHITE, size=72), S(66), DUR + 1, 300),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1640, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 170, pop=True, fade=0.12))
card = E.source_card(['NHS · Moorfields Eye Hospital', 'RECONSTRUCTION · not medical advice'], pill_text='REAL CONDITION')
ovs.append(E.Overlay(card, S(66), DUR + 1, E.W / 2, 1620, pop=True, fade=0))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(68), DUR + 1, E.W / 2, 1790, pop=True, fade=0.1))

music = E.decode('/home/claude/remake/shared/music.mp3')
sfx = [(A + 'sfx_whoosh.mp3', S(20) - 0.2, f('WH_DB', '-15')), (A + 'sfx_whoosh.mp3', S(23) - 0.15, f('WH_DB', '-15') - 2)]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.5, 1.0, 1.5, 2.0, 2.6, 3.0, 3.5, S(9) + 0.3, S(15) + 0.3, S(18), S(20) + 0.3, S(23) + 0.3, S(30) + 0.3, S(36),
       S(40) + 0.3, S(45), S(49) + 0.3, S(53) + 0.3, S(57), S(63) + 0.1, S(66) + 0.3, DUR - 0.05]
E.render(OUT + f'ep{EP}_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
