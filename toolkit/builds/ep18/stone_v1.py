"""Code-drawn belly button stone inside the n2 cross-section (ILLUSTRATION)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# pocket in n2 image coords (720x1280)
L, R, T, CY = 298, 434, 450, 712
RAD = (R - L) / 2
CX = (L + R) / 2
BOT = CY + RAD
SS = 2  # texture supersample (texture px per image px)
TW, TH = int((R - L) * SS), int((BOT - T) * SS)


def _u_mask():
    m = Image.new('L', (TW, TH), 0)
    d = ImageDraw.Draw(m)
    d.rectangle((0, 0, TW - 1, (CY - T) * SS), fill=255)
    d.ellipse((0, (CY - T - RAD) * SS, TW - 1, (CY - T + RAD) * SS), fill=255)
    return np.array(m.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255


def _noise(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255


def _texture():
    h, w = TH, TW
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xc = (xx - w / 2) / (w / 2)
    # broad, soft layers that sag in the middle (laid down from the bottom up)
    yb = yy - 26 * (1 - xc ** 2) + 18 * _noise(h, w, 50, 1)
    band = 0.5 + 0.5 * np.sin(2 * math.pi * yb / 38.0 + 4 * _noise(h, w, 70, 2))
    low = _noise(h, w, 30, 3)
    light = np.array([232, 212, 168], np.float32)
    deep = np.array([182, 150, 100], np.float32)
    k = np.clip(0.55 * band + 0.45 * low, 0, 1)
    col = light * k[..., None] + deep * (1 - k[..., None])
    # waxy amber skin oil
    oil = np.clip((_noise(h, w, 22, 4) - 0.55) * 3, 0, 1)
    amber = np.array([188, 132, 58], np.float32)
    col = col * (1 - 0.5 * oil[..., None]) + amber * 0.5 * oil[..., None]
    # lumpy relief lit from the top-left
    hgt = _noise(h, w, 26, 6)
    gy, gx = np.gradient(hgt)
    lit = 1 + 3.0 * (-gx - gy)
    col *= np.clip(lit, 0.75, 1.25)[..., None]
    # a few compacted flakes
    rng = np.random.default_rng(5)
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(40):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        a, b = rng.uniform(2, 5), rng.uniform(0.8, 1.6)
        c = int(rng.uniform(215, 235))
        d.ellipse((x - a, y - b, x + a, y + b), fill=(c, c - 14, c - 50))
    col = np.array(im.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)
    # visible growth layers: thin darker lines laid down from the bottom up
    lines = np.zeros((h, w), np.float32)
    ph = (yb / 44.0) % 1.0
    lines = np.exp(-((ph - 0.5) / 0.05) ** 2) * (0.55 + 0.45 * _noise(h, w, 20, 8))
    col *= (1 - 0.2 * lines)[..., None]
    # rounded shading (a plug in a round hole)
    shade = 0.55 + 0.45 * np.sqrt(np.clip(1 - xc ** 2, 0, 1))
    col *= shade[..., None]
    return col


TEX = None
UMASK = None
DARKN = None


def _init():
    global TEX, UMASK, DARKN
    if TEX is None:
        TEX = _texture()
        UMASK = _u_mask()
        DARKN = _noise(TH, TW, 30, 9)


def stone_rgba(fill=1.0, dark=0.0, reveal=1.0, gloss=0.0):
    """fill: 0-1 of pocket filled from the bottom. dark: 0-1 how black the top cap is.
    reveal: 0-1 top-down wipe (for 'only the top'). Returns RGBA texture (TW x TH)."""
    _init()
    h, w = TH, TW
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    top = h * (1 - fill)
    xc = (np.mgrid[0:h, 0:w][1] - w / 2) / (w / 2)
    edge = top + 26 * xc ** 2 + 8 * (_noise_cache(h, w) - 0.5)
    a = np.clip((yy - edge) / 3.0, 0, 1) * UMASK
    if reveal < 1:
        a *= np.clip((h * reveal - yy) / 6.0, 0, 1)
    col = TEX.copy()
    if dark > 0:
        cap = 0.36 * h
        g = np.clip((cap - (yy - top)) / (0.5 * cap), 0, 1) ** 1.3
        g = np.clip(g * dark * (0.85 + 0.3 * DARKN), 0, 1)
        blk = np.array([38, 30, 24], np.float32)
        col = col * (1 - g[..., None]) + blk * g[..., None]
    if gloss > 0:
        xc = (np.mgrid[0:h, 0:w][1] - w * 0.36) / (w * 0.08)
        hl = np.exp(-xc ** 2) * gloss * 70
        col = col + hl[..., None]
    out = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


_NC = None


def _noise_cache(h, w):
    global _NC
    if _NC is None:
        _NC = _noise(h, w, 10, 11)
    return _NC
