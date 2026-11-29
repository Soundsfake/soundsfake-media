import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
sys.path.insert(0, '/home/claude/remake/ep18')
import sf_engine as E

A = '/home/claude/remake/ep18/assets/'
OUT = '/home/claude/remake/ep18/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 83, len(words)
vo = E.decode(A + 'vo.mp3')
PAUSE = float(os.environ.get('PAUSE', '1.3'))
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={71: 0.32})
# open a gap after "...belly button." so the extraction gets room to play
# splice at the quietest 20 ms between "button" and "It" (measured; transcript timings run late here)
_mono = vo_t.mean(1) if vo_t.ndim > 1 else vo_t
_w = int(0.02 * E.SR)
_lo, _hi = int(W2[62]['start'] * E.SR), int((W2[63]['end'] + 0.05) * E.SR)
_rms = [np.sqrt((_mono[i:i + _w] ** 2).mean()) for i in range(_lo, _hi - _w, _w // 4)]
_rms = np.array(_rms)
_q = np.where(_rms <= _rms.min() * 3.2)[0]          # the quiet run (within ~10 dB of the floor)
_ni = _lo + int(np.median(_q)) * (_w // 4) + _w // 2
print('splice at', round(_ni / E.SR, 3))
_gap = np.zeros((int(round(PAUSE * E.SR)),) + vo_t.shape[1:], dtype=vo_t.dtype)
_f = int(0.012 * E.SR)
_a, _b = vo_t[:_ni].copy(), vo_t[_ni:].copy()
_ramp = np.linspace(1, 0, _f).reshape((-1,) + (1,) * (vo_t.ndim - 1))
_a[-_f:] *= _ramp; _b[:_f] *= _ramp[::-1]
vo_t = np.concatenate([_a, _gap, _b])
for _w in W2[63:]:
    _w['start'] += PAUSE; _w['end'] += PAUSE
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = W2[82]['end'] + 0.55
print('dur', round(DUR, 2))
YEL = E.YELLOW
RED, GREY = (215, 45, 45), (40, 40, 40)


def pill(text, bg=YEL, fg=(0, 0, 0), size=58, arrow=False):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850, arrow=arrow)


# ---------- cross-section: painted stone (n2a pale / n2b black top) built up over the empty pocket (n2) ----------
N2 = np.array(Image.open(A + 'n2.png').convert('RGB')).astype(np.float32)
N2A = np.array(Image.open(A + 'n2a.png').convert('RGB')).astype(np.float32)
N2B = np.array(Image.open(A + 'n2b.png').convert('RGB')).astype(np.float32)
PX, PY, QX, QY, K0 = 362, 625, 540, 800, 2.4
UL, UR, UT, UB = 299, 425, 462, 802
URAD = (UR - UL) / 2
UCY = UB - URAD
_yy, _xx = np.mgrid[0:1280, 0:720].astype(np.float32)
_um = Image.new('L', (720, 1280), 0)
_d = ImageDraw.Draw(_um)
_d.rectangle((UL, UT - 30, UR, UCY), fill=255)
_d.ellipse((UL, UCY - URAD, UR, UCY + URAD), fill=255)
UMASK = np.array(_um.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
_xc = np.clip((_xx - (UL + UR) / 2) / URAD, -1, 1)
_rng = np.random.default_rng(7)
_edge = np.array(Image.fromarray((_rng.random((40, 23)) * 255).astype(np.uint8)).resize((720, 1280), Image.BICUBIC)).astype(np.float32) / 255
rng = np.random.default_rng(18)


class CrossSection:
    """Cut-through: reveal the hidden stone, then rebuild it layer by layer, then the top turns black."""
    def __init__(self, t0, t1, reveal_t, reset_t, fill_t0, fill_t1, dark_t0, dark_t1):
        self.t0, self.t1 = t0, t1
        self.reveal_t, self.reset_t = reveal_t, reset_t
        self.fill_t0, self.fill_t1, self.dark_t0, self.dark_t1 = fill_t0, fill_t1, dark_t0, dark_t1
        n = 42
        ts = np.linspace(fill_t0 - 0.35, fill_t1 - 0.6, n) + rng.uniform(-0.08, 0.08, n)
        self.parts = [(float(t), float(rng.uniform(UL + 18, UR - 18)), int(rng.integers(0, 3)),
                       float(rng.uniform(13, 20)), float(rng.uniform(0, 6.28))) for t in ts]

    def k(self, t):
        u = (t - self.t0) / max(0.1, self.t1 - self.t0)
        return K0 * (1.0 + 0.07 * E.ease(u))

    def to_canvas(self, x, y, k):
        return QX + (x - PX) * k, QY + (y - PY) * k

    def fill_y(self, fill):
        return UB - fill * (UB - UT)

    def frame_img(self, t):
        """Compose the 720x1280 illustration for time t."""
        if t < self.reset_t:
            r = 0.14 + 0.86 * E.ease(min(1, max(0, (t - self.reveal_t) / 0.75)))
            ycut = UT + r * (UB - UT)
            show = np.clip((ycut - _yy) / 4.0, 0, 1) * UMASK
            fade = 1.0 if t < self.reset_t - 0.18 else max(0.0, (self.reset_t - t) / 0.18)
            show *= fade
            img = N2B * show[..., None] + N2 * (1 - show[..., None])
            base = N2B
            return img, base, None
        fill = E.ease(min(1, max(0, (t - self.fill_t0) / (self.fill_t1 - self.fill_t0))))
        fill = 0.03 + 0.97 * fill
        dark = E.ease(min(1, max(0, (t - self.dark_t0) / (self.dark_t1 - self.dark_t0))))
        stone = N2A * (1 - dark) + N2B * dark
        fy = self.fill_y(fill) + 5 * (_edge - 0.5) - 6 * (1 - _xc ** 2)
        show = np.clip((_yy - fy) / 2.5, 0, 1) * UMASK
        img = stone * show[..., None] + N2 * (1 - show[..., None])
        # outside the pocket use the painted base so walls never jump
        outside = 1 - UMASK
        img = img * (1 - outside[..., None]) + stone * outside[..., None]
        return img, stone, fill

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        k = self.k(t)
        img, base, fill = self.frame_img(t)
        if t < self.reset_t:   # outside the pocket keep the painted walls too
            outside = 1 - UMASK
            img = img * (1 - outside[..., None]) + N2A * outside[..., None]
        pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        x0, y0 = PX - QX / k, PY - QY / k
        bg = pil.resize((E.W, E.H), Image.BICUBIC, box=(x0, y0, x0 + E.W / k, y0 + E.H / k))
        canvas.paste(bg.convert('RGBA'), (0, 0))
        d = ImageDraw.Draw(canvas)
        # top face of the growing plug (a soft pale ellipse so it reads as 3-D)
        if fill is not None and fill < 0.995:
            fy = self.fill_y(fill)
            half = URAD if fy < UCY else math.sqrt(max(0.0, URAD ** 2 - (fy - UCY) ** 2))
            if half > 6:
                cx, cy = self.to_canvas((UL + UR) / 2, fy - 4, k)
                lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
                ImageDraw.Draw(lay).ellipse((cx - half * k * 0.96, cy - 7 * k / 2.4 * 2.2, cx + half * k * 0.96, cy + 7 * k / 2.4 * 2.2), fill=(245, 230, 195, 150))
                canvas.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
        # falling flakes and oil drops
        if self.fill_t0 - 0.4 <= t < self.fill_t1 + 0.2:
            for (ts, x, kind, sz, rot) in self.parts:
                if not (ts <= t < ts + 0.55):
                    continue
                u = (t - ts) / 0.55
                land = 0.03 + 0.97 * E.ease(min(1, max(0, (ts + 0.55 - self.fill_t0) / (self.fill_t1 - self.fill_t0))))
                y_land = self.fill_y(land) + 4
                y_img = (UT - 80) + (y_land - (UT - 80)) * (u ** 1.6)
                X, Y = self.to_canvas(x, y_img, k)
                s = sz * k / 1.62
                if kind == 2:
                    d.ellipse((X - s * 0.7, Y - s, X + s * 0.7, Y + s * 0.8), fill=(200, 140, 50, 235), outline=(120, 80, 20, 255), width=2)
                    d.ellipse((X - s * 0.3, Y - s * 0.6, X - s * 0.05, Y - s * 0.25), fill=(255, 235, 180, 220))
                else:
                    a = rot + u * 3
                    pts = [(X + s * 1.6 * math.cos(a + i * 2.1) * (1 if i % 2 else 0.55),
                            Y + s * 0.8 * math.sin(a + i * 2.1)) for i in range(6)]
                    d.polygon(pts, fill=(238, 226, 196, 245), outline=(150, 130, 95, 255))


class Ring:
    """A yellow ring that draws itself round the black dot."""
    def __init__(self, t0, t1, cx, cy, rx, ry):
        self.t0, self.t1, self.cx, self.cy, self.rx, self.ry = t0, t1, cx, cy, rx, ry

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        p = E.ease(min(1, (t - self.t0) / 0.3))
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        box = (self.cx - self.rx, self.cy - self.ry, self.cx + self.rx, self.cy + self.ry)
        d.arc(box, -90, -90 + 360 * p, fill=(0, 0, 0, 160), width=20)
        d.arc(box, -90, -90 + 360 * p, fill=(*YEL, 255), width=12)
        canvas.alpha_composite(lay)


class Ruler:
    """A ruler that draws across the stone, then the 3.5 cm figure."""
    def __init__(self, t0, t1, done_t, x0, x1, y, stone_y):
        self.t0, self.t1, self.done_t, self.x0, self.x1, self.y, self.sy = t0, t1, done_t, x0, x1, y, stone_y
        self.f = E.font(E.F_MONT, 30, 900)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = (t - self.t0) / (self.t1 - self.t0)
        x0 = self.x0[0] + (self.x0[1] - self.x0[0]) * u
        x1 = self.x1[0] + (self.x1[1] - self.x1[0]) * u
        p = E.ease(min(1, max(0, (t - self.t0) / (self.done_t - self.t0))))
        d = ImageDraw.Draw(canvas)
        xe = x0 + (x1 - x0) * p
        y = self.y
        # guide lines down to the stone edges
        for xx in (x0, xe):
            for yy in range(int(y + 40), int(self.sy), 22):
                d.line((xx, yy, xx, yy + 11), fill=(255, 255, 255, 230), width=4)
        d.rounded_rectangle((x0 - 14, y - 34, xe + 14, y + 34), radius=10, fill=(*YEL, 250), outline=(0, 0, 0, 255), width=4)
        mm = 35
        for i in range(mm + 1):
            xx = x0 + (x1 - x0) * i / mm
            if xx > xe:
                break
            L = 30 if i % 10 == 0 else (20 if i % 5 == 0 else 12)
            d.line((xx, y - 34, xx, y - 34 + L), fill=(0, 0, 0, 255), width=3)
            if i % 10 == 0 and i:
                d.text((xx, y + 14), f'{i // 10}', font=self.f, fill=(0, 0, 0, 255), anchor='mm')


class Big:
    """Big figure that slams in."""
    def __init__(self, t0, t1, text, y, size=220, col=YEL):
        self.t0, self.t1, self.y = t0, t1, y
        f = E.font(E.F_ANTON, size)
        w = int(f.getlength(text)) + 60
        im = Image.new('RGBA', (w, int(size * 1.35)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((w / 2, im.height / 2), text, font=f, fill=col, anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0))
        self.img = im

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        s = 1.0 if dt >= 0.14 else 1.5 - 0.5 * E.ease(dt / 0.14)
        im = self.img if s == 1 else self.img.resize((int(self.img.width * s), int(self.img.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.y - im.height / 2)))


# ---------- shots ----------
C1, C2, C3 = A + 'c1.mp4', A + 'c2.mp4', A + 'c3.mp4'
C4 = A + os.environ.get('C4', 'c4.mp4')
C4_IN, C4_OUT = float(os.environ.get('C4_IN', '0.3')), float(os.environ.get('C4_OUT', '4.6'))
POP_AT = float(os.environ.get('POP_AT', '3.6'))   # seconds into the source clip where the stone comes free
shots = [
    E.ClipShot(C1, 0.0, S(24), src_in=0.0, src_out=5.0, zoom=1.12, zoom_end=1.38, punch=False),   # hook: the plug in the navel
    E.StillShot(A + 'n2.png', S(24), S(54), s0=1.0, s1=1.0, punch=False),                          # (covered by CrossSection)
    E.ClipShot(C4, S(54), S(63), src_in=C4_IN, src_out=C4_OUT, punch=False),                       # tweezers pull the whole stone out
    E.ClipShot(C2, S(63), S(71), src_in=0.0, src_out=2.6, punch=False),                            # the specimen, measured
    E.ClipShot(C3, S(71), DUR + 0.1, src_in=0.0, src_out=5.0, punch=False),                        # orbit to the pale underside
]

E.GLUE |= {('belly', 'button'), ('belly', 'button.'), ('a', 'stone.'), ('only', 'the'), ('skin', 'oil'), ('hard', 'lump,'),
           ('almost', 'black.'), ('three', 'and'), ('a', 'half'), ('on', 'top,'), ('own', 'skin.')}
emph = {'stone.', 'years', 'hurting.', 'black', 'dot', 'top.', 'Dead', 'skin', 'oil', 'hard', 'lump,', 'black.',
        'three', 'half', 'centimetres', 'Black', 'top,', 'pale', 'underneath.', 'own', 'skin.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)

k_end = 1.38
zc = lambda t: 1.12 + (k_end - 1.12) * E.ease(t / S(24))
ring_t = S(18)
z = zc(ring_t + 0.6)
cxr, cyr = 540 + (548 - 540) * z, 960 + (950 - 960) * z
pre = [
    CrossSection(S(24), S(54), reveal_t=S(24), reset_t=S(27), fill_t0=S(27) + 0.15, fill_t1=S(46) + 0.1,
                 dark_t0=S(50), dark_t1=Se(53)),
    Ring(ring_t, S(24), cxr, cyr, 155 * z, 245 * z),
    Ruler(S(65), S(71), Se(69), x0=(205, 212), x1=(885, 900), y=575, stone_y=690),
    Big(S(65), S(71), '3.5 CM', 410, size=200),
]
ovs[:0] = pre
ovs += [
    O(pill('PAINLESS FOR YEARS'), S(13), S(16) - 0.03, 1460),
    O(pill('ONLY THE TOP', bg=RED, fg=(255, 255, 255)), S(24), S(27) - 0.03, 1460),
    O(pill('DEAD SKIN + SKIN OIL'), S(28), S(39) - 0.03, 1460),
    O(pill('PACKED HARD'), S(46), S(50) - 0.03, 1460),
    O(pill('REAL CASE · 2016', bg=GREY, fg=(255, 255, 255)), S(56), S(63) - 0.03, 1460),
    O(pill("DON'T DIG AT IT · SEE A DOCTOR", bg=GREY, fg=(255, 255, 255), size=46), S(76), DUR + 1, 430),
]
EP = int(os.environ.get('EP', '18'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, S(24) - 0.03, E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(79), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))
card = E.source_card(['Mihara, J Gen Intern Med 2016 · 3.5 × 3 × 1 cm', 'RECONSTRUCTION · not real footage'], pill_text='CASE REPORT')
ovs.append(E.Overlay(card, S(79), DUR + 1, E.W / 2, 1470, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'pop.mp3', max(Se(62) + 0.08, S(54) + (POP_AT - C4_IN) * (S(63) - S(54)) / (C4_OUT - C4_IN)), float(os.environ.get('POP_DB', '-9'))),
    (A + 'clink.mp3', Se(69) - 0.05, float(os.environ.get('CLINK_DB', '-12'))),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx, music_db_gap=-21.0)
key = [0.0, 0.6, S(4), S(13), S(19), S(23), S(25), S(26), S(29), S(33), S(38), S(44), S(48), S(52), S(54),
       S(56), S(60), S(66), Se(69), S(72), S(77), S(80), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
