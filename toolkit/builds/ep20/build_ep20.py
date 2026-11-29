import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep20/assets/'
OUT = '/home/claude/remake/ep20/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 88, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={79: 0.32})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = W2[87]['end'] + 0.55
print('dur', round(DUR, 2))
YEL = E.YELLOW
RED, GREY = (215, 45, 45), (40, 40, 40)
f = lambda k, d: float(os.environ.get(k, d))


def pill(text, bg=YEL, fg=(0, 0, 0), size=58):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850)


# ---------- X-ray reveal: photo of the biggest fish scans over into the X-ray, then pushes in on the hidden fish ----------
I5 = Image.open(A + 'i5.png').convert('RGB')
I6 = Image.open(A + 'i6.png').convert('RGB')
INNER = (372, 485)            # centre of the inner fish in image px (720x1280)


class XRay:
    def __init__(self, t0, t1, scan_t, push_t0, ring_t, k1=2.35):
        self.t0, self.t1, self.scan_t, self.push_t0, self.ring_t, self.k1 = t0, t1, scan_t, push_t0, ring_t, k1
        self.k0 = 1.5

    def view(self, t):
        u = E.ease(min(1, max(0, (t - self.push_t0) / (self.t1 - self.push_t0))))
        k = self.k0 * (1.03 + 0.03 * min(1, max(0, (t - self.t0) / 2))) + (self.k1 - self.k0) * u
        cx = 360 + (INNER[0] - 360) * u
        cy = 640 + (INNER[1] - 640) * u
        return k, cx, cy

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        k, cx, cy = self.view(t)
        box = (cx - E.W / 2 / k, cy - E.H / 2 / k, cx + E.W / 2 / k, cy + E.H / 2 / k)
        a = I5.resize((E.W, E.H), Image.BICUBIC, box=box)
        b = I6.resize((E.W, E.H), Image.BICUBIC, box=box)
        s = (t - self.scan_t) / 0.6          # scan bar sweeps top to bottom
        if s <= 0:
            img = a
        elif s >= 1:
            img = b
        else:
            yb = int(E.H * s)
            img = a.copy()
            img.paste(b.crop((0, 0, E.W, yb)), (0, 0))
            d = ImageDraw.Draw(img)
            for i, al in enumerate((60, 120, 255)):
                d.rectangle((0, yb - 6 + i * 3, E.W, yb - 4 + i * 3), fill=(190, 230, 255))
        canvas.paste(img.convert('RGBA'), (0, 0))
        if t >= self.ring_t:   # ring round the hidden fish
            p = E.ease(min(1, (t - self.ring_t) / 0.3))
            X = E.W / 2 + (INNER[0] - cx) * k
            Y = E.H / 2 + (INNER[1] - cy) * k
            rx, ry = 70 * k, 118 * k
            lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            dd.arc((X - rx, Y - ry, X + rx, Y + ry), -90, -90 + 360 * p, fill=(0, 0, 0, 170), width=20)
            dd.arc((X - rx, Y - ry, X + rx, Y + ry), -90, -90 + 360 * p, fill=(*YEL, 255), width=12)
            canvas.alpha_composite(lay)


class Arrow:
    """One clean arrow pointing at the breathing opening."""
    def __init__(self, t0, t1, tip, tail):
        self.t0, self.t1, self.tip, self.tail = t0, t1, tip, tail

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        p = E.ease(min(1, (t - self.t0) / 0.3))
        (x1, y1), (x0, y0) = self.tip, self.tail
        xe, ye = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
        d = ImageDraw.Draw(canvas)
        ang = math.atan2(ye - y0, xe - x0)
        for col, w in (((0, 0, 0, 200), 22), ((*YEL, 255), 13)):
            d.line((x0, y0, xe - 30 * math.cos(ang), ye - 30 * math.sin(ang)), fill=col, width=w)
            hs = 46 if w > 20 else 38
            pts = [(xe, ye), (xe - hs * math.cos(ang - 0.5), ye - hs * math.sin(ang - 0.5)),
                   (xe - hs * math.cos(ang + 0.5), ye - hs * math.sin(ang + 0.5))]
            d.polygon(pts, fill=col)


class Counter:
    """The one meter: fish counted out of the bucket, 1..11, then +4 = 15."""
    def __init__(self, t0, t1, n11_t, plus_t, y=430):
        self.t0, self.t1, self.n11, self.plus, self.y = t0, t1, n11_t, plus_t, y
        self.fb = E.font(E.F_ANTON, 230)
        self.fs = E.font(E.F_MONT, 52, 900)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        if t < self.n11:
            n = 1 + int(10 * E.ease((t - self.t0) / (self.n11 - self.t0)))
        elif t < self.plus:
            n = 11
        else:
            n = 15
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((300, self.y - 170, 780, self.y + 190), radius=40, fill=(10, 14, 22, 200))
        col = YEL if n == 15 else (255, 255, 255)
        d.text((540, self.y - 10), str(n), font=self.fb, fill=col, anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
        d.text((540, self.y + 140), 'FISH', font=self.fs, fill=(255, 255, 255), anchor='mm')
        if self.n11 <= t < self.plus + 0.5 and t >= self.plus - 0.45:
            d.text((850, self.y - 60), '+4', font=E.font(E.F_ANTON, 120), fill=(*YEL, 255), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
        canvas.alpha_composite(lay)


class Inset:
    """Rounded X-ray inset of the nested fish over the final sea cucumber shot."""
    def __init__(self, t0, t1, y=640):
        self.t0, self.t1, self.y = t0, t1, y
        w, h = 520, 600
        cx, cy = INNER
        crop = I6.crop((int(cx - 108), int(cy - 125), int(cx + 108), int(cy + 125))).resize((w, h), Image.LANCZOS)
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=36, fill=255)
        im = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, 0, w + 15, h + 15), radius=42, fill=(*YEL, 255))
        im.paste(crop, (8, 8), m)
        self.img = im

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        s = 1.0 if dt >= 0.18 else 0.6 + 0.4 * E.ease(dt / 0.18)
        im = self.img if s == 1 else self.img.resize((int(self.img.width * s), int(self.img.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.y - im.height / 2)))


