import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep15/assets/'
OUT = '/home/claude/remake/ep15/out/'
TIKTOK = os.environ.get('TIKTOK') == '1'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 84, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={62: 0.32})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = W2[83]['end'] + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW
CARD_Y, CARD_R = (255, 214, 0), (226, 30, 40)
RED, GREY = (220, 45, 45), (40, 40, 40)


def pill(text, bg=YEL, fg=(0, 0, 0), size=58, arrow=False):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850, arrow=arrow)


def card_img(col, w=150, num=None, outline_only=False, alpha=255):
    h = int(w * 1.38)
    im = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if outline_only:
        d.rounded_rectangle((12, 12, 12 + w, 12 + h), radius=int(w * 0.09), outline=(*col, alpha), width=max(6, w // 18))
        return im
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((18, 20, 18 + w, 20 + h), radius=int(w * 0.09), fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.rounded_rectangle((12, 12, 12 + w, 12 + h), radius=int(w * 0.09), fill=(*col, alpha), outline=(255, 255, 255, alpha), width=max(3, w // 40))
    if num is not None:
        f = E.font(E.F_ANTON, int(w * 0.62))
        d.text((12 + w / 2, 12 + h / 2), str(num), font=f, fill=(0, 0, 0, 200), anchor='mm')
    return im


def rot(im, a):
    return im.rotate(a, expand=True, resample=Image.BICUBIC)


class HookCards:
    """Three fanned yellow cards (the cover) -> collapse to one on 'ONE' -> fan out 1, 2, 3 on 'THREE yellow cards'."""
    def __init__(self, t1, cy=1090, w=150):
        self.t1, self.cy, self.w = t1, cy, w
        self.cards = [rot(card_img(CARD_Y, w, n), a) for n, a in ((1, 14), (2, 0), (3, -14))]
        self.cov = [rot(card_img(CARD_Y, w), a) for a in (14, 0, -14)]
        self.one = card_img(CARD_Y, w, 1)

    def draw(self, canvas, t):
        if t >= self.t1:
            return
        if t < S(5):  # cover state: three blank fanned cards
            imgs, spread = self.cov, 1.0
            if t > S(5) - 0.25:
                spread = max(0.0, (S(5) - t) / 0.25)
        elif t < S(7):
            imgs, spread = [self.one], 0
        else:
            k = min(3, 1 + int((t - S(7)) / max(0.05, (S(9) - S(7)) / 2)))
            imgs, spread = self.cards[:k], 1.0
        n = len(imgs)
        for i, im in enumerate(imgs):
            off = (i - (n - 1) / 2) * 190 * spread if n > 1 else 0
            canvas.alpha_composite(im, (int(E.W / 2 + off - im.width / 2), int(self.cy - im.height / 2 + abs(off) * 0.12)))
        if t > self.t1 - 0.2:
            pass


class Tracker:
    """Booking tracker: three yellow slots + one red slot. Slots fill at the given times; the red slot can flash empty."""
    def __init__(self, t0, t1, y, fills, red_fill, flash=None):
        self.t0, self.t1, self.y, self.fills, self.red_fill, self.flash = t0, t1, y, fills, red_fill, flash
        self.w = 74
        self.slotY = card_img(CARD_Y, self.w, outline_only=True, alpha=200)
        self.slotR = card_img(CARD_R, self.w, outline_only=True, alpha=200)
        self.fullY = card_img(CARD_Y, self.w)
        self.fullR = card_img(CARD_R, self.w)
        f = E.font(E.F_MONT, 30, 850)
        self.lab = E.pill_img('BOOKINGS', size=30, fg=(255, 255, 255), bg=(0, 0, 0, 170), pad=(16, 8), weight=850)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        gap = 22
        sw = self.slotY.width
        total = 4 * sw + 3 * gap + 30
        x0 = E.W / 2 - total / 2
        bg = Image.new('RGBA', (int(total + 40), sw * 2), (0, 0, 0, 0))
        ImageDraw.Draw(bg).rounded_rectangle((0, 0, bg.width - 1, int(self.slotY.height + 30)), radius=22, fill=(10, 10, 12, 170))
        canvas.alpha_composite(bg, (int(x0 - 20), int(self.y - 15)))
        for i in range(3):
            x = x0 + i * (sw + gap)
            ft = self.fills[i]
            if ft is not None and t >= ft:
                im = self.fullY
                dt = t - ft
                if dt < 0.15:
                    s = 1.5 - 0.5 * E.ease(dt / 0.15)
                    im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
                canvas.alpha_composite(im, (int(x + sw / 2 - im.width / 2), int(self.y + self.slotY.height / 2 - im.height / 2)))
            else:
                canvas.alpha_composite(self.slotY, (int(x), int(self.y)))
        x = x0 + 3 * (sw + gap) + 30
        if self.red_fill is not None and t >= self.red_fill:
            im = self.fullR
            dt = t - self.red_fill
            if dt < 0.15:
                s = 1.6 - 0.6 * E.ease(dt / 0.15)
                im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
            canvas.alpha_composite(im, (int(x + sw / 2 - im.width / 2), int(self.y + self.slotY.height / 2 - im.height / 2)))
        else:
            show = True
            if self.flash and self.flash[0] <= t < self.flash[1]:
                show = int((t - self.flash[0]) * 6) % 2 == 0
                if show:
                    big = card_img(CARD_R, self.w, outline_only=True, alpha=255)
                    canvas.alpha_composite(big, (int(x), int(self.y)))
                    continue_draw = False
            if show:
                canvas.alpha_composite(self.slotR, (int(x), int(self.y)))


class BigCard:
    """A big card that slams in, holds, and shrinks away."""
    def __init__(self, t0, t1, col, x, y, w=300, num=None, angle=-8, outline=False, blink=False):
        self.t0, self.t1, self.x, self.y, self.blink = t0, t1, x, y, blink
        self.img = rot(card_img(col, w, num, outline_only=outline), angle)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        if self.blink and int(dt * 6) % 2 == 1:
            return
        s = 1.0 if dt >= 0.14 else 1.7 - 0.7 * E.ease(dt / 0.14)
        rem = self.t1 - t
        if rem < 0.12:
            s *= max(0.05, rem / 0.12)
        im = self.img if s == 1.0 else self.img.resize((max(1, int(self.img.width * s)), max(1, int(self.img.height * s))), Image.BILINEAR)
        canvas.alpha_composite(im, (int(self.x - im.width / 2), int(self.y - im.height / 2)))


class Clock:
    """Match clock: 90:00 ticking into stoppage, then FULL TIME."""
    def __init__(self, t0, t1, t_ft, y=430):
        self.t0, self.t1, self.t_ft, self.y = t0, t1, t_ft, y
        self.f = E.font(E.F_ANTON, 110)
        self.fs = E.font(E.F_MONT, 40, 850)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        ft = t >= self.t_ft
        txt = 'FULL TIME' if ft else '90+'
        w = 560
        im = Image.new('RGBA', (w, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 169), radius=26, fill=(12, 12, 14, 230), outline=(255, 255, 255, 70), width=3)
        if ft:
            d.rounded_rectangle((14, 14, w - 15, 155), radius=18, fill=(*YEL, 255))
            d.text((w / 2, 88), txt, font=self.f, fill=(0, 0, 0), anchor='mm')
        else:
            d.text((w / 2, 88), txt, font=self.f, fill=(255, 255, 255), anchor='mm')
        dt = t - (self.t_ft if ft else self.t0)
        s = 1.0 if dt >= 0.12 else 1.25 - 0.25 * E.ease(dt / 0.12)
        if s != 1.0:
            im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.y - im.height / 2)))


class Dim:
    def __init__(self, t0, t1, a=150):
        self.t0, self.t1, self.a = t0, t1, a
        self.L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, a))

    def draw(self, canvas, t):
        if self.t0 <= t < self.t1:
            k = min(1.0, (t - self.t0) / 0.15)
            if k < 1:
                L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, int(self.a * k)))
                canvas.alpha_composite(L)
            else:
                canvas.alpha_composite(self.L)


