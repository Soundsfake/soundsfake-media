import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/eptl/assets/'
OUT = '/home/claude/remake/eptl/out/'
YT = os.environ.get('YT', '0') == '1'          # YouTube-safe cut (v8.3 §2.3)
EP = int(os.environ.get('EP', '21'))
FR = OUT + ('frames_yt' if YT else 'frames')
os.makedirs(FR, exist_ok=True)
words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 81, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={66: 0.32, 71: 0.22})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = W2[80]['end'] + 0.55
print('dur', round(DUR, 2))
YEL = E.YELLOW
f = lambda k, d: float(os.environ.get(k, d))


def pill(text, bg=YEL, fg=(0, 0, 0), size=56):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)


def load_fit(path):
    return Image.open(path).convert('RGB').resize((E.W, E.H), Image.LANCZOS)


class Cutaway:
    """Cross-section of the mouth: stages crossfade (time compressed) with a slow push toward the tongue."""
    def __init__(self, t0, t1, stages, ctr=(0.45, 0.55), k1=1.25):
        self.t0, self.t1, self.ctr, self.k1 = t0, t1, ctr, k1
        self.ims = {n: load_fit(A + n) for n, _ in stages}
        self.stages = stages            # [(file, t_start_of_fade_in), ...] first has t=None

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = E.ease((t - self.t0) / (self.t1 - self.t0))
        k = 1.02 + (self.k1 - 1.02) * u
        cx = E.W * (0.5 + (self.ctr[0] - 0.5) * u); cy = E.H * (0.5 + (self.ctr[1] - 0.5) * u)
        box = (cx - E.W / 2 / k, cy - E.H / 2 / k, cx + E.W / 2 / k, cy + E.H / 2 / k)
        img = self.ims[self.stages[0][0]].resize((E.W, E.H), Image.BILINEAR, box=box)
        for n, ts in self.stages[1:]:
            x = min(1, max(0, (t - ts) / 0.8))
            if x > 0:
                img = Image.blend(img, self.ims[n].resize((E.W, E.H), Image.BILINEAR, box=box), E.ease(x))
        canvas.paste(img.convert('RGBA'), (0, 0))


class CleanOpen:
    """YouTube cut only: the fish with a normal tongue for the first second, dissolving into the clip with the parasite."""
    def __init__(self, t1=1.0, fade=0.3):
        self.t1, self.fade = t1, fade
        self.im = load_fit(A + 'j1clean.png').convert('RGBA')

    def draw(self, canvas, t):
        if t >= self.t1:
            return
        k = 1.0 + 0.03 * t
        im = self.im.resize((E.W, E.H), Image.BILINEAR, box=(E.W / 2 - E.W / 2 / k, E.H / 2 - E.H / 2 / k, E.W / 2 + E.W / 2 / k, E.H / 2 + E.H / 2 / k))
        a = 1.0 if t < self.t1 - self.fade else (self.t1 - t) / self.fade
        if a < 1:
            im = im.copy(); im.putalpha(int(255 * a))
        canvas.alpha_composite(im)


# ---------- shots ----------
CA, CB, CC = A + 'cA.mp4', A + 'cB.mp4', A + 'cC.mp4'
end_start = S(71) + (f('YT_END_DELAY', '0.8') if YT else 0.0)
shots = [
    E.ClipShot(CA, 0.0, S(10), src_in=f('A_IN', '0.0'), src_out=f('A_OUT', '4.0'), zoom=1.0, zoom_end=1.06, punch=False),   # fish with the parasite for a tongue
    E.StillShot(A + 'j2a.png', S(10), S(24), s0=1.0, s1=1.0, punch=False),                                                     # (covered by Cutaway 1)
    E.ClipShot(CB, S(24), S(33), src_in=f('B_IN', '0.0'), src_out=f('B_OUT', '4.0'), zoom=1.0, zoom_end=1.08, punch=False), # the louse itself
    E.StillShot(A + 'j2a.png', S(33), S(46), s0=1.0, s1=1.0, punch=False),                                                     # (covered by Cutaway 2)
    E.StillShot(A + 'j1.png', S(46), S(63), s0=1.02, s1=1.22, c0=(0.5, 0.5), c1=(0.5, 0.56), punch=False),                     # where the tongue used to be
    E.ClipShot(CC, S(63), end_start, src_in=f('C_IN', '0.0'), src_out=f('C_OUT', '4.0'), punch=False),                       # it can still feed
    E.StillShot(A + 'j5.png', end_start, DUR + 0.1, s0=1.04, s1=1.14, c0=(0.5, 0.5), c1=(0.5, 0.52), punch=False),             # the face in the mouth
]

E.GLUE |= {('living', 'parasite'), ('a', 'tongue.'), ('real', 'tongue'), ('hooked', 'legs'), ('what', 'remains.'),
           ('tongue-eating', 'louse.'), ('waste', 'away.'), ('stays', 'anchored'), ('strangest', 'part?'),
           ('still', 'feed.'), ('this', 'inside?'), ('used', 'to'), ('to', 'be.')}
emph = {'parasite', 'tongue.', 'shrinking,', 'hooked', 'legs', 'crustacean', 'tongue-eating', 'louse.', 'waste', 'away.',
        'anchored', 'strangest', 'feed.', 'eat', 'inside?'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)

pre = [
    Cutaway(S(10), S(24), [('j2a.png', None), ('j2c.png', S(13))], ctr=(0.42, 0.6)),
    Cutaway(S(33), S(46), [('j2a.png', None), ('j2b.png', S(33) + 0.25), ('j2c.png', S(41))], ctr=(0.42, 0.6)),
]
if YT:
    pre.append(CleanOpen(t1=1.0))
ovs[:0] = pre
ovs += [
    O(pill('TONGUE SHRINKING'), S(13), S(17) - 0.03, 430),
    O(pill('HOOKED LEGS'), S(18), S(24) - 0.03, 430),
    O(pill('TONGUE-EATING LOUSE'), S(31), S(33) - 0.03, 430),
    O(pill('TIME COMPRESSED', bg=(40, 40, 40), fg=(255, 255, 255), size=44), S(33) + 0.2, S(46) - 0.03, 430),
    O(pill('WHERE THE TONGUE WAS'), S(55), S(63) - 0.03, 430),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, min(6.0, S(24) - 0.03), E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(75), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))
card = E.source_card(['Brusca & Gilligan, Copeia (1983)', 'ILLUSTRATION · AI reconstruction, time compressed'], pill_text='SCIENCE · 1983')
ovs.append(E.Overlay(card, S(72), DUR + 1, E.W / 2, 1470, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
audio = E.mix(DUR, vo_t, music=music, sfx=[])
key = [0.0, 0.5, 1.0, 1.5, 2.5, S(10) + 0.1, S(14) + 0.5, S(18) + 0.3, S(24) + 0.1, S(28), S(31) + 0.2, S(33) + 0.5, S(38), S(43),
       S(46) + 0.1, S(55), S(63) + 0.1, S(63) + 1.0, S(67), S(71) + 0.1, end_start + 0.1, S(75), DUR - 0.05]
name = f'ep{EP}_yt_v7.mp4' if YT else f'ep{EP}_v7.mp4'
E.render(OUT + name, DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done', name)
