import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep19/assets/'
OUT = '/home/claude/remake/ep19/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 75, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={70: 0.32})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = W2[74]['end'] + 0.55
print('dur', round(DUR, 2))
YEL = E.YELLOW
RED, GREY, BLUE = (215, 45, 45), (40, 40, 40), (25, 70, 190)

# reuse Stamp from the Episode 13 build
_src = open('/home/claude/remake/ep13/build_ep13.py').read()
_ns = {'E': E, 'Image': Image, 'ImageDraw': ImageDraw, 'ImageFilter': ImageFilter, 'math': math, 'np': np, 'RED': RED, 'YEL': YEL}
exec(_src[_src.index('class Stamp'):_src.index('class Arrow')], _ns)
Stamp = _ns['Stamp']


def pill(text, bg=YEL, fg=(0, 0, 0), size=58):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850)


class Dim:
    def __init__(self, t0, t1, a=150):
        self.t0, self.t1, self.a = t0, t1, a

    def draw(self, canvas, t):
        if self.t0 <= t < self.t1:
            k = min(1.0, (t - self.t0) / 0.2)
            canvas.alpha_composite(Image.new('RGBA', canvas.size, (0, 0, 0, int(self.a * k))))


class Tower:
    """F1-style timing tower, P1-P20. The highlighted car sits at P15, then climbs to P1 between climb_t0 and climb_t1."""
    def __init__(self, t0, t1, climb_t0=None, climb_t1=None, x=1050, y=330, row=44):
        self.t0, self.t1, self.c0, self.c1 = t0, t1, climb_t0, climb_t1
        self.x, self.y, self.row = x, y, row
        self.f = E.font(E.F_MONT, 30, 900)
        self.fb = E.font(E.F_MONT, 32, 900)

    def pos(self, t):
        if self.c0 is None or t < self.c0:
            return 15.0
        u = E.ease(min(1, (t - self.c0) / (self.c1 - self.c0)))
        return 15.0 - 14.0 * u

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        a = min(1.0, (t - self.t0) / 0.2)
        w, rh = 340, self.row
        x1 = self.x; x0 = x1 - w
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x0 - 10, self.y - 10, x1 + 10, self.y + 20 * rh + 10), radius=16, fill=(10, 12, 20, 215))
        p = self.pos(t)
        hp = int(round(p))
        others = [i for i in range(1, 21)]
        # rows: everyone else shuffles down as the highlight climbs
        for i in range(1, 21):
            yy = self.y + (i - 1) * rh
            d.text((x0 + 12, yy + rh / 2), f'P{i}', font=self.f, fill=(200, 200, 200, 255), anchor='lm')
            if i != hp:
                d.rounded_rectangle((x0 + 90, yy + 11, x1 - 14, yy + rh - 11), radius=6, fill=(70, 74, 88, 255))
        yy = self.y + (p - 1) * rh
        d.rounded_rectangle((x0 - 4, yy + 2, x1 + 4, yy + rh - 2), radius=8, fill=(*YEL, 255))
        d.rounded_rectangle((x0 + 2, yy + 6, x0 + 14, yy + rh - 6), radius=3, fill=(*BLUE, 255))
        d.text((x0 + 24, yy + rh / 2), f'P{max(1, int(round(p)))}', font=self.fb, fill=(0, 0, 0, 255), anchor='lm')
        d.text((x0 + 104, yy + rh / 2), 'ALONSO', font=self.fb, fill=(0, 0, 0, 255), anchor='lm')
        if a < 1:
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
        canvas.alpha_composite(lay)


class Big:
    def __init__(self, t0, t1, text, y, size=200, col=YEL):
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


class Calendar:
    """Tear-off calendar: 2008 flips to 2009 at flip_t."""
    def __init__(self, t0, t1, flip_t, y=720):
        self.t0, self.t1, self.ft, self.y = t0, t1, flip_t, y
        self.fy = E.font(E.F_ANTON, 190)
        self.fm = E.font(E.F_MONT, 46, 900)

    def page(self, year, top='SINGAPORE GP'):
        w, h = 560, 470
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=(250, 250, 248, 255), outline=(0, 0, 0, 255), width=6)
        d.rounded_rectangle((0, 0, w - 1, 120), radius=26, fill=(*RED, 255))
        d.rectangle((0, 70, w - 1, 120), fill=(*RED, 255))
        d.text((w / 2, 62), top, font=self.fm, fill=(255, 255, 255, 255), anchor='mm')
        d.text((w / 2, 300), year, font=self.fy, fill=(20, 20, 20, 255), anchor='mm')
        for rx in (120, w - 120):
            d.ellipse((rx - 16, -10, rx + 16, 22), fill=(60, 60, 60, 255))
        return im

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        a = min(1.0, (t - self.t0) / 0.2)
        new = self.page('2009', 'NEARLY A YEAR LATER')
        old = self.page('2008')
        x = int(E.W / 2 - new.width / 2); y = int(self.y - new.height / 2)
        if t >= self.ft:
            canvas.alpha_composite(new, (x, y))
        u = (t - self.ft) / 0.35
        if u < 1:
            if u <= 0:
                pg = old
                if a < 1:
                    arr = np.array(pg); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); pg = Image.fromarray(arr)
                canvas.alpha_composite(pg, (x, y))
            else:   # old page tears away upwards and falls off
                sh = max(1, int(old.height * (1 - u)))
                pg = old.resize((old.width, sh))
                pg = pg.rotate(-12 * u, expand=True, resample=Image.BICUBIC)
                canvas.alpha_composite(pg, (x - 20, int(y - 140 * u)))