def coffee_img(size=150):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = size
    d.rounded_rectangle((s * 0.18, s * 0.34, s * 0.70, s * 0.92), radius=int(s * 0.08), fill=(255, 255, 255, 255), outline=(60, 40, 30, 255), width=5)
    d.ellipse((s * 0.62, s * 0.46, s * 0.90, s * 0.74), outline=(60, 40, 30, 255), width=9)
    d.rectangle((s * 0.22, s * 0.38, s * 0.66, s * 0.47), fill=(120, 72, 40, 255))
    for i, x in enumerate((0.32, 0.44, 0.56)):
        d.arc((s * (x - 0.05), s * 0.06, s * (x + 0.05), s * 0.30), 250, 110, fill=(240, 240, 240, 230), width=5)
    return im


class Loyalty:
    """Coffee-shop style loyalty card: 3 yellow-card stamps, 4th slot = FREE coffee."""
    def __init__(self, t0, t1, y, stamps, coffee_t):
        self.t0, self.t1, self.y, self.stamps, self.coffee_t = t0, t1, y, stamps, coffee_t
        w, h = 900, 470
        base = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(base)
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 24, w + 10, h + 14), radius=40, fill=(0, 0, 0, 140))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        d.rounded_rectangle((10, 10, w + 10, h + 10), radius=40, fill=(250, 244, 230, 255), outline=(60, 40, 30, 255), width=6)
        ft = E.font(E.F_MONT, 50, 900)
        fs = E.font(E.F_MONT, 30, 700)
        d.text((10 + w / 2, 80), "REFEREE'S LOYALTY CARD", font=ft, fill=(60, 40, 30), anchor='mm')
        d.text((10 + w / 2, 128), 'Collect 4 bookings, get a free coffee', font=fs, fill=(110, 90, 70), anchor='mm')
        self.slots = []
        sx = 10 + 60
        for i in range(4):
            cx = sx + 100 + i * 190
            cy = 300
            d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), outline=(150, 130, 110, 255), width=5)
            self.slots.append((cx, cy))
        d.text((self.slots[3][0], 410), 'FREE', font=E.font(E.F_MONT, 32, 900), fill=(60, 40, 30), anchor='mm')
        self.base = base
        self.stamp = rot(card_img(CARD_Y, 82), -12)
        self.cup = coffee_img(140)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        s = 1.0 if dt >= 0.18 else 0.6 + 0.4 * E.ease(dt / 0.18)
        im = self.base.copy()
        for (cx, cy), st in zip(self.slots[:3], self.stamps):
            if t >= st:
                k = t - st
                sc = 1.0 if k >= 0.12 else 1.6 - 0.6 * E.ease(k / 0.12)
                p = self.stamp if sc == 1 else self.stamp.resize((int(self.stamp.width * sc), int(self.stamp.height * sc)), Image.BILINEAR)
                im.alpha_composite(p, (int(cx - p.width / 2), int(cy - p.height / 2)))
        if t >= self.coffee_t:
            k = t - self.coffee_t
            sc = 1.0 if k >= 0.18 else 0.3 + 0.7 * E.ease(k / 0.18)
            cx, cy = self.slots[3]
            p = self.cup if sc == 1 else self.cup.resize((int(self.cup.width * sc), int(self.cup.height * sc)), Image.BILINEAR)
            im.alpha_composite(p, (int(cx - p.width / 2), int(cy - p.height / 2)))
        if s != 1.0:
            im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.y - im.height / 2)))


