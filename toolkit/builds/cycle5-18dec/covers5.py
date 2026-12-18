import sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
W=(255,255,255); Y=g['YEL']
C = [('ep43','i1e.png',[('THIS CORE WAS',W,110),('GROWING INTO',W,110),('HIS TOE',Y,190)],1150,'EPISODE 43'),
     ('ep44','i1e.png',[('THAT YELLOW',W,110),('CRUST IS A',W,110),('ROCK',Y,200)],1150,'EPISODE 44'),
     ('ep45','i1e.png',[('THAT BLACK DOT',W,100),('IN YOUR EAR',W,105),('ISN\'T DIRT',Y,170)],1150,'EPISODE 45'),
     ('yt43','i1.png',[('10 OF 12 HAD',W,110),('NO DISABILITY',W,105),('GOLD STRIPPED',Y,140)],1150,None),
     ('yt44','i1.png',[('WHY YOU CAN\'T',W,100),('TICKLE',Y,200),('YOURSELF',W,120)],1150,None),
     ('yt45','i1.png',[('SEA OTTERS',W,120),('SLEEP IN A',W,110),('KELP SEATBELT',Y,140)],1150,None)]
thumbs=[]
for d,img,lines,y,ep in C:
    im = Image.open(f'{d}/assets/{img}').convert('RGB').resize((1080,1920), Image.LANCZOS)
    im, yend = g['title'](im, lines, y)
    im = im.convert('RGBA')
    if ep:
        p = E.pill_img(ep, size=50, fg=(0,0,0), bg=(*E.YELLOW,245), pad=(28,12), weight=850)
        im.alpha_composite(p, (70,150))
    im.convert('RGB').save(f'{d}/out/{d}_cover.jpg', quality=92)
    thumbs.append(im.convert('RGB').resize((180,320)))
c=Image.new('RGB',(180*6,320)); [c.paste(t,(i*180,0)) for i,t in enumerate(thumbs)]; c.save('/tmp/covers5.jpg')
