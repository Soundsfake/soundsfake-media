"""Ep 25: The Phantom Goal (handoff 030, Kießling, Hoffenheim 1-2 Leverkusen, 18 Oct 2013). SPORT.

RV9: frame one = the ball flying at the net (object, big, moving), line 1 'This header missed the goal...'.
Ball through the net is drawn in code over a photoreal still (no AI ball-into-net clips, rule 10).
Real stock: goalpost/net close-up (Pixabay 122965), stadium aerial (239964), amateur match (10783).
"""
import json, os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep25/assets/'
OUT = '/home/claude/remake/ep25/out/'
EP = int(os.environ.get('EP', '25'))
FR = OUT + 'frames'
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

PLATE = Image.open(A + 'plate_1080.png').convert('RGB')
pa = np.asarray(PLATE).astype(np.int16)
netmask = (pa.min(axis=2) > 150)
netmask[:, 430:] = False                      # strings only in the net area left of the post
NET = Image.fromarray(np.dstack([np.asarray(PLATE), (netmask * 255).astype(np.uint8)]), 'RGBA')
BALL = Image.open(A + 'ball.png').convert('RGBA')
bb = BALL.getbbox(); BALL = BALL.crop(bb)
HOLE = (318, 520)


def ball_img(d, blur=0.0, rot=0.0):
    b = BALL.rotate(rot, resample=Image.BILINEAR).resize((max(4, int(d)), max(4, int(d))), Image.LANCZOS)
    if blur > 0.5:
        b = b.filter(ImageFilter.GaussianBlur(blur))
    return b


def bez(p0, p1, p2, u):
    return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])


class PlateBall:
    """Photoreal goal-corner still; ball flies in from the pitch and slips through the torn side net.
    Passes behind the net strings once through the hole. Optional push-in and dotted trail."""
    def __init__(self, t0, t1, tf0, tf1, k0=1.0, k1=1.06, ctr=(0.5, 0.5), trail=False, rest_after=True):
        self.t0, self.t1, self.tf0, self.tf1 = t0, t1, tf0, tf1
        self.k0, self.k1, self.ctr, self.trail, self.rest_after = k0, k1, ctr, trail, rest_after

    def path(self, u):
        # pitch (bottom-left, near camera, big) -> hole (small) -> just behind the net
        if u < 0.82:
            v = u / 0.82
            x, y = bez((230, 1560), (120, 900), HOLE, E.ease(v) * 0.15 + v * 0.85)
            d = 400 * (1 - v) + 118 * v
            return x, y, d, False
        v = (u - 0.82) / 0.18
        x, y = HOLE[0] - 22 * v, HOLE[1] - 95 * v
        return x, y, 118 - 18 * v, True

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        frame = PLATE.copy().convert('RGBA')
        u = (t - self.tf0) / (self.tf1 - self.tf0)
        if u >= 0 or self.rest_after:
            uu = min(1.0, max(0.0, u))
            if self.trail and uu > 0:
                d = ImageDraw.Draw(frame)
                n = int(40 * uu)
                for i in range(0, n, 2):
                    px, py, _, _ = self.path(i / 40)
                    d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(*YEL, 230))
            if u >= 0:
                x, y, dia, behind = self.path(uu)
                blur = 3.0 if 0 < uu < 0.8 else 0
                b = ball_img(dia, blur, rot=-260 * uu)
                # soft shadow on the grass while in flight
                frame.alpha_composite(b, (int(x - b.width / 2), int(y - b.height / 2)))
                if behind:
                    frame.alpha_composite(NET)
        # push-in
        a = E.ease(min(1, max(0, (t - self.t0) / (self.t1 - self.t0))))
        k = self.k0 + (self.k1 - self.k0) * a
        cx = E.W * (0.5 + (self.ctr[0] - 0.5) * a); cy = E.H * (0.5 + (self.ctr[1] - 0.5) * a)
        hw, hh = E.W / 2 / k, E.H / 2 / k
        cx = min(max(cx, hw), E.W - hw); cy = min(max(cy, hh), E.H - hh)
        self.box = (cx - hw, cy - hh, cx + hw, cy + hh)
        canvas.paste(frame.resize((E.W, E.H), Image.BILINEAR, box=self.box), (0, 0))

    def map(self, px, py):
        x0, y0, x1, y1 = self.box
        return (px - x0) / (x1 - x0) * E.W, (py - y0) / (y1 - y0) * E.H, E.W / (x1 - x0)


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
    """Scoreboard bug: LEV a-b HOF, flips at given times."""
    def __init__(self, t0, t1, steps, y=560):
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
        x0, y0 = (E.W - w) // 2, self.y - h // 2
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w, h], 26, fill=(15, 15, 18, 235))
        col = tuple(int(c + (255 - c) * flash) for c in YEL)
        d.rounded_rectangle([165, 12, w - 165, h - 12], 18, fill=(*col, 255))
        d.text((84, h / 2), 'LEV', font=self.fs, fill=WHITE, anchor='mm')
        d.text((w - 84, h / 2), 'HOF', font=self.fs, fill=WHITE, anchor='mm')
        d.text((w / 2, h / 2 + 2), sc, font=self.f, fill=(0, 0, 0), anchor='mm')
        canvas.alpha_composite(im, (x0, y0))


