"""Generic Sounds Fake build for cycle 1 (6 Dec 2026). One config per video.

cfg keys:
  dir, out (mp4 name), keep_before {word_idx: s}
  shots: list of dicts, each covering [start_word, next shot's start_word):
     {'w': idx, 'clip': 'v1.mp4', 'in': 0.0, 'out': 6.0, 'z0': 1.0, 'z1': 1.1}
     {'w': idx, 'still': 'i1.png', 's0': 1.0, 's1': 1.1, 'c0': (.5,.5), 'c1': (.5,.5)}
  pills: list of (word_idx, text, colour) ; colour in RED/YEL/BLK/GRN ; last runs to end
  emph, glue
  sfx: list of (file, ('w', idx, offset) or seconds, dB)
  card: (line1, line2, pill) shown from card_w ; follow: text ; ep: int or None
"""
import json, os, sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

YEL, RED, WHITE, GREEN = E.YELLOW, (226, 38, 38), (255, 255, 255), (34, 170, 80)
COL = {'RED': (RED, WHITE), 'YEL': (YEL, (0, 0, 0)), 'BLK': ((20, 20, 20), YEL), 'GRN': (GREEN, WHITE)}


def build(cfg):
    D = cfg['dir'].rstrip('/') + '/'
    A, OUT = D + 'assets/', D + 'out/'
    os.makedirs(OUT, exist_ok=True)
    FR = OUT + os.environ.get('FRDIR', 'frames')
    os.makedirs(FR, exist_ok=True)
    words = json.load(open(A + 'words_fast.json'))['words']
    vo = E.decode(A + 'vo_fast.wav')
    vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before=cfg.get('keep_before', {}))
    S = lambda i: W2[i]['start'] if i < len(W2) else W2[-1]['end'] + 0.5
    DUR = W2[-1]['end'] + cfg.get('tail', 0.5)
    print(cfg['out'], 'dur', round(DUR, 2), ' '.join(f"{i}:{w['text']}@{w['start']:.2f}" for i, w in enumerate(W2) if i % 4 == 0))

    shots = []
    sh = cfg['shots']
    for k, s in enumerate(sh):
        t0 = 0.0 if k == 0 else S(s['w'])
        t1 = DUR + 0.1 if k == len(sh) - 1 else S(sh[k + 1]['w'])
        if 'clip' in s:
            shots.append(E.ClipShot(A + s['clip'], t0, t1, src_in=s.get('in', 0.0), src_out=s.get('out', 6.0),
                                    zoom=s.get('z0', 1.0), zoom_end=s.get('z1', 1.1), punch=s.get('punch', k > 0)))
        else:
            shots.append(E.StillShot(A + s['still'], t0, t1, s0=s.get('s0', 1.0), s1=s.get('s1', 1.1),
                                     c0=s.get('c0', (0.5, 0.5)), c1=s.get('c1', (0.5, 0.5)), punch=s.get('punch', True)))

    E.GLUE |= set(cfg.get('glue', set()))
    YT = cfg.get('style') == 'yt'
    caps = E.caption_overlays(W2, set(cfg.get('emph', set())), y=cfg.get('cap_y', 1330 if YT else 1450))
    caps[0].pop = False
    ovs = list(caps)
    P = cfg['pills']
    for k, (w, text, col) in enumerate(P):
        bg, fg = COL[col]
        t0 = 0.0 if k == 0 else S(w) + 0.03
        t1 = DUR + 1 if k == len(P) - 1 else S(P[k + 1][0]) - 0.03
        if YT:
            img = E.pill_img(text, size=50, fg=(255, 255, 255), bg=(12, 12, 12, 200), pad=(26, 12), weight=750)
            ovs.append(E.Overlay(img, t0, t1, 60 + img.width / 2, cfg.get('pill_y', 230), pop=False, fade=0.12))
        else:
            img = E.pill_img(text, size=64 if len(text) < 14 else 58, fg=fg, bg=(*bg, 245), pad=(32, 15), weight=850)
            ovs.append(E.Overlay(img, t0, t1, E.W / 2, cfg.get('pill_y', 300), pop=(k > 0), fade=0.08))
    if not YT:
        ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, 6.0, E.W / 2, 1640, pop=True, fade=0.15))
    if cfg.get('ep') and not YT:
        tag = E.pill_img(cfg['ep'] if isinstance(cfg['ep'], str) else f"EP. {cfg['ep']}", size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
        ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 170, pop=True, fade=0.12))
    l1, l2, pt = cfg['card']
    ovs.append(E.Overlay(E.source_card([l1, l2], pill_text=pt), S(cfg['card_w']), DUR + 1, E.W / 2, 1620, pop=True, fade=0))
    fol = E.pill_img(cfg['follow'], size=50, fg=(0, 0, 0), bg=(255, 255, 255, 240), pad=(30, 14), weight=800) if YT else E.pill_img(cfg['follow'], size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
    ovs.append(E.Overlay(fol, S(cfg['follow_w']), DUR + 1, E.W / 2, 1790, pop=True, fade=0.1))

    music = E.decode(cfg.get('music', '/home/claude/remake/shared/music.mp3'))
    sfx = []
    for f, t, db in cfg.get('sfx', []):
        if isinstance(t, tuple):
            t = S(t[1]) + t[2]
        sfx.append((A + f, t, db))
    audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
    key = sorted(set([0.0, 0.4, 0.8, 1.2, 2.0] + [S(s['w']) + 0.3 for s in sh[1:]] + [S(w) + 0.2 for w, _, _ in P[1:]] + [DUR - 0.05]))
    E.render(OUT + cfg['out'], DUR, shots, ovs, audio, frames_dir=FR, frame_times=key)
    json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
    return DUR
