import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep21/assets/'
OUT = '/home/claude/remake/ep21/out/'
YT = os.environ.get('YT', '0') == '1'          # YouTube-safe cut (v8.3 §2.3)
os.makedirs(OUT + ('frames_yt' if YT else 'frames'), exist_ok=True)
words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 84, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={71: 0.36, 77: 0.22})
# Dramatic pause before "this is what can fall out": measure the quiet run after "loose" in the tightened voice,
# insert true silence at its middle, then shift every later word. (Scribe timed "this" ~0.3 s late.)
PAUSE = float(os.environ.get('PAUSE', '0.30'))
_m = np.abs(vo_t).mean(1); _hop = int(E.SR * 0.01); _n = len(_m) // _hop
_db = 20 * np.log10(np.sqrt((_m[:_n * _hop].reshape(_n, _hop) ** 2).mean(1) + 1e-12) / (np.abs(vo_t).max() + 1e-9))
_a, _b = int((W2[70]['start'] + 0.25) * 100), int((W2[70]['start'] + 1.6) * 100)
best, cur, best_end = 0, 0, _a
for _i in range(_a, _b):
    cur = cur + 1 if _db[_i] < -45 else 0
    if cur > best:
        best, best_end = cur, _i + 1
q0, q1 = (best_end - best) / 100, best_end / 100
print('quiet run after "loose": %.2f-%.2f' % (q0, q1))
mid = (q0 + q1) / 2
ins = int(round(mid * E.SR))
vo_t = np.concatenate([vo_t[:ins], np.zeros((int(PAUSE * E.SR), 2), dtype=vo_t.dtype), vo_t[ins:]])
W2[70] = dict(W2[70], end=min(W2[70]['end'], q0))
W2[71] = dict(W2[71], start=q1)
for w in W2[71:]:
    w['start'] += PAUSE
    w['end'] += PAUSE
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = W2[83]['end'] + 0.55
print('dur', round(DUR, 2))
YEL = E.YELLOW
f = lambda k, d: float(os.environ.get(k, d))


def pill(text, bg=YEL, fg=(0, 0, 0), size=56):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)


def load_fit(path):
    return Image.open(path).convert('RGB').resize((E.W, E.H), Image.LANCZOS)


class Crypt:
    """Cutaway of one tonsil pocket: empty -> debris collects -> hardens into a stone. Slow push on the pocket."""
    def __init__(self, t0, t1, tb, tc, ctr=(0.515, 0.47)):
        self.t0, self.t1, self.tb, self.tc, self.ctr = t0, t1, tb, tc, ctr
        self.ims = [load_fit(A + n) for n in ('i5.png', 'i5b.png', 'i5c.png')]

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = E.ease((t - self.t0) / (self.t1 - self.t0))
        k = 1.04 + 0.30 * u
        cx = E.W * (0.5 + (self.ctr[0] - 0.5) * u); cy = E.H * (0.5 + (self.ctr[1] - 0.5) * u)
        box = (cx - E.W / 2 / k, cy - E.H / 2 / k, cx + E.W / 2 / k, cy + E.H / 2 / k)
        a, b, c = (im.resize((E.W, E.H), Image.BILINEAR, box=box) for im in self.ims)
        xb = min(1, max(0, (t - self.tb) / 0.9))      # debris settles in
        xc = min(1, max(0, (t - self.tc) / 0.9))      # hardens
        img = Image.blend(a, b, E.ease(xb)) if xb < 1 else b
        if xc > 0:
            img = Image.blend(img, c, E.ease(xc))
        canvas.paste(img.convert('RGBA'), (0, 0))


class CleanOpen:
    """YouTube cut only: clean mouth for the first second, then dissolves into the clip with the stone."""
    def __init__(self, t1=1.0, fade=0.3):
        self.t1, self.fade = t1, fade
        self.im = load_fit(A + 'i1clean.png').convert('RGBA')

    def draw(self, canvas, t):
        if t >= self.t1:
            return
        k = 1.0 + 0.03 * t
        im = self.im.resize((E.W, E.H), Image.BILINEAR, box=(E.W / 2 - E.W / 2 / k, E.H / 2 - E.H / 2 / k, E.W / 2 + E.W / 2 / k, E.H / 2 + E.H / 2 / k))
        a = 1.0 if t < self.t1 - self.fade else (self.t1 - t) / self.fade
        if a < 1:
            im = im.copy(); im.putalpha(int(255 * a))
        canvas.alpha_composite(im)


class Ruler:
    """Millimetre scale under the stone and rice grain on the final shot."""
    def __init__(self, t0, t1, x0=f('RUL_X0', '330'), y=f('RUL_Y', '1010'), px_per_mm=f('PX_MM', '38'), mm=8):
        self.t0, self.t1, self.x0, self.y, self.p, self.mm = t0, t1, x0, y, px_per_mm, mm

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        p = E.ease(min(1, (t - self.t0) / 0.3))
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        L = self.p * self.mm * p
        d.rectangle((self.x0 - 6, self.y - 6, self.x0 + L + 6, self.y + 46), fill=(0, 0, 0, 120))
        d.line((self.x0, self.y, self.x0 + L, self.y), fill=(*YEL, 255), width=5)
        for i in range(self.mm + 1):
            x = self.x0 + i * self.p
            if x > self.x0 + L + 0.5:
                break
            h = 28 if i % 5 == 0 else 16
            d.line((x, self.y, x, self.y + h), fill=(*YEL, 255), width=4)
        if p >= 1:
            fo = E.font(E.F_MONT, 34, 800)
            d.text((self.x0 + L + 18, self.y + 14), 'mm', font=fo, fill=(255, 255, 255), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))
        canvas.alpha_composite(lay)


