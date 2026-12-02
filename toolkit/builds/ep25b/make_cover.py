import sys, os
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
EP = os.environ.get('EP', '25')
im = Image.open('assets/s2.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
im, yend = g['title'](im, [('BIGGER THAN', (255, 255, 255), 200), ('HIS KIDNEY', g['YEL'], 220)], 1180)
print('text end', yend)
im = im.convert('RGBA')
ep = E.pill_img(f'EPISODE {EP}', size=50, fg=(0, 0, 0), bg=(*E.YELLOW, 245), pad=(28, 12), weight=850)
im.alpha_composite(ep, (70, 150)); im.convert('RGB').save(f'out/ep{EP}_cover.jpg', quality=92)
im.convert('RGB').resize((540, 960)).save('out/cover_small.jpg', quality=85)
