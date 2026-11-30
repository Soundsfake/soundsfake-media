import sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
im = Image.open('assets/s2.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
im, yend = g['title'](im, [('THIS CAME OUT', (255, 255, 255), 140), ('OF HIS THROAT', g['YEL'], 140)], 1470)
print('text end', yend)
im.convert('RGB').save('out/tonsil_yt_v3_cover.jpg', quality=92)
im.resize((360, 640)).save('out/qc_cover.jpg')