# ---------- shots ----------
CA, CB, CC = A + 'cA.mp4', A + 'cB.mp4', A + 'cC_clean.mp4'
f = lambda k, d: float(os.environ.get(k, d))
shots = [
    E.ClipShot(CA, 0.0, S(10), src_in=f('A_IN', '0.0'), src_out=f('A_OUT', '5.0'), punch=False),        # the crash
    E.StillShot(A + 's2.png', S(10), S(18), s0=1.0, s1=1.08, punch=False),                              # 15th on the grid
    E.ClipShot(CB, S(18), S(28), src_in=f('B_IN', '0.0'), src_out=f('B_OUT', '5.0'), punch=False),      # early fuel stop
    E.StillShot(A + 's1e.png', S(28), S(34), s0=1.04, s1=1.16, punch=False),                            # teammate crashed
    E.StillShot(A + 's3.png', S(34), S(39), s0=1.0, s1=1.1, punch=False),                               # safety car
    E.ClipShot(CC, S(39), S(50), src_in=f('C_IN', '0.0'), src_out=f('C_OUT', '5.0'), punch=False),      # 15th to winning
    E.StillShot(A + 's1e.png', S(50), S(63), s0=1.1, s1=1.2, punch=False),                              # a year later: deliberate
    E.StillShot(A + 'cC_last.png', S(63), DUR + 0.1, s0=1.0, s1=1.06, punch=False),                     # question over the finish
]

E.GLUE |= {('F1', 'driver'), ('his', 'own'), ('own', 'car.'), ('in', '2008,'), ('Fernando', 'Alonso'), ('started', 'fifteenth.'),
           ('for', 'fuel'), ('raced', 'on.'), ('Nelson', 'Piquet'), ('Piquet', 'Junior'), ('safety', 'car.'), ('the', 'race.'),
           ('a', 'year'), ('the', 'truth'), ('was', 'deliberate.'), ('to', 'be'), ('be', 'involved.'), ('still', 'count?')}
emph = {'ordered', 'crash', 'fifteenth.', 'fuel', 'crashed.', 'safety', 'car.', 'fifteenth', 'winning', 'race.',
        'truth', 'deliberate.', 'not', 'involved.', 'count?'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)

pre = [
    Tower(S(15), S(18) - 0.03),
    Tower(S(39), S(47) + 0.05, climb_t0=S(45), climb_t1=S(47) - 0.05),
    Big(S(47) + 0.05, S(50), '15TH → 1ST', 795, size=190),
    Dim(S(50), S(63), 120),
    Calendar(S(50), S(57), flip_t=S(52)),
    Stamp(S(60), S(63), 540, 760, ['CRASH WAS', 'DELIBERATE'], size=110, rot=-7),
]
ovs[:0] = pre
ovs += [
    O(pill('STARTED 15TH'), S(16), S(18) - 0.03, 1460),
    O(pill('EARLY FUEL STOP'), S(20), S(28) - 0.03, 1460),
    O(pill('TEAMMATE CRASHES', bg=RED, fg=(255, 255, 255)), S(32), S(34) - 0.03, 1460),
    O(pill('SAFETY CAR'), S(37), S(39) - 0.03, 1460),
    O(pill('RENAULT ADMITTED IT', bg=RED, fg=(255, 255, 255)), S(57), S(63) - 0.03, 1460),
    O(pill('ALONSO NOT FOUND INVOLVED', bg=GREY, fg=(255, 255, 255), size=48), S(63), DUR + 1, 430),
]
EP = int(os.environ.get('EP', '19'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, min(6.0, S(18) - 0.03), E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
sport = E.pill_img('SPORT', size=36, fg=(255, 255, 255), bg=(30, 120, 60, 235), pad=(18, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
ovs.append(E.Overlay(sport, 0.25, DUR + 1, 60 + tag.width + 16 + sport.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(70), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))
card = E.source_card(['Singapore GP 2008 · F1 official history & results', 'RECONSTRUCTION · not real footage'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(66), DUR + 1, E.W / 2, 1470, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
amb = E.decode(A + 'ambience.mp3')
sfx = [
    (A + 'impact.mp3', f('IMPACT_T', '1.2'), f('IMPACT_DB', '-14')),
    (amb, S(18), f('AMB_DB', '-22')),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.6, 1.5, S(6), S(11), S(16), S(20), S(25), S(30), S(35), S(38), S(42), S(46), Se(47) + 0.2,
       S(51), S(53), S(61), S(64), S(68), S(72), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
