import sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
W=(255,255,255); Y=g['YEL']
C = [('ep40','i2.png',[('THAT LUMP WAS',W,105),('HIDING A',W,105),('SPIKE',Y,190)],1180,'EPISODE 40'),
     ('ep41','i2.png',[('NOT A BLOOD',W,110),('CLOT...',W,110),('A LEECH',Y,180)],1150,'EPISODE 41'),
     ('ep42','i1.png',[('2:30 AM.',W,110),('SOMETHING CRAWLED',W,85),('IN HIS EAR',Y,150)],1200,'EPISODE 42'),
     ('yt40','i2.png',[('THE WINNING FISH',W,90),('WAS FULL OF',W,100),('LEAD',Y,200)],1150,'YT40'),
     ('yt41','i1.png',[('THIS FISH SLEEPS',W,90),('IN ITS OWN',W,110),('SLIME',Y,200)],1200,'YT41'),
     ('yt42','i1.png',[('SHOT IN THE FACE',W,90),('THEN THEY PRINTED',W,85),('A NEW BEAK',Y,150)],1200,'YT42')]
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
c=Image.new('RGB',(180*6,320)); [c.paste(t,(i*180,0)) for i,t in enumerate(thumbs)]; c.save('/tmp/covers.jpg')
