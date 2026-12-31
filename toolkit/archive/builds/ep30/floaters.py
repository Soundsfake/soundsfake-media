"""Code-drawn eye floaters (translucent squiggles, dots and rings) drifting over a frame, plus photopsia flashes."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


class Floaters:
    def __init__(self, t0, t1, W, H, n=7, seed=3, dots=6, shower_t=None, shower_n=70, jerk=(), alpha=1.0, fadein=0.25):
        self.t0, self.t1, self.W, self.H = t0, t1, W, H
        self.jerk = list(jerk)          # times of an eye movement: floaters swing, then settle
        self.alpha = alpha
        self.fadein = fadein
        rng = np.random.default_rng(seed)
        self.items = []
        for i in range(n):              # squiggly strands
            L = rng.uniform(260, 560); k = rng.integers(3, 6)
            pts = []
            ph = rng.uniform(0, 6.28, k); amp = rng.uniform(18, 55, k); fr = rng.uniform(0.5, 2.0, k)
            for s in np.linspace(0, 1, 60):
                x = s * L
                y = sum(amp[j] * math.sin(fr[j] * s * 6.28 + ph[j]) for j in range(k)) / 1.6
                pts.append((x - L / 2, y))
            ang = rng.uniform(0, 6.28)
            self.items.append(dict(kind='strand', pts=pts, ang=ang, x=rng.uniform(0.12, 0.88) * W, y=rng.uniform(0.15, 0.85) * H,
                                   vx=rng.uniform(-14, 14), vy=rng.uniform(10, 34), w=rng.uniform(11, 17),
                                   a=rng.uniform(95, 145), rot=rng.uniform(-0.08, 0.08), dep=rng.uniform(0.6, 1.4)))
        for i in range(dots):           # dots and rings
            self.items.append(dict(kind='ring' if i % 2 else 'dot', x=rng.uniform(0.1, 0.9) * W, y=rng.uniform(0.1, 0.9) * H,
                                   r=rng.uniform(10, 26), vx=rng.uniform(-10, 10), vy=rng.uniform(8, 26), a=rng.uniform(60, 110),
                                   dep=rng.uniform(0.6, 1.4)))
        self.shower_t = shower_t
        self.shower = [dict(x=rng.uniform(0.05, 0.95) * W, y=rng.uniform(0.05, 0.95) * H, r=rng.uniform(4, 11),
                            vy=rng.uniform(20, 70), vx=rng.uniform(-15, 15), a=rng.uniform(80, 150), d=rng.uniform(0, 0.6))
                       for _ in range(shower_n)]

    def _offset(self, t, dep):
        ox = oy = 0.0
        for tj in self.jerk:
            dt = t - tj
            if dt >= 0:
                # saccade: the scene jumps right, floaters lag then swing past and settle (damped)
                ox += -220 * dep * math.exp(-dt * 1.6) * math.cos(dt * 4.0)
                oy += -60 * dep * math.exp(-dt * 1.6) * math.sin(dt * 3.0)
        return ox, oy

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = t - self.t0
        fade = (min(1.0, u / self.fadein) if self.fadein > 0 else 1.0) * self.alpha
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for it in self.items:
            ox, oy = self._offset(t, it['dep'])
            x = (it['x'] + it['vx'] * u + ox) % (self.W + 300) - 150
            y = (it['y'] + it['vy'] * u + oy) % (self.H + 300) - 150
            a = int(it['a'] * fade)
            if it['kind'] == 'strand':
                ang = it['ang'] + it['rot'] * u
                ca, sa = math.cos(ang), math.sin(ang)
                pts = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in it['pts']]
                d.line(pts, fill=(70, 80, 96, a), width=int(it['w']), joint='curve')
                d.line(pts, fill=(225, 232, 240, int(a * 1.1)), width=max(3, int(it['w'] * 0.42)), joint='curve')
            elif it['kind'] == 'dot':
                r = it['r']; d.ellipse((x - r, y - r, x + r, y + r), fill=(70, 80, 96, a)); d.ellipse((x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45), fill=(225, 232, 240, a))
            else:
                r = it['r'] * 1.4; d.ellipse((x - r, y - r, x + r, y + r), outline=(50, 56, 66, a), width=5)
        if self.shower_t is not None and t >= self.shower_t:
            v = t - self.shower_t
            for s in self.shower:
                if v < s['d']:
                    continue
                w = v - s['d']
                a = int(s['a'] * min(1, w / 0.3) * self.alpha)
                x = s['x'] + s['vx'] * w; y = s['y'] + s['vy'] * w; r = s['r']
                d.ellipse((x - r, y - r, x + r, y + r), fill=(35, 38, 44, a))
        lay = lay.filter(ImageFilter.GaussianBlur(4.5))
        canvas.alpha_composite(lay)


class Flashes:
    """Brief bright arcs at the edge of vision (photopsia)."""
    def __init__(self, times, W, H, side='right'):
        self.times, self.W, self.H, self.side = times, W, H, side

    def draw(self, canvas, t):
        for i, tf in enumerate(self.times):
            dt = t - tf
            if 0 <= dt < 0.35:
                a = (1 - dt / 0.35) ** 1.5
                lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
                d = ImageDraw.Draw(lay)
                cx = self.W * (1.05 if (i % 2 == 0) else -0.05); cy = self.H * (0.35 + 0.2 * (i % 3))
                R = self.H * 0.42
                d.arc((cx - R, cy - R, cx + R, cy + R), 100 if i % 2 == 0 else -80, 260 if i % 2 == 0 else 80,
                      fill=(255, 255, 240, int(255 * a)), width=26)
                lay = lay.filter(ImageFilter.GaussianBlur(9))
                canvas.alpha_composite(lay)
                wash = Image.new('RGBA', canvas.size, (255, 255, 250, int(70 * a)))
                canvas.alpha_composite(wash)
