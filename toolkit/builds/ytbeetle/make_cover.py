import sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
im = Image.open('assets/i1.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
im, yend = g['title'](im, [('THIS BEETLE GOT EATEN', (255, 255, 255), 110), ('THEN MADE THE', g['YEL'], 160), ('TOAD THROW UP', g['YEL'], 160)], 420)
print('text end', yend)
im.save('out/beetle_cover.jpg', quality=92)
im.resize((360, 640)).save('/tmp/cover_b.jpg', quality=85)
