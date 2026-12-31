"""Ep 29: The Worm in Your Toilet Came Out of a Cricket (horsehair worm). For Sat 5 Dec 2026 16:00.

0     - S(13)  V1: long thin worm writhing in a white toilet bowl (src 0-4).
S(13) - S(19)  k1 cricket still push: IT CAME OUT OF A CRICKET.
S(19) - S(39)  k1 -> k2 (see-through cricket, worm coiled inside) on "It grows inside".
S(39) - S(50)  V3: cricket walks to the puddle and dives in (splash).
S(50) - S(58)  V4: worm sliding out of the floating cricket (src 0-1.6 only; the take thickens after).
S(58) - end    V1 again (src 2-6): UP TO 30 CM / HARMLESS TO YOU / ...UNLESS YOU'RE A CRICKET. Loops to frame one.
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep29/assets/'
OUT = '/home/claude/remake/ep29/out/'
EP = int(os.environ.get('EP', '29'))
FR = OUT + os.environ.get('FRDIR', 'frames')
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL, RED, WHITE, GREEN = E.YELLOW, (226, 38, 38), (255, 255, 255), (34, 170, 80)

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 74, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={8: 0.2, 13: 0.18, 39: 0.2, 50: 0.15, 58: 0.15, 70: 0.22})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(73) + 0.5
print('dur', round(DUR, 2))
for i in (8, 13, 19, 23, 32, 39, 47, 50, 58, 65, 70, 73):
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



V1, V3, V4 = A + 'v1.mp4', A + 'v3.mp4', A + 'v4.mp4'
v1a = E.ClipShot(V1, 0.0, S(13), src_in=0.0, src_out=4.0, zoom=1.04, zoom_end=1.14, punch=False)
v3 = E.ClipShot(V3, S(39), S(50), src_in=0.0, src_out=f('V3_OUT', '4.6'), zoom=1.05, zoom_end=1.15)
v4 = E.ClipShot(V4, S(50), S(58), src_in=0.0, src_out=1.6, zoom=1.0, zoom_end=1.06)
v1b = E.ClipShot(V1, S(58), DUR + 0.1, src_in=2.0, src_out=6.0, zoom=1.0, zoom_end=1.1)
shots = [v1a, E.StillShot(A + 'k1.png', S(13), S(39), s0=1.0, s1=1.0, punch=False), v3, v4, v1b]
crk = Xfade(S(13), S(19), 'k1.png', None, 99, k0=1.05, k1=1.25, c0=(0.45, 0.52), ctr=(0.42, 0.5))
xr = Xfade(S(19), S(39), 'k1.png', 'k2.png', S(23) - 0.1, fade=0.9, k0=1.3, k1=1.75, c0=(0.42, 0.5), ctr=(0.42, 0.48))
ovs = [crk, xr]

E.GLUE |= {('your', 'toilet...'), ('from', 'you.'), ('a', 'cricket.'), ('horsehair', 'worm.'), ('its', 'insides,'),
           ('cricket', 'itself.'), ('for', 'water...'), ('jump', 'in.'), ('its', 'body.'), ('thirty', 'centimetres...'),
           ('to', 'you.'), ('a', 'cricket.')}
emph = {'toilet...', "didn't", 'you.', 'cricket.', 'horsehair', 'worm.', 'insides,', 'longer', 'water...', 'jump',
        'bursts', 'body.', 'thirty', 'centimetres...', 'harmless'}
caps = E.caption_overlays(W2, emph, y=1450)
caps[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
pill = lambda text, bg=YEL, fg=(0, 0, 0), size=58: E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)
ovs += caps
ovs += [
    O(pill('FOUND IN A TOILET', bg=RED, fg=WHITE, size=62), 0.0, S(8) - 0.03, 300, pop=False),
    O(pill("IT DIDN'T COME FROM YOU", bg=(20, 20, 20), fg=YEL), S(8), S(13) - 0.03, 300),
    O(pill('IT CAME OUT OF A CRICKET', bg=RED, fg=WHITE), S(13) + 0.05, S(19) - 0.03, 300),
    O(pill('HORSEHAIR WORM'), S(19), S(23) - 0.03, 300),
    O(pill('GROWING INSIDE IT', bg=RED, fg=WHITE), S(23), S(32) - 0.03, 300),
    O(pill('LONGER THAN THE CRICKET'), S(32), S(39) - 0.03, 300),
    O(pill('IT STEERS IT TO WATER', bg=(20, 20, 20), fg=YEL), S(39) + 0.05, S(47) - 0.03, 300),
    O(pill('...AND IN IT GOES', bg=RED, fg=WHITE), S(47), S(50) - 0.03, 300),
    O(pill('THEN IT BURSTS OUT', bg=RED, fg=WHITE, size=62), S(50), S(58) - 0.03, 1260),
    O(pill('UP TO 30 CM LONG'), S(58) + 0.05, S(65) - 0.03, 300),
    O(pill('HARMLESS TO YOU', bg=GREEN, fg=WHITE), S(65), S(70) - 0.03, 300),
    O(pill("...UNLESS YOU'RE A CRICKET", bg=RED, fg=WHITE), S(70), DUR + 1, 300),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1640, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 170, pop=True, fade=0.12))
card = E.source_card(['Univ. of Minnesota & Iowa State Extension', 'RECONSTRUCTION · harmless to people and pets'], pill_text='REAL PARASITE')
ovs.append(E.Overlay(card, S(65), DUR + 1, E.W / 2, 1620, pop=True, fade=0))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(70), DUR + 1, E.W / 2, 1790, pop=True, fade=0.1))

music = E.decode('/home/claude/remake/shared/music.mp3')
dive_t = S(39) + (f('DIVE_SRC', '2.1')) / v3.speed
sfx = [
    (A + 'sfx_squirm.mp3', 0.15, f('SQ_DB', '-17')),
    (A + 'sfx_splash.mp3', dive_t, f('SP_DB', '-10')),
    (A + 'sfx_squirm.mp3', S(50) + 0.1, f('SQ_DB', '-17') + 3),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, S(13) + 0.3, S(19) + 0.3, S(23) + 0.5, S(32) + 0.3, S(39) + 0.4, S(43), S(46), S(48),
       S(50) + 0.3, S(53), S(58) + 0.3, S(65) + 0.3, S(70) + 0.5, DUR - 0.05]
E.render(OUT + f'ep{EP}_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
