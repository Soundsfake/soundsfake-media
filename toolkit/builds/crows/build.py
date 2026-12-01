"""Crow REVENGE cut (stock-footage TikTok test v2). Real Pixabay crow footage only, darker grade, tense score.
Hook: 'Crows keep a list of faces they want revenge on. And yours could be on it.' over a crow turning to the lens.
Stories: Gene Carter, Seattle (NYT Oct 2024); Shiva Kewat, Madhya Pradesh (Times of India / NPR 2019); UW mask study (17 yrs).
"""
import json, os, sys
import numpy as np
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

B = '/home/claude/stock/crow2/'
C = B + 'cuts/'
OUT = B + 'out/'
FR = OUT + 'frames'
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL = E.YELLOW
RED = (220, 30, 30)

words = json.load(open(B + 'words_fast.json'))['words']
assert len(words) == 122, len(words)
vo = E.decode(B + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.12, keep_before={10: 0.2, 16: 0.22, 26: 0.3, 70: 0.3, 80: 0.3, 96: 0.25, 107: 0.3, 117: 0.35})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(121) + f('TAIL', '1.4')
print('dur', round(DUR, 2))


def clip(name, t0, t1, src_in=0.0, z0=1.0, z1=1.08):
    return E.ClipShot(C + name + '.mp4', t0, t1, src_in=src_in, zoom=z0, zoom_end=z1, punch=False)


cutsT = [0.0, S(10), S(16), S(27), S(39), S(47), S(59), S(63), S(70), S(80), S(85), S(96), S(107), S(117), DUR + 0.1]
names = ['A1', 'A2', 'B', 'C', 'D', 'E1', 'E2', 'F', 'G', 'H', 'E3', 'J', 'K', 'L']
src = {'A1': 0.6, 'A2': 0.0, 'B': 0.0, 'C': 0.0, 'D': 0.0, 'J': 0.0, 'E1': 0.0, 'E2': 0.0, 'F': 0.0, 'G': 0.0, 'H': 0.0,
       'E3': 0.0, 'K': 0.0, 'K2': 3.6, 'L': 0.0}
zoom = {'A1': (1.0, 1.15), 'L': (1.0, 1.25), 'C': (1.0, 1.12), 'J': (1.0, 1.1)}
shots = []
for i, n in enumerate(names):
    z0, z1 = zoom.get(n, (1.02, 1.1))
    shots.append(clip(n, cutsT[i], cutsT[i + 1], src_in=src[n], z0=z0, z1=z1))

E.GLUE |= {('want', 'revenge'), ('a', 'rake'), ('kitchen', 'window.'), ('his', 'car.'), ('which', 'bus'),
           ('moved', 'house.'), ('baby', 'crow.'), ('his', 'hands.'), ('three', 'years,'), ('seventeen', 'years.'),
           ('on', 'the'), ('the', 'list.')}
emph = {'list', 'revenge', 'yours', 'rake', 'Once.', 'year,', 'stared', 'Dive-bombed', 'bus', 'waited', 'chase',
        'moved', 'house.', 'baby', 'died', 'three', 'years,', 'attacked', 'grudge', 'seventeen', 'years.', 'scream',
        'already', 'list.'}
CAP_Y = int(f('CAP_Y', '1470'))
ovs = list(E.caption_overlays(W2, emph, y=CAP_Y))


def pill(text, bg=YEL, fg=(0, 0, 0), size=60):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(30, 14), weight=850)


O = lambda img, t0, t1, y=380, x=E.W / 2: E.Overlay(img, t0, t1, x, y, pop=True, fade=0.06)
ovs += [
    O(pill('CROWS KEEP A LIST', bg=RED, fg=(255, 255, 255), size=74), 0.0, S(16) - 0.03, y=300),
    O(pill('THREW A RAKE. ONCE.'), S(22), S(27) - 0.03),
    O(pill('ALMOST A YEAR'), S(28), S(39) - 0.03),
    O(pill('DIVE-BOMBED', bg=RED, fg=(255, 255, 255), size=70), S(39), S(47) - 0.03),
    O(pill('THEY LEARNED HIS BUS', size=56), S(51), S(60) - 0.03),
    O(pill('HE HAD TO MOVE HOUSE', size=56), S(65), S(70) - 0.03),
    O(pill('INDIA', bg=(30, 30, 30), fg=(255, 255, 255)), S(70), S(76) - 0.03),
    O(pill('TRIED TO SAVE A BABY CROW', size=50), S(76), S(80) - 0.03),
    O(pill('3 YEARS OF ATTACKS', bg=RED, fg=(255, 255, 255), size=60), S(86), S(96) - 0.03),
    O(pill('17-YEAR GRUDGE', size=68), S(102), S(107) - 0.03),
    O(pill('DO CROWS SCREAM AT YOU? ↓', size=54), S(117) + 0.2, DUR + 1, y=1680),
]
card = E.source_card(['NYT 2024 · Times of India 2019 · Univ. of Washington', 'Real crow footage (Pixabay)'], pill_text='TRUE STORIES')
ovs.append(E.Overlay(card, Se(121) + 0.1, DUR + 1, E.W / 2, 330, pop=True, fade=0))


def norm_peak(x, peak_db=-3.0):
    return x * (10 ** (peak_db / 20) / (np.abs(x).max() + 1e-9))


caw = norm_peak(E.decode('/home/claude/stock/crowbuild/src/caw.mp3'))
sfx = [(caw, 0.0, f('CAW0_DB', '-12')), (caw, S(39) - 0.05, f('CAW1_DB', '-13')), (caw, S(110) - 0.1, f('CAW_DB', '-10'))]
music = E.decode(B + 'music.mp3')
fl = int(E.SR * 1.2)
music[-fl:] *= np.linspace(1, 0, fl)[:, None]
music = np.concatenate([music, np.zeros((int(E.SR * 3), music.shape[1]), music.dtype)])
audio = E.mix(DUR, vo_t, music=music, sfx=sfx, music_db_gap=f('MGAP', '-9'), music_db_under=f('MUND', '-17'))
key = [0.0, 0.6, 1.5, S(10) + 0.3, S(16) + 0.3, S(22) + 0.2, S(28) + 0.3, S(39) + 0.3, S(47) + 0.3, S(51) + 0.3, S(59) + 0.3,
       S(65) + 0.2, S(70) + 0.3, S(76) + 0.2, S(80) + 0.3, S(86) + 0.3, S(96) + 0.3, S(102) + 0.2, S(107) + 0.3,
       S(117) + 0.4, DUR - 0.05]
E.render(OUT + 'crows_revenge_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
