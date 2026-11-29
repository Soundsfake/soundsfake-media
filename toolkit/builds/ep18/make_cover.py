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
c.paste(half('assets/n1.png',0.47),(0,0)); c.paste(half('assets/n3.png',0.42),(0,960))
ImageDraw.Draw(c).rectangle((0,955,1080,965),fill=(255,255,255))
im,yend=g['title'](c,[('BELLY BUTTON',(255,255,255),190),('STONE',g['YEL'],210)],770)
print('text end',yend)
im=im.convert('RGBA')
ep=E.pill_img('EPISODE 18',size=50,fg=(0,0,0),bg=(*E.YELLOW,245),pad=(28,12),weight=850)
im.alpha_composite(ep,((1080-ep.width)//2,150))
im.convert('RGB').save('assets/ep18_cover.jpg',quality=92)
