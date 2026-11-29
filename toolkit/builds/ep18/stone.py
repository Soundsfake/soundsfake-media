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
    m = np.array(m.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    from scipy import ndimage
    dist = ndimage.distance_transform_edt(m > 0.5)
    rough = (_noise(TH, TW, 18, 21) - 0.5) * 9 + 3
    return np.clip((dist - rough) / 2.0, 0, 1).astype(np.float32)


def _noise(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255


def _texture():
    h, w = TH, TW
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xc = (xx - w / 2) / (w / 2)
    # irregular compacted layers, laid down from the bottom up
    yb = yy - 30 * (1 - xc ** 2) + 46 * _noise(h, w, 46, 1) + 12 * _noise(h, w, 14, 12)
    band = 0.5 + 0.5 * np.sin(2 * math.pi * yb / 52.0)
    low = _noise(h, w, 34, 3)
    wax = np.array([236, 216, 170], np.float32)     # pale keratin wax
    tan = np.array([186, 152, 102], np.float32)
    brown = np.array([120, 92, 62], np.float32)     # oxidised patches
    k = np.clip(0.35 * band + 0.65 * low, 0, 1)
    col = wax * k[..., None] + tan * (1 - k[..., None])
    patches = np.clip((_noise(h, w, 26, 13) - 0.6) * 3.5, 0, 1) * 0.7
    col = col * (1 - patches[..., None]) + brown * patches[..., None]
    oil = np.clip((_noise(h, w, 22, 4) - 0.58) * 3, 0, 1)
    amber = np.array([196, 140, 60], np.float32)
    col = col * (1 - 0.45 * oil[..., None]) + amber * 0.45 * oil[..., None]
    # lumpy relief, lit from the top-left, with a waxy sheen
    hgt = 0.65 * _noise(h, w, 30, 6) + 0.35 * _noise(h, w, 11, 7)
    hgt = np.array(Image.fromarray((hgt * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
    gy, gx = np.gradient(hgt)
    slope = -(gx + gy)
    col *= np.clip(1 + 7.0 * slope, 0.7, 1.3)[..., None]
    spec = np.clip((slope - 0.025) * 30, 0, 1) ** 2
    col = col + spec[..., None] * 90
    # faint layer seams
    ph = (yb / 52.0) % 1.0
    seam = np.exp(-((ph - 0.5) / 0.04) ** 2) * (0.4 + 0.6 * _noise(h, w, 24, 8))
    col *= (1 - 0.14 * seam)[..., None]
    # a few flecks
    rng = np.random.default_rng(5)
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(30):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        a, b = rng.uniform(2, 4), rng.uniform(0.8, 1.4)
        c = int(rng.uniform(225, 245))
        d.ellipse((x - a, y - b, x + a, y + b), fill=(c, c - 10, c - 40))
    col = np.array(im.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)
    # rounded shading (a plug in a round hole)
    shade = 0.5 + 0.5 * np.sqrt(np.clip(1 - xc ** 2, 0, 1))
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
