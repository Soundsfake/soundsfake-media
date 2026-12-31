import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep11/assets/'
OUT = '/home/claude/remake/ep11/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 82, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={74: 0.3})
S = lambda i: W2[i]['start']
END_SPEECH = W2[81]['end']
DUR = END_SPEECH + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW
GREEN, RED, GREY = (60, 200, 90), (230, 60, 60), (40, 40, 40)


def pill(text, bg=YEL, fg=(0, 0, 0), size=58):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850)


# ---------- cartoon mosquito sprite (matches the painted one: big white eyes, orange nose, striped body) ----------
def _mozzie(size, flap, face_left):
    k = 4; s = size * k
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = s * 0.55, s * 0.55
    # legs
    for i in range(3):
        x0 = cx - s * 0.05 + i * s * 0.07
        d.line([(x0, cy + s * 0.05), (x0 - s * 0.08, cy + s * 0.3)], fill=(40, 25, 15, 230), width=int(k * 1.6))
    # wings (flap = 0..1)
    for side, alpha in ((1, 140), (-1, 110)):
        ang = math.radians(-60 - 35 * flap * side)
        wx, wy = cx + math.cos(ang) * s * 0.34, cy + math.sin(ang) * s * 0.34
        w = Image.new('RGBA', (s, s), (0, 0, 0, 0)); wd = ImageDraw.Draw(w)
        wd.ellipse((wx - s * 0.1, wy - s * 0.2, wx + s * 0.1, wy + s * 0.2), fill=(235, 225, 210, alpha), outline=(120, 100, 80, 160), width=k)
        w = w.rotate(-math.degrees(ang) - 90, center=(wx, wy))
        im.alpha_composite(w)
    # abdomen with stripes
    d.ellipse((cx - s * 0.02, cy - s * 0.06, cx + s * 0.34, cy + s * 0.14), fill=(95, 55, 30, 255), outline=(40, 20, 10, 255), width=k)
    for j in range(3):
        xx = cx + s * 0.07 + j * s * 0.08
        d.line([(xx, cy - s * 0.05), (xx, cy + s * 0.13)], fill=(55, 30, 15, 255), width=int(k * 1.5))
    # head + eyes + proboscis
    d.line([(cx - s * 0.16, cy + s * 0.02), (cx - s * 0.42, cy + s * 0.26)], fill=(210, 110, 40, 255), width=int(k * 2.2))
    d.ellipse((cx - s * 0.2, cy - s * 0.12, cx + s * 0.02, cy + s * 0.08), fill=(90, 55, 30, 255), outline=(40, 20, 10, 255), width=k)
    for ex in (cx - s * 0.17, cx - s * 0.07):
        d.ellipse((ex - s * 0.06, cy - s * 0.12, ex + s * 0.06, cy), fill=(255, 255, 255, 255), outline=(30, 20, 10, 255), width=k)
        d.ellipse((ex - s * 0.025, cy - s * 0.08, ex + s * 0.02, cy - s * 0.035), fill=(20, 15, 10, 255))
    im = im.resize((size, size), Image.LANCZOS)
    if not face_left:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


SPR = {}
def mozzie(size, flap, face_left):
    key = (size, round(flap * 4) / 4, face_left)
    if key not in SPR:
        SPR[key] = _mozzie(size, key[1], face_left)
    return SPR[key]


class Swarm:
    """Mosquitoes fly in from given start points and then orbit a target (or hold a queue slot)."""
    def __init__(self, t0, t1, targets, starts, size=70, fly=0.9, orbit=(70, 40), speed=2.2, seed=1, stagger=0.15, hold=False):
        rnd = random.Random(seed)
        self.t0, self.t1, self.size, self.fly, self.orbit, self.speed, self.hold = t0, t1, size, fly, orbit, speed, hold
        self.m = [dict(tx=tx, ty=ty, sx=sx, sy=sy, ph=rnd.random() * 6.28, delay=i * stagger)
                  for i, ((tx, ty), (sx, sy)) in enumerate(zip(targets, starts))]

    def pos(self, m, t):
        dt = t - self.t0 - m['delay']
        if dt < 0:
            return None
        ox = self.orbit[0] * math.cos(self.speed * dt + m['ph']); oy = self.orbit[1] * math.sin(self.speed * 1.3 * dt + m['ph'])
        if self.hold:
            ox, oy = 4 * math.sin(dt * 9 + m['ph']), 6 * math.sin(dt * 5 + m['ph'])
        u = min(1.0, dt / self.fly); e = 1 - (1 - u) ** 3
        x = m['sx'] + (m['tx'] + ox - m['sx']) * e; y = m['sy'] + (m['ty'] + oy - m['sy']) * e
        return x, y

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        for m in self.m:
            p = self.pos(m, t)
            if p is None:
                continue
            p2 = self.pos(m, t + 0.03) or p
            face_left = (p2[0] - p[0]) < 0 if not self.hold else True
            flap = 0.5 + 0.5 * math.sin(t * 60 + m['ph'])
            sp = mozzie(self.size, flap, face_left)
            canvas.alpha_composite(sp, (int(p[0] - self.size / 2), int(p[1] - self.size / 2)))


