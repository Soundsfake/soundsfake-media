import json, math, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep9/assets/'
OUT = '/home/claude/remake/ep9/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 81, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={74: 0.32})
S = lambda i: W2[i]['start']
END_SPEECH = W2[80]['end']
DUR = END_SPEECH + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW
GREEN, RED = (60, 200, 90), (230, 60, 60)

class Microbes:
    """Little round microbes wobbling inside an ellipse (code animation, no credits)."""

    def __init__(self, t0, t1, cx, cy, rx, ry, n=14, seed=3, r=17, fill=(120, 205, 80), edge=(35, 95, 25), stagger=0.04):
        self.t0, self.t1 = t0, t1
        self.fill, self.edge, self.r = fill, edge, r
        rnd = random.Random(seed)
        self.m = []
        for k in range(n):
            a = rnd.random() * 2 * math.pi; q = math.sqrt(rnd.random())
            self.m.append(dict(x=cx + rx * q * math.cos(a), y=cy + ry * q * math.sin(a),
                               ph=rnd.random() * 6.28, delay=k * stagger, sz=rnd.uniform(0.75, 1.25)))

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        layer = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        for m in self.m:
            dt = t - self.t0 - m['delay']
            if dt < 0:
                continue
            g = min(1.0, dt / 0.14)
            g = g * (1 + 0.25 * max(0, 1 - dt / 0.25) * (dt > 0.14))
            r = self.r * m['sz'] * g * (1 + 0.08 * math.sin(t * 8 + m['ph']))
            if r < 1:
                continue
            x = m['x'] + 6 * math.sin(t * 3.3 + m['ph']); y = m['y'] + 5 * math.cos(t * 2.9 + m['ph'])
            d.ellipse((x - r, y - r * 0.85, x + r, y + r * 0.85), fill=(*self.fill, 240), outline=(*self.edge, 255), width=3)
            d.ellipse((x - r * 0.45, y - r * 0.45, x - r * 0.05, y - r * 0.1), fill=(255, 255, 255, 140))
        canvas.alpha_composite(layer)




def pill(text, bg=YEL, fg=(0, 0, 0), size=58):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850)


class Bubbles:
    """Gas bubbles rising out of the sludge into the dome of the tank."""
    def __init__(self, t0, t1, x0, x1, ybot, ytop, n=18, seed=4):
        rnd = random.Random(seed); self.t0, self.t1 = t0, t1
        self.b = [dict(x=rnd.uniform(x0, x1), ph=rnd.random(), sp=rnd.uniform(0.5, 0.9), r=rnd.uniform(6, 13)) for _ in range(n)]
        self.ybot, self.ytop = ybot, ytop

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for b in self.b:
            p = ((t - self.t0) * b['sp'] + b['ph']) % 1.0
            y = self.ybot + (self.ytop - self.ybot) * p; x = b['x'] + 8 * math.sin(p * 9 + b['ph'] * 6)
            a = int(220 * min(1, p * 5) * min(1, (1 - p) * 4)); r = b['r']
            d.ellipse((x - r, y - r, x + r, y + r), outline=(235, 250, 230, a), width=3, fill=(220, 240, 200, a // 4))
        canvas.alpha_composite(L)


class GasFlow:
    """Little gas dots running along the pipe from the tank up to the lantern."""
    def __init__(self, t0, t1, pts, n=9, speed=0.55, r=11, col=(255, 230, 120)):
        self.t0, self.t1, self.pts, self.n, self.sp, self.r, self.col = t0, t1, pts, n, speed, r, col
        seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        self.seg, self.L = seg, sum(seg)

    def at(self, u):
        d = u * self.L
        for i, s in enumerate(self.seg):
            if d <= s:
                f = d / s; (x0, y0), (x1, y1) = self.pts[i], self.pts[i + 1]
                return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            d -= s
        return self.pts[-1]

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        fade = min(1, (t - self.t0) / 0.2, (self.t1 - t) / 0.2)
        for k in range(self.n):
            u = ((t - self.t0) * self.sp + k / self.n) % 1.0
            x, y = self.at(u); a = int(235 * fade * min(1, u * 6) * min(1, (1 - u) * 6))
            d.ellipse((x - self.r - 5, y - self.r - 5, x + self.r + 5, y + self.r + 5), fill=(*self.col, a // 3))
            d.ellipse((x - self.r, y - self.r, x + self.r, y + self.r), fill=(*self.col, a), outline=(150, 110, 20, a), width=2)
        canvas.alpha_composite(L)


def bag_icon(h=120):
    w = int(h * 0.72); im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(6, h * 0.28), (w + 2, h * 0.28), (w - 4, h + 2), (12, h + 2)], fill=(196, 150, 96, 255), outline=(60, 40, 20, 255), width=4)
    d.polygon([(10, h * 0.28), (w * 0.3, h * 0.05), (w * 0.62, h * 0.12), (w - 2, h * 0.28)], fill=(176, 130, 80, 255), outline=(60, 40, 20, 255), width=4)
    d.line([(w * 0.25, h * 0.55), (w * 0.75, h * 0.55)], fill=(150, 108, 64, 255), width=3)
    return im


class Bags:
    """One bag, then ten bags popping in (two rows of five)."""
    def __init__(self, t_one, t_ten, t_end, y0=1460, gap=150, h=120):
        self.icon = bag_icon(h); self.t_one, self.t_ten, self.t_end = t_one, t_ten, t_end
        xs = [E.W / 2 + (i - 2) * gap for i in range(5)]
        self.pos = [(x, y0) for x in xs] + [(x, y0 + h + 30) for x in xs]

    def draw(self, canvas, t):
        if not (self.t_one <= t < self.t_end):
            return
        show = [(0, self.t_one)] + [(k, self.t_ten + 0.06 * (k - 1)) for k in range(1, 10)]
        for k, tk in show:
            if t < tk:
                continue
            g = min(1.0, (t - tk) / 0.12); s = g * (1 + 0.2 * max(0, 1 - (t - tk) / 0.25) * (t - tk > 0.12))
            if s <= 0.02:
                continue
            ic = self.icon.resize((max(1, int(self.icon.width * s)), max(1, int(self.icon.height * s))))
            x, y = self.pos[2 if k == 0 and t < self.t_ten else k]
            canvas.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))


