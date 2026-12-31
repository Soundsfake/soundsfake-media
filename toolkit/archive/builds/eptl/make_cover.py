import sys, os
sys.path.insert(0,'/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src=open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g={}; sys.argv=['x']; exec(src,g)
EP=os.environ.get('EP','21')
def make(img,out,y):
    im=Image.open(img).convert('RGB').resize((1080,1920),Image.LANCZOS)
    im,yend=g['title'](im,[('TONGUE EATER',g['YEL'],220),('INSIDE A FISH',(255,255,255),190)],y)
    print(out,'text end',yend)
    im=im.convert('RGBA'); ep=E.pill_img(f'EPISODE {EP}',size=50,fg=(0,0,0),bg=(*E.YELLOW,245),pad=(28,12),weight=850)
    im.alpha_composite(ep,(70,150)); im.convert('RGB').save(out,quality=92)
make('assets/j5.png',f'assets/ep{EP}_cover.jpg',1330)
make('assets/j1.png',f'assets/ep{EP}_cover_yt.jpg',1330)