class Trails:
    """Wavy scent trails drifting up off the forearm (a visual metaphor, no chemistry)."""
    def __init__(self, t0, t1, xs, ybot, ytop, col=(255, 230, 170)):
        self.t0, self.t1, self.xs, self.ybot, self.ytop, self.col = t0, t1, xs, ybot, ytop, col

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        grow = min(1.0, (t - self.t0) / 0.8)
        for i, x0 in enumerate(self.xs):
            pts = []
            n = 40
            for k in range(n + 1):
                f = k / n
                if f > grow:
                    break
                y = self.ybot + (self.ytop - self.ybot) * f
                x = x0 + 28 * math.sin(f * 7 + t * 3 + i * 1.7) * (0.3 + f)
                pts.append((x, y))
            if len(pts) > 2:
                d.line(pts, fill=(*self.col, 150), width=18, joint='curve')
                d.line(pts, fill=(255, 255, 240, 210), width=7, joint='curve')
        L = L.filter(ImageFilter.GaussianBlur(2))
        canvas.alpha_composite(L)


class RedX:
    def __init__(self, t0, t1, x, y, s=80):
        self.t0, self.t1, self.x, self.y, self.s = t0, t1, x, y, s

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        s = self.s * min(1, (t - self.t0) / 0.15)
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for a, b in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
            p = [(self.x + a[0] * s, self.y + a[1] * s), (self.x + b[0] * s, self.y + b[1] * s)]
            d.line(p, fill=(0, 0, 0, 255), width=34); d.line(p, fill=(*RED, 255), width=22)
        canvas.alpha_composite(L)


