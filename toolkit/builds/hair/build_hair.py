import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

from PIL import Image, ImageDraw, ImageFilter

A = '/home/claude/remake/hair/assets/'

TUNNELS = [(197, 430), (328, 410), (432, 396), (566, 383), (689, 392), (796, 395), (884, 374),
           (996, 364)]


class TunnelSeal:
    """Code animation on the cross-section: caps pop onto each open tunnel, then cold
    pulses come down and bounce off the caps."""

    def __init__(self, t_caps, t_cold, t_end, gap=0.09):
        self.t_caps, self.t_cold, self.t_end, self.gap = t_caps, t_cold, t_end, gap
        cap = Image.new('RGBA', (90, 60), (0, 0, 0, 0))
        d = ImageDraw.Draw(cap)
        d.ellipse((12, 14, 78, 46), fill=(0, 0, 0, 70))
        cap = cap.filter(ImageFilter.GaussianBlur(4))
        d = ImageDraw.Draw(cap)
        d.ellipse((14, 10, 76, 42), fill=(250, 252, 255, 255), outline=(205, 215, 225, 255), width=2)
        d.ellipse((26, 14, 52, 24), fill=(255, 255, 255, 255))
        self.cap = cap

    def draw(self, canvas, t):
        if t < self.t_caps or t >= self.t_end:
            return
        for i, (x, y) in enumerate(TUNNELS):
            ti = self.t_caps + i * self.gap
            if t < ti:
                continue
            u = (t - ti) / 0.14
            sc = 1.0 if u >= 1 else (0.2 + 1.0 * E.ease(u) + 0.15 * math.sin(math.pi * min(1, u)))
            im = self.cap.resize((max(1, int(90 * sc)), max(1, int(60 * sc))), Image.BILINEAR)
            canvas.alpha_composite(im, (int(x - im.width / 2), int(y - 8 - im.height / 2)))
        # cold pulses bounce off the caps (drawn on their own layer so they blend)
        if not (self.t_cold <= t < self.t_cold + 0.05 * len(TUNNELS) + 0.7):
            return
        layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for i, (x, y) in enumerate(TUNNELS):
            ti = self.t_cold + i * 0.05
            dt = t - ti
            if dt < 0 or dt > 0.7:
                continue
            if dt < 0.38:
                yy = (y - 210) + 170 * E.ease(dt / 0.38)
                a = 255
            else:
                yy = y - 40 - 60 * (dt - 0.38) / 0.32
                a = int(255 * max(0.0, 1 - (dt - 0.38) / 0.32))
            col = (110, 195, 255, a)
            for k in range(2):
                cy = yy - k * 38
                d.line((x - 30, cy - 22, x, cy, x + 30, cy - 22), fill=(255, 255, 255, a), width=17,
                       joint='curve')
                d.line((x - 30, cy - 22, x, cy, x + 30, cy - 22), fill=col, width=11, joint='curve')
            if 0.34 < dt < 0.5:
                r = 10 + 60 * (dt - 0.34)
                d.ellipse((x - r, y - 26 - r * 0.5, x + r, y - 26 + r * 0.5), outline=(255, 255, 255, 220),
                          width=4)
        canvas.alpha_composite(layer)
OUT = '/home/claude/remake/hair/out/'
os.makedirs(OUT, exist_ok=True)
os.makedirs(OUT + 'frames', exist_ok=True)

words_all = json.load(open(A + 'words.json'))['words']
words = [w for w in words_all if not w['text'].startswith('[')]
assert len(words) == 88, len(words)

vo = E.decode(A + 'vo_raw.mp3')
# keep slightly longer pauses before the comic beats
keep_before = {23: 0.28, 82: 0.24, 86: 0.24}
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before=keep_before)
S = lambda i: W2[i]['start']
END_SPEECH = W2[87]['end']
DUR = END_SPEECH + 0.82  # the bleat is the button; stop as it ends
print('tightened VO', round(len(vo_t) / E.SR, 2), 's; speech end', round(END_SPEECH, 2),
      'dur', round(DUR, 2), 'cuts', len(cuts))

