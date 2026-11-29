import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep16/assets/'
OUT = '/home/claude/remake/ep16/out/'
TIKTOK = os.environ.get('TIKTOK') == '1'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 78, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={71: 0.32})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = W2[77]['end'] + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW
CYAN = (90, 220, 255)
GREY = (40, 40, 40)
NOFIG = not os.path.exists(A + 'fig1.png')
if NOFIG:   # preview without the paper's figure: no real panels, illustrative shape only
    P = {'seq': [['C', '10am'], ['D', '1pm'], ['E', '4pm'], ['F', '7pm'], ['G', '10pm']], 'graph': [0.35, 0.6, 1.0, 0.72, 0.5]}
else:
    P = json.load(open(A + 'panels.json'))   # crop boxes + graph values read off Figure 1
    FIG = Image.open(A + 'fig1.png').convert('RGB')


def pill(text, bg=YEL, fg=(0, 0, 0), size=58, arrow=False):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850, arrow=arrow)


def dark_version(path, k):
    im = Image.open(path).convert('RGB')
    im = ImageEnhance.Brightness(im).enhance(k)
    out = A + os.path.basename(path).replace('.png', f'_dark{int(k * 100)}.png')
    im.save(out)
    return out


I1_DARK = dark_version(A + 'i1.png', 0.035)


def panel(key, width=640):
    x0, y0, x1, y1 = P['boxes'][key]
    im = FIG.crop((x0, y0, x1, y1))
    h = int(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS).convert('RGBA')
    fr = Image.new('RGBA', (width + 16, h + 16), (255, 255, 255, 255))
    fr.alpha_composite(im, (8, 8))
    return fr


def glowbar(v, w=620, h=620):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=(8, 10, 16, 225), outline=(255, 255, 255, 60), width=3)
    d.text((w / 2, 60), 'GLOW LEVEL', font=E.font(E.F_MONT, 48, 900), fill=(255, 255, 255), anchor='mm')
    bx0, bx1, by0, by1 = w / 2 - 90, w / 2 + 90, 120, h - 50
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=20, outline=(200, 200, 200, 255), width=5)
    top = by1 - (by1 - by0 - 20) * v
    d.rounded_rectangle((bx0 + 10, top, bx1 - 10, by1 - 10), radius=14, fill=(*CYAN, 255))
    return im


class Panels:
    """The real false-colour photon images, one after another, each with its clock time."""
    def __init__(self, seq, y=760, width=640):
        self.seq = seq  # list of (key, time_label, t0, t1)
        self.y = y
        self.imgs = {k: (panel(k, width) if not NOFIG else glowbar(P['graph'][i])) for i, (k, _, _, _) in enumerate(seq)}
        self.f = E.font(E.F_ANTON, 92)

    def draw(self, canvas, t):
        for k, lab, t0, t1 in self.seq:
            if t0 <= t < t1:
                im = self.imgs[k]
                dt = t - t0
                s = 1.0 if dt >= 0.12 else 0.9 + 0.1 * E.ease(dt / 0.12)
                if s != 1:
                    im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
                canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.y - im.height / 2)))
                # clock label above
                lb = E.pill_img(lab, size=66, fg=(0, 0, 0), bg=(*YEL, 250), pad=(30, 12), weight=900)
                canvas.alpha_composite(lb, (int(E.W / 2 - lb.width / 2), int(self.y - im.height / 2 - lb.height - 18)))


