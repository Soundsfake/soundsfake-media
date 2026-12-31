import json, math, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep10/assets/'
OUT = '/home/claude/remake/ep10/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 78, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={67: 0.32})
S = lambda i: W2[i]['start']
END_SPEECH = W2[77]['end']
DUR = END_SPEECH + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW
GREEN, RED = (60, 200, 90), (230, 60, 60)
env = lambda k, d: float(os.environ.get(k, d))


def pill(text, bg=YEL, fg=(0, 0, 0), size=58):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850)


class Morph:
    """Full-frame crossfade to a still with the same framing (day eye -> sleeping night eye)."""
    def __init__(self, path, t0, t1, ramp=0.6):
        self.img = Image.open(path).convert('RGBA').resize((E.W, E.H), Image.LANCZOS)
        self.t0, self.t1, self.ramp = t0, t1, ramp

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        a = min(1.0, (t - self.t0) / self.ramp)
        im = self.img.copy(); im.putalpha(int(255 * a))
        canvas.alpha_composite(im)


class Moon:
    """Small crescent moon that fades in at the top right."""
    def __init__(self, t0, t1, x=900, y=330, r=58):
        self.t0, self.t1, self.x, self.y, self.r = t0, t1, x, y, r

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        a = min(1.0, (t - self.t0) / 0.4)
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        x, y, r = self.x, self.y, self.r
        d.ellipse((x - r - 18, y - r - 18, x + r + 18, y + r + 18), fill=(255, 240, 170, int(50 * a)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 236, 150, int(255 * a)))
        m = Image.new('L', (E.W, E.H), 0); ImageDraw.Draw(m).ellipse((x - r + 30, y - r - 14, x + r + 30, y + r - 14), fill=255)
        L.putalpha(Image.composite(Image.new('L', (E.W, E.H), 0), L.getchannel('A'), m))
        canvas.alpha_composite(L)


class Strollers:
    """A few tiny pale specks wandering slowly along the closed eyelid."""
    def __init__(self, t0, t1, box, n=5, seed=11):
        rnd = random.Random(seed); self.t0, self.t1 = t0, t1
        x0, y0, x1, y1 = box
        self.s = [dict(x=rnd.uniform(x0, x1), y=rnd.uniform(y0, y1), a=rnd.uniform(0, 6.28), sp=rnd.uniform(18, 30),
                       delay=k * 0.25) for k in range(n)]

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for s in self.s:
            dt = t - self.t0 - s['delay']
            if dt < 0:
                continue
            ang = s['a'] + 0.6 * math.sin(dt * 1.3 + s['a'])
            x = s['x'] + s['sp'] * dt * math.cos(s['a']); y = s['y'] + 6 * math.sin(dt * 2 + s['a'])
            al = int(230 * min(1, dt / 0.3))
            dx, dy = 9 * math.cos(ang), 3 * math.sin(ang)
            d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=(245, 235, 210, al), width=7)
            d.ellipse((x + dx - 4, y + dy - 4, x + dx + 4, y + dy + 4), fill=(255, 248, 230, al))
        canvas.alpha_composite(L)