class Inset:
    """Top-down mini diagram: goal line, near post, side net with a gap, ball path outside the post into the gap."""
    def __init__(self, t0, t1, cx=800, cy=640, w=420, h=520):
        self.t0, self.t1, self.cx, self.cy, self.w, self.h = t0, t1, cx, cy, w, h

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        w, h = self.w, self.h
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w, h], 28, fill=(10, 60, 30, 235), outline=WHITE, width=4)
        gl = int(h * 0.66); px = int(w * 0.50)
        d.line([(16, gl), (w - 16, gl)], fill=WHITE, width=6)                        # goal line
        d.line([(16, int(h * 0.2)), (px, int(h * 0.2))], fill=(220, 220, 220), width=3)  # back net
        # side net (post -> back) with a gap just behind the post
        gap0, gap1 = gl - 70, gl - 20
        d.line([(px, int(h * 0.2)), (px, gap0)], fill=(230, 230, 230), width=5)
        d.line([(px, gap1), (px, gl)], fill=(230, 230, 230), width=5)
        d.ellipse([px - 14, gl - 14, px + 14, gl + 14], fill=WHITE)               # post
        f = E.font(E.F_MONT, 36, 850)
        d.text((px - 120, int(h * 0.42)), 'GOAL', font=f, fill=WHITE, anchor='mm')
        d.text((px + 95, int(h * 0.42)), 'WIDE', font=f, fill=(255, 120, 120), anchor='mm')
        # ball path
        u = min(1.0, max(0.0, (t - self.t0 - 0.3) / 1.6))
        pts = []
        for i in range(41):
            v = i / 40 * u
            if v < 0.75:
                q = v / 0.75
                pts.append((px + 150 - 80 * q, h - 20 - (h - 20 - (gap0 + gap1) / 2) * q))
            else:
                q = (v - 0.75) / 0.25
                pts.append((px + 70 - 120 * q, (gap0 + gap1) / 2 - 10 * q))
        for i in range(0, len(pts) - 1, 2):
            d.line([pts[i], pts[i + 1]], fill=YEL, width=7)
        if pts:
            x, y = pts[-1]
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=WHITE, outline=(0, 0, 0), width=3)
        if u > 0.7:
            d.text((px + 100, (gap0 + gap1) / 2 - 4), '← HOLE', font=E.font(E.F_MONT, 28, 850), fill=YEL, anchor='lm')
        canvas.alpha_composite(im, (int(self.cx - w / 2), int(self.cy - h / 2)))


class Stamp:
    def __init__(self, t0, t1, text, cy=820, color=RED):
        self.t0, self.t1, self.cy = t0, t1, cy
        f = E.font(E.F_MONT, 118, 900)
        tw = int(f.getlength(text)) + 70
        im = Image.new('RGBA', (tw, 190), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([6, 6, tw - 6, 184], 20, outline=(*color, 255), width=12)
        d.text((tw / 2, 97), text, font=f, fill=(*color, 255), anchor='mm')
        self.img = im.rotate(-8, expand=True, resample=Image.BICUBIC)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        s = 1.6 - 0.6 * E.ease(min(1, dt / 0.16))
        im = self.img.resize((int(self.img.width * s), int(self.img.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.cy - im.height / 2)))


T_WATCH = S(11); T_SLIP = S(17); T_TWO = S(27); T_OTHER = S(31); T_APP = S(41); T_FIN = S(45)
hook = PlateBall(0.0, T_WATCH, 0.0, S(4) + 0.35, k0=1.0, k1=1.06, ctr=(0.42, 0.42))
replay = PlateBall(T_SLIP, T_TWO, T_SLIP + 0.1, S(24), k0=1.18, k1=1.28, ctr=(0.34, 0.33), trail=True)
final = PlateBall(T_FIN, DUR + 0.1, -10, -9, k0=1.2, k1=1.32, ctr=(0.32, 0.30))
PS = lambda a, b: E.StillShot(A + 'plate_1080.png', a, b, s0=1.0, s1=1.0, punch=False)
shots = [
    PS(0.0, T_WATCH), PS(T_SLIP, T_TWO), PS(T_FIN, DUR + 0.1),
    E.ClipShot(A + 'net.mp4', T_WATCH, T_SLIP, src_in=1.0, zoom=1.0, zoom_end=1.18, punch=False),
    E.ClipShot(A + 'stadium.mp4', T_TWO, T_OTHER, src_in=0.5, zoom=1.0, zoom_end=1.08, punch=False),
    E.ClipShot(A + 'match.mp4', T_OTHER, T_APP, src_in=0.0, zoom=1.04, zoom_end=1.12, punch=False),
    E.StillShot(A + 'gavel_916.png', T_APP, T_FIN, s0=1.0, s1=1.08, c0=(0.5, 0.55), c1=(0.55, 0.62), punch=False),
]
ovs = [hook, replay, final]

E.GLUE |= {('the', 'goal...'), ('gave', 'it'), ('it', 'anyway.'), ('a', 'hole,'), ('the', 'post.'),
           ('a', 'replay.'), ('was', 'rejected.'), ('a', 'two-one'), ('two-one', 'win.')}
emph = {'missed', 'goal...', 'anyway.', 'side', 'net.', 'hole,', 'outside', 'two-nil.', 'back,', 'replay.',
        'rejected.', 'missed...', 'two-one', 'win.'}
CAP_Y = int(f('CAP_Y', '1470'))
ovs += list(E.caption_overlays(W2, emph, y=CAP_Y))


def pill(text, bg=YEL, fg=(0, 0, 0), size=58):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)