shots = [
    # 1 hook: scissors already cutting on frame one
    E.ClipShot(A + 'v1_snip.mp4', 0.0, S(10), src_in=0.0, punch=False),
    # 2 the worn tooth (locked set starts)
    E.StillShot(A + 'i2_worn_tooth.png', S(10), S(18), s0=1.0, s1=1.10, c0=(0.5, 0.5), c1=(0.5, 0.42)),
    # 3 naive attempt: hair on the same tooth, flat "nothing"
    E.StillShot(A + 'i8_hair_on_tooth.png', S(18), S(24), s0=1.10, s1=1.16, c0=(0.5, 0.42), c1=(0.5, 0.40),
                shake=[S(23)]),
    # 4 keratin from wool: tilt from wool down to the gel
    E.StillShot(A + 'i3_wool_keratin.png', S(24), S(32), s0=1.25, s1=1.25, c0=(0.5, 0.30), c1=(0.5, 0.72)),
    # 5 painted film on the same tooth
    E.StillShot(A + 'i9_film.png', S(32), S(41), s0=1.06, s1=1.18, c0=(0.5, 0.45), c1=(0.5, 0.38)),
    # 6 spit hits it (zoom-in cutaway)
    E.StillShot(A + 'i4_saliva.png', S(41), S(46), s0=1.0, s1=1.12, c0=(0.5, 0.40), c1=(0.5, 0.62)),
    # 7 crystal scaffold forming
    E.ClipShot(A + 'v4_scaffold.mp4', S(46), S(58), src_in=0.0, src_out=3.0),
    # 8 layer by layer
    E.ClipShot(A + 'v4_scaffold.mp4', S(58), S(67), src_in=3.0, src_out=5.0, zoom=1.0, zoom_end=1.08),
    # 9 enamel-like coat
    E.ClipShot(A + 'v6_tooth_hero.mp4', S(67), S(71), src_in=0.5, src_out=3.5),
    # 10 tunnels sealing
    E.StillShot(A + 'i6_channels_frame.png', S(71), S(82), s0=1.0, s1=1.0, punch=False),
    # 11 back to the coated tooth for "not your hair, though"
    E.ClipShot(A + 'v6_tooth_hero.mp4', S(82), S(86), src_in=3.0, src_out=5.0, zoom=1.0, zoom_end=1.06),
    # 12 payoff: the recurring ram from the Friday video lowers his sunglasses
    E.ClipShot(A + 'ram_glasses_clip.mp4', S(86), DUR + 0.1, src_in=0.2, src_out=2.6, zoom=1.08, zoom_end=1.0),
]

E.GLUE |= {('ice', 'cream'), ('line', 'up'), ('lock', 'on'), ('worn', 'tooth'), ('enamel-like', 'coat'), ('crystal', 'scaffold')}
emph = {'hair', 'keratin', 'nothing', 'wool', 'film', 'spit', 'crystal', 'scaffold',
        'enamel-like', 'ice', 'cream', "sheep's", 'never', 'tunnels'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False  # frame one shows the full caption

labels = [
    ('KERATIN', S(28), S(32)),
    ('CRYSTAL SCAFFOLD', S(56), S(58) - 0.05),
    ('ENAMEL-LIKE COAT', S(69), S(71) - 0.05),
    ('TUNNELS SEALED', S(76), S(82) - 0.05),
]
for txt, t0, t1 in labels:
    cy = 620 if txt == 'TUNNELS SEALED' else 330
    ovs.append(E.Overlay(E.label_img(txt), t0, t1, E.W / 2, cy, pop=True, fade=0.08))
ovs.insert(0, TunnelSeal(S(73), S(79), S(82)))

# owner's rule: DETAILS IN CAPTION pill 0.25-6 s under the subtitles
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0,
                     E.W / 2, 1590, pop=True, fade=0.15))
# research caveat on screen during the payoff
card = E.source_card(["King's College London, 2025", 'Lab study used keratin from wool'])
ovs.append(E.Overlay(card, S(82), DUR + 1, E.W / 2, 1545, pop=True, fade=0))

# ---- audio
music = E.decode(A + 'music.mp3')
hit = E.decode(A + 'sfx_hit.mp3')
baa = E.decode(A + 'sfx_baa.mp3')
sfx = [
    (A + 'sfx_snip.mp3', 0.02, -4.0),
    (A + 'sfx_snip.mp3', S(6) - 0.05, -6.0),
    (A + 'sfx_thud.mp3', S(23) - 0.02, -4.0),
    (A + 'sfx_drips.mp3', S(43) - 0.05, -5.0),
    (A + 'sfx_crystal.mp3', S(49), -9.0),
    (A + 'sfx_seal.mp3', S(73), -8.0),
    (baa, END_SPEECH - 0.10, -3.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)

key_times = [S(73) + 0.5, S(79) + 0.3, S(80) + 0.2, 0.0, 0.5, 1.5, 2.9, S(10) + 0.3, S(18) + 0.3, S(23) + 0.1, S(28) + 0.2, S(32) + 0.4,
             S(41) + 0.3, S(47), S(56) + 0.2, S(60), S(69) + 0.2, S(76) + 0.2, S(83), S(86) + 0.3,
             DUR - 0.1]
E.render(OUT + 'hair_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames',
         frame_times=key_times)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done', OUT + 'hair_v7.mp4')