class RedX:
    def __init__(self, t0, t1, x, y, s=70):
        self.t0, self.t1, self.x, self.y, self.s = t0, t1, x, y, s

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        g = min(1, (t - self.t0) / 0.15); s = self.s * g
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for (a, b) in [((-1, -1), (1, 1)), ((-1, 1), (1, -1))]:
            p = [(self.x + a[0] * s, self.y + a[1] * s), (self.x + b[0] * s, self.y + b[1] * s)]
            d.line(p, fill=(0, 0, 0, 255), width=34); d.line(p, fill=(*RED, 255), width=22)
        canvas.alpha_composite(L)


V1 = A + 'v1_dog.mp4'; V2 = A + 'v2_hatch.mp4'; V3 = A + 'v3_light.mp4'
env = lambda k, d: float(os.environ.get(k, d))
shots = [
    E.ClipShot(V1, 0.0, S(7), src_in=0.0, src_out=min(2.8, S(7)), punch=False),
    E.StillShot(A + 'i2.png', S(7), S(18), s0=1.0, s1=1.08, c0=(0.5, 0.5), c1=(0.6, 0.5)),
    E.ClipShot(V2, S(18), S(31), src_in=0.2, src_out=5.0),
    E.StillShot(A + 'i5.png', S(31), S(38), s0=1.0, s1=1.3, c0=(0.5, 0.5), c1=(0.42, 0.42)),
    E.StillShot(A + 'i4.png', S(38), S(49), s0=1.0, s1=1.0),
    E.StillShot(A + 'i5.png', S(49), S(54), s0=1.0, s1=1.0),                    # gas runs up the pipe, lamp still dark
    E.ClipShot(V3, S(54), S(58), src_in=0.25, src_out=2.25, punch=False),          # flame comes on at "burned"
    E.StillShot(A + 'i1.png', S(58), S(74), s0=1.0, s1=1.0),
    E.ClipShot(V1, S(74), DUR + 0.1, src_in=2.4, src_out=5.0, punch=False),
]

E.GLUE |= {('two', 'days'), ('ten', 'bags'), ('two', 'hours'), ('bright', 'deposit.')}
emph = {'poo', 'streetlamp.', 'waste.', 'tank', 'handle.', 'straight', 'away.', 'days', 'air.', 'stored,', 'dark.',
        'one', 'ten', 'bags', 'hours', 'bright', 'deposit.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False

O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
PIPE = [(432, 730), (432, 300), (395, 245)]   # i5/v3 framing: box top -> up the post -> lantern base
ovs[:0] = [
    RedX(S(15), S(18), 940, 1090),
    Microbes(S(38) + 0.2, S(49), 540, 880, 230, 150, n=20, seed=3, r=12, stagger=0.05),
    Bubbles(S(39), S(49), 260, 820, 640, 330),
    GasFlow(S(49), S(54) + 0.3, PIPE),
    Bags(S(59), S(67), S(74)),
]
ovs += [
    O(pill('WASTED FUEL', bg=RED, fg=(255, 255, 255)), S(10), S(18) - 0.03, 330),
    O(pill('FREE PAPER BAGS'), S(20), S(31) - 0.03, 1460),
    O(pill('NOT YET...', bg=(40, 40, 40), fg=(255, 255, 255)), S(33), S(38) - 0.03, 1460),
    O(pill('DAY 1'), S(40), S(43), 1460),
    O(pill('DAY 2'), S(43), S(49) - 0.03, 1460, pop=True),
    O(E.label_img('NO AIR'), S(47), S(49) - 0.03, 1590),
    O(pill('GAS STORED'), S(50), S(54) - 0.03, 1460),
    O(pill('BURNS AFTER DARK'), S(54), S(58) - 0.03, 1460),
    O(pill('≈ 2 HOURS'), S(70), S(74) - 0.03, 430),
    O(E.label_img('INVENTOR\'S ESTIMATE', size=44), S(70), S(74) - 0.03, 525),
]
EP = int(os.environ.get('EP', '9'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), S(7), S(18) - 0.03, E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, E.W - 60 - tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(76), DUR + 1, E.W / 2, 1650, pop=True, fade=0.1))
card = E.source_card(['Brian Harper · Malvern Hills, 2018', 'Small trial gas lamp, not a national scheme'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(76), DUR + 1, E.W / 2, 1460, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'hatch.mp3', S(18) + env('HATCH', '0.7'), -6.0),
    (A + 'crank.mp3', S(18) + env('CRANK', '2.5'), -7.0),
    (A + 'ignite.mp3', S(54) + env('IGNITE', '0.1'), -5.0),
    (A + 'bark.mp3', END_SPEECH + 0.02, -6.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.8, 2.0, S(9), S(16), S(20), S(24), S(28), S(33), S(37), S(40), S(45), S(50), S(53), S(56), S(60), S(68), S(71), S(76), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
