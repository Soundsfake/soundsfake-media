import sys
sys.path.insert(0, '/home/claude/remake/engine')
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
im = Image.open('out/cover_base.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
im, yend = g['title'](im, [('CROWS KEEP', (255, 255, 255), 165), ('A LIST', g['YEL'], 190)], 1250)
print('text end', yend)
im.convert('RGB').save('out/crows_cover.jpg', quality=92)
im.resize((360, 640)).save('out/qc_cover.jpg')
