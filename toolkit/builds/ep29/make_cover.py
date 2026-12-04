import sys, os
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
EP = os.environ.get('EP', '29')
im = Image.open('assets/t1.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
z, cx, cy = 1.1, 0.5, 0.42
vw, vh = im.width / z, im.height / z
x0 = min(max(cx * im.width - vw / 2, 0), im.width - vw); y0 = min(max(cy * im.height - vh / 2, 0), im.height - vh)
im = im.resize((1080, 1920), Image.LANCZOS, box=(x0, y0, x0 + vw, y0 + vh))
im, yend = g['title'](im, [('FOUND THIS IN YOUR TOILET?', (255, 255, 255), 110), ('IT CAME OUT', g['YEL'], 170), ('OF A CRICKET', g['YEL'], 170)], 1180)
print('text end', yend)
im = im.convert('RGBA')
ep = E.pill_img(f'EPISODE {EP}', size=50, fg=(0, 0, 0), bg=(*E.YELLOW, 245), pad=(28, 12), weight=850)
im.alpha_composite(ep, (70, 150)); im.convert('RGB').save(f'out/ep{EP}_cover.jpg', quality=92)
im.convert('RGB').resize((360, 640)).save('/tmp/cover29.jpg', quality=85)
