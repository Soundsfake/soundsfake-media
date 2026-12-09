import sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
W=(255,255,255); Y=g['YEL']
C = [('ep34','i1.png',[('NOT DIRT.',W,120),('NOT BLACKHEADS.',Y,150),('SO WHAT IS IT?',Y,150)],1180,34),
     ('ep35','i1.png',[('A TICK CRAWLED',W,110),('INTO HIS',Y,170),('EAR',Y,170)],300,35),
     ('ep36','i3.png',[("THIS BUMP",W,120),("WON'T",Y,180),('POP',Y,180)],300,36),
     ('yt34','i3.png',[('THIS CATERPILLAR IS',W,100),('FULL OF',Y,170),('BABIES',Y,170)],1250,'YT34')]
thumbs=[]
for d,img,lines,y,ep in C:
    im = Image.open(f'{d}/assets/{img}').convert('RGB').resize((1080,1920), Image.LANCZOS)
    im, yend = g['title'](im, lines, y)
    im = im.convert('RGBA')
    if ep:
        p = E.pill_img(ep if isinstance(ep,str) else f'EPISODE {ep}', size=50, fg=(0,0,0), bg=(*E.YELLOW,245), pad=(28,12), weight=850)
        im.alpha_composite(p, (70,150))
    im.convert('RGB').save(f'{d}/out/{d}_cover.jpg', quality=92)
    thumbs.append(im.convert('RGB').resize((180,320)))
c=Image.new('RGB',(180*4,320)); [c.paste(t,(i*180,0)) for i,t in enumerate(thumbs)]; c.save('/tmp/covers.jpg')
