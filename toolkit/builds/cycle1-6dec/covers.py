import sys
sys.path.insert(0, '/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src = open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g = {}; sys.argv = ['x']; exec(src, g)
W=(255,255,255); Y=g['YEL']
C = [('ep31','i1.png',[('YOUR SPIT DID THIS',W,110),('IT TURNED',Y,170),('INTO A STONE',Y,170)],1180,31),
     ('ep32','cover_src.png',[('THAT BUMP WAS',W,120),('HIDING',Y,180),('THIS HAIR',Y,180)],1150,32),
     ('ep33','i1.png',[('YOUR EARWAX',W,120),('TURNED INTO',Y,170),('THIS PLUG',Y,170)],1180,33),
     ('yta','i1.png',[('SWALLOWED BY A FROG',W,100),('THEN IT WALKED',Y,160),('OUT ITS BUTT',Y,160)],330,'YT31'),
     ('ytb','i2.png',[('THIS SLUG CUT OFF',W,110),('ITS OWN',Y,180),('HEAD',Y,180)],1280,'YT32'),
     ('ytc','i3.png',[('THIS FROG BREAKS',W,110),('ITS OWN',Y,180),('BONES',Y,180)],1180,'YT33')]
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