# ---------- shots ----------
CA, CC = A + 'cA.mp4', A + 'cC.mp4'
A_IN, A_OUT = f('A_IN', '0.0'), f('A_OUT', '4.0')
C_IN, C_OUT = f('C_IN', '0.0'), f('C_OUT', '4.0')
c_start = S(66) if not YT else S(66) + f('YT_C_SKIP', '0.6')
shots = [
    E.ClipShot(CA, 0.0, S(7), src_in=A_IN, src_out=A_OUT, zoom=1.02, zoom_end=1.12, punch=False),          # open mouth, stone on tonsil
    E.StillShot(A + 'i2.png', S(7), S(14), s0=1.04, s1=1.12, c0=(0.5, 0.45), c1=(0.47, 0.32), punch=False),   # brushing
    E.StillShot(A + 'i3.png', S(14), S(16), s0=1.10, s1=1.16, c0=(0.48, 0.33), c1=(0.48, 0.3), punch=False),  # breath check
    E.StillShot(A + 'i4.png', S(16), S(27), s0=1.04, s1=1.16, c0=(0.5, 0.45), c1=(0.52, 0.36), punch=False),  # throat
    E.StillShot(A + 'i5.png', S(27), S(56), s0=1.0, s1=1.0, punch=False),                                     # (covered by Crypt)
    E.StillShot(A + 'i7.png', S(56), c_start, s0=1.0, s1=1.08, c0=(0.5, 0.5), c1=(0.5, 0.5), punch=False), # stone in its pit
    E.ClipShot(CC, c_start, S(77), src_in=C_IN + (c_start - S(66)), src_out=C_IN + (S(77) - S(66)), zoom=1.08, zoom_end=1.12, punch=False),         # it comes loose
    E.StillShot(A + 'i6.png', S(77), DUR + 0.1, s0=1.10, s1=1.18, c0=(0.5, 0.48), c1=(0.5, 0.47), punch=False),  # the stone beside rice
]

E.GLUE |= {('grow', 'stones'), ('your', 'tonsils.'), ('your', 'teeth'), ('bad', 'breath.'), ('your', 'throat.'),
           ('tiny', 'pockets'), ('food', 'debris,'), ('dead', 'cells'), ('build', 'up'), ('white', 'or'),
           ('or', 'yellow'), ('yellow', 'lumps.'), ('grain', 'of'), ('of', 'rice.'), ('comes', 'loose...'),
           ('fall', 'out.'), ('that', 'was?')}
emph = {'stones', 'tonsils.', 'bad', 'breath.', 'stuck', 'pockets', 'bacteria', 'harden', 'lumps.', 'rice.',
        'loose...', 'fall', 'out.', 'guessed'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)

pre = [Crypt(S(27), S(56), tb=S(33), tc=S(47))]
if YT:
    pre.append(CleanOpen(t1=1.0))
# ruler dropped: crossed the stone; rice grain + card give the scale
ovs[:0] = pre
ovs += [
    O(pill('BAD BREATH'), S(14), S(16) - 0.03, 560),
    O(pill('"SOMETHING STUCK"'), S(23), S(27) - 0.03, 560),
    O(pill('TONSIL POCKET'), S(31), S(33) - 0.03, 560),
    O(pill('FOOD + DEAD CELLS + BACTERIA', size=48), S(33), S(41) - 0.03, 560),
    O(pill('MINERALS HARDEN IT'), S(43), S(56) - 0.03, 560),
    O(pill('RICE-GRAIN SIZE'), S(63), c_start - 0.03, 560),
]
EP = int(os.environ.get('EP', '21'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, min(6.0, S(16) - 0.03), E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(80), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))
card = E.source_card(['Case report stone: 6 × 4 mm (Clin Case Rep, 2021)', 'ILLUSTRATION · AI reconstruction, time compressed'], pill_text='REAL CONDITION')
ovs.append(E.Overlay(card, S(78), DUR + 1, E.W / 2, 1470, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
audio = E.mix(DUR, vo_t, music=music, sfx=[], music_db_gap=-21.0)
key = [0.0, 0.5, 1.0, 1.5, S(7) - 0.05, S(7) + 0.1, S(14), S(16), S(27) - 0.05, S(27) + 0.1, S(33) + 0.5, S(41), S(47) + 0.5, S(55),
       S(56) + 0.1, S(63), c_start + 0.1, c_start + 1.0, c_start + 2.0, S(76), S(77) + 0.1, S(80), DUR - 0.05]
name = f'ep{EP}_yt_v7.mp4' if YT else f'ep{EP}_v7.mp4'
E.render(OUT + name, DUR, shots, ovs, audio, frames_dir=OUT + ('frames_yt' if YT else 'frames'), frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done', name)
