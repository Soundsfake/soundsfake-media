"""Sounds Fake v7 render engine (rebuilt 15 Nov 2026).

Shots (clips or code-animated stills) cut on word boundaries, word-timed
captions with yellow emphasis, step labels, the DETAILS pill, a source card,
SFX and a ducked music bed. The video ends shortly after the last word.
"""
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 48000
FONTS = '/home/claude/remake/fonts'
F_MONT = os.path.join(FONTS, 'Montserrat[wght].ttf')
F_ANTON = os.path.join(FONTS, 'Anton-Regular.ttf')
F_DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
YELLOW = (255, 214, 10)


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight is not None:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


# ---------------------------------------------------------------- audio

def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2',
                          '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def tighten(vo, words, keep=0.14, keep_before=None, thresh_db=-38.0, min_sil=0.20):
    """Shorten every pause to `keep` s (or keep_before[word_index] before that word).
    Returns new audio, mapping function, and words with new times."""
    keep_before = keep_before or {}
    mono = np.abs(vo).mean(axis=1)
    hop = int(SR * 0.01)
    n = len(mono) // hop
    rms = np.sqrt((mono[:n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms / (rms.max() + 1e-9))
    silent = db < thresh_db
    # silent runs
    runs, i = [], 0
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            runs.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    total = len(vo) / SR
    cuts = []  # (start, end) of removed audio
    for s, e in runs:
        if e - s < min_sil:
            continue
        if s <= 0.001:  # leading silence: keep 0.03 s
            if e > 0.06:
                cuts.append((0.0, e - 0.03))
            continue
        if e >= total - 0.011:  # trailing silence: keep 0.1
            cuts.append((s + 0.1, total))
            continue
        k = keep
        for wi, kv in keep_before.items():
            ws = words[wi]['start']
            if s - 0.25 <= ws <= e + 0.25:
                k = kv
        if e - s > k + 0.02:
            mid = (s + e) / 2
            cuts.append((mid - (e - s - k) / 2, mid + (e - s - k) / 2))
    cuts.sort()

    def tmap(t):
        removed = 0.0
        for cs, ce in cuts:
            if t >= ce:
                removed += ce - cs
            elif t > cs:
                removed += t - cs
        return t - removed

    keep_mask = np.ones(len(vo), dtype=bool)
    for cs, ce in cuts:
        keep_mask[int(cs * SR):int(ce * SR)] = False
    # short crossfade-free removal is fine at silence; apply tiny fades at joins
    out = vo[keep_mask]
    nw = []
    for w in words:
        nw.append(dict(w, start=tmap(w['start']), end=tmap(w['end'])))
    return out, tmap, nw, cuts


def place(track, clip, t, gain_db=0.0, fade_out=0.0):
    i = int(round(t * SR))
    if i >= len(track):
        return
    seg = clip * (10 ** (gain_db / 20))
    if fade_out > 0:
        nf = min(len(seg), int(fade_out * SR))
        seg = seg.copy()
        seg[-nf:] *= np.linspace(1, 0, nf)[:, None]
    j = min(len(track), i + len(seg))
    track[i:j] += seg[:j - i]


def envelope(x, win=0.05):
    mono = np.abs(x).mean(axis=1)
    k = max(1, int(SR * win))
    c = np.convolve(mono, np.ones(k) / k, mode='same')
    return c


def mix(duration, vo, music=None, sfx=(), music_db_gap=-17.0, music_db_under=-27.0,
        music_fade=0.4):
    n = int(math.ceil(duration * SR))
    bus = np.zeros((n, 2), dtype=np.float32)
    v = vo[:n]
    bus[:len(v)] += v
    if music is not None:
        m = music
        while len(m) < n:
            m = np.concatenate([m, music])
        m = m[:n].copy()
        env = envelope(np.pad(v, ((0, n - len(v)), (0, 0))), 0.08)
        act = np.clip(env / (env.max() * 0.08 + 1e-9), 0, 1)
        # smooth (attack/release ~150 ms)
        k = int(SR * 0.15)
        act = np.convolve(act, np.ones(k) / k, mode='same')
        gdb = music_db_gap + (music_db_under - music_db_gap) * np.clip(act, 0, 1)
        g = 10 ** (gdb / 20)
        m *= g[:, None]
        nf = int(music_fade * SR)
        m[-nf:] *= np.linspace(1, 0, nf)[:, None]
        m[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
        bus += m
    for path_or_arr, t, gdb in sfx:
        clip = decode(path_or_arr) if isinstance(path_or_arr, str) else path_or_arr
        place(bus, clip, t, gdb)
    # end fade (very short) and safety
    nf = int(0.06 * SR)
    bus[-nf:] *= np.linspace(1, 0, nf)[:, None]
    peak = np.abs(bus).max()
    if peak > 0.98:
        bus *= 0.98 / peak
    return bus


def write_wav(path, x):
    import wave
    x16 = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(x16.tobytes())


# ---------------------------------------------------------------- visuals

def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class StillShot:
    def __init__(self, path, t0, t1, s0=1.0, s1=1.08, c0=(0.5, 0.5), c1=(0.5, 0.5),
                 punch=True, shake=None):
        im = Image.open(path).convert('RGB')
        # cover-fit to 1.3x canvas for headroom
        base_w, base_h = int(W * 1.3), int(H * 1.3)
        sc = max(base_w / im.width, base_h / im.height)
        self.src = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        self.t0, self.t1, self.s0, self.s1, self.c0, self.c1 = t0, t1, s0, s1, c0, c1
        self.punch = punch
        self.shake = shake or []  # list of times for a tiny shake

    def frame(self, t):
        u = ease((t - self.t0) / max(1e-6, self.t1 - self.t0))
        s = self.s0 + (self.s1 - self.s0) * u
        if self.punch:
            dt = t - self.t0
            if dt < 0.16:
                s *= 1.0 + 0.06 * (1 - dt / 0.16) ** 2
        cx = self.c0[0] + (self.c1[0] - self.c0[0]) * u
        cy = self.c0[1] + (self.c1[1] - self.c0[1]) * u
        # viewport in src pixels: canvas of size W/s .. relative to src scale (src = 1.3x canvas)
        vw = self.src.width / s
        vh = self.src.height / s
        x0 = cx * self.src.width - vw / 2
        y0 = cy * self.src.height - vh / 2
        for ts in self.shake:
            if 0 <= t - ts < 0.25:
                a = (1 - (t - ts) / 0.25) * 14
                x0 += a * math.sin((t - ts) * 90)
                y0 += a * 0.6 * math.cos((t - ts) * 77)
        x0 = max(0, min(self.src.width - vw, x0))
        y0 = max(0, min(self.src.height - vh, y0))
        return self.src.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))


class ClipShot:
    def __init__(self, path, t0, t1, src_in=0.0, src_out=None, zoom=1.0, zoom_end=None,
                 punch=True):
        self.path, self.t0, self.t1 = path, t0, t1
        dur = t1 - t0
        info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                          'format=duration', '-of', 'json', path],
                                         capture_output=True, text=True).stdout)
        clip_len = float(info['format']['duration'])
        if src_out is None:
            src_out = min(clip_len, src_in + dur)
        self.speed = (src_out - src_in) / dur
        self.src_in = src_in
        self.zoom, self.zoom_end = zoom, (zoom_end if zoom_end is not None else zoom)
        self.punch = punch
        self.nframes = int(round(dur * FPS)) + 2
        vf = (f"trim=start={src_in}:end={src_out},setpts=(PTS-STARTPTS)/{self.speed:.5f},"
              f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}")
        self.proc = None
        self.vf = vf
        self.last = None
        self.count = 0

    def _open(self):
        self.proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', self.path, '-vf', self.vf,
                                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                     stdout=subprocess.PIPE)

    def frame(self, t):
        if self.proc is None:
            self._open()
        want = int((t - self.t0) * FPS + 1e-6)
        while self.count <= want:
            buf = self.proc.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break
            self.last = Image.frombuffer('RGB', (W, H), buf, 'raw', 'RGB', 0, 1)
            self.count += 1
        im = self.last
        u = (t - self.t0) / max(1e-6, self.t1 - self.t0)
        z = self.zoom + (self.zoom_end - self.zoom) * ease(u)
        if self.punch and t - self.t0 < 0.16:
            z *= 1.0 + 0.05 * (1 - (t - self.t0) / 0.16) ** 2
        if abs(z - 1.0) > 1e-3:
            vw, vh = W / z, H / z
            x0, y0 = (W - vw) / 2, (H - vh) / 2
            im = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))
        return im

    def close(self):
        if self.proc:
            self.proc.stdout.close()
            self.proc.kill()
            self.proc = None


