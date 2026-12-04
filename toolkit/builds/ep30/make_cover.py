import sys, os
sys.path.insert(0, '/home/claude/remake/engine'); sys.path.insert(0, '/home/claude/remake/ep30')
import sf_engine as E
from floaters import Floaters
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
EP = os.environ.get('EP', '30')
im = Image.open('assets/s1.png').convert('RGBA').resize((1080, 1920), Image.LANCZOS)
Floaters(0, 10, 1080, 1920, n=7, seed=3, dots=6, fadein=0).draw(im, 0.2)
im, yend = g['title'](im.convert('RGB'), [('SEE THESE SQUIGGLES?', (255, 255, 255), 130), ("THEY'RE INSIDE", g['YEL'], 180), ('YOUR EYE', g['YEL'], 180)], 1120)
print('text end', yend)
im = im.convert('RGBA')
ep = E.pill_img(f'EPISODE {EP}', size=50, fg=(0, 0, 0), bg=(*E.YELLOW, 245), pad=(28, 12), weight=850)
im.alpha_composite(ep, (70, 150)); im.convert('RGB').save(f'out/ep{EP}_cover.jpg', quality=92)
im.convert('RGB').resize((360, 640)).save('/tmp/cover30.jpg', quality=85)
