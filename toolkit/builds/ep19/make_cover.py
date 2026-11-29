import sys
sys.path.insert(0,'/home/claude/remake/engine')
import sf_engine as E
from PIL import Image, ImageDraw
src=open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g={}; sys.argv=['x']; exec(src,g)
def half(p,cy):
    im=Image.open(p).convert('RGB').resize((1080,1920),Image.LANCZOS)
    y=int(cy*1920-480); y=max(0,min(960,y)); return im.crop((0,y,1080,y+960))
c=Image.new('RGB',(1080,1920))
c.paste(half('assets/s1e.png',0.55),(0,0)); c.paste(half('assets/s4.png',0.56),(0,960))
ImageDraw.Draw(c).rectangle((0,955,1080,965),fill=(255,255,255))
im,yend=g['title'](c,[('ORDERED',(255,255,255),200),('TO CRASH',g['YEL'],200)],760)
print('text end',yend)
im=im.convert('RGBA')
ep=E.pill_img('EPISODE 19',size=50,fg=(0,0,0),bg=(*E.YELLOW,245),pad=(28,12),weight=850)
im.alpha_composite(ep,((1080-ep.width)//2,150))
im.convert('RGB').save('assets/ep19_cover.jpg',quality=92)
