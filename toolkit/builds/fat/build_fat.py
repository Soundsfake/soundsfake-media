import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/fat/assets/'
OUT = '/home/claude/remake/fat/out/'
os.makedirs(OUT + 'frames', exist_ok=True)

DROP_T = float(os.environ.get('DROP_T', '2.0'))  # time of the drop landing in v3 (source secs)

words_all = json.load(open(A + 'words.json'))['words']
words = [w for w in words_all if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 84, len(words)
# 0 You 6 perfume 7 First 9 pull 12 fatberg 19 But 23 germs 24 so 26 blast 29 steam 30 But
# 31 bacteria 35 so 37 give 40 gene 43 plant 44 Now 46 eat 56 pine 57 forest 58 But 64 drops
# 65 so 69 shops 71 It 75 Christmas 76 tree 77 Just 82 tree 83 grew

vo = E.decode(A + 'vo_raw.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={77: 0.30})
S = lambda i: W2[i]['start']
END_SPEECH = W2[83]['end']
DUR = END_SPEECH + 0.45
print('tightened VO', round(len(vo_t) / E.SR, 2), 'speech end', round(END_SPEECH, 2), 'dur',
      round(DUR, 2))


class Germs:
    """Small green germ capsules wriggling over the lump (code animation for 'crawling with germs')."""

    def __init__(self, t0, t1, cx=540, cy=600, rx=330, ry=230, n=18, seed=4):
        self.t0, self.t1 = t0, t1
        rnd = random.Random(seed)
        self.g = []
        for k in range(n):
            a = rnd.random() * 2 * math.pi
            r = math.sqrt(rnd.random())
            self.g.append(dict(x=cx + rx * r * math.cos(a), y=cy + ry * r * math.sin(a),
                               ang=rnd.random() * 180, ph=rnd.random() * 6.28,
                               delay=k * 0.035, sz=rnd.uniform(0.8, 1.2)))

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        layer = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0))
        for g in self.g:
            dt = t - self.t0 - g['delay']
            if dt < 0:
                continue
            s = min(1.0, dt / 0.15) * g['sz']
            L, Wd = 74 * s, 32 * s
            if L < 2:
                continue
            ang = math.radians(g['ang'] + 18 * math.sin(t * 7 + g['ph']))
            x = g['x'] + 10 * math.sin(t * 3.1 + g['ph'])
            y = g['y'] + 7 * math.cos(t * 2.7 + g['ph'])
            cap = Image.new('RGBA', (int(L + 12), int(Wd + 12)), (0, 0, 0, 0))
            d = ImageDraw.Draw(cap)
            d.rounded_rectangle((6, 6, 6 + L, 6 + Wd), radius=Wd / 2, fill=(90, 200, 70, 235),
                                outline=(30, 90, 25, 255), width=3)
            cap = cap.rotate(math.degrees(ang), expand=True, resample=Image.BICUBIC)
            layer.alpha_composite(cap, (int(x - cap.width / 2), int(y - cap.height / 2)))
        canvas.alpha_composite(layer)


