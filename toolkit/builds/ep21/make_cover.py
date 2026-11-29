import sys
sys.path.insert(0,'/home/claude/remake/engine')
import sf_engine as E
from PIL import Image, ImageDraw
src=open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g={}; sys.argv=['x']; exec(src,g)
def make(img, out, ring=None, y=1180):
    im=Image.open(img).convert('RGB').resize((1080,1920),Image.LANCZOS)
    if ring:
        lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay); x,yy,r=ring
        d.ellipse((x-r,yy-r*1.15,x+r,yy+r*1.15),outline=(0,0,0,170),width=22)
        d.ellipse((x-r,yy-r*1.15,x+r,yy+r*1.15),outline=(*E.YELLOW,255),width=12)
        im=im.convert('RGBA'); im.alpha_composite(lay); im=im.convert('RGB')
    im,yend=g['title'](im,[('STONES GROW IN',(255,255,255),190),('YOUR TONSILS',g['YEL'],210)],y)
    print(out,'text end',yend)
    im=im.convert('RGBA')
    ep=E.pill_img(f"EPISODE {__import__('os').environ.get('EP','21')}",size=50,fg=(0,0,0),bg=(*E.YELLOW,245),pad=(28,12),weight=850)
    im.alpha_composite(ep,(70,150))
    im.convert('RGB').save(out,quality=92)
make('assets/i1.png',f"assets/ep{__import__('os').environ.get('EP','21')}_cover.jpg",ring=(int(__import__('os').environ.get('RX','281')),int(__import__('os').environ.get('RY','806')),70))
make('assets/i6.png',f"assets/ep{__import__('os').environ.get('EP','21')}_cover_yt.jpg",y=1300)