# ---------------------------------------------------------------- overlays

def text_img(text, size=84, weight=800, fill=(255, 255, 255), stroke=9, colors=None,
             path=F_MONT, shadow=True):
    """Render one line; `colors` = list of per-word fills."""
    f = font(path, size, weight if path == F_MONT else None)
    words = text.split(' ')
    space = f.getlength(' ')
    widths = [f.getlength(w) for w in words]
    tw = int(sum(widths) + space * (len(words) - 1)) + 2 * stroke + 20
    asc, desc = f.getmetrics()
    th = asc + desc + 2 * stroke + 20
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = stroke + 10
    for i, w in enumerate(words):
        col = colors[i] if colors else fill
        d.text((x, stroke + 10), w, font=f, fill=col, stroke_width=stroke,
               stroke_fill=(0, 0, 0))
        x += widths[i] + space
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        a = im.split()[3].filter(ImageFilter.GaussianBlur(10))
        sh.putalpha(a.point(lambda v: int(v * 0.55)))
        base = Image.new('RGBA', (im.width + 12, im.height + 16), (0, 0, 0, 0))
        base.alpha_composite(sh, (6, 12))
        base.alpha_composite(im, (0, 0))
        im = base
    return im


def pill_img(text, size=58, fg=(255, 255, 255), bg=(0, 0, 0, 190), pad=(34, 18),
             arrow=False, weight=800):
    f = font(F_MONT, size, weight)
    tw = f.getlength(text)
    aw = 0
    fa = font(F_DEJAVU, int(size * 1.0))
    if arrow:
        aw = fa.getlength(' ↓')
    asc, desc = f.getmetrics()
    w = int(tw + aw + 2 * pad[0])
    h = int(asc + desc + 2 * pad[1])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg)
    d.text((pad[0], pad[1] - 2), text, font=f, fill=fg)
    if arrow:
        d.text((pad[0] + tw, pad[1] - 4), ' ↓', font=fa, fill=fg)
    return im


