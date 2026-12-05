"""YouTube-only: bombardier beetle makes a toad throw it up. For Sat 5 Dec 2026 15:30 (YouTube only).
0-S8 v1 tongue grab | S8-S13 i2 x-ray push to beetle | S13-S31 v2 blast inside | S31-S44 v1 tail (toad holding on, pop)
S44-S55 v3 slimy beetle | S55-S65 i1 face-off still (43% escaped) | S65-end v3 tail walks off -> loops to frame one.
"""
import json, os, sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep31yt/assets/'
OUT = '/home/claude/remake/ep31yt/out/'
FR = OUT + os.environ.get('FRDIR', 'frames')
os.makedirs(FR, exist_ok=True)
f = lambda k, d: float(os.environ.get(k, d))
YEL, RED, WHITE, GREEN = E.YELLOW, (226, 38, 38), (255, 255, 255), (34, 170, 80)

words = json.load(open(A + 'words_fast.json'))['words']
assert len(words) == 72, len(words)
vo = E.decode(A + 'vo_fast.wav')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={8: 0.2, 13: 0.18, 31: 0.18, 40: 0.15, 44: 0.12, 55: 0.2, 65: 0.25})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = Se(71) + 0.5
print('dur', round(DUR, 2))
for i in (8, 13, 19, 26, 31, 36, 40, 44, 49, 52, 55, 65, 68, 71):
    print(i, W2[i]['text'], round(S(i), 2))

V1, V2, V3 = A + 'v1.mp4', A + 'v2.mp4', A + 'v3.mp4'
shots = [
    E.ClipShot(V1, 0.0, S(8), src_in=0.3, src_out=2.6, zoom=1.04, zoom_end=1.12, punch=False),
    E.StillShot(A + 'i2.png', S(8), S(13), s0=1.0, s1=1.25, c0=(0.5, 0.5), c1=(0.6, 0.5), punch=True),
    E.ClipShot(V2, S(13), S(31), src_in=0.0, src_out=f('V2_OUT', '6.0'), zoom=1.1, zoom_end=1.25),
    E.ClipShot(V1, S(31), S(44), src_in=f('V1B_IN', '2.6'), src_out=f('V1B_OUT', '6.0'), zoom=1.15, zoom_end=1.3),
    E.ClipShot(V3, S(44), S(55), src_in=0.0, src_out=2.6, zoom=1.05, zoom_end=1.15),
    E.StillShot(A + 'i1.png', S(55), S(65), s0=1.0, s1=1.12, c0=(0.5, 0.55), c1=(0.55, 0.7), punch=True),
    E.ClipShot(V3, S(65), DUR + 0.1, src_in=2.6, src_out=5.4, zoom=1.0, zoom_end=1.08),
]

E.GLUE |= {('a', 'toad.'), ('bombardier', 'beetle.'), ('the', 'stomach,'), ('its', 'backside...'), ('boiling', 'water.'),
           ('it', 'pop'), ('the', 'toad.'), ('holds', 'on...'), ('back', 'up.'), ('in', 'slime.'), ('still', 'alive.'),
           ('almost', 'half'), ('walks', 'off.')}
emph = {'swallowed', 'toad.', 'bombardier', 'blast', 'backside...', 'boiling', 'pop', 'throws', 'up.', 'slime.', 'alive.',
        'half', 'escaped', 'walks', 'off.'}
caps = E.caption_overlays(W2, emph, y=1450)
caps[0].pop = False
O = lambda img, t0, t1, y=300, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)
pill = lambda text, bg=YEL, fg=(0, 0, 0), size=58: E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)
ovs = list(caps)
ovs += [
    O(pill('IT JUST GOT EATEN', bg=RED, fg=WHITE, size=64), 0.0, S(8) - 0.03, pop=False),
    O(pill('BOMBARDIER BEETLE'), S(8), S(13) - 0.03),
    O(pill('INSIDE THE STOMACH', bg=RED, fg=WHITE), S(13), S(19) - 0.03),
    O(pill('IT FIRES FROM ITS BUM', bg=(20, 20, 20), fg=YEL), S(19), S(26) - 0.03),
    O(pill('AS HOT AS BOILING WATER', bg=RED, fg=WHITE), S(26), S(31) - 0.03),
    O(pill('YOU CAN HEAR IT POP'), S(31), S(40) - 0.03),
    O(pill('THE TOAD HOLDS ON...', bg=(20, 20, 20), fg=YEL), S(40), S(44) - 0.03),
    O(pill('THEN THROWS IT UP', bg=RED, fg=WHITE, size=64), S(44), S(49) - 0.03),
    O(pill('COVERED IN SLIME'), S(49), S(52) - 0.03),
    O(pill('STILL ALIVE', bg=GREEN, fg=WHITE, size=66), S(52), S(55) - 0.03),
    O(pill('43% ESCAPED ALIVE'), S(55), S(65) - 0.03),
    O(pill('...AND WALKS OFF', bg=GREEN, fg=WHITE), S(65), DUR + 1),
]
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1640, pop=True, fade=0.15))
card = E.source_card(['Sugiura & Sato, Kobe University (2018)', 'RECONSTRUCTION · real lab experiment'], pill_text='REAL STUDY')
ovs.append(E.Overlay(card, S(55), DUR + 1, E.W / 2, 1620, pop=True, fade=0))
follow = E.pill_img('FOLLOW FOR MORE', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(65), DUR + 1, E.W / 2, 1790, pop=True, fade=0.1))

music = E.decode('/home/claude/remake/shared/music.mp3')
sfx = [
    (A + 'sfx_slurp.mp3', (0.8 - 0.3) * S(8) / 2.3 - 0.05, f('SL_DB', '-12')),
    (A + 'sfx_pop.mp3', S(13) + 1.75 * (S(31) - S(13)) / 6, f('POP_DB', '-12')),
    (A + 'sfx_pop.mp3', S(36), f('POP_DB', '-12') + 2),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.3, 0.6, 1.0, 1.5, 2.0, 2.5, S(8) + 0.3, S(13) + 0.3, S(19) + 0.3, S(26) + 0.3, S(31) + 0.4, S(40) + 0.2,
       S(44) + 0.3, S(49) + 0.3, S(52) + 0.2, S(55) + 0.4, S(65) + 0.4, DUR - 0.05]
E.render(OUT + 'beetle_v1.mp4', DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