class Photons:
    """Sparse single specks of light drifting into a point (the camera lens), with a counter."""
    def __init__(self, t0, t1, target, n=26, seed=3, counter=True, area=None, life=0.9, color=CYAN, label=None):
        self.t0, self.t1, self.target, self.counter, self.life, self.color = t0, t1, target, counter, life, color
        r = np.random.RandomState(seed)
        span = t1 - t0
        self.dots = []
        for i in range(n):
            st = t0 + span * (i + r.rand() * 0.6) / n
            if area:
                x0, y0, x1, y1 = area
                p = (x0 + r.rand() * (x1 - x0), y0 + r.rand() * (y1 - y0))
            else:
                ang = r.rand() * 2 * math.pi
                d = 420 + r.rand() * 260
                p = (target[0] + d * math.cos(ang), target[1] + d * math.sin(ang))
            self.dots.append((st, p))
        self.font = E.font(E.F_MONT, 46, 850)
        self.label = label

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1 + self.life):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        count = 0
        for st, (px, py) in self.dots:
            if t < st:
                continue
            u = (t - st) / self.life
            if u >= 1:
                count += 1
                continue
            if self.target is not None:
                x = px + (self.target[0] - px) * E.ease(u); y = py + (self.target[1] - py) * E.ease(u)
                a = int(255 * min(1, 3 * (1 - u)))
            else:
                x, y = px, py
                a = int(255 * math.sin(math.pi * u))
            for rr, aa in ((22, 0.2), (12, 0.45), (6, 1.0)):
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(*self.color, int(a * aa)))
        L = L.filter(ImageFilter.GaussianBlur(1.2))
        canvas.alpha_composite(L)
        if self.counter and t < self.t1:
            txt = f'PHOTONS COUNTED: {count}'
            im = E.pill_img(txt, size=44, fg=(255, 255, 255), bg=(0, 0, 0, 190), pad=(22, 10), weight=850)
            canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), 400))


class EyeX:
    """An eye icon that gets crossed out."""
    def __init__(self, t0, t1, cx, cy, cross_t):
        self.t0, self.t1, self.cx, self.cy, self.cross_t = t0, t1, cx, cy, cross_t

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        cx, cy, w, h = self.cx, self.cy, 300, 150
        dt = t - self.t0
        s = 1.0 if dt >= 0.15 else 0.6 + 0.4 * E.ease(dt / 0.15)
        w, h = w * s, h * s
        pts = []
        for i in range(41):
            a = math.pi * i / 40
            pts.append((cx - w / 2 * math.cos(a), cy - h / 2 * math.sin(a)))
        for i in range(41):
            a = math.pi * i / 40
            pts.append((cx + w / 2 * math.cos(a), cy + h / 2 * math.sin(a)))
        d.polygon(pts, outline=(255, 255, 255, 255), width=12)
        d.ellipse((cx - h * 0.33, cy - h * 0.33, cx + h * 0.33, cy + h * 0.33), outline=(255, 255, 255, 255), width=12)
        if t >= self.cross_t:
            u = min(1.0, (t - self.cross_t) / 0.18)
            x0, y0, x1, y1 = cx - w * 0.62, cy - h * 0.95, cx + w * 0.62, cy + h * 0.95
            d.line((x0, y0, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u), fill=(235, 50, 50, 255), width=22)
        canvas.alpha_composite(L)


