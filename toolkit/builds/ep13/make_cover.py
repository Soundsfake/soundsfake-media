import sys, os
sys.path.insert(0,'/home/claude/remake/engine'); sys.argv=['x']
import sf_engine as E
from PIL import Image, ImageDraw
src=open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g={}; exec(src,g)
# reuse the Board drawer from the build script without rendering
code=open('build_ep13.py').read()
start=code.index('class Board'); end=code.index('class Stamp')
ns={'E':E,'Image':Image,'ImageDraw':ImageDraw,'YEL':E.YELLOW}
exec(code[start:end],ns)
RED,BLUE=(220,45,45),(40,105,230)
im=Image.open('assets/i1.png').convert('RGB').resize((1080,1920),Image.LANCZOS)
im,yend=g['title'](im,[('149 OWN',(255,255,255),230),('GOALS?!',g['YEL'],230)],1100)
print('text end',yend)
b=ns['Board'](0,1,0,('ADEMA',BLUE),('SOE',RED),lambda t:(149,0),title='ON PURPOSE',scale=1.0).img(149,0)
im=im.convert('RGBA'); im.alpha_composite(b,((1080-b.width)//2, 330)); print('board end', 330+b.height)
ep=E.pill_img('EPISODE 13',size=50,fg=(0,0,0),bg=(*E.YELLOW,245),pad=(28,12),weight=850)
im.alpha_composite(ep,((1080-ep.width)//2,200))
im.convert('RGB').save('assets/ep13_cover.jpg',quality=92)