def label_img(text, size=66):
    """Step label: white bold caps on a dark translucent rounded box."""
    f = font(F_MONT, size, 850)
    tw = f.getlength(text)
    asc, desc = f.getmetrics()
    padx, pady = 30, 14
    w, h = int(tw + 2 * padx), int(asc + desc + 2 * pady)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=(10, 10, 10, 175))
    d.text((padx, pady - 3), text, font=f, fill=(255, 255, 255))
    return im


def source_card(lines, pill_text='RESEARCH STAGE'):
    p = pill_img(pill_text, size=40, fg=(0, 0, 0), bg=(*YELLOW, 255), pad=(24, 10), weight=850)
    f = font(F_MONT, 34, 650)
    lw = max(int(f.getlength(l)) for l in lines)
    asc, desc = f.getmetrics()
    lh = asc + desc + 6
    padx, pady = 28, 20
    w = max(p.width, lw) + 2 * padx
    h = p.height + 14 + lh * len(lines) + 2 * pady
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=(12, 12, 12, 185))
    im.alpha_composite(p, ((w - p.width) // 2, pady))
    y = pady + p.height + 14
    for l in lines:
        tw = f.getlength(l)
        d.text(((w - tw) / 2, y), l, font=f, fill=(255, 255, 255))
        y += lh
    return im


class Overlay:
    def __init__(self, img, t0, t1, cx, cy, pop=True, fade=0.12, anchor='center'):
        self.img, self.t0, self.t1, self.cx, self.cy = img, t0, t1, cx, cy
        self.pop, self.fade, self.anchor = pop, fade, anchor

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        im = self.img
        dt = t - self.t0
        if self.pop and dt < 0.10:
            s = 0.86 + 0.14 * ease(dt / 0.10)
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))),
                           Image.BILINEAR)
        alpha = 1.0
        if self.fade and self.t1 - t < self.fade:
            alpha = max(0.0, (self.t1 - t) / self.fade)
        if alpha < 1.0:
            im = im.copy()
            a = im.split()[3].point(lambda v: int(v * alpha))
            im.putalpha(a)
        x = int(self.cx - im.width / 2)
        y = int(self.cy - im.height / 2)
        canvas.alpha_composite(im, (max(0, x), max(0, y)))


NO_END = {'a', 'an', 'the', 'to', 'of', 'your', 'and', 'but', 'so', 'that', 'into', 'in',
          'for', "it's", 'you', 'is', 'was'}


