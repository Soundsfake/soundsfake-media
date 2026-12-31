import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/urine/assets/'
OUT = '/home/claude/remake/urine/out/'
os.makedirs(OUT + 'frames', exist_ok=True)

words_all = json.load(open(A + 'words.json'))['words']
words = [w for w in words_all if not w['text'].startswith('[')]
assert len(words) == 92, len(words)

vo = E.decode(A + 'vo_raw.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={13: 0.2, 84: 0.26})
S = lambda i: W2[i]['start']
END_SPEECH = W2[91]['end']
DUR = END_SPEECH + 0.45
print('tightened VO', round(len(vo_t) / E.SR, 2), 'speech end', round(END_SPEECH, 2), 'dur',
      round(DUR, 2))


class StrengthChart:
    """Code-drawn strength comparison (MPa): real pee 5, a house needs 30-40, pure urea 50+."""

    def __init__(self, t0, t1, t_urea):
        self.t0, self.t1, self.t_urea = t0, t1, t_urea
        self.f_lab = E.font(E.F_MONT, 44, 850)
        self.f_val = E.font(E.F_MONT, 46, 850)
        self.f_ttl = E.font(E.F_MONT, 32, 700)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        pw, ph = 960, 470
        x0, y0 = (E.W - pw) // 2, 170
        panel = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(panel)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=30, fill=(12, 12, 12, 200))
        d.text((36, 26), 'COMPRESSION STRENGTH (MPa)', font=self.f_ttl, fill=(200, 200, 200))
        bx, bw = 330, 560  # bar origin and width for 55 MPa
        sc = bw / 55.0
        appear = E.ease((t - self.t0) / 0.35)
        rows = [('REAL PEE', 5, (255, 99, 71)), ('HOUSE NEEDS', (30, 40), (190, 190, 190)),
                ('PURE UREA', 50, (64, 220, 120))]
        for i, (lab, val, col) in enumerate(rows):
            ry = 100 + i * 118
            if i == 2 and t < self.t_urea:
                continue
            d.text((36, ry + 6), lab, font=self.f_lab, fill=(255, 255, 255))
            if isinstance(val, tuple):
                a, b = val
                xa, xb = bx + a * sc, bx + b * sc
                d.rounded_rectangle((xa, ry, xb, ry + 64), radius=10, fill=(*col, 150))
                d.text((xb + 14, ry + 6), '30–40', font=self.f_val, fill=(255, 255, 255))
            else:
                grow = appear if i == 0 else E.ease((t - self.t_urea) / 0.55)
                v = val * grow
                d.rounded_rectangle((bx, ry, bx + max(14, v * sc), ry + 64), radius=10, fill=col)
                txt = f'{int(round(v))}' if i == 0 else (f'{int(round(v))}+' if grow > 0.98 else f'{int(round(v))}')
                d.text((bx + max(14, v * sc) + 14, ry + 6), txt, font=self.f_val, fill=(255, 255, 255))
        canvas.alpha_composite(panel, (x0, y0))


shots = [
    # 1 hook: amber liquid already pouring into the sand on frame one
    E.ClipShot(A + 'v1_pour.mp4', 0.0, S(18), src_in=0.0, src_out=5.04, punch=False),
    # 2 mix in bacteria
    E.StillShot(A + 'i2_bacteria_powder.png', S(18), S(23), s0=1.05, s1=1.22, c0=(0.5, 0.62), c1=(0.45, 0.66)),
    # 3 crystals glue the grains
    E.ClipShot(A + 'v2_crystals.mp4', S(23), S(35), src_in=0.0, src_out=5.04),
    # 4 not enough calcium: it crumbles (edit of the hero block, same jar)
    E.StillShot(A + 'i8_crumbling.png', S(35), S(43), s0=1.0, s1=1.10, c0=(0.5, 0.5), c1=(0.45, 0.52),
                shake=[S(42)]),
    # 5 pump calcium-rich pee through the mould for three days
    E.StillShot(A + 'i3_tubing.png', S(43), S(56), s0=1.0, s1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.48)),
    # 6 solid, like sandstone
    E.ClipShot(A + 'v3_hero_block.mp4', S(56), S(61), src_in=0.0, src_out=2.6),
    # 7-8 strength test with the chart
    E.StillShot(A + 'i6_strength.png', S(61), S(84), s0=1.0, s1=1.14, c0=(0.5, 0.62), c1=(0.5, 0.70)),
    # 9 payoff: the bottle of pee was the weak part
    E.StillShot(A + 'i7_hero_block.png', S(84), DUR + 0.1, s0=1.55, s1=1.75, c0=(0.74, 0.54), c1=(0.76, 0.55)),
]

E.GLUE |= {('three', 'days'), ('six', 'times'), ('ten', 'times'), ('pure', 'urea'),
           ('smelly', 'sand'), ('weak', 'part'), ('on', 'a'), ('a', 'pile'), ('pile', 'of'),
           ('of', 'sand')}
emph = {'pee', "pee's", 'brick', 'smelly', 'bacteria', 'chalky', 'crystals', 'crumbles',
        'calcium', 'three', 'days', 'solid', 'six', 'weak', 'ten', 'stronger'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False

labels = [
    ('CALCIUM CARBONATE', S(29), S(35) - 0.05),
]
for txt, t0, t1 in labels:
    ovs.append(E.Overlay(E.label_img(txt), t0, t1, E.W / 2, 330, pop=True, fade=0.08))
# three-day counter
d1 = S(53)
ovs.append(E.Overlay(E.label_img('DAY 1'), d1 - 0.35, d1 + 0.2, E.W / 2, 330, pop=True, fade=0))
ovs.append(E.Overlay(E.label_img('DAY 2'), d1 + 0.2, S(55), E.W / 2, 330, pop=True, fade=0))
ovs.append(E.Overlay(E.label_img('DAY 3'), S(55), S(56) - 0.05, E.W / 2, 330, pop=True, fade=0.08))

ovs.append(StrengthChart(S(63), S(84) - 0.04, S(77)))

ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0,
                     E.W / 2, 1590, pop=True, fade=0.15))
card = E.source_card(['University of Stuttgart, 2025', 'Real urine: 5 MPa. Houses need 30–40.'])
ovs.append(E.Overlay(card, S(84), DUR + 1, E.W / 2, 300, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
hit = E.decode(A + 'sfx_hit.mp3')
sfx = [
    (A + 'sfx_pour.mp3', 0.02, -6.0),
    (A + 'sfx_crumble.mp3', S(42) - 0.05, -3.0),
    (A + 'sfx_pump.mp3', S(48) - 0.05, -9.0),
    (A + 'sfx_thud.mp3', S(67), -6.0),
    (A + 'sfx_powerup.mp3', S(77) - 0.1, -6.0),
    (A + 'sfx_thud.mp3', S(91) + 0.05, -5.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)

key_times = [0.0, 0.6, 3.0, S(15), S(18) + 0.3, S(24), S(29) + 0.2, S(36), S(42) + 0.1, S(45),
             S(54) + 0.1, S(56) + 0.3, S(64) + 0.4, S(70), S(79), S(83), S(86), DUR - 0.05]
E.render(OUT + 'urine_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames',
         frame_times=key_times)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