class Meter:
    """Brightness ladder: your eye's threshold line far above a tiny bar = the body's glow (1,000x lower)."""
    def __init__(self, t0, t1, y_top=420, y_bot=1180, grow=0.5):
        self.t0, self.t1, self.yt, self.yb, self.grow = t0, t1, y_top, y_bot, grow
        self.f = E.font(E.F_MONT, 40, 850)
        self.fb = E.font(E.F_ANTON, 120)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        u = min(1.0, (t - self.t0) / self.grow)
        x0, x1 = 300, 780
        d.rounded_rectangle((x0 - 30, self.yt - 70, x1 + 30, self.yb + 40), radius=30, fill=(8, 10, 16, 200))
        # threshold line (top)
        yth = self.yt + 40
        d.line((x0, yth, x1, yth), fill=(255, 255, 255, 255), width=8)
        d.text(((x0 + x1) / 2, yth - 34), 'WHAT YOUR EYES CAN SEE', font=self.f, fill=(255, 255, 255), anchor='mm')
        # bar for the body's glow: 1/1000 of the height (min 6 px so it is visible)
        full = self.yb - yth
        bh = max(6, full / 1000)
        d.rectangle((x0 + 150, self.yb - bh, x1 - 150, self.yb), fill=(*CYAN, 255))
        d.text(((x0 + x1) / 2, self.yb - 40), 'YOUR GLOW', font=self.f, fill=(*CYAN, 255), anchor='mm')
        # dashed gap arrow
        if u > 0.3:
            ya, yb2 = yth + 30, self.yb - 80
            yy = ya
            while yy < ya + (yb2 - ya) * min(1, (u - 0.3) / 0.7):
                d.line((540, yy, 540, min(yy + 22, yb2)), fill=(*YEL, 255), width=8)
                yy += 40
        if u >= 1:
            d.text((540, (yth + self.yb) / 2), '1,000×', font=self.fb, fill=(*YEL, 255), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
            d.text((540, (yth + self.yb) / 2 + 92), 'TOO FAINT', font=self.f, fill=(*YEL, 255), anchor='mm')
        canvas.alpha_composite(L)


class Graph:
    """Daily rhythm redrawn from Fig. 1H: points at 10:10, 13:10, 16:10, 19:10, 22:10."""
    def __init__(self, t0, t1, vals, y=780, grow=0.9):
        self.t0, self.t1, self.vals, self.y, self.grow = t0, t1, vals, y, grow
        self.f = E.font(E.F_MONT, 36, 800)
        self.fb = E.font(E.F_MONT, 46, 900)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = min(1.0, (t - self.t0) / self.grow)
        w, h = 880, 560
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=(8, 10, 16, 215), outline=(255, 255, 255, 60), width=3)
        d.text((w / 2, 46), 'HOW BRIGHT YOU GLOWED', font=self.fb, fill=(255, 255, 255), anchor='mm')
        labs = ['10am', '1pm', '4pm', '7pm', '10pm']
        gx0, gx1, gy0, gy1 = 90, w - 70, 190, h - 90
        v = self.vals; lo, hi = min(v), max(v); rng = (hi - lo) or 1
        pts = [(gx0 + (gx1 - gx0) * i / 4, gy1 - (gy1 - gy0) * (0.12 + 0.82 * (vv - lo) / rng)) for i, vv in enumerate(v)]
        d.line((gx0, gy1, gx1, gy1), fill=(200, 200, 200, 255), width=3)
        for i, (x, y) in enumerate(pts):
            d.text((x, gy1 + 40), labs[i], font=self.f, fill=(220, 220, 220), anchor='mm')
        k = u * 4
        seg = [pts[0]]
        for i in range(1, 5):
            if k >= i:
                seg.append(pts[i])
            elif k > i - 1:
                f = k - (i - 1)
                seg.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f))
        if len(seg) > 1:
            d.line(seg, fill=(*CYAN, 255), width=12, joint='curve')
        for i, (x, y) in enumerate(pts):
            if k >= i:
                d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(*CYAN, 255))
        pk = int(np.argmax(v))
        if u >= 1:
            x, y = pts[pk]
            d.ellipse((x - 26, y - 26, x + 26, y + 26), outline=(*YEL, 255), width=8)
            d.text((x, y - 58), 'PEAK', font=self.fb, fill=(*YEL, 255), anchor='mm')
        canvas.alpha_composite(im, (int(E.W / 2 - w / 2), int(self.y - h / 2)))


