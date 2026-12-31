import sys, os
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E

A = '/home/claude/remake/carousel1/assets/'
OUT = '/home/claude/remake/carousel1/out/'
os.makedirs(OUT, exist_ok=True)
YEL = E.YELLOW
GREEN = (40, 190, 100)
WHITE = (255, 255, 255)

SLIDES = [
    dict(img='p1.png', kicker='SCIENTISTS SWABBED 22 HOMES',
         head=['YOUR KITCHEN', 'IS GERMIER THAN', 'YOUR BATHROOM'], head_col=[WHITE, WHITE, YEL],
         body=['These **5 spots** are germier', 'than your toilet seat.'], fix=None, swipe=True),
    dict(img='p1.png', num='1', title='THE SPONGE',
         body=['Over **75%** of kitchen sponges', 'tested had coliform bacteria,', 'the family that includes E. coli.',
               '', 'The worst bits pack **54 billion**', 'bacteria into a sugar-cube space.'],
         fix='Swap it every week'),
    dict(img='p2.png', num='2', title='THE SINK',
         body=['Coliform bacteria turned up', 'in **45%** of kitchen sinks.', '', 'You rinse your veg in there.'],
         fix='Disinfect the basin weekly, the drain monthly'),
    dict(img='p3.png', num='3', title='THE TOOTHBRUSH HOLDER',
         body=['The germiest spot in the', 'bathroom: **27%** had coliform', 'bacteria.', '', 'That\'s where your toothbrush lives.'],
         fix='Wash it once or twice a week'),
    dict(img='p4.png', num='4', title='THE PET BOWL',
         body=['Ranked the **4th germiest**', 'item in the whole house.', '', 'Your dog deserves better.'],
         fix='Wash it every day in hot soapy water'),
    dict(img='p5.png', num='5', title='THE COFFEE MAKER',
         body=['**Half** of the water tanks', 'swabbed had yeast and mould', 'growing inside.'],
         fix='Run white vinegar through it, then plain water (check the manual)'),
    dict(img='p6.png', kicker='AND THE TOILET SEAT?',
         head=['IT DIDN\'T EVEN', 'MAKE THE TOP 10'], head_col=[WHITE, YEL],
         body=['Probably because it\'s the one', 'thing we actually clean.'],
         share='Send this to whoever\'s in charge of the sponge',
         sources='Sources: NSF International household germ study (22 US homes, 2011) · Cardinale et al., Scientific Reports (2017)'),
]


def cover(im, W, H):
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)), Image.LANCZOS)
    x = (im.width - W) // 2
    y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def shade(W, H, top=0.42, bottom=0.55, a_top=225, a_bot=235):
    g = Image.new('L', (1, H), 0)
    for y in range(H):
        a = 0
        if y < H * top:
            a = int(a_top * (1 - y / (H * top)) ** 1.2)
        if y > H * (1 - bottom):
            a = max(a, int(a_bot * ((y - H * (1 - bottom)) / (H * bottom)) ** 0.9))
        g.putpixel((0, y), a)
    g = g.resize((W, H))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    L.putalpha(g)
    return L


def rich_line(d, x, y, text, size, anchor_center, W):
    """Draw a line with **bold yellow** segments. Returns line height."""
    f = E.font(E.F_MONT, size, 800)
    fb = E.font(E.F_MONT, size, 900)
    parts = []
    bold = False
    for i, seg in enumerate(text.split('**')):
        if seg:
            parts.append((seg, bold))
        bold = not bold
    total = sum((fb if b else f).getlength(s) for s, b in parts)
    cx = (W - total) / 2 if anchor_center else x
    for s, b in parts:
        ff = fb if b else f
        d.text((cx, y), s, font=ff, fill=YEL if b else WHITE, stroke_width=4, stroke_fill=(0, 0, 0))
        cx += ff.getlength(s)
    return int(size * 1.32)


