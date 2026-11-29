import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/ep17/assets/'
OUT = '/home/claude/remake/ep17/out/'
os.makedirs(OUT + 'frames', exist_ok=True)
words = [w for w in json.load(open(A + 'words.json'))['words']
         if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert len(words) == 84, len(words)
vo = E.decode(A + 'vo.mp3')
vo_t, tmap, W2, cuts = E.tighten(vo, words, keep=0.14, keep_before={67: 0.32})
S = lambda i: W2[i]['start']
Se = lambda i: W2[i]['end']
DUR = W2[83]['end'] + 0.5
print('dur', round(DUR, 2))
YEL = E.YELLOW
RED, BLUE, GREEN, WHITE_T, GREY = (215, 45, 45), (40, 105, 230), (30, 150, 70), (120, 120, 120), (40, 40, 40)

# reuse Episode 13's scoreboard and stamp
src = open('/home/claude/remake/ep13/build_ep13.py').read()
ns = {'E': E, 'Image': Image, 'ImageDraw': ImageDraw, 'YEL': YEL, 'RED': RED, 'math': math}
exec(src[src.index('class Board'):src.index('class Arrow')], ns)
Board, Stamp = ns['Board'], ns['Stamp']


def pill(text, bg=YEL, fg=(0, 0, 0), size=58, arrow=False):
    return E.pill_img(text, size=size, fg=fg, bg=(*bg, 245), pad=(34, 16), weight=850, arrow=arrow)


def cover_fit(im, W, H, cx=0.5, cy=0.5, zoom=1.0):
    s = max(W / im.width, H / im.height) * zoom
    im2 = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    x = int((im2.width - W) * cx); y = int((im2.height - H) * cy)
    return im2.crop((x, y, x + W, y + H))


S1 = Image.open(A + 's1.png').convert('RGBA')
S2 = Image.open(A + 's2.png').convert('RGBA')


class Split:
    """Two pitches stacked: match 1 on top, match 2 below, with a white divider and labels."""
    def __init__(self, t0, t1, labels=True):
        self.t0, self.t1, self.labels = t0, t1, labels
        h = E.H // 2
        self.lab1 = E.pill_img('MATCH 1', size=36, fg=(255, 255, 255), bg=(0, 0, 0, 190), pad=(18, 8), weight=850)
        self.lab2 = E.pill_img('MATCH 2', size=36, fg=(255, 255, 255), bg=(0, 0, 0, 190), pad=(18, 8), weight=850)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = (t - self.t0) / max(0.1, self.t1 - self.t0)
        h = E.H // 2
        top = cover_fit(S1, E.W, h, 0.5, 0.12, 1.05 + 0.05 * u)
        bot = cover_fit(S2, E.W, h, 0.5, 0.35, 1.05 + 0.05 * u)
        dt = t - self.t0
        if dt < 0.2:   # slide the halves in
            k = E.ease(dt / 0.2)
            canvas.alpha_composite(top, (int(-E.W * (1 - k)), 0))
            canvas.alpha_composite(bot, (int(E.W * (1 - k)), h))
        else:
            canvas.alpha_composite(top, (0, 0))
            canvas.alpha_composite(bot, (0, h))
        d = ImageDraw.Draw(canvas)
        d.rectangle((0, h - 5, E.W, h + 5), fill=(255, 255, 255, 255))
        if self.labels:
            canvas.alpha_composite(self.lab1, (E.W - 50 - self.lab1.width, 230))
            canvas.alpha_composite(self.lab2, (E.W - 50 - self.lab2.width, h + 30))


class Big:
    """A big number that slams in."""
    def __init__(self, t0, t1, text, y, size=300, col=YEL):
        self.t0, self.t1, self.y = t0, t1, y
        f = E.font(E.F_ANTON, size)
        w = int(f.getlength(text)) + 60
        im = Image.new('RGBA', (w, int(size * 1.35)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((w / 2, im.height / 2), text, font=f, fill=col, anchor='mm', stroke_width=14, stroke_fill=(0, 0, 0))
        self.img = im

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        s = 1.0 if dt >= 0.14 else 1.5 - 0.5 * E.ease(dt / 0.14)
        im = self.img if s == 1 else self.img.resize((int(self.img.width * s), int(self.img.height * s)), Image.BILINEAR)
        canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.y - im.height / 2)))