# ---------- shots ----------
V1 = A + 'v1_card.mp4'
V1_OUT = float(os.environ.get('V1_OUT', '5.0'))
shots = [
    E.ClipShot(V1, 0.0, S(10), src_in=0.0, src_out=2.4, punch=False),                                   # hook: ref shakes the card (clip after 2.5 s: odd red cheeks, unused)
    E.StillShot(A + 'i2b.png', S(10), S(15), s0=1.35, s1=1.45, c0=(0.8, 0.36), c1=(0.8, 0.34)),          # he kept playing: defender strolls off grinning
    E.StillShot(A + 'i1.png', S(15), S(23), s0=1.0, s1=1.12, c0=(0.5, 0.5), c1=(0.42, 0.36)),           # first booking
    E.StillShot(A + 'i2b.png', S(23), S(36), s0=1.0, s1=1.1, c0=(0.5, 0.5), c1=(0.38, 0.4)),             # second booking, ref writing
    E.StillShot(A + 'i2b.png', S(36), S(42), s0=1.15, s1=1.22, c0=(0.74, 0.38), c1=(0.76, 0.38)),       # he stays on the pitch
    E.StillShot(A + 'i1.png', S(42), S(47), s0=1.3, s1=1.2, c0=(0.5, 0.18), c1=(0.5, 0.2)),            # stadium / final whistle
    E.StillShot(A + 'i3.png', S(47), S(62), s0=1.0, s1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.38)),            # confrontation, third yellow, red
    E.StillShot(A + 'i1.png', S(62), DUR + 0.1, s0=1.05, s1=1.15, c0=(0.5, 0.45), c1=(0.5, 0.4)),       # loyalty card payoff
]

