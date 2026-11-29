import sys
sys.path.insert(0,'/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
src=open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g={}; sys.argv=['x']; exec(src,g)
im=Image.open('assets/n5.png').convert('RGB').resize((1080,1920),Image.LANCZOS)
im,yend=g['title'](im,[('BELLY BUTTON',(255,255,255),150),('STONE',g['YEL'],185)],1250)
print('text end',yend)
im=im.convert('RGBA')
ep=E.pill_img('EPISODE 18',size=50,fg=(0,0,0),bg=(*E.YELLOW,245),pad=(28,12),weight=850)
im.alpha_composite(ep,((1080-ep.width)//2,1160))
im.convert('RGB').save('assets/ep18_cover2.jpg',quality=92)
