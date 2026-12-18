import sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
W=(255,255,255); Y=g['YEL']
C = [('yt43b','d1.png',[('HOW DOLPHINS',W,115),('SLEEP WITH',W,115),('HALF A BRAIN',Y,150)],1150,None),
     ('ep46','i1z.png',[('THAT SPLINTER',W,110),('ISN\'T WOOD.',W,110),('IT\'S A HAIR',Y,160)],1150,'EPISODE 46')]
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
c=Image.new('RGB',(180*2,320)); [c.paste(t,(i*180,0)) for i,t in enumerate(thumbs)]; c.save('/tmp/covers6.jpg')