class BigQ:
    def __init__(self, t0, t1, x, y, size=260):
        self.t0, self.t1, self.x, self.y = t0, t1, x, y
        f = E.font(E.F_MONT, size, 900)
        im = Image.new('RGBA', (size, int(size * 1.3)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((size / 2, size * 0.65), '?', font=f, fill=(*YEL, 255), anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0, 255))
        self.img = im

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0; s = min(1.0, dt / 0.18) * (1 + 0.15 * max(0, 1 - dt / 0.35))
        im = self.img.resize((max(1, int(self.img.width * s)), max(1, int(self.img.height * s))))
        bob = 8 * math.sin(dt * 4)
        canvas.alpha_composite(im, (int(self.x - im.width / 2), int(self.y - im.height / 2 + bob)))


V1 = A + 'v1_pint.mp4'; V2 = A + 'v2_arm.mp4'; V3 = A + 'v3_queue.mp4'
shots = [
    E.ClipShot(V1, 0.0, S(8), src_in=0.0, src_out=min(2.8, S(8)), punch=False),
    E.StillShot(A + 'i1.png', S(8), S(20), s0=1.0, s1=1.12, c0=(0.5, 0.5), c1=(0.38, 0.4)),
    E.ClipShot(V2, S(20), S(28), src_in=0.0, src_out=4.0, punch=False),        # mosquito hovers by the glass: "you blame the beer"
    E.StillShot(A + 'i2_clean.png', S(28), S(43), s0=1.0, s1=1.0),
    E.StillShot(A + 'i1.png', S(43), S(55), s0=1.15, s1=1.25, c0=(0.38, 0.38), c1=(0.33, 0.34)),
    E.StillShot(A + 'i1.png', S(55), S(66), s0=1.0, s1=1.0),
    E.StillShot(A + 'i2_clean.png', S(66), S(74), s0=1.0, s1=1.06, c0=(0.5, 0.5), c1=(0.42, 0.48)),
    E.ClipShot(V3, S(74), DUR + 0.1, src_in=0.4, src_out=5.0, punch=False),
]

E.GLUE |= {('mosquito', 'magnet.'), ('main', 'course.'), ('body', 'heat,'), ('water', 'drinkers.'), ('beer', 'drinkers')}
emph = {'mosquito', 'magnet.', 'course.', 'beer.', 'glass.', 'you.', 'breath', 'heat,', 'more', 'changed.', 'buffet.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False

# geometry (canvas px) for i1 / clips from i1 at s=1: man's head ~(300,390), his arms ~(290,760); woman's head ~(830,460)
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
R = random.Random(7)
ovs[:0] = [
    # hook: a few mosquitoes peel off and home in on the beer drinker
    Swarm(0.35, S(8), [(330, 470), (250, 560), (400, 640)], [(1100, 300), (1150, 700), (900, -60)], size=190, fly=1.0, orbit=(60, 34), seed=2, stagger=0.25),
    # "main course": five orbit him
    Swarm(S(9), S(20), [(320, 460)] * 5, [(1150, 200), (1150, 600), (-80, 300), (600, -80), (1150, 950)], size=170, fly=0.9,
          orbit=(170, 110), speed=1.8, seed=4, stagger=0.2),
    # not the glass: one flies from the glass to the arm and circles it
    Swarm(S(29), S(43), [(430, 800)], [(880, 560)], size=220, fly=1.1, orbit=(110, 45), speed=2.0, seed=5),
    RedX(S(31), S(36), 880, 760, s=95),
    Trails(S(36), S(43), [330, 450, 570], 900, 430),
    # study: beer side gets more
    Swarm(S(57), S(66), [(300, 470)] * 8, [(R.uniform(-100, 1180), R.choice([-80, 2000])) for _ in range(8)], size=150, fly=1.0,
          orbit=(150, 110), speed=1.6, seed=8, stagger=0.12),
    Swarm(S(57), S(66), [(860, 330)] * 2, [(1180, 300), (1180, 900)], size=150, fly=1.0, orbit=(110, 40), speed=1.4, seed=9, stagger=0.4),
    # cause unknown
    Trails(S(66), S(74), [330, 450, 570], 900, 430),
    BigQ(S(68), S(74), 450, 420),
    # buffet queue
    Swarm(S(74) + 0.1, DUR + 1, [(470 + 22 * i, 680 - 115 * i) for i in range(5)], [(1250, 300 + 80 * i) for i in range(5)], size=170,
          fly=0.8, seed=11, stagger=0.12, hold=True),
]
ovs += [
    O(pill('YOUR PINT'), 0.25, S(8) - 0.03, 1460),
    O(pill('MAIN COURSE', bg=RED, fg=(255, 255, 255)), S(16), S(20) - 0.03, 1460),
    O(pill('THE BEER?', bg=GREY, fg=(255, 255, 255)), S(22), S(28) - 0.03, 1460),
    O(pill('NOT THE GLASS', bg=RED, fg=(255, 255, 255)), S(30), S(36) - 0.03, 1460),
    O(pill('BODY ODOUR'), S(37), S(43) - 0.03, 1460),
    O(pill('BREATH: NO CHANGE', bg=GREY, fg=(255, 255, 255)), S(46), S(55) - 0.03, 1460),
    O(pill('BODY HEAT: NO CHANGE', bg=GREY, fg=(255, 255, 255)), S(50), S(55) - 0.03, 1570),
    O(pill('BEER', size=50), S(57), S(66) - 0.03, 200, x=330),
    O(pill('WATER', bg=(120, 190, 255), size=50), S(57), S(66) - 0.03, 200, x=830),
    O(pill('BEER vs WATER'), S(58), S(66) - 0.03, 1460),
    O(E.label_img('STUDY RESULT · 2010', size=40), S(58), S(66) - 0.03, 1570),
    O(pill('CAUSE UNKNOWN', bg=GREY, fg=(255, 255, 255)), S(69), S(74) - 0.03, 1460),
]
EP = int(os.environ.get('EP', '11'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), S(8), S(20) - 0.03, E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(76), DUR + 1, E.W / 2, 1650, pop=True, fade=0.1))
card = E.source_card(['Lefèvre et al., PLOS ONE (2010)', 'Malaria mosquitoes; cause still unknown'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(76), DUR + 1, E.W / 2, 1460, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'garden.mp3', 0.0, -18.0),
    (A + 'clunk.mp3', float(os.environ.get('CLUNK', '0.55')), -6.0),
    (A + 'buzz.mp3', 0.9, -12.0),
    (A + 'buzz.mp3', S(29) + 0.2, -11.0),
    (A + 'buzz.mp3', S(74) + 0.2, -13.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.8, 2.0, S(10), S(17), S(22), S(26), S(30), S(34), S(39), S(47), S(52), S(58), S(62), S(68), S(72), S(75), S(78), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
