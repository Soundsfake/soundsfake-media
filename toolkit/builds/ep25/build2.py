"""Ep 25 v2: The Phantom Goal, rebuilt with AI footage (owner, 1 Dec 20:26).

0-3.6  Veo: header flies past OUTSIDE the post (frame one = the ball, big), keeper lands. MISSED -> GOAL GIVEN, 1-0 -> 2-0.
3.6-7.4  Replay: pixel-aligned stills, ball pressing at the torn side net -> ball inside the goal. Push-in, REPLAY bug, ring.
7.4-9.5  Veo: striker hands on head while team-mates celebrate (cut before AI shirt text appears).
9.5-11.4 Veo: blue players appeal to the referee. 2-1, REPLAY DEMANDED.
11.4-13  Referee pointing to the centre + REJECTED stamp.
13-end   Ball inside the torn net, FINAL 2-1 RESULT STOOD, source card, follow.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep25/assets/'
OUT = '/home/claude/remake/ep25/out/'
EP = int(os.environ.get('EP', '25'))
FR = OUT + 'frames2'
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL, RED, GREEN, WHITE = E.YELLOW, (226, 38, 38), (34, 170, 80), (255, 255, 255)

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 54, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.13, keep_before={5: 0.22, 11: 0.2, 27: 0.2, 41: 0.3, 45: 0.25})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(53) + 0.6
print('dur', round(DUR, 2))


class Xfade:
    """Pixel-aligned stills crossfading at tb, with a push-in toward ctr."""
    def __init__(self, t0, t1, a, b, tb, fade=0.35, k0=1.0, k1=1.12, ctr=(0.5, 0.5)):
        self.t0, self.t1, self.tb, self.fade, self.k0, self.k1, self.ctr = t0, t1, tb, fade, k0, k1, ctr
        self.a = Image.open(A + a).convert('RGB'); self.b = Image.open(A + b).convert('RGB') if b else None

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        img = self.a
        if self.b is not None and t >= self.tb:
            img = Image.blend(self.a, self.b, E.ease(min(1, (t - self.tb) / self.fade)))
        u = E.ease((t - self.t0) / (self.t1 - self.t0))
        k = self.k0 + (self.k1 - self.k0) * u
        cx = E.W * (0.5 + (self.ctr[0] - 0.5) * u); cy = E.H * (0.5 + (self.ctr[1] - 0.5) * u)
        hw, hh = E.W / 2 / k, E.H / 2 / k
        cx = min(max(cx, hw), E.W - hw); cy = min(max(cy, hh), E.H - hh)
        self.box = (cx - hw, cy - hh, cx + hw, cy + hh)
        canvas.paste(img.resize((E.W, E.H), Image.BILINEAR, box=self.box).convert('RGBA'), (0, 0))

    def map(self, px, py):
        x0, y0, x1, y1 = self.box
        return (px * E.W - x0) / (x1 - x0) * E.W, (py * E.H - y0) / (y1 - y0) * E.H, E.W / (x1 - x0)


class Ring:
    def __init__(self, t0, t1, shot, px, py, r):
        self.t0, self.t1, self.shot, self.px, self.py, self.r = t0, t1, shot, px, py, r

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = E.ease(min(1.0, (t - self.t0) / 0.35))
        x, y, s = self.shot.map(self.px, self.py)
        r = self.r * s
        ImageDraw.Draw(canvas).arc([x - r, y - r, x + r, y + r], -90, -90 + 360 * u, fill=YEL, width=12)


class Score:
    def __init__(self, t0, t1, steps, y=1210):
        self.t0, self.t1, self.steps, self.y = t0, t1, steps, y
        self.f = E.font(E.F_MONT, 66, 850); self.fs = E.font(E.F_MONT, 40, 800)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        sc, tf = self.steps[0][1], self.steps[0][0]
        for ts, s in self.steps:
            if t >= ts:
                sc, tf = s, ts
        flash = max(0.0, 1 - (t - tf) / 0.4) if tf > self.t0 else 0
        w, h = 520, 116
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w, h], 26, fill=(15, 15, 18, 235))
        col = tuple(int(c + (255 - c) * flash) for c in YEL)
        d.rounded_rectangle([165, 12, w - 165, h - 12], 18, fill=(*col, 255))
        d.text((84, h / 2), 'LEV', font=self.fs, fill=WHITE, anchor='mm')
        d.text((w - 84, h / 2), 'HOF', font=self.fs, fill=WHITE, anchor='mm')
        d.text((w / 2, h / 2 + 2), sc, font=self.f, fill=(0, 0, 0), anchor='mm')
        canvas.alpha_composite(im, ((E.W - w) // 2, self.y - h // 2))


class Stamp:
    def __init__(self, t0, t1, text, cy=820, color=RED):
        self.t0, self.t1, self.cy = t0, t1, cy
        fnt = E.font(E.F_MONT, 118, 900)
        tw = int(fnt.getlength(text)) + 70
        im = Image.new('RGBA', (tw, 190), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([6, 6, tw - 6, 184], 20, outline=(*color, 255), width=12)
        d.text((tw / 2, 97), text, font=fnt, fill=(*color, 255), anchor='mm')
        self.img = im.rotate(-8, expand=True, resample=Image.BICUBIC)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        s = 1.6 - 0.6 * E.ease(min(1, (t - self.t0) / 0.16))
        im = self.img.resize((int(self.img.width * s), int(self.img.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.cy - im.height / 2)))


T_WATCH = S(11); T_SLIP = S(19); T_TWO = S(27); T_OTHER = S(27) + 1.62; T_APP = S(41); T_FIN = S(45)
replay = Xfade(T_WATCH, T_TWO, 'b1_1080.png', 'b2_1080.png', tb=S(20), fade=0.45, k0=1.0, k1=1.14, ctr=(0.45, 0.42))
final = Xfade(T_FIN, DUR + 0.1, 'b2_1080.png', None, tb=99, k0=1.1, k1=1.24, ctr=(0.5, 0.62))
PS = lambda a, b: E.StillShot(A + 'b1_1080.png', a, b, s0=1.0, s1=1.0, punch=False)
C_IN, C_OUT = 1.5, 3.12
shots = [
    E.ClipShot(A + 'a_wide.mp4', 0.0, T_WATCH, src_in=0.0, src_out=T_WATCH, zoom=1.0, zoom_end=1.06, punch=False),
    PS(T_WATCH, T_TWO),
    E.ClipShot(A + 'c_celeb.mp4', T_TWO, T_OTHER, src_in=C_IN, src_out=C_OUT, zoom=1.04, zoom_end=1.1, punch=False),
    E.ClipShot(A + 'd_ref.mp4', T_OTHER, T_FIN, src_in=0.0, zoom=1.02, zoom_end=1.1, punch=False),
    PS(T_FIN, DUR + 0.1),
]
ovs = [replay, final]

E.GLUE |= {('the', 'goal...'), ('gave', 'it'), ('it', 'anyway.'), ('a', 'hole,'), ('the', 'post.'),
           ('a', 'replay.'), ('was', 'rejected.'), ('a', 'two-one'), ('two-one', 'win.')}
emph = {'missed', 'goal...', 'anyway.', 'side', 'net.', 'hole,', 'outside', 'two-nil.', 'back,', 'replay.',
        'rejected.', 'missed...', 'two-one', 'win.'}
ovs += list(E.caption_overlays(W2, emph, y=int(f('CAP_Y', '1470'))))


def pill(text, bg=YEL, fg=(0, 0, 0), size=58):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)


O = lambda img, t0, t1, y=400, x=E.W / 2: E.Overlay(img, t0, t1, x, y, pop=True, fade=0.06)
replay_bug = E.pill_img('REPLAY', size=40, fg=WHITE, bg=(200, 30, 30, 235), pad=(20, 9), weight=850)
ovs += [
    O(pill('MISSED', bg=RED, fg=WHITE, size=74), S(2), S(7) - 0.03, y=420),
    O(pill('GOAL GIVEN', bg=GREEN, fg=WHITE, size=74), S(8), T_WATCH - 0.03, y=420),
    Score(S(5), T_WATCH, [(S(5), '1–0'), (S(8) + 0.05, '2–0')]),
    E.Overlay(replay_bug, T_WATCH, T_TWO, E.W - 40 - replay_bug.width / 2, 250, pop=False, fade=0),
    O(pill('HOLE IN THE SIDE NET', size=54), S(13), T_SLIP - 0.03, y=420),
    Ring(S(13) + 0.1, S(20), replay, 0.70, 0.37, 215),
    O(pill('STRAIGHT THROUGH IT', size=54), S(20) + 0.1, T_TWO - 0.03, y=420),
    Score(T_TWO, T_APP, [(T_TWO, '2–0'), (S(36), '2–1')]),
    O(pill('REPLAY DEMANDED', bg=(30, 30, 30), fg=WHITE, size=56), S(38), T_APP - 0.03, y=420),
    Stamp(S(44), T_FIN, 'REJECTED', cy=820),
    O(pill('FINAL 2–1 · RESULT STOOD', size=54), S(49), DUR + 1, y=420),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, min(6.0, S(17) - 0.03), E.W / 2, 1640, pop=True, fade=0.15))
rec = E.pill_img('AI RECONSTRUCTION', size=30, fg=WHITE, bg=(0, 0, 0, 150), pad=(16, 8), weight=750)
ovs.append(E.Overlay(rec, 0.0, T_WATCH, E.W - 40 - rec.width / 2, 250, pop=False, fade=0))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(51), DUR + 1, E.W / 2, 1665, pop=True, fade=0.1))
card = E.source_card(['Bundesliga · 18 Oct 2013 · Hoffenheim 1–2 Leverkusen', 'AI RECONSTRUCTION · not real footage'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(49), DUR + 1, E.W / 2, 600, pop=True, fade=0))


def norm_peak(x, peak_db=-3.0):
    return x * (10 ** (peak_db / 20) / (np.abs(x).max() + 1e-9))


net = norm_peak(E.decode(A + 'sfx_net.mp3'))
roar = norm_peak(E.decode(A + 'sfx_roar.mp3'))
crowd = norm_peak(E.decode('/home/claude/remake/ep23/assets/sfx_crowd.mp3'))
sfx = [(crowd, 0.0, f('CROWD0_DB', '-22')), (roar, S(8), f('ROAR_DB', '-14')), (net, S(20) - 0.05, f('NET_DB', '-12')),
       (crowd, T_TWO, f('CROWD_DB', '-17'))]
music = E.decode('/home/claude/remake/shared/music.mp3')
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.3, 0.7, S(5) + 0.2, S(8) + 0.3, T_WATCH + 0.3, S(13) + 0.4, S(20) + 0.6, T_TWO + 0.3, T_TWO + 1.5,
       T_OTHER + 0.3, S(38) + 0.3, T_APP + 0.3, S(44) + 0.3, T_FIN + 0.3, S(51) + 0.2, DUR - 0.05]
E.render(OUT + f'ep{EP}_v2.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
print('done')
