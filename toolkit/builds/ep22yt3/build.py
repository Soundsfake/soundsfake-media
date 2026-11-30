"""Tonsil stones, YouTube v3 (30 Nov 2026). YouTube only.

Modelled on the tonsil-stone Shorts that already have millions of views on YouTube: a person, the stone coming out,
a disgusted reaction, the smell. Cough first (0.45 s lead), palm reveal by ~1.7 s, sniff/recoil by ~4 s,
'tonsil stone' named at ~5 s. No EP tag / DETAILS pill (re-test), no end cover; ends on the cough to loop.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep22yt3/assets/'
OUT = '/home/claude/remake/ep22yt3/out/'
FR = OUT + 'frames'
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 74, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={10: 0.2, 14: 0.3, 16: 0.2, 20: 0.2, 41: 0.15, 65: 0.2})
LEAD = f('LEAD', '0.45')                       # the cough plays before the voice
vo_t = np.concatenate([np.zeros((int(LEAD * E.SR), vo_t.shape[1]), dtype=vo_t.dtype), vo_t])
for w in W2:
    w['start'] += LEAD
    w['end'] += LEAD
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(73) + 0.45
print('dur', round(DUR, 2))
YEL = E.YELLOW
V1, V2, AB = A + 'v1.mp4', A + 'v2.mp4', A + 'ab.mp4'

T1 = S(10)          # "Then he smelled it"
T2 = S(16)          # "It's a tonsil stone"
T_POCK = S(20)      # "Your tonsils are full of tiny pockets"
T_FILL = S(27)      # "Food, dead cells..."
T_SMELL = S(41)     # "Those bacteria make sulfur gases"
T_RICE = S(52)      # "Most are no bigger than a grain of rice"
T_END = S(65)       # "And one could be in your throat right now"


def still_map(shot, t, px, py):
    u = E.ease((t - shot.t0) / max(1e-6, shot.t1 - shot.t0))
    s = shot.s0 + (shot.s1 - shot.s0) * u
    cx = shot.c0[0] + (shot.c1[0] - shot.c0[0]) * u
    cy = shot.c0[1] + (shot.c1[1] - shot.c0[1]) * u
    sw, sh = shot.src.width, shot.src.height
    vw, vh = sw / s, sh / s
    x0 = max(0, min(sw - vw, cx * sw - vw / 2)); y0 = max(0, min(sh - vh, cy * sh - vh / 2))
    return (px * sw - x0) / vw * E.W, (py * sh - y0) / vh * E.H, s


class Ring:
    def __init__(self, t0, t1, shot, px, py, rx, ry):
        self.t0, self.t1, self.shot, self.px, self.py, self.rx, self.ry = t0, t1, shot, px, py, rx, ry

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = E.ease(min(1.0, (t - self.t0) / 0.35))
        x, y, s = still_map(self.shot, t, self.px, self.py)
        rx, ry = self.rx * s, self.ry * s
        ImageDraw.Draw(canvas).arc([x - rx, y - ry, x + rx, y + ry], -90, -90 + 360 * u, fill=YEL, width=12)


shots = [
    E.ClipShot(V1, 0.0, T1, src_in=f('V1_IN', '0.0'), src_out=f('V1_OUT', '3.4'), zoom=1.0, zoom_end=1.10, punch=False),
    E.ClipShot(V2, T1, T2, src_in=f('V2_IN', '1.0'), src_out=f('V2_OUT', '4.0'), zoom=1.10, zoom_end=1.16, punch=False),
    E.StillShot(A + 'f.png', T2, T_POCK, s0=1.12, s1=1.0, c0=(0.55, 0.45), c1=(0.5, 0.5), punch=False),
    E.StillShot(A + 'a.png', T_POCK, T_FILL, s0=1.0, s1=1.1, c0=(0.5, 0.5), c1=(0.5, 0.55), punch=False),
    E.ClipShot(AB, T_FILL, T_FILL + 4.0, src_in=0.0, src_out=4.0, zoom=1.1, zoom_end=1.16, punch=False),
    E.StillShot(A + 'b.png', T_FILL + 4.0, T_SMELL, s0=1.16, s1=1.2, c0=(0.5, 0.56), c1=(0.5, 0.57), punch=False),
    E.StillShot(A + 's3.png', T_SMELL, T_RICE, s0=1.0, s1=1.12, c0=(0.5, 0.4), c1=(0.55, 0.32), punch=False),
    E.StillShot(A + 'd.png', T_RICE, T_END, s0=1.18, s1=1.06, c0=(0.4, 0.46), c1=(0.5, 0.46), punch=False),
    E.StillShot(A + 's1.png', T_END, DUR + 0.1, s0=1.0, s1=1.1, c0=(0.5, 0.4), c1=(0.52, 0.36), punch=False),
]

E.GLUE |= {('grain', 'of'), ('of', 'rice,'), ('dead', 'cells'), ('right', 'now.'), ('tiny', 'pockets.'),
           ('rotten', 'eggs.'), ('big', 'mistake.'), ('tonsil', 'stone.'), ('sulfur', 'gases...')}
emph = {'coughed...', 'throat.', 'smelled', 'mistake.', 'tonsil', 'stone.', 'pockets.', 'bacteria', 'minerals',
        'sulfur', 'rotten', 'eggs.', 'rice,', 'harmless.', 'throat'}
CAP_Y = int(f('CAP_Y', '1540'))
ovs = E.caption_overlays(W2, emph, y=CAP_Y)
ovs[0].pop = False


def pill(text, bg=YEL, fg=(0, 0, 0), size=54):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(30, 14), weight=850)


O = lambda img, t0, t1, y, x=E.W / 2: E.Overlay(img, t0, t1, x, y, pop=True, fade=0.08)
ovs[:0] = [Ring(S(54), T_END, shots[7], 0.322, 0.452, 200, 160)]
ovs += [
    O(pill('TONSIL STONE', size=64), S(18), T_POCK - 0.03, 330),
    O(pill('TONSIL POCKET'), S(25), T_FILL - 0.03, 330),
    O(pill('FOOD + DEAD CELLS + BACTERIA', size=46), T_FILL, S(36) - 0.03, 330),
    O(pill('MINERALS HARDEN IT'), S(36), T_SMELL - 0.03, 330),
    O(pill('SULFUR GASES', bg=(120, 170, 40)), S(44), S(48) - 0.03, 1380),
    O(pill('SMELLS LIKE ROTTEN EGGS', bg=(120, 170, 40)), S(48), T_RICE - 0.03, 1380),
    O(pill('≈ A GRAIN OF RICE'), S(57), S(61) - 0.03, 560),
    O(pill('USUALLY HARMLESS', bg=(30, 30, 30), fg=(255, 255, 255), size=48), S(61), T_END - 0.03, 560),
]
card = E.source_card(['Cleveland Clinic · Am Fam Physician (2023)', 'AI RECONSTRUCTION · not real footage'], pill_text='REAL CONDITION')
ovs.append(E.Overlay(card, S(67), DUR + 1, E.W / 2, 330, pop=True, fade=0))

SR = E.SR


def norm_peak(x, peak_db=-3.0):
    return x * (10 ** (peak_db / 20) / (np.abs(x).max() + 1e-9))


def trim(x, dur, fade=0.05):
    y = x[:int(dur * SR)].copy()
    nf = int(fade * SR)
    y[-nf:] *= np.linspace(1, 0, nf)[:, None]
    return y


cough = norm_peak(E.decode(A + 'sfx_cough.mp3'))
sniff = norm_peak(trim(E.decode(A + 'sfx_sniff.mp3'), 0.34))
sfx = [
    (cough, f('COUGH_T', '0.0'), f('COUGH_DB', '-3')),
    (sniff, Se(13) + 0.02, f('SNIFF_DB', '-6')),
]
music = E.decode('/home/claude/remake/shared/music.mp3')
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, T1 + 0.4, T1 + 1.0, T1 + 1.6, T2 + 0.2, S(18) + 0.2, T_POCK + 0.3, S(25) + 0.2,
       T_FILL + 1.0, S(36) + 0.3, T_SMELL + 0.3, S(48) + 0.3, T_RICE + 0.3, S(57) + 0.3, S(61) + 0.3, T_END + 0.3, S(67) + 0.4, DUR - 0.05]
E.render(OUT + 'tonsil_yt_v3_raw.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
