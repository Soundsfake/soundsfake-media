from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/home/claude/remake/fonts/Anton-Regular.ttf'
YEL=(255,214,0)
def base(src, shift):
    im=Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS)
    out=Image.new('RGB',(1080,1920))
    top=im.crop((0,0,1080,40)).resize((1080,shift+40),Image.BICUBIC)
    out.paste(top,(0,0)); out.paste(im,(0,shift))
    return out
def fit(text,maxw,cap):
    s=cap
    while s>60:
        f=ImageFont.truetype(F,s)
        if f.getbbox(text)[2]<=maxw: return f
        s-=4
def title(im, lines, y0):
    W=1080; gap=10
    sh=Image.new('RGBA',im.size,(0,0,0,0)); d2=ImageDraw.Draw(sh)
    layer=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(layer)
    y=y0
    for text,col,cap in lines:
        f=fit(text,960,cap); b=f.getbbox(text); w=b[2]-b[0]; x=(W-w)//2-b[0]
        d2.text((x+6,y+10),text,font=f,fill=(0,0,0,150),stroke_width=10,stroke_fill=(0,0,0,150))
        d.text((x,y),text,font=f,fill=col,stroke_width=9,stroke_fill=(20,20,20))
        y+=b[3]+gap
    im=im.convert('RGBA'); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(layer)
    return im.convert('RGB'), y
for name,src,shift,lines in [
  ('hair','../hair/assets/i7_tooth_hero.png',230,[('HAIR CAN',(255,255,255),210),('REPAIR TEETH?',YEL,210)]),
  ('urine','../urine/assets/i7_hero_block.png',230,[('URINE INTO',(255,255,255),210),('CONCRETE?',YEL,210)]),
]:
    im=base(src,shift); im,yend=title(im,lines,250); print(name,'text ends y',yend)
    im.save(f'{name}_cover_v7.jpg',quality=92)
# preview with 3:4 grid crop guides
a=Image.open('hair_cover_v7.jpg'); b=Image.open('urine_cover_v7.jpg')
p=Image.new('RGB',(1100,960),'white'); p.paste(a.resize((540,960)),(0,0)); p.paste(b.resize((540,960)),(560,0))
d=ImageDraw.Draw(p)
for x0 in (0,560):
    for yy in (120,840): d.line([(x0,yy),(x0+540,yy)],fill=(255,0,0),width=2)
p.save('preview.jpg')