# ---------- shots ----------
C1, C2, C3 = A + 'c1.mp4', A + 'c2.mp4', A + 'c3.mp4'
shots = [
    E.ClipShot(C1, 0.0, S(19), src_in=f('C1_IN', '0.0'), src_out=f('C1_OUT', '5.0'), zoom=1.14, zoom_end=1.24, punch=False),     # fish half inside the sea cucumber
    E.ClipShot(C3, S(19), S(31), src_in=f('C3_IN', '0.0'), src_out=f('C3_OUT', '5.0'), punch=False),   # it breathes through its rear
    E.ClipShot(C2, S(31), S(41), src_in=f('C2_IN', '0.3'), src_out=f('C2_OUT', '5.0'), punch=False),   # tail-first entry
    E.StillShot(A + 'i4.png', S(41), S(50), s0=1.12, s1=1.2, c0=(0.5, 0.44), c1=(0.5, 0.42), punch=False),  # the bucket
    E.StillShot(A + 'i5.png', S(50), S(72), s0=1.0, s1=1.0, punch=False),                              # (covered by XRay)
    E.StillShot(A + 'i3.png', S(72), DUR + 0.1, s0=1.05, s1=1.18, c0=(0.5, 0.55), c1=(0.5, 0.58), punch=False),  # head poking out
]

E.GLUE |= {('Fifteen', 'fish'), ('ONE', 'sea'), ('sea', 'cucumber.'), ('biggest', 'fish'), ('a', 'secret'), ('its', 'own.'),
           ('Sea', 'cucumbers'), ('their', 'rear.'), ('sneak', 'inside'), ('and', 'hide.'), ("scientist's", 'bucket'),
           ('after', 'fish.'), ('one', 'X-rayed.'), ('a', 'later'), ('the', 'scan'), ('another', 'fish'), ('that', 'fish.'),
           ('A', 'sixteenth'), ('a', 'backside.')}
emph = {'Fifteen', 'ONE', 'secret', 'breathe', 'rear.', 'sneak', 'inside', 'fish', 'X-rayed.', 'another',
        'ridiculous.', 'sixteenth', 'passenger?', 'backside.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)

pre = [
    XRay(S(50), S(72), scan_t=Se(56) - 0.55, push_t0=S(57), ring_t=S(67)),
    Arrow(S(21), S(31) - 0.03, tip=(f('ARROW_X', '505'), f('ARROW_Y', '925')), tail=(250, 720)),
    Counter(S(45), S(50) - 0.03, n11_t=S(48), plus_t=S(49)),
    Inset(S(75), DUR + 1, y=660),
]
ovs[:0] = pre
ovs += [
    O(pill('BREATHES HERE'), S(22), S(31) - 0.03, 660),
    O(pill('TAIL FIRST'), S(36), S(41) - 0.03, 1460),
    O(pill('X-RAY', bg=GREY, fg=(255, 255, 255)), Se(56), S(67) - 0.03, 1460),
    O(pill('16TH REPORTED'), S(69), S(72) - 0.03, 1460),
]
EP = int(os.environ.get('EP', '20'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, min(6.0, S(21) - 0.03), E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(81), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))
card = E.source_card(['15 fish: Meyer-Rochow (1977) · 16th: his 2016 recollection', 'RECONSTRUCTION · not real footage or a real X-ray'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(78), DUR + 1, E.W / 2, 1470, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
amb = E.decode(A + 'ambience.mp3')
amb = np.concatenate([amb, amb, amb])
amb_len = int(round((S(41) + 0.1) * E.SR))
amb = amb[:amb_len].copy()
fo = int(0.4 * E.SR); ramp = np.linspace(1, 0, fo).reshape((-1,) + (1,) * (amb.ndim - 1)); amb[-fo:] *= ramp
sfx = [
    (amb, 0.0, f('AMB_DB', '-8')),
    (A + 'xray.mp3', Se(56) - 1.05, f('XRAY_DB', '-14')),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.6, 2.0, S(12), S(20), S(24), S(29), S(32), S(36), S(39), S(43), S(47), S(49) + 0.2,
       S(52), Se(56) - 0.25, Se(56) + 0.3, S(62), S(68), S(70), S(73), S(77), S(82), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
