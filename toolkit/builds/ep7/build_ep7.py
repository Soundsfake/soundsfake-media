import json, math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
import numpy as np

A = '/home/claude/remake/ep7/assets/'
OUT = '/home/claude/remake/ep7/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 84, len(words)
vo = E.decode(A + 'vo_raw.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={79: 0.32, 75: 0.18})
S = lambda i: W2[i]['start']
END_SPEECH = W2[83]['end']
DUR = END_SPEECH + 0.45
print('dur', round(DUR, 2))

# pitch coordinates on canvas when i2_pitch is shown whole (s=1.0)
TOP = (540, 70); BOT = (540, 1790); MID = (540, 885)
BLUE, RED, YEL = (25, 80, 210), (215, 35, 45), E.YELLOW


class Arrows:
    """Red arrows from the ball to both nets: 'score in either net'."""
    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1

    def _arrow(self, d, p0, p1, u):
        x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u
        d.line((p0[0], p0[1], x, y), fill=(*RED, 255), width=18)
        ang = math.atan2(y - p0[1], x - p0[0]); L = 48
        pts = [(x, y), (x - L * math.cos(ang - 0.5), y - L * math.sin(ang - 0.5)),
               (x - L * math.cos(ang + 0.5), y - L * math.sin(ang + 0.5))]
        d.polygon(pts, fill=(*RED, 255))

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        layer = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        u1 = min(1, max(0, (t - self.t0) / 0.5)); u2 = min(1, max(0, (t - self.t0 - 0.35) / 0.5))
        if u1 > 0: self._arrow(d, (MID[0], MID[1] - 40), (TOP[0], TOP[1] + 120), u1)
        if u2 > 0: self._arrow(d, (MID[0], MID[1] + 40), (BOT[0], BOT[1] - 120), u2)
        canvas.alpha_composite(layer)


class Rings:
    """Pulsing yellow rings round the Barbados defenders at both nets."""
    def __init__(self, t0, t1, spots=((540, 172), (540, 1612))):
        self.t0, self.t1, self.spots = t0, t1, spots

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        layer = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        for k, (x, y) in enumerate(self.spots):
            dt = t - self.t0 - k * 0.25
            if dt < 0:
                continue
            g = min(1, dt / 0.2) * (1 + 0.06 * math.sin(dt * 9))
            rx, ry = 250 * g, 95 * g
            d.ellipse((x - rx, y - ry, x + rx, y + ry), outline=(*YEL, 255), width=12)
        canvas.alpha_composite(layer)


class Margin:
    """'WIN BY 2' meter: two slots, first filled; second fills at t_fill."""
    def __init__(self, t0, t1, t_fill=None, y=520, label='NEED TO WIN BY 2'):
        self.t0, self.t1, self.t_fill, self.y, self.label = t0, t1, t_fill, y, label
        self.lab = E.label_img(label, size=50)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        a = min(1, (t - self.t0) / 0.15)
        layer = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        layer.alpha_composite(self.lab, ((E.W - self.lab.width) // 2, self.y))
        bw, bh, gap = 150, 110, 30; x0 = E.W // 2 - bw - gap // 2; yb = self.y + self.lab.height + 20
        for k in range(2):
            x = x0 + k * (bw + gap)
            filled = k == 0 or (self.t_fill is not None and t >= self.t_fill)
            pop = 1.0
            if k == 1 and self.t_fill is not None and 0 <= t - self.t_fill < 0.15:
                pop = 1 + 0.25 * (1 - (t - self.t_fill) / 0.15)
            cx, cy = x + bw / 2, yb + bh / 2; hw, hh = bw / 2 * pop, bh / 2 * pop
            d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=22,
                                fill=(*YEL, 245) if filled else (0, 0, 0, 150),
                                outline=(20, 20, 20, 255), width=6)
            f = E.font(E.F_MONT, 70, 850)
            txt = '+1' if filled else '?'
            tw = d.textlength(txt, font=f)
            d.text((cx - tw / 2, cy - 45), txt, font=f, fill=(0, 0, 0, 255) if filled else (255, 255, 255, 255))
        if a < 1:
            layer.putalpha(Image.eval(layer.getchannel('A'), lambda v: int(v * a)))
        canvas.alpha_composite(layer)


def score(text):
    return E.pill_img(text, size=58, fg=(0, 0, 0), bg=(*YEL, 245), pad=(34, 16), weight=850)


shots = [
    E.ClipShot(A + 'v1_react.mp4', 0.0, S(12), src_in=0.3, src_out=2.0, punch=False),
    E.StillShot(A + 'i2_pitch.png', S(12), S(22), s0=1.0, s1=1.0),
    E.StillShot(A + 'i2_pitch.png', S(22), S(30), s0=1.0, s1=1.0, punch=False),
    E.ClipShot(A + 'v1_react.mp4', S(30), S(38), src_in=0.3, src_out=2.0),
    E.StillShot(A + 'i2_pitch.png', S(38), S(57), s0=1.0, s1=1.0),
    E.StillShot(A + 'i2_pitch.png', S(57), S(68), s0=1.0, s1=1.04),
    E.ClipShot(A + 'v3_golden.mp4', S(68), S(79), src_in=0.0, src_out=min(3.5, S(79) - S(68))),
    E.ClipShot(A + 'v1_react.mp4', S(79), DUR + 0.1, src_in=0.0, src_out=min(2.0, DUR + 0.1 - S(79))),
]

E.GLUE |= {('own', 'net.'), ('own', 'goal'), ('extra', 'time,'), ('extra', "time's"),
           ('both', 'goals'), ('either', 'net')}
emph = {'own', 'net.', 'two–one,', 'two.', 'double.', 'smash', 'two–two.', 'either', 'both', 'goals',
        'once.', 'best'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
ovs.insert(0, Arrows(S(51), S(57)))
ovs.insert(0, Rings(S(62), S(68)))

O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
ovs += [
    O(score('BARBADOS 2–1 GRENADA'), S(13), S(30), 380),
    Margin(S(17), S(30), t_fill=S(28), y=470, label='NEED TO WIN BY 2'),
    O(E.label_img('EXTRA TIME: 1 GOAL = 2'), S(24), S(30) - 0.03, 900),
    O(score('BARBADOS 2–2 GRENADA'), S(38), S(57), 380),
    O(E.label_img('EXTRA TIME IS BACK ON'), S(39), S(43) - 0.03, 520),
    O(E.label_img("EITHER NET = YOU'RE OUT"), S(52), S(57) - 0.03, 520),
    O(E.label_img('GOLDEN GOAL = 2'), S(75), S(79) - 0.03, 330),
    O(score('BARBADOS THROUGH'), S(77), S(79) - 0.03, 470),
    O(E.label_img('RECONSTRUCTION', size=40), S(12), S(57), 250, x=E.W - 60 - E.label_img('RECONSTRUCTION', size=40).width / 2, pop=False),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1590, pop=True, fade=0.15))
EP = int(os.environ.get('EP', '7'))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(79), DUR + 1, E.W / 2, 1650, pop=True, fade=0.1))
card = E.source_card(['Barbados v Grenada, 1994 Caribbean Cup', 'Real match record. Rule scrapped after.'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(79), DUR + 1, E.W / 2, 1460, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'sfx_kick.mp3', 0.05, -4.0),
    (A + 'sfx_gasp.mp3', 0.6 * S(12) / 2.0, -10.0),
    (A + 'sfx_kick.mp3', S(30), -4.0),
    (A + 'sfx_gasp.mp3', S(30) + 0.6 * (S(38) - S(30)) / 2.0, -10.0),
    (A + 'sfx_whistle.mp3', S(67) - 0.1, -8.0),
    (A + 'sfx_roar.mp3', S(68) + float(os.environ.get('ROAR', '0.6')), -8.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.6, 1.8, S(13) + 0.2, S(19), S(25), S(29), S(33), S(39), S(45), S(53), S(60), S(66), S(70), S(73), S(77), S(80), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
