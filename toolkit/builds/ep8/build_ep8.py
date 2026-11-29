import json, math, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep8/assets/'
OUT = '/home/claude/remake/ep8/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 84, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={77: 0.32})
S = lambda i: W2[i]['start']
END_SPEECH = W2[83]['end']
DUR = END_SPEECH + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW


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




class Morph:
    """Full-frame crossfade to a still (milk bowl -> cheese wheel, same tray, same framing)."""
    def __init__(self, path, t0, t1, ramp=0.6):
        self.img = Image.open(path).convert('RGBA').resize((E.W, E.H), Image.LANCZOS)
        self.t0, self.t1, self.ramp = t0, t1, ramp

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        a = min(1.0, (t - self.t0) / self.ramp)
        im = self.img.copy(); im.putalpha(int(255 * a))
        canvas.alpha_composite(im)


V1 = A + 'v1_armpit.mp4'; V2 = A + 'v2_milk_up.mp4'; V3 = A + 'v3_sniff.mp4'
V1_IN, V1_OUT = float(os.environ.get('V1_IN', '0')), float(os.environ.get('V1_OUT', '4.8'))
V2_IN, V2_OUT = float(os.environ.get('V2_IN', '0')), float(os.environ.get('V2_OUT', '4.8'))
V3_IN, V3_OUT = float(os.environ.get('V3_IN', '0')), float(os.environ.get('V3_OUT', '4.8'))

# armpit on i1 at s=1.7, c=(0.30,0.42): rel (0.295,0.40) -> canvas ~ (531, 894)
shots = [
    E.ClipShot(V1, 0.0, S(3), src_in=0.0, src_out=1.5, punch=False),          # arm up, armpit on show
    E.ClipShot(V1, S(3), S(6), src_in=2.3, src_out=3.4),                      # points at the cheese
    E.StillShot(A + 'i1.png', S(6), S(20), s0=1.4, s1=1.4, c0=(0.38, 0.40), c1=(0.38, 0.40)),
    E.StillShot(A + 'i3_up.png', S(20), S(31), s0=1.2, s1=1.2, c0=(0.45, 0.47), c1=(0.45, 0.47)),
    E.ClipShot(V2, S(31), S(42), src_in=0.0, src_out=min(5.0, S(42) - S(31)), punch=False),
    E.ClipShot(V3, S(42), S(55), src_in=0.5, src_out=4.2),
    E.StillShot(A + 'i5_up.png', S(55), S(70), s0=1.0, s1=1.0),
    E.StillShot(A + 'i2_up.png', S(70), S(77), s0=1.15, s1=1.25, c0=(0.5, 0.47), c1=(0.5, 0.47)),
    E.StillShot(A + 'i7_up.png', S(77), DUR + 0.1, s0=1.0, s1=1.08, c0=(0.5, 0.5), c1=(0.55, 0.47)),
]

E.GLUE |= {('stinky', 'cheese'), ('cheese', 'board'), ('your', 'skin.'), ('a', 'dish.')}
emph = {'armpit', 'cheese.', 'bacteria', 'skin.', 'swab', 'dish.', 'milk,', 'person', 'feet', 'armpits.',
        'sniffing,', 'eating.', 'deodorant.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False

GREEN, RED = (60, 200, 90), (230, 60, 60)
pk = dict(fill=(170, 90, 235), edge=(70, 25, 120))   # matching orange microbes: cheese rind <-> foot
ovs[:0] = [
    Morph(A + 'i2_up.png', S(39), S(42)),
    Microbes(S(13), S(20), 405, 965, 120, 160, n=16, seed=2, r=18),                 # skin bacteria in the armpit
    Microbes(S(26), S(31), 676, 976, 105, 48, n=14, seed=5, r=13, stagger=0.06),    # colonies grow in the dish
    Microbes(S(59), S(70), 265, 1000, 140, 90, n=13, seed=7, r=19, **pk),            # stinky cheese bacteria
    Microbes(S(66), S(70), 795, 810, 95, 150, n=11, seed=9, r=19, stagger=0.03, **pk),  # same ones on the foot
]

p1 = pill('SWEAT ALONE: NO', bg=RED, fg=(255, 255, 255), size=46); p2 = pill('SKIN BACTERIA: YES', bg=GREEN, size=46)
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
ovs += [
    O(p1, S(6), S(12) - 0.03, 345, x=60 + p1.width / 2),
    O(p2, S(13), S(20) - 0.03, 345, x=60 + p2.width / 2),
    O(E.label_img('1. SWAB THE SKIN'), S(21), S(31) - 0.03, 430),
    O(E.label_img('2. GROW IN A DISH'), S(26), S(31) - 0.03, 540),
    O(E.label_img('3. ADD TO MILK'), S(31), S(42) - 0.03, 430),
    O(pill('= CHEESE'), S(39), S(42) - 0.03, 545),
    O(pill('SAME BACTERIA'), S(66), S(70) - 0.03, 420),
    O(pill('SNIFF: YES', bg=GREEN), S(73), S(77) - 0.03, 430),
    O(pill('EAT: NO', bg=RED, fg=(255, 255, 255)), S(75), S(77) - 0.03, 545),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), S(6), S(20) - 0.03, E.W / 2, 1590, pop=True, fade=0.15))
EP = int(os.environ.get('EP', '8'))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(79), DUR + 1, E.W / 2, 1650, pop=True, fade=0.1))
card = E.source_card(['Selfmade · Science Gallery Dublin, 2013', 'Art experiment, not for eating'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(79), DUR + 1, E.W / 2, 1460, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'gloop.mp3', S(39) - 0.2, 6.0),
    (A + 'sniff.mp3', S(42) + float(os.environ.get('SNIFF', '0.15')), -8.0),
    (A + 'spray.mp3', S(83), -9.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.7, 2.0, S(8), S(15), S(18), S(22), S(28), S(33), S(40), S(44), S(48), S(52), S(57), S(62), S(68),
       S(72), S(76), S(80), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
