import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep12/assets/'
OUT = '/home/claude/remake/ep12/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 81, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={69: 0.3})
S = lambda i: W2[i]['start']
END_SPEECH = W2[80]['end']
DUR = END_SPEECH + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW
GREEN, RED, GREY = (60, 200, 90), (230, 60, 60), (40, 40, 40)


def pill(text, bg=YEL, fg=(0, 0, 0), size=58):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850)


class Glow:
    """Pulsing glow on a brain region (stylised, not a scan)."""
    def __init__(self, t0, t1, x, y, r=120, col=(255, 70, 40)):
        self.t0, self.t1, self.x, self.y, self.r, self.col = t0, t1, x, y, r, col

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        g = min(1.0, dt / 0.35) * (0.8 + 0.2 * math.sin(dt * 7))
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for k in range(10, 0, -1):
            rr = self.r * k / 10 * (0.9 + 0.1 * g)
            a = int(200 * g * (1 - k / 11) ** 0.6)
            d.ellipse((self.x - rr, self.y - rr * 0.75, self.x + rr, self.y + rr * 0.75), fill=(*self.col, a))
        L = L.filter(ImageFilter.GaussianBlur(10))
        canvas.alpha_composite(L)


class Link:
    """Pulses travelling along a line between two brain areas."""
    def __init__(self, t0, t1, p0, p1, col=(90, 220, 255)):
        self.t0, self.t1, self.p0, self.p1, self.col = t0, t1, p0, p1, col

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0; grow = min(1.0, dt / 0.5)
        (x0, y0), (x1, y1) = self.p0, self.p1
        xe, ye = x0 + (x1 - x0) * grow, y0 + (y1 - y0) * grow
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.line([(x0, y0), (xe, ye)], fill=(*self.col, 120), width=26)
        d.line([(x0, y0), (xe, ye)], fill=(230, 250, 255, 230), width=9)
        for k in range(4):
            u = ((dt * 0.9) + k / 4) % 1.0
            if u > grow:
                continue
            px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            d.ellipse((px - 16, py - 16, px + 16, py + 16), fill=(255, 255, 255, 240))
        L = L.filter(ImageFilter.GaussianBlur(2))
        canvas.alpha_composite(L)


class Waves:
    """Sound-wave arcs drifting in toward the hearing area."""
    def __init__(self, t0, t1, x, y):
        self.t0, self.t1, self.x, self.y = t0, t1, x, y

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for k in range(4):
            u = ((t - self.t0) * 0.8 + k / 4) % 1.0
            r = 60 + (1 - u) * 330
            a = int(230 * min(1, u * 4) * min(1, (1 - u) * 3))
            d.arc((self.x - r, self.y - r, self.x + r, self.y + r), 135, 225, fill=(255, 255, 255, a), width=14)
        canvas.alpha_composite(L)


class Tension:
    """Cartoon stress marks round her head (comic, never mocking): a red 'vein' symbol and little zigzags."""
    def __init__(self, t0, t1, x, y):
        self.t0, self.t1, self.x, self.y = t0, t1, x, y

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0; g = min(1.0, dt / 0.15); j = 6 * math.sin(dt * 40)
        L = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        vx, vy, r = self.x - 170, self.y - 230, 46 * g
        for ang in (45, 135, 225, 315):
            cx = vx + math.cos(math.radians(ang)) * r * 0.9; cy = vy + math.sin(math.radians(ang)) * r * 0.9
            d.arc((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), ang + 90, ang + 270, fill=(230, 40, 40, 255), width=14)
        for side in (-1, 1):
            for k in range(3):
                x0 = self.x + side * (230 + k * 10) + j * side; y0 = self.y - 120 + k * 70
                pts = [(x0, y0), (x0 + side * 30, y0 + 12), (x0, y0 + 24), (x0 + side * 30, y0 + 36)]
                d.line(pts, fill=(40, 40, 40, int(230 * g)), width=9)
        canvas.alpha_composite(L)