class Droplets:
    """Golden oil droplets drifting toward the mite's head."""
    def __init__(self, t0, t1, target, n=7, seed=5):
        rnd = random.Random(seed); self.t0, self.t1, self.tx, self.ty = t0, t1, *target
        self.d = [dict(x=target[0] + rnd.uniform(140, 300) * rnd.choice([-1, 1]), y=target[1] + rnd.uniform(-160, 120),
                       ph=k / n, r=rnd.uniform(15, 24)) for k in range(n)]

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); dr = ImageDraw.Draw(L)
        for d in self.d:
            p = ((t - self.t0) * 0.55 + d['ph']) % 1.0
            x = d['x'] + (self.tx - d['x']) * p; y = d['y'] + (self.ty - d['y']) * p
            a = int(230 * min(1, p * 5) * min(1, (1 - p) * 5)); r = d['r'] * (1 - 0.5 * p)
            dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 205, 70, a), outline=(150, 100, 10, a), width=2)
            dr.ellipse((x - r * 0.45, y - r * 0.5, x - r * 0.05, y - r * 0.1), fill=(255, 255, 255, a // 2))
        canvas.alpha_composite(L)


V1 = A + 'v1_mite_z.mp4'; V2 = A + 'v2_follicle.mp4'; V3 = A + 'v3_night.mp4'
shots = [
    E.ClipShot(V1, 0.0, S(6), src_in=0.0, src_out=min(env('V1_OUT', '2.8'), S(6)), punch=False),
    E.StillShot(A + 'i1.png', S(6), S(17), s0=1.0, s1=1.08, c0=(0.5, 0.5), c1=(0.48, 0.45)),
    E.StillShot(A + 'i1.png', S(17), S(22), s0=1.08, s1=2.4, c0=(0.48, 0.45), c1=(0.45, 0.27)),   # "zoom into one lash"
    E.ClipShot(V2, S(22), S(33), src_in=0.0, src_out=env('V2_OUT', '5.0'), punch=False),
    E.StillShot(A + 'i1.png', S(33), S(39), s0=1.0, s1=1.05),
    E.StillShot(A + 'i5.png', S(39), S(43), s0=1.05, s1=1.1),
    E.ClipShot(V3, S(43), S(55), src_in=0.0, src_out=2.75, punch=False),          # after 2.8 s the mite's body stretches unnaturally
    E.StillShot(A + 'i5.png', S(55), S(67), s0=1.0, s1=1.08, c0=(0.5, 0.5), c1=(0.5, 0.42)),
    E.ClipShot(V3, S(67), DUR + 0.1, src_in=0.9, src_out=2.75, zoom=1.0, zoom_end=1.15, punch=False),
]

E.GLUE |= {('eight-legged', 'mite'), ('skin', 'oil.'), ('most', 'adults')}
emph = {'mites', 'eyelashes.', 'normal.', 'lash,', 'eight-legged', 'headfirst', 'oil.', 'daylight', 'sleep,',
        'crawl', 'face,', 'mate.', 'harmless.', 'flatmates,', 'night.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False

O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
ovs[:0] = [
    Droplets(S(29), S(33), (440, 1120), n=10),
    Morph(A + 'i5.png', S(37), S(39), ramp=0.9),
    Moon(S(37), S(43)),
    Strollers(S(59), S(67), (360, 600, 700, 660)),
]
ovs += [
    O(pill('YOUR EYELASHES'), 0.25, S(6) - 0.03, 1460),
    O(pill('TOO SMALL TO SEE', bg=(40, 40, 40), fg=(255, 255, 255)), S(9), S(17) - 0.03, 1460),
    O(E.label_img('RECONSTRUCTION', size=40), S(22), S(33) - 0.03, 350),
    O(pill('HAIR FOLLICLE'), S(22), S(27), 1460),
    O(pill('~0.3 mm LONG'), S(27), S(33) - 0.03, 1460),
    O(pill('DAYTIME: STAYS INSIDE', bg=(40, 40, 40), fg=(255, 255, 255)), S(34), S(39) - 0.03, 1460),
    O(pill('ACTIVE AT NIGHT'), S(44), S(55) - 0.03, 1460),
    O(pill('USUALLY HARMLESS', bg=GREEN), S(63), S(67) - 0.03, 1460),
]
EP = int(os.environ.get('EP', '10'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), S(6), S(17) - 0.03, E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(69), DUR + 1, E.W / 2, 1650, pop=True, fade=0.1))
card = E.source_card(['Univ. of Reading · Mol. Biol. & Evolution, 2022', 'Common skin mites; not a diagnosis'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(69), DUR + 1, E.W / 2, 1460, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'night.mp3', S(37), -14.0),
    (A + 'scuttle.mp3', S(43) + env('SCUTTLE', '0.6'), -8.0),
    (A + 'night.mp3', S(55), -16.0),
    (A + 'scuttle.mp3', S(67) + 0.3, -11.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.8, 2.0, S(8), S(14), S(18), S(20), S(23), S(27), S(30), S(35), S(38), S(41), S(45), S(50), S(57), S(64), S(68), S(72), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