class Sign:
    """Shop-door style 'office hours' sign."""
    def __init__(self, t0, t1, y):
        self.t0, self.t1, self.y = t0, t1, y
        w, h = 760, 400
        im = Image.new('RGBA', (w, h + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.line((w / 2 - 160, 0, w / 2 - 250, 90), fill=(200, 200, 200, 255), width=6)
        d.line((w / 2 + 160, 0, w / 2 + 250, 90), fill=(200, 200, 200, 255), width=6)
        d.rounded_rectangle((0, 90, w - 1, h + 89), radius=26, fill=(250, 246, 236, 255), outline=(30, 30, 30, 255), width=8)
        d.text((w / 2, 160), 'GLOW · OFFICE HOURS', font=E.font(E.F_MONT, 50, 900), fill=(30, 30, 30), anchor='mm')
        rows = [('10am', 'dim'), ('4pm', 'PEAK'), ('10pm', 'winding down')]
        fr = E.font(E.F_MONT, 44, 750)
        for i, (a, b) in enumerate(rows):
            yy = 245 + i * 70
            col = (200, 140, 0) if b == 'PEAK' else (60, 60, 60)
            d.text((90, yy), a, font=fr, fill=col, anchor='lm')
            d.text((w - 90, yy), b, font=fr, fill=col, anchor='rm')
        self.img = im

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        ang = 6 * math.exp(-dt * 3) * math.cos(dt * 9)
        im = self.img.rotate(ang, expand=True, resample=Image.BICUBIC, center=(self.img.width / 2, 0))
        canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.y - im.height / 2)))


class Black:
    def __init__(self, t0, t1, a=255, fade=0.0):
        self.t0, self.t1, self.a, self.fade = t0, t1, a, fade

    def draw(self, canvas, t):
        if self.t0 <= t < self.t1:
            k = 1.0 if self.fade <= 0 else min(1, (t - self.t0) / self.fade)
            canvas.alpha_composite(Image.new('RGBA', (E.W, E.H), (0, 0, 0, int(self.a * k))))


# ---------- timing ----------
T_PRESS = float(os.environ.get('T_PRESS', '0.85'))   # moment the rocker flips in the clip (src seconds)
SW_IN = 0.30
t_sw0 = S(6)                                         # 'But turn off the lights'
t_click = Se(10) - 0.1                               # click lands on 'lights'
sw_len = t_click - t_sw0
sw_src_in = max(0.0, T_PRESS - sw_len)
shots = [
    E.StillShot(A + 'i1.png', 0.0, t_sw0, s0=1.0, s1=1.08, c0=(0.5, 0.45), c1=(0.5, 0.4)),            # frame one = cover: the lab
    E.ClipShot(A + 'v1_switch.mp4', t_sw0, t_click, src_in=sw_src_in, src_out=T_PRESS, punch=False),   # the switch
    E.StillShot(I1_DARK, t_click, S(17), s0=1.08, s1=1.12, c0=(0.5, 0.4), c1=(0.5, 0.38)),             # lights off: nothing to see
    E.StillShot(A + 'i2.png', S(17), S(30), s0=1.0, s1=1.15, c0=(0.5, 0.42), c1=(0.6, 0.36)),           # the camera
    E.StillShot(I1_DARK, S(30), S(39) + 0.0, s0=1.0, s1=1.0),                                          # panels over black
    E.StillShot(A + 'i3.png', S(39), S(51), s0=1.0, s1=1.15, c0=(0.5, 0.4), c1=(0.5, 0.34)),            # cell
    E.StillShot(I1_DARK, S(51), DUR + 0.1, s0=1.0, s1=1.0),                                            # meter, graph, sign over black
]