GLUE = set()  # pairs of words that must stay on the same caption (case/punctuation ignored)

# Fixed 29 Nov 2026: emph and GLUE entries used to be compared raw against words stripped of
# punctuation, so entries written with it ('stone.', ('belly', 'button.')) never matched.
# Both sides now go through _norm.
_PUNCT = '.,?!:;…"\'“”‘’'


def _norm(s):
    """Lower-case a word and strip surrounding punctuation, so 'Stone.' matches 'stone'."""
    return s.lower().replace('’', "'").strip(_PUNCT)


def _fits(ch, max_words, max_chars):
    return len(ch) <= max_words and len(' '.join(x['text'] for x in ch)) <= max_chars


def _split(ch, max_words, max_chars):
    if _fits(ch, max_words, max_chars) or len(ch) == 1:
        return [ch]
    glue = {(_norm(a), _norm(b)) for a, b in GLUE}
    best = None
    for k in range(1, len(ch)):
        last = _norm(ch[k - 1]['text'])
        first = _norm(ch[k]['text'])
        if last in NO_END or (last, first) in glue:
            continue
        a, b = ch[:k], ch[k:]
        score = max(len(' '.join(x['text'] for x in a)), len(' '.join(x['text'] for x in b)))
        if best is None or score < best[0]:
            best = (score, k)
    if best is None:
        return [ch]  # no clean split: keep together (renderer shrinks to fit)
    k = best[1]
    return _split(ch[:k], max_words, max_chars) + _split(ch[k:], max_words, max_chars)


def caption_overlays(words, emph, y=1290, max_words=5, max_chars=22, size=86, end_pad=0.25,
                     first_from_zero=True):
    """Phrases end at punctuation; long phrases are split into balanced chunks that never
    end on a function word. `emph` words go yellow (case/punctuation ignored).
    Returns Overlay objects."""
    emph_n = {_norm(e) for e in emph}
    ws = [w for w in words if not w['text'].startswith('[')]
    phrases, cur = [], []
    for w in ws:
        cur.append(w)
        if w['text'][-1] in '.,?!':
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    chunks = []
    for ph in phrases:
        chunks += _split(ph, max_words, max_chars)
    ovs = []
    for i, ch in enumerate(chunks):
        t0 = 0.0 if (i == 0 and first_from_zero) else ch[0]['start']
        t1 = chunks[i + 1][0]['start'] if i + 1 < len(chunks) else ch[-1]['end'] + end_pad
        text = ' '.join(x['text'] for x in ch).upper()
        cols = []
        for x in ch:
            cols.append(YELLOW if _norm(x['text']) in emph_n else (255, 255, 255))
        img = text_img(text, size=size, colors=cols)
        if img.width > W - 60:
            s = (W - 60) / img.width
            img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
        ovs.append(Overlay(img, t0, t1, W / 2, y, pop=True, fade=0))
    return ovs


# ---------------------------------------------------------------- render

def render(out_path, duration, shots, overlays, audio, crf=18, preset='veryfast',
           frames_dir=None, frame_times=()):
    wav = out_path.replace('.mp4', '_mix.wav')
    write_wav(wav, audio)
    tmp = out_path.replace('.mp4', '_v.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                          '-preset', preset, '-crf', str(crf), '-pix_fmt', 'yuv420p', tmp],
                         stdin=subprocess.PIPE)
    n = int(round(duration * FPS))
    shots = sorted(shots, key=lambda s: s.t0)
    want = {int(round(ft * FPS)) for ft in frame_times}
    for k in range(n):
        t = k / FPS
        sh = None
        for s in shots:
            if s.t0 <= t < s.t1 or (s is shots[-1] and t >= s.t0):
                sh = s
        base = sh.frame(t).convert('RGBA')
        for o in overlays:
            o.draw(base, t)
        rgb = base.convert('RGB')
        p.stdin.write(rgb.tobytes())
        if frames_dir and k in want:
            rgb.save(os.path.join(frames_dir, f'f_{t:06.2f}.jpg'), quality=88)
        for s in shots:
            if isinstance(s, ClipShot) and s.proc and t >= s.t1 + 0.1:
                s.close()
    p.stdin.close()
    p.wait()
    for s in shots:
        if isinstance(s, ClipShot):
            s.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', wav, '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k',
                    '-ar', '48000', '-shortest', '-movflags', '+faststart', out_path],
                   check=True)
    os.remove(tmp)
    return out_path
