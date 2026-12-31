import sys
sys.path.insert(0, '/home/claude/remake/engine')
from PIL import Image
im = Image.open('assets/a_start_clean.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
im, yend = g['title'](im, [('WENT WIDE.', (255, 255, 255), 160), ('GOAL GIVEN', g['YEL'], 165)], 1180)
print('text end', yend)
im.convert('RGB').save('out/ep25_cover.jpg', quality=92)
im.resize((360, 640)).save('out/qc_cover.jpg')
