import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/gold/assets/'
OUT = '/home/claude/remake/gold/out/'
os.makedirs(OUT + 'frames', exist_ok=True)

DROP_T = float(os.environ.get('DROP_T', '2.0'))  # time of the drop landing in v3 (source secs)

words_all = json.load(open(A + 'words.json'))['words']
words = [w for w in words_all if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 85, len(words)
# 0 You 6 perfume 7 First 9 pull 12 fatberg 19 But 23 germs 24 so 26 blast 29 steam 30 But
# 31 bacteria 35 so 37 give 40 gene 43 plant 44 Now 46 eat 56 pine 57 forest 58 But 64 drops
# 65 so 69 shops 71 It 75 Christmas 76 tree 77 Just 82 tree 83 grew

vo = E.decode(A + 'vo_raw.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={75: 0.30})
S = lambda i: W2[i]['start']
END_SPEECH = W2[84]['end']
DUR = END_SPEECH + 0.45
print('tightened VO', round(len(vo_t) / E.SR, 2), 'speech end', round(END_SPEECH, 2), 'dur',
      round(DUR, 2))


class Soup:
    """Coloured metal dots swirling in the beaker (code animation for 'a soup of every metal')."""

    COLS = [(255, 200, 30), (214, 110, 50), (190, 190, 200), (120, 170, 110), (240, 240, 240)]

    def __init__(self, t0, t1, cx=540, cy=960, rx=200, ry=250, n=30, seed=7):
        self.t0, self.t1, self.cx, self.cy, self.rx, self.ry = t0, t1, cx, cy, rx, ry
        rnd = random.Random(seed)
        self.d = [dict(a=rnd.random() * 6.28, r=math.sqrt(rnd.random()) * 0.9,
                       sp=rnd.uniform(0.6, 1.4) * rnd.choice([1, 1, -1]), col=self.COLS[k % 5],
                       sz=rnd.uniform(13, 20), delay=k * 0.02, ph=rnd.random() * 6.28)
                  for k in range(n)]

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        layer = Image.new('RGBA', (E.W, E.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for g in self.d:
            dt = t - self.t0 - g['delay']
            if dt < 0:
                continue
            s = min(1.0, dt / 0.15)
            a = g['a'] + g['sp'] * dt * 1.6
            r = g['r'] + 0.06 * math.sin(dt * 3 + g['ph'])
            x = self.cx + self.rx * r * math.cos(a)
            y = self.cy + self.ry * r * math.sin(a) * 0.9
            rr = g['sz'] * s
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(*g['col'], 240),
                      outline=(40, 40, 40, 200), width=3)
        canvas.alpha_composite(layer)


shots = [
    E.ClipShot(A + 'v1_cart.mp4', 0.0, S(7), src_in=0.0, src_out=S(7), punch=False),
    E.StillShot(A + 'i2_board.png', S(7), S(12), s0=1.55, s1=1.7, c0=(0.5, 0.7), c1=(0.52, 0.71)),
    E.StillShot(A + 'i2_board.png', S(12), S(19), s0=2.6, s1=2.9, c0=(0.66, 0.74), c1=(0.68, 0.75)),
    E.StillShot(A + 'i2_board.png', S(19), S(22), s0=1.45, s1=1.55, c0=(0.5, 0.7), c1=(0.5, 0.7)),
    E.StillShot(A + 'i3_furnace.png', S(22), S(35), s0=1.05, s1=1.35, c0=(0.5, 0.62), c1=(0.5, 0.66),
                shake=[S(29)]),
    E.StillShot(A + 'i4_dissolve.png', S(35), S(43), s0=1.3, s1=1.55, c0=(0.5, 0.6), c1=(0.5, 0.64)),
    E.StillShot(A + 'i4b_soup.png', S(43), S(53), s0=1.6, s1=1.6, c0=(0.5, 0.62), c1=(0.5, 0.62)),
    E.ClipShot(A + 'v2_gold.mp4', S(53), S(68), src_in=0.0, src_out=5.04),
    E.StillShot(A + 'i5_dishes.png', S(68), S(75), s0=1.6, s1=1.75, c0=(0.5, 0.68), c1=(0.5, 0.69)),
    E.ClipShot(A + 'v3_drawer.mp4', S(75), DUR + 0.1, src_in=0.0, src_out=DUR + 0.1 - S(75)),
]

E.GLUE |= {('gold', 'mine'), ('thin', 'coating'), ('twelve', 'hundred'), ('gold', 'rush'),
           ('junk', 'drawer'), ('second', 'step')}
emph = {'gold', 'mine.', 'coating,', 'melt', 'furnace', 'twelve', 'hundred', 'degrees.', 'acid.',
        'soup', 'reusable', 'solid.', 'copper.', 'rush', 'junk', 'drawer.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False

ovs.append(E.Overlay(E.label_img('1,200\u00b0C+'), S(32), S(35) - 0.03, E.W / 2, 330, pop=True, fade=0.08))
ovs.append(Soup(S(45), S(53)))
ovs.append(E.Overlay(E.label_img('GOLD COMPOUND'), S(62), S(68) - 0.03, E.W / 2, 330, pop=True, fade=0.08))
ovs.append(E.Overlay(E.label_img('GOLD COMPOUND', size=44), S(68) + 0.15, S(75) - 0.03, 300, 720, pop=True, fade=0.08))
ovs.append(E.Overlay(E.label_img('COPPER', size=44), S(72), S(75) - 0.03, 800, 800, pop=True, fade=0.08))

ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0,
                     E.W / 2, 1590, pop=True, fade=0.15))
EP = int(os.environ.get('EP', '6'))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*E.YELLOW, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*E.YELLOW, 245),
                    pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(75), DUR + 1, E.W / 2, 1590, pop=True, fade=0.1))
card = E.source_card(['University of Edinburgh, licensed May 2026', 'Not at industrial scale yet'])
ovs.append(E.Overlay(card, S(68), DUR + 1, E.W / 2, 420, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'sfx_cart.mp3', 0.0, -6.0),
    (A + 'sfx_cart.mp3', 0.45, -8.0),
    (A + 'sfx_furnace.mp3', S(22) - 0.05, -9.0),
    (A + 'sfx_fizz.mp3', S(38) - 0.05, -6.0),
    (A + 'sfx_drawer.mp3', S(75) - 0.05, -9.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)

key_times = [0.0, 0.5, S(8), S(14), S(20), S(24), S(33), S(39), S(47), S(56), S(64), S(70), S(73),
             S(77), DUR - 0.05]
E.render(OUT + f'gold_v7_ep{EP}.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames',
         frame_times=key_times)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