def wrap_text(text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def render(sl, idx, W, H, tag):
    im = Image.open(A + sl['img']).convert('RGB')
    bg = cover(im, W, H).convert('RGBA')
    bg.alpha_composite(shade(W, H))
    d = ImageDraw.Draw(bg)
    tall = H > 1500
    top = 150 if tall else 70
    # counter + brand
    cnt = E.pill_img(f'{idx + 1}/7', size=34, fg=(0, 0, 0), bg=(*WHITE, 230), pad=(16, 8), weight=850)
    bg.alpha_composite(cnt, (W - 60 - cnt.width, top))
    brand = E.pill_img('SOUNDS FAKE', size=34, fg=(0, 0, 0), bg=(*YEL, 240), pad=(16, 8), weight=900)
    bg.alpha_composite(brand, (60, top))
    y = top + 110
    if 'head' in sl:
        if sl.get('kicker'):
            k = E.pill_img(sl['kicker'], size=44, fg=WHITE, bg=(0, 0, 0, 200), pad=(22, 10), weight=850)
            bg.alpha_composite(k, ((W - k.width) // 2, y)); y += k.height + 30
        fh = E.font(E.F_ANTON, 128 if tall else 112)
        for line, col in zip(sl['head'], sl['head_col']):
            d.text((W / 2, y), line, font=fh, fill=col, anchor='ma', stroke_width=8, stroke_fill=(0, 0, 0))
            y += int(fh.size * 1.08)
    else:
        num = E.font(E.F_ANTON, 170 if tall else 150)
        d.text((W / 2, y - 10), f'#{sl["num"]}', font=num, fill=YEL, anchor='ma', stroke_width=8, stroke_fill=(0, 0, 0))
        y += int(num.size * 1.02)
        ft = E.font(E.F_ANTON, 96 if tall else 84)
        for line in wrap_text(sl['title'], ft, W - 120):
            d.text((W / 2, y), line, font=ft, fill=WHITE, anchor='ma', stroke_width=7, stroke_fill=(0, 0, 0))
            y += int(ft.size * 1.08)
    # body near the bottom
    size = 50 if tall else 44
    body_h = sum(int(size * 1.32) if l else int(size * 0.55) for l in sl['body'])
    fix_h = 0
    if sl.get('fix'):
        fix_h = 190
    if sl.get('share'):
        fix_h = 260
    if sl.get('swipe'):
        fix_h = 120
    bottom = H - (340 if tall else 70)
    yb = bottom - fix_h - body_h
    for l in sl['body']:
        if not l:
            yb += int(size * 0.55); continue
        yb += rich_line(d, 0, yb, l, size, True, W)
    if sl.get('fix'):
        yb += 26
        f = E.font(E.F_MONT, 42 if tall else 38, 850)
        lab = 'THE FIX: '
        lines = wrap_text(lab + sl['fix'], f, W - 220)
        bh = len(lines) * int(f.size * 1.3) + 44
        box = Image.new('RGBA', (W - 120, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle((0, 0, box.width - 1, bh - 1), radius=28, fill=(*GREEN, 240))
        ty = 22
        for i, l in enumerate(lines):
            bd.text((box.width / 2, ty), l, font=f, fill=WHITE, anchor='ma')
            ty += int(f.size * 1.3)
        bg.alpha_composite(box, (60, int(yb)))
    if sl.get('share'):
        yb += 30
        f = E.font(E.F_MONT, 44 if tall else 40, 900)
        lines = wrap_text(sl['share'], f, W - 200)
        bh = len(lines) * int(f.size * 1.3) + 44
        box = Image.new('RGBA', (W - 120, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle((0, 0, box.width - 1, bh - 1), radius=28, fill=(*YEL, 245))
        ty = 22
        for l in lines:
            bd.text((box.width / 2, ty), l, font=f, fill=(0, 0, 0), anchor='ma'); ty += int(f.size * 1.3)
        bg.alpha_composite(box, (60, int(yb)))
        yb += bh + 22
        fs = E.font(E.F_MONT, 26 if tall else 24, 650)
        for l in wrap_text(sl['sources'], fs, W - 140):
            d.text((W / 2, yb), l, font=fs, fill=(225, 225, 225), anchor='ma', stroke_width=2, stroke_fill=(0, 0, 0))
            yb += int(fs.size * 1.35)
    if sl.get('swipe'):
        sw = E.pill_img('SWIPE  →', size=52, fg=(0, 0, 0), bg=(*YEL, 245), pad=(30, 14), weight=900)
        bg.alpha_composite(sw, ((W - sw.width) // 2, bottom - sw.height))
    bg.convert('RGB').save(OUT + f'{tag}_{idx + 1:02d}.jpg', quality=93)


for i, sl in enumerate(SLIDES):
    render(sl, i, 1080, 1920, 'tiktok')
    render(sl, i, 1080, 1350, 'insta')
print('ok')