v3_len = 5.04
shots = [
    # 1 hook: the fatberg in the sewer, already moving on frame one
    E.ClipShot(A + 'v1_sewer.mp4', 0.0, S(6), src_in=0.0, src_out=S(6), punch=False),
    # flash-forward on "perfume": the end state
    E.StillShot(A + 'i6_vial.png', S(6), S(7), s0=2.3, s1=2.45, c0=(0.465, 0.6), c1=(0.465, 0.6)),
    # 2 back in the sewer, pushing in on the lump
    E.ClipShot(A + 'v1_sewer.mp4', S(7), S(12), src_in=S(6), src_out=S(6) + (S(12) - S(7)),
               zoom=1.0, zoom_end=1.18),
    # 3 pulled out onto the tray
    E.StillShot(A + 'i2_lump.png', S(12), S(19), s0=1.05, s1=1.22, c0=(0.5, 0.6), c1=(0.5, 0.64)),
    # 4 crawling with germs
    E.StillShot(A + 'i2_lump.png', S(19), S(24), s0=1.55, s1=1.65, c0=(0.5, 0.66), c1=(0.5, 0.66),
                shake=[S(21)]),
    # 5 steam
    E.StillShot(A + 'i3_steam.png', S(24), S(30), s0=1.1, s1=1.3, c0=(0.5, 0.6), c1=(0.5, 0.62)),
    # 6 bacteria don't make perfume: close on the bacterium
    E.StillShot(A + 'i4_gene.png', S(30), S(35), s0=1.5, s1=1.6, c0=(0.47, 0.62), c1=(0.47, 0.62)),
    # 7 give them a gene from a plant: reveal the sprig and the DNA
    E.StillShot(A + 'i4_gene.png', S(35), S(44), s0=1.35, s1=1.05, c0=(0.5, 0.55), c1=(0.5, 0.45)),
    # 8 they eat the fat (paid clip, best part second half)
    E.ClipShot(A + 'v2_micro.mp4', S(44), S(58), src_in=1.2, src_out=5.04),
    # 9 only a few drops (paid clip)
    E.ClipShot(A + 'v3_vial_crop.mp4', S(58), S(71), src_in=max(0.6, 3.8 - (S(71) - S(58))), src_out=3.8),
    # 10 smells like a Christmas tree: the sprig
    E.StillShot(A + 'i6_vial.png', S(71), S(77), s0=1.9, s1=2.1, c0=(0.6, 0.62), c1=(0.62, 0.62)),
    # 11 callback: back to the sewer
    E.ClipShot(A + 'v1_sewer.mp4', S(77), DUR + 0.1, src_in=3.2, src_out=3.2 + (DUR + 0.1 - S(77)),
               zoom=1.08, zoom_end=1.0),
]

E.GLUE |= {('sewer', 'fat'), ('wet', 'wipes'), ('pine', 'forest'), ('few', 'drops'),
           ('christmas', 'tree'), ('cooking', 'grease')}
emph = {'perfume', 'perfume,', 'fatberg', 'fatberg:', 'germs', 'steam', 'gene', 'plant', 'pine', 'forest',
        'few', 'drops', 'christmas', 'tree', 'grew'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False

ovs.append(Germs(S(21), S(24)))
ovs.append(E.Overlay(E.label_img('PINENE'), S(56), S(58) - 0.03, E.W / 2, 330, pop=True, fade=0.08))

ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0,
                     E.W / 2, 1590, pop=True, fade=0.15))
EP = int(os.environ.get('EP', '5'))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*E.YELLOW, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*E.YELLOW, 245),
                    pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(71), DUR + 1, E.W / 2, 1590, pop=True, fade=0.1))
card = E.source_card(['University of Edinburgh, 2025', 'Lab only: tiny amounts so far'])
ovs.append(E.Overlay(card, S(71), DUR + 1, E.W / 2, 300, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
slosh = E.decode(A + 'sfx_slosh.mp3')
slosh_a = slosh[int(0.0 * E.SR):int(2.2 * E.SR)].copy()
slosh_a[-int(0.4 * E.SR):] *= __import__('numpy').linspace(1, 0, int(0.4 * E.SR))[:, None]
slosh_b = slosh[int(4.0 * E.SR):int(6.0 * E.SR)].copy()
slosh_b[-int(0.4 * E.SR):] *= __import__('numpy').linspace(1, 0, int(0.4 * E.SR))[:, None]
drop_at = S(71) - 0.04
sfx = [
    (slosh_a, 0.0, -8.0),
    (A + 'sfx_squelch.mp3', S(12) - 0.03, -4.0),
    (A + 'sfx_steam.mp3', S(26) - 0.05, -8.0),
    (A + 'sfx_drop.mp3', drop_at - 0.03, -4.0),
    (slosh_b, S(77) - 0.05, -10.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)

key_times = [0.0, 0.5, S(6) + 0.2, S(8), S(12) + 0.3, S(17), S(22), S(26), S(32), S(38), S(46),
             S(56) + 0.2, S(60), drop_at, S(73), S(79), DUR - 0.05]
E.render(OUT + f'fat_v7_ep{EP}.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames',
         frame_times=key_times)
json.dump({'dur': DUR, 'words': W2, 'drop_at': drop_at}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