O = lambda img, t0, t1, y=400, x=E.W / 2: E.Overlay(img, t0, t1, x, y, pop=True, fade=0.06)
ovs += [
    O(pill('MISSED', bg=RED, fg=WHITE, size=70), S(2), S(7) - 0.03, y=380),
    O(pill('GOAL GIVEN', bg=GREEN, fg=WHITE, size=70), S(8), T_WATCH - 0.03, y=380),
    Score(S(5), T_WATCH, [(S(5), '1–0'), (S(8) + 0.05, '2–0')], y=1210),
    O(pill('SIDE NETTING', size=56), S(13), T_SLIP - 0.03),
    Ring(S(21), T_TWO, replay, HOLE[0], HOLE[1], 105),
    Inset(S(23), T_TWO, cx=800, cy=760, w=480, h=600),
    O(pill('HOLE IN THE NET', size=56), S(22), S(23) - 0.02, y=400),
    Score(T_TWO, T_APP, [(T_TWO, '1–0'), (S(29), '2–0'), (S(35), '2–1')], y=1210),
    O(pill('REPLAY DEMANDED', bg=(30, 30, 30), fg=WHITE, size=56), S(38), T_APP - 0.03, y=400),
    Stamp(S(44), T_FIN, 'REJECTED', cy=760),
    O(pill('FINAL 2–1 · RESULT STOOD', size=54), S(49), DUR + 1, y=1010),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, min(6.0, S(17) - 0.03), E.W / 2, 1640, pop=True, fade=0.15))
rec = E.pill_img('RECONSTRUCTION', size=30, fg=WHITE, bg=(0, 0, 0, 150), pad=(16, 8), weight=750)
ovs.append(E.Overlay(rec, 0.0, T_WATCH, E.W - 40 - rec.width / 2, 250, pop=False, fade=0))
ovs.append(E.Overlay(rec, T_SLIP, T_TWO, E.W - 40 - rec.width / 2, 250, pop=False, fade=0))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(51), DUR + 1, E.W / 2, 1665, pop=True, fade=0.1))
card = E.source_card(['Bundesliga · 2013 · Hoffenheim 1–2 Leverkusen', 'RECONSTRUCTION · not real footage of the goal'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(49), DUR + 1, E.W / 2, 1180, pop=True, fade=0))


def norm_peak(x, peak_db=-3.0):
    return x * (10 ** (peak_db / 20) / (np.abs(x).max() + 1e-9))


net = norm_peak(E.decode(A + 'sfx_net.mp3'))
crowd = norm_peak(E.decode('/home/claude/remake/ep23/assets/sfx_crowd.mp3'))
T_IN = hook.tf0 + 0.82 * (hook.tf1 - hook.tf0)
sfx = [(net, T_IN - 0.05, f('NET_DB', '-12')), (crowd, S(8), f('CROWD_DB', '-16'))]
music = E.decode('/home/claude/remake/shared/music.mp3')
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.4, 0.9, T_IN, S(5) + 0.2, S(8) + 0.3, T_WATCH + 0.4, S(13) + 0.3, T_SLIP + 0.4, S(21) + 0.3, S(23) + 1.0,
       T_TWO + 0.3, S(29) + 0.2, S(35) + 0.2, S(38) + 0.2, S(44) + 0.3, T_FIN + 0.3, S(51) + 0.2, DUR - 0.05]
E.render(OUT + f'ep{EP}_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