E.GLUE |= {('in', 'the'), ('the', 'dark.'), ('a', 'thing.'), ('of', 'light.'), ('the', 'day.'), ('office', 'hours.'), ('around', '4pm.')}
emph = {'glows', 'dark.', "can't", 'single', 'specks', 'rose', 'fell', 'chemical', 'reactions', 'thousand', 'faint', '4pm.', 'office', 'hours.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)

seq_keys = P['seq']  # e.g. [['C','10:10'],['D','13:10'],['E','16:10'],['F','19:10'],['G','22:10']]
pt0, pt1 = S(30), S(39) + 0.25
step = (pt1 - pt0) / len(seq_keys)
pan_seq = [(k, lab, pt0 + i * step, pt0 + (i + 1) * step) for i, (k, lab) in enumerate(seq_keys)]

pre = []
if not TIKTOK:
    t_img = Image.new('RGBA', (1080, 360), (0, 0, 0, 0)); td = ImageDraw.Draw(t_img)
    f1 = E.font(E.F_ANTON, 132)
    for i, (txt, col) in enumerate((('YOU GLOW', (255, 255, 255)), ('IN THE DARK', YEL))):
        y = 80 + i * 150
        td.text((540, y), txt, font=f1, fill=col, anchor='mm', stroke_width=10, stroke_fill=(0, 0, 0))
    pre.append(E.Overlay(t_img, 0.0, S(3), 540, 1000, pop=False, fade=0.15))
pre += [
    EyeX(Se(13) - 0.1, S(17), 540, 760, S(14)),
    Photons(S(22), S(29) + 0.2, (430, 700), n=22, seed=4),
    Panels(pan_seq, y=780, width=620),
    Photons(S(41), S(50), None, n=70, seed=7, counter=False, area=(160, 330, 920, 1040), life=0.8, color=(255, 240, 150)),
    Meter(S(51), S(63)),
    Graph(S(63), S(71) + 0.05, P['graph']),
    Sign(S(71), DUR + 1, 760),
]
ovs[:0] = pre
ovs += [
    O(pill('YOUR BODY EMITS LIGHT'), 0.25, S(6) - 0.03, 1460),
    O(pill('TOO FAINT TO SEE', bg=GREY, fg=(255, 255, 255)), S(14), S(17) - 0.03, 1460),
    O(E.label_img('JAPAN · 2009', size=50), S(17), S(22), 1460),
    O(pill('COUNTS SINGLE PHOTONS'), S(25), S(30) - 0.03, 1460),
    O(E.label_img('ILLUSTRATION' if NOFIG else 'FALSE COLOUR · PHOTON EMISSION, NOT HEAT', size=34), S(30), pt1, 1180),
    O(pill('IT CHANGES THROUGH THE DAY'), S(32), pt1 - 0.03, 1460),
    O(E.label_img('Pattern from Kobayashi et al., PLOS ONE 2009' if NOFIG else 'Kobayashi et al., PLOS ONE 2009 · Fig. 1 · CC BY', size=30), S(30), pt1, 1560),
    O(pill('CHEMICAL REACTIONS'), S(41), S(51) - 0.03, 1460),
    O(E.label_img('ILLUSTRATION', size=34), S(39), S(51), 1560),
    O(E.label_img('Illustration of the study pattern · 5 volunteers' if NOFIG else 'Redrawn from Fig. 1H · 5 volunteers', size=30), S(63), S(71), 1560),
]
EP = int(os.environ.get('EP', '16'))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(72), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))
lines = ['Kobayashi et al., PLOS ONE (2009)', '5 men in their 20s · 20-min camera exposures']
if not TIKTOK:
    card = E.source_card(lines, pill_text='STUDY')
else:
    f = E.font(E.F_MONT, 34, 650)
    w = int(max(f.getlength(l) for l in lines)) + 56
    card = Image.new('RGBA', (w, 2 * 48 + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, w - 1, card.height - 1), radius=26, fill=(12, 12, 12, 185))
    for i, l in enumerate(lines):
        d.text((w / 2, 44 + i * 48), l, font=f, fill=(255, 255, 255), anchor='mm')
ovs.append(E.Overlay(card, S(72), DUR + 1, E.W / 2, 1470, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'click.mp3', t_click - 0.03, -6.0),
    (A + 'room.mp3', t_click, -24.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.6, t_sw0 + 0.2, t_click + 0.1, S(15), S(20), S(27), S(31), S(33), S(35), S(37), S(42), S(47), S(53), S(58), S(61), S(65), S(69), S(72), S(75), DUR - 0.05]
name = f'ep{EP}_v7' + ('_nofig' if NOFIG else '') + ('_tiktok' if TIKTOK else '')
E.render(OUT + name + '.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