V1 = A + 'v1_crunch.mp4'; V2 = A + 'v2_flinch.mp4'; V3 = A + 'v3_offer.mp4'
BRAIN_EMO = (594, 790); BRAIN_EAR = (530, 905); BRAIN_MOUTH = (845, 770)
shots = [
    E.ClipShot(V1, 0.0, S(8), src_in=0.0, src_out=S(8), punch=False),
    E.StillShot(A + 'i1.png', S(8), S(16), s0=1.0, s1=1.25, c0=(0.5, 0.5), c1=(0.7, 0.33)),
    E.ClipShot(A + 'v4_angry.mp4', S(16), S(31), src_in=0.0, src_out=3.6, punch=False),   # owner: she must look angry
    E.ClipShot(A + 'v4_woman.mp4', S(31), S(34), src_in=1.8, src_out=2.7, punch=False),
    E.StillShot(A + 'i3.png', S(34), S(62), s0=1.0, s1=1.0),
    E.ClipShot(A + 'v4_woman.mp4', S(62), S(69), src_in=2.7, src_out=5.0, punch=False),
    E.ClipShot(V3, S(69), DUR + 0.1, src_in=0.3, src_out=5.0, punch=False),
]

E.GLUE |= {('switch', 'off.'), ('emotion', 'alarm'), ('two', 'heads'), ('own', 'mouth,')}
emph = {'furious.', 'annoying.', 'anger', 'panic', 'misophonia.', 'sound.', 'overdrive.', 'mouth,', 'chewing.', 'two', 'heads'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False

O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
ovs[:0] = [
    Waves(S(35), S(41), BRAIN_EAR[0] - 40, BRAIN_EAR[1]),
    Glow(S(41), S(62), *BRAIN_EMO, r=150, col=(255, 70, 40)),
    Link(S(52), S(62), BRAIN_EAR, BRAIN_MOUTH),
    Glow(S(55), S(62), *BRAIN_MOUTH, r=120, col=(90, 200, 255)),
]
ovs += [
    O(pill('NOT JUST ANNOYING', bg=GREY, fg=(255, 255, 255)), S(12), S(16) - 0.03, 1460),
    O(pill('ANGER OR PANIC', bg=RED, fg=(255, 255, 255)), S(24), S(31) - 0.03, 1460),
    O(pill('MISOPHONIA', size=72), S(32), S(34) - 0.03, 1460),
    O(E.label_img('NOT JUST THE SOUND', size=50), S(35), S(41), 420),
    O(E.label_img('EMOTION ALARM · 2017', size=50), S(42), S(52), 420),
    O(E.label_img('HEARING → MOUTH-MOVEMENT AREA', size=46), S(52), S(62), 420),
    O(pill('2021 · PROPOSED EXPLANATION', bg=GREY, fg=(255, 255, 255), size=46), S(56), S(62) - 0.03, 1460),
    O(pill('AS IF THEY\'RE CHEWING TOO', size=52), S(62), S(69) - 0.03, 1460),
]
EP = int(os.environ.get('EP', '12'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), S(8), S(16) - 0.03, E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, E.W - 60 - tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(71), DUR + 1, E.W / 2, 1650, pop=True, fade=0.1))
card = E.source_card(['Newcastle Univ. · Current Biology 2017, J. Neurosci 2021', 'Real condition; mechanism still being studied'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(71), DUR + 1, E.W / 2, 1460, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'office.mp3', 0.0, -22.0),
    (A + 'crunch.mp3', float(os.environ.get('CRUNCH', '1.0')), -10.0),
    (A + 'glow.mp3', S(41), -12.0),
    (A + 'glow.mp3', S(55), -13.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.9, 2.0, S(10), S(13), S(18), S(25), S(32), S(36), S(43), S(47), S(53), S(57), S(60), S(64), S(67), S(70), S(74), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