class Tiles:
    """Four club name tiles; a 10-YEAR BAN stamp lands on each in turn."""
    def __init__(self, t0, t1, stamp_t, life_t, y=760):
        self.t0, self.t1, self.stamp_t, self.life_t, self.y = t0, t1, stamp_t, life_t, y
        clubs = [('PLATEAU UTD FEEDERS', RED), ('AKURBA FC', GREEN), ('POLICE MACHINE', BLUE), ('BABAYARO FC', WHITE_T)]
        f = E.font(E.F_MONT, 38, 900)
        self.tiles = []
        for name, col in clubs:
            im = Image.new('RGBA', (450, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, 449, 189), radius=24, fill=(12, 12, 14, 225), outline=(*col, 255), width=8)
            lines = name.split(' ') if len(name) > 14 else [name]
            if len(lines) > 2:
                lines = [' '.join(lines[:2]), ' '.join(lines[2:])]
            for i, l in enumerate(lines):
                d.text((225, 95 + (i - (len(lines) - 1) / 2) * 48), l, font=f, fill=(255, 255, 255), anchor='mm')
            self.tiles.append(im)
        st = Image.new('RGBA', (360, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
        d.rounded_rectangle((4, 4, 355, 105), radius=14, fill=(255, 255, 255, 230), outline=(*RED, 255), width=8)
        d.text((180, 56), '10-YEAR BAN', font=E.font(E.F_ANTON, 62), fill=(*RED, 255), anchor='mm')
        self.stamp = st.rotate(-10, expand=True, resample=Image.BICUBIC)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        pos = [(55, self.y), (575, self.y), (55, self.y + 215), (575, self.y + 215)]
        for i, (im, (x, y)) in enumerate(zip(self.tiles, pos)):
            dt = t - (self.t0 + 0.08 * i)
            if dt < 0:
                continue
            s = 1.0 if dt >= 0.15 else 0.7 + 0.3 * E.ease(dt / 0.15)
            ii = im if s == 1 else im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
            canvas.alpha_composite(ii, (int(x + (450 - ii.width) / 2), int(y + (190 - ii.height) / 2)))
            ts = self.stamp_t + 0.12 * i
            if t >= ts:
                k = t - ts
                sc = 1.0 if k >= 0.12 else 1.7 - 0.7 * E.ease(k / 0.12)
                p = self.stamp if sc == 1 else self.stamp.resize((int(self.stamp.width * sc), int(self.stamp.height * sc)), Image.BILINEAR)
                canvas.alpha_composite(p, (int(x + 225 - p.width / 2), int(y + 95 - p.height / 2)))


class Tally:
    """Own-goal tally marks 1-2-3 with a label."""
    def __init__(self, t0, t1, times, y=700):
        self.t0, self.t1, self.times, self.y = t0, t1, times, y
        self.lab = E.pill_img('OWN GOALS BY THEIR CAPTAIN', size=40, fg=(255, 255, 255), bg=(0, 0, 0, 200), pad=(20, 10), weight=850)
        self.f = E.font(E.F_ANTON, 230)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        canvas.alpha_composite(self.lab, (int(E.W / 2 - self.lab.width / 2), int(self.y - 220)))
        n = sum(1 for x in self.times if t >= x)
        if n:
            im = Image.new('RGBA', (400, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.text((200, 150), str(n), font=self.f, fill=(*YEL, 255), anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0))
            dt = t - self.times[n - 1]
            s = 1.0 if dt >= 0.12 else 1.4 - 0.4 * E.ease(dt / 0.12)
            if s != 1:
                im = im.resize((int(400 * s), int(300 * s)), Image.BILINEAR)
            canvas.alpha_composite(im, (int(E.W / 2 - im.width / 2), int(self.y - im.height / 2 + 30)))


# ---------- shots ----------
VA, VB, VC = A + 'vA.mp4', A + 'vB.mp4', A + 'vC.mp4'
VA_OUT = float(os.environ.get('VA_OUT', '3.2'))
shots = [
    E.ClipShot(VB, 0.0, S(9), src_in=0.0, src_out=2.8, punch=False),                                      # hook: another goal, nobody bothers
    E.StillShot(A + 's1.png', S(9), S(31), s0=1.0, s1=1.0),                                                 # (covered by Split)
    E.StillShot(A + 's1.png', S(31), S(37), s0=1.05, s1=1.12, c0=(0.5, 0.4), c1=(0.5, 0.35)),              # half-time 7-0
    E.StillShot(A + 's1.png', S(37), S(46), s0=1.15, s1=1.45, c0=(0.6, 0.3), c1=(0.66, 0.22)),             # second half: push in on the lazy keeper
    E.ClipShot(VB, S(46), S(52), src_in=2.8, src_out=5.0, punch=False),                                    # still nobody bothers
    E.StillShot(A + 's1.png', S(52), S(59), s0=1.0, s1=1.0),                                                # (covered by Split)
    E.StillShot(A + 's1.png', S(59), S(67), s0=1.2, s1=1.4, c0=(0.6, 0.25), c1=(0.62, 0.22)),              # captain's own goals: their goal
    E.ClipShot(VC, S(67), DUR + 0.1, src_in=0.0, src_out=5.0, punch=False),                                # walk off
]

E.GLUE |= {('forty-six', 'goals.'), ('same', 'time.'), ('goal', 'difference.'), ('own', 'goals.'), ('ten', 'years.'), ('For', 'life.'), ('a', 'minute.')}
emph = {'forty-six', 'goals.', 'same', 'time.', 'level', 'difference.', 'seven-nil.', 'seventy-two', 'minute.', 'Seventy-nine', 'sixty-seven', 'three', 'own', 'caught.', 'ten', 'years.', 'life.'}
ovs = E.caption_overlays(W2, emph, y=1290)
ovs[0].pop = False
O = lambda img, t0, t1, y, x=E.W / 2, pop=True: E.Overlay(img, t0, t1, x, y, pop=pop, fade=0.08)

PLAT, AKU, POL, BAB = ('PLATEAU', RED), ('AKURBA', GREEN), ('POLICE M.', BLUE), ('BABAYARO', WHITE_T)


def race(t):
    t0, t1 = S(39), S(46) + 0.3
    if t < t0:
        return (7, 0)
    if t >= t1:
        return (79, 0)
    u = (t - t0) / (t1 - t0)
    return (7 + int(72 * u ** 1.4), 0)


h2 = E.H // 2
pre = [
    Big(S(5), S(9), '146', 560, size=260),
    Split(S(9), S(31)),
    Board(S(17), S(31), 420, PLAT, AKU, lambda t: (0, 0), scale=0.72),
    Board(S(17), S(31), h2 + 210, POL, BAB, lambda t: (0, 0), scale=0.72),
    Board(S(31), S(37), 430, PLAT, AKU, lambda t: (7, 0), title='HALF-TIME', scale=0.88),
    Board(S(37), S(52), 430, PLAT, AKU, race, title='SECOND HALF', scale=0.88),
    Split(S(52), S(59), labels=False),
    Board(S(54), S(59), 430, PLAT, AKU, lambda t: (79, 0), title='FULL TIME', scale=0.88),
    Board(S(56), S(59), h2 + 160, POL, BAB, lambda t: (67, 0), title='FULL TIME', scale=0.88),
    Tally(S(59), S(67), [Se(64) - 0.2, Se(65) - 0.15, Se(66) - 0.1], y=720),
    Tiles(S(71), DUR + 1, S(75), S(82), y=560),
    Stamp(S(82), DUR + 1, 540, 1090, ['LIFE BANS', 'FOR PLAYERS'], size=84, rot=-6),
]
ovs[:0] = pre
ovs += [
    O(pill('SAME KICK-OFF'), S(13), S(17) - 0.03, 1460),
    O(pill('LEVEL ON POINTS'), S(21), S(24) - 0.03, 1460),
    O(pill('GOAL DIFFERENCE DECIDES', bg=RED, fg=(255, 255, 255)), S(24), S(31) - 0.03, 1460),
    O(pill('72 IN ONE HALF', bg=RED, fg=(255, 255, 255)), S(40), S(46) - 0.03, 1460),
    O(pill('1+ GOAL A MINUTE'), S(46), S(52) - 0.03, 1460),
    O(pill('THEY ALL GOT CAUGHT', bg=GREY, fg=(255, 255, 255)), S(67), S(71) - 0.03, 1460),
]
EP = int(os.environ.get('EP', '17'))
ovs.append(E.Overlay(E.pill_img('DETAILS IN CAPTION', size=58, arrow=True), 0.25, S(9) - 0.03, E.W / 2, 1590, pop=True, fade=0.15))
tag = E.pill_img(f'EP. {EP}', size=44, fg=(0, 0, 0), bg=(*YEL, 235), pad=(22, 10), weight=850)
sport = E.pill_img('SPORT', size=36, fg=(255, 255, 255), bg=(30, 120, 60, 235), pad=(18, 10), weight=850)
ovs.append(E.Overlay(tag, 0.25, DUR + 1, 60 + tag.width / 2, 250, pop=True, fade=0.12))
ovs.append(E.Overlay(sport, 0.25, DUR + 1, 60 + tag.width + 16 + sport.width / 2, 250, pop=True, fade=0.12))
follow = E.pill_img(f'FOLLOW FOR EPISODE {EP + 1}', size=54, fg=(0, 0, 0), bg=(*YEL, 245), pad=(32, 16), weight=850)
ovs.append(E.Overlay(follow, S(79), DUR + 1, E.W / 2, 1660, pop=True, fade=0.1))
card = E.source_card(['Nigeria, July 2013 · NFF findings (Reuters, AP)', 'RECONSTRUCTION · not real footage'], pill_text='TRUE STORY')
ovs.append(E.Overlay(card, S(79), DUR + 1, E.W / 2, 1470, pop=True, fade=0))

music = E.decode(A + 'music.mp3')
sfx = [
    (A + 'crowd.mp3', 0.0, -21.0),
    (A + 'whistle.mp3', S(31) - 0.05, -12.0),
    (A + 'crowd.mp3', S(37), -22.0),
    (A + 'whistle.mp3', S(52) - 0.05, -11.0),
    (A + 'whistle.mp3', S(52) + 0.45, -13.0),
]
audio = E.mix(DUR, vo_t, music=music, sfx=sfx)
key = [0.0, 0.6, S(6), S(11), S(19), S(26), S(33), S(41), S(45), S(49), S(55), S(57), S(62), S(66), S(69), S(76), S(83), DUR - 0.05]
E.render(OUT + f'ep{EP}_v7.mp4', DUR, shots, ovs, audio, frames_dir=OUT + 'frames', frame_times=key)
json.dump({'dur': DUR, 'words': W2}, open(OUT + 'timing.json', 'w'), indent=1)
print('done')
