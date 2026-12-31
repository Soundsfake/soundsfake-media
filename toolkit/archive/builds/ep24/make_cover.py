import sys
sys.path.insert(0, '/home/claude/remake/engine')
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
im = Image.open('assets/m1x.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
im, yend = g['title'](im, [('TOOTH IN', (255, 255, 255), 170), ('HIS NOSE', g['YEL'], 170)], 1330)
print('text end', yend)
im.convert('RGB').save('out/ep24_cover.jpg', quality=92)
im.resize((360, 640)).save('out/qc_cover.jpg')
