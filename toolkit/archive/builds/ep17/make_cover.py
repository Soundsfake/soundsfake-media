import sys
sys.path.insert(0,'/home/claude/remake/engine')
import sf_engine as E
from PIL import Image, ImageDraw
src=open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g={}; sys.argv=['x']; exec(src,g)
code=open('/home/claude/remake/ep13/build_ep13.py').read()
ns={'E':E,'Image':Image,'ImageDraw':ImageDraw,'YEL':E.YELLOW,'RED':(215,45,45)}
exec(code[code.index('class Board'):code.index('class Stamp')],ns)
RED,BLUE,GREEN,GREYT=(215,45,45),(40,105,230),(30,150,70),(120,120,120)
def fit(im,W,H,cy):
    s=max(W/im.width,H/im.height)*1.05; im=im.resize((int(im.width*s),int(im.height*s))); x=(im.width-W)//2; y=int((im.height-H)*cy); return im.crop((x,y,x+W,y+H))
c=Image.new('RGB',(1080,1920))
c.paste(fit(Image.open('assets/s1.png').convert('RGB'),1080,960,0.12),(0,0)); c.paste(fit(Image.open('assets/s2.png').convert('RGB'),1080,960,0.35),(0,960))
ImageDraw.Draw(c).rectangle((0,955,1080,965),fill=(255,255,255))
b1=ns['Board'](0,1,0,('PLATEAU',RED),('AKURBA',GREEN),lambda t:(79,0),scale=0.88).img(79,0)
b2=ns['Board'](0,1,0,('POLICE M.',BLUE),('BABAYARO',GREYT),lambda t:(67,0),scale=0.88).img(67,0)
c=c.convert('RGBA'); c.alpha_composite(b1,((1080-b1.width)//2,420)); c.alpha_composite(b2,((1080-b2.width)//2,1040))
im,yend=g['title'](c.convert('RGB'),[('146 GOALS',(255,255,255),180),('TO CHEAT',g['YEL'],180)],1210)
print('text end',yend)
im=im.convert('RGBA')
ep=E.pill_img('EPISODE 17',size=50,fg=(0,0,0),bg=(*E.YELLOW,245),pad=(28,12),weight=850)
sp=E.pill_img('SPORT',size=42,fg=(255,255,255),bg=(30,120,60,240),pad=(22,12),weight=850)
x=(1080-ep.width-16-sp.width)//2
im.alpha_composite(ep,(x,270)); im.alpha_composite(sp,(x+ep.width+16,270+(ep.height-sp.height)//2))
im.convert('RGB').save('assets/ep17_cover.jpg',quality=92)