E.GLUE |= {('yellow', 'cards.'), ('red', 'card.'), ('THIRD', 'time.'), ('the', 'red.'), ('loyalty', 'card.'), ('free', 'coffee.'), ('final', 'whistle')}
emph = {'ONE', 'THREE', 'booked.', 'AGAIN,', 'missed', 'red', 'card.', 'THIRD', 'time.', 'THEN', 'red.', 'loyalty', 'free', 'coffee.', 'playing.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)

fills = [Se(21) - 0.15, Se(28) - 0.2, S(55)]
pre = []
if not TIKTOK:
    # frame one = cover: title over the three fanned cards
    t_img = Image.new('RGBA', (1080, 330), (0, 0, 0, 0))
    td = ImageDraw.Draw(t_img)
    f1 = E.font(E.F_ANTON, 150)
    for i, (txt, col) in enumerate((('THREE', (255, 255, 255)), ('YELLOWS?!', CARD_Y))):
        y = 80 + i * 160
        td.text((540, y), txt, font=f1, fill=(0, 0, 0), anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0))
        td.text((540, y), txt, font=f1, fill=col, anchor='mm')
    pre.append(E.Overlay(t_img, 0.0, S(5), 540, 820, pop=False, fade=0.15))
pre += [
    HookCards(S(10) + 0.25, cy=1080),
    Tracker(S(15), S(62) + 0.35, 1545, fills, S(61), flash=(S(33), S(36))),
    BigCard(fills[0], S(23), CARD_Y, 540, 900, num=1),
    BigCard(fills[1], S(32), CARD_Y, 540, 900, num=2),
    BigCard(S(33), S(36), CARD_R, 540, 900, outline=True, blink=True, angle=6),
    Clock(S(42), S(47) + 0.6, S(45) + 0.1, y=760),
    BigCard(S(55), S(59), CARD_Y, 540, 880, num=3),
    BigCard(S(61) - 0.05, S(62) + 0.45, CARD_R, 540, 880, angle=8, w=330),
    Dim(S(62) + 0.35, DUR + 1, 140),
    Loyalty(S(62) + 0.4, DUR + 1, 800, [S(72), S(72) + 0.18, S(72) + 0.36], S(82)),
]
ovs[:0] = pre
ovs += [
    O(E.label_img('2006 WORLD CUP', size=50), S(15), S(20), 1460),
    O(pill('FIRST WARNING'), S(20), S(23) - 0.03, 1460),
    O(pill('SECOND YELLOW… NO RED', bg=RED, fg=(255, 255, 255)), S(33), S(42) - 0.03, 1460),
    O(pill('STILL PLAYING'), S(11), S(15) - 0.03, 1460),
    O(pill('THIRD YELLOW'), S(55), S(57) - 0.03, 1460),
    O(E.label_img('CROATIA 2–2 AUSTRALIA', size=50), S(57), S(62) - 0.03, 1460),
]
EP = int(os.environ.get('EP', '15'))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
sport = E.pill_img('SPORT', size=36, fg=(255, 255, 255), bg=(30, 120, 60, 235), pad=(18, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
ovs.append(E.Overlay(sport, 0.25, DUR + 1, 60 + tag.width + 16 + sport.width / 2, 250, pop=True, fade=0.12))
rec = E.pill_img('RECONSTRUCTION', size=28, fg=(255, 255, 255), bg=(0, 0, 0, 170), pad=(16, 8), weight=750)
ovs.append(E.Overlay(rec, 0.25, DUR + 1, 60 + rec.width / 2, 312, pop=False, fade=0))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(74), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))
if not TIKTOK:
    card = E.source_card(['World Cup 2006 · Croatia 2–2 Australia', 'Ref Graham Poll · 3 yellows to Josip Šimunić'], pill_text='TRUE STORY')
    ovs.append(E.Overlay(card, S(74), DUR + 1, E.W / 2, 1480, pop=True, fade=0))
