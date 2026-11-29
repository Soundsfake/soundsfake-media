import sys
sys.path.insert(0,'/home/claude/remake/engine')
import sf_engine as E
from PIL import Image, ImageDraw
src=open('/home/claude/remake/covers/make.py').read().split('for name,src')[0]
g={}; sys.argv=['x']; exec(src,g)
im=Image.open('assets/i1.png').convert('RGB').resize((1080,1920),Image.LANCZOS)
# X-ray inset of the nested fish, top right
I6=Image.open('assets/i6.png').convert('RGB')
cx,cy=372,485
w,h=400,470
crop=I6.crop((cx-150,cy-176,cx+150,cy+176)).resize((w,h),Image.LANCZOS)
m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),radius=30,fill=255)
frame=Image.new('RGBA',(w+14,h+14),(0,0,0,0)); ImageDraw.Draw(frame).rounded_rectangle((0,0,w+13,h+13),radius=36,fill=(*E.YELLOW,255))
frame.paste(crop,(7,7),m)
im=im.convert('RGBA'); im.alpha_composite(frame.rotate(-4,expand=True,resample=Image.BICUBIC),(620,150)); im=im.convert('RGB')
im,yend=g['title'](im,[('15 FISH',g['YEL'],230),('ONE BACKSIDE',(255,255,255),150)],1180)
print('text end',yend)
im=im.convert('RGBA')
ep=E.pill_img('EPISODE 20',size=50,fg=(0,0,0),bg=(*E.YELLOW,245),pad=(28,12),weight=850)
im.alpha_composite(ep,(70,150))
im.convert('RGB').save('assets/ep20_cover.jpg',quality=92)