else:
    f = E.font(E.F_MONT, 34, 650)
    lines = ['World Cup 2006 · Croatia 2–2 Australia', 'Ref Graham Poll · 3 yellows to Josip Šimunić']
    w = int(max(f.getlength(l) for l in lines)) + 56
    im = Image.new('RGBA', (w, 2 * 48 + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, im.height - 1), radius=26, fill=(12, 12, 12, 185))
    for i, l in enumerate(lines):
        d.text((w / 2, 44 + i * 48), l, font=f, fill=(255, 255, 255), anchor='mm')
    ovs.append(E.Overlay(im, S(74), DUR + 1, E.W / 2, 1480, pop=True, fade=0))


def thump(dur=0.18, f0=110):
    n = int(E.SR * dur); tt = np.arange(n) / E.SR
    s = np.sin(2 * np.pi * f0 * tt * (1 - 0.4 * tt / dur)) * np.exp(-tt * 28)
    s += 0.25 * np.random.RandomState(1).randn(n) * np.exp(-tt * 60)
    s = (s / np.abs(s).max() * 0.7).astype(np.float32)
    return np.stack([s, s], 1)


music = E.decode(A + 'music.mp3')
st = thump()
sfx = [
    (A + 'crowd.mp3', 0.0, -21.0),
    (A + 'whistle.mp3', fills[0] - 0.1, -15.0),
    (A + 'whistle.mp3', fills[1] - 0.1, -15.0),
    (A + 'crowd.mp3', S(23), -22.0),
    (A + 'whistle.mp3', S(45) - 0.05, -10.0),
    (A + 'whistle.mp3', S(45) + 0.45, -12.0),
    (A + 'crowd.mp3', S(47), -21.0),
    (A + 'whistle.mp3', S(55) - 0.1, -14.0),
    (st, S(72), -9.0), (st, S(72) + 0.18, -9.0), (st, S(72) + 0.36, -9.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.6, S(6), S(8), S(9) + 0.1, S(12), S(17), S(21), S(25), S(29), S(34), S(39), S(44), S(46), S(50), S(56), S(60), S(61) + 0.1, S(64), S(73), S(78), S(83), DUR - 0.05]
name = f'ep{EP}_v7' + ('_tiktok' if TIKTOK else '')
E.render(OUT + name + '.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
