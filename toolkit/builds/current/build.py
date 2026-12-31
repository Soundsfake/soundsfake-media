"""Current Sounds Fake builder (31 Dec 2026). Import build() and give it one config per version.

Work in a new folder with assets/ and out/ inside it, and run from that folder.
  assets/music.mp3   copy of /home/claude/remake/shared/music.mp3
  assets/<vo>.wav and <vo>.json   made by prep.py from the voice file and its word timings

Config keys:
  out    file name            vo    name used in prep.py       tail   seconds after the last word, 0.4 at most
  keep   {word index: pause in seconds kept before that word}
  shots  [(first word index, 'clip.mp4', source in, source out, {z0, z1, c0, c1, dt, punch}), ...]
         a still is the same with 'x.png', 0, 0. dt shifts the cut. Keep playback speed close to 1.
  emph   caption words in yellow     glue   {('word','pair')} never split
  pills  [(from word, to word, 'TEXT', 'R'|'Y'|'K')]   sits at y=1310
  card   (line 1, line 2, 'SOURCES') with card_w=(from word, to word)
  ep     'EP. N' (leave out on YouTube)   follow, follow_w   'FOLLOW FOR EPISODE N+1' (leave out on YouTube)
  sfx    [('file.mp3', word index, offset, dB, seconds or 0)]
Dead space: build() prints a DEAD SPACE line for every loose pause, long ending or stretch over 3 seconds with
nothing new. Fix each one, or be able to say why it stays. Pauses named in keep count as deliberate.
"""
import json,os,sys
sys.path.insert(0,'/home/claude/remake/engine')
import sf_engine as E
from PIL import Image
YEL,RED=E.YELLOW,(226,38,38); A='assets/'
class Clip(E.ClipShot):
    """ClipShot with a movable zoom centre and sharper upscale"""
    def __init__(s,path,t0,t1,i,o,z0=1.,z1=1.05,c0=(.5,.5),c1=None,punch=True):
        super().__init__(A+path,t0,t1,src_in=i,src_out=o,zoom=1,zoom_end=1,punch=False)
        s.vf=s.vf.replace(':force_original_aspect_ratio=increase',':force_original_aspect_ratio=increase:flags=lanczos')+',unsharp=5:5:0.5'
        s.z=(z0,z1);s.c=(c0,c1 or c0);s.p=punch
    def frame(s,t):
        im=super().frame(t); u=E.ease((t-s.t0)/max(1e-6,s.t1-s.t0)); z=s.z[0]+(s.z[1]-s.z[0])*u
        if s.p and t-s.t0<.16: z*=1+.05*(1-(t-s.t0)/.16)**2
        if z<=1.001: return im
        cx=s.c[0][0]+(s.c[1][0]-s.c[0][0])*u; cy=s.c[0][1]+(s.c[1][1]-s.c[0][1])*u
        vw,vh=E.W/z,E.H/z; x=min(max(cx*E.W-vw/2,0),E.W-vw); y=min(max(cy*E.H-vh/2,0),E.H-vh)
        return im.resize((E.W,E.H),Image.LANCZOS,box=(x,y,x+vw,y+vh))
def dead_space(c,W,D,cuts):
    """List loose pauses, a long ending and stretches with no new shot or label"""
    out=[]
    for i in range(1,len(W)):
        g=W[i]['start']-W[i-1]['end']
        if g>.3 and i not in c.get('keep',{}): out.append(f"{g:.2f}s pause at {W[i-1]['end']:.1f}s before '{W[i]['text']}'")
        if g>.6: out.append(f"{g:.2f}s pause at {W[i-1]['end']:.1f}s is long even for a deliberate one")
    if D-W[-1]['end']>.4+1e-6: out.append(f"{D-W[-1]['end']:.2f}s after the last word: trim to 0.4s or less")
    ev=sorted(set([0.]+list(cuts)+[W[p[0]]['start'] for p in c['pills'] if p[0]<len(W)]+[D]))
    for a,b in zip(ev,ev[1:]):
        if b-a>3: out.append(f"{a:.1f}s to {b:.1f}s has no new shot or label: check something changes in the picture")
    for x in out: print('DEAD SPACE:',x)
    if not out: print('DEAD SPACE: none found')
    return out
def build(c):
    words=json.load(open(A+c['vo']+'.json'))['words']; vo=E.decode(A+c['vo']+'.wav')
    vo_t,_,W,_=E.tighten(vo,words,keep=.14,keep_before=c.get('keep',{}))
    S=lambda i:W[i]['start'] if i<len(W) else W[-1]['end']+.5
    D=W[-1]['end']+c['tail']; sh=c['shots']; shots=[]
    for k,s in enumerate(sh):
        t0=0. if k==0 else S(s[0])+s[4].get('dt',0); t1=D+.1 if k==len(sh)-1 else S(sh[k+1][0])+sh[k+1][4].get('dt',0)
        o={a:b for a,b in s[4].items() if a!='dt'}
        if s[1].endswith('.mp4'): shots.append(Clip(s[1],t0,t1,s[2],s[3],punch=o.pop('punch',k>0),**o)); print(k,s[1],round(t0,2),round(t1,2),'speed',round((s[3]-s[2])/(t1-t0),2))
        else: shots.append(E.StillShot(A+s[1],t0,t1,s0=o.get('z0',1),s1=o.get('z1',1.1),c0=o.get('c0',(.5,.5)),c1=o.get('c1',o.get('c0',(.5,.5))))); print(k,s[1],round(t0,2),round(t1,2))
    dead_space(c,W,D,[S(x[0])+x[4].get('dt',0) for x in sh[1:]])
    E.GLUE|=set(c.get('glue',set()))
    caps=E.caption_overlays(W,set(c['emph']),y=1450,end_pad=.35); caps[0].pop=False; ov=list(caps)
    for w0,w1,txt,col in c['pills']:
        fg,bg=((255,255,255),(*RED,245)) if col=='R' else ((0,0,0),(*YEL,245)) if col=='Y' else ((255,255,255),(12,12,12,215))
        ov.append(E.Overlay(E.pill_img(txt,size=54,fg=fg,bg=bg,pad=(30,14),weight=850),S(w0),S(w1),E.W/2,1310,pop=True,fade=.08))
    if c.get('ep'):
        tag=E.pill_img(c['ep'],size=44,fg=(0,0,0),bg=(*YEL,235),pad=(22,10),weight=850); ov.append(E.Overlay(tag,.0,D+1,60+tag.width/2,170,pop=False,fade=0))
    l1,l2,pt=c['card']; ov.append(E.Overlay(E.source_card([l1,l2],pill_text=pt),S(c['card_w'][0]),S(c['card_w'][1]),E.W/2,1625,pop=True,fade=.1))
    if c.get('follow'):
        f=E.pill_img(c['follow'],size=50,fg=(0,0,0),bg=(*YEL,245),pad=(30,14),weight=850); ov.append(E.Overlay(f,S(c['follow_w']),D+1,E.W/2,1610,pop=True,fade=0))
    sfx=[]
    for f,w,dt,db,ln in c['sfx']:
        x=E.decode(A+f)
        if ln: x=x[:int(ln*E.SR)].copy(); n=int(.25*E.SR); import numpy as np; x[-n:]*=np.linspace(1,0,n)[:,None]
        sfx.append((x,max(0,S(w)+dt) if w else dt,db))
    au=E.mix(D,vo_t,music=E.decode(A+'music.mp3'),sfx=sfx,music_db_gap=-13,music_db_under=-21)
    os.makedirs('out',exist_ok=True); E.render('out/'+c['out'],D,shots,ov,au,crf=17,preset='medium')
    json.dump({'dur':D,'words':W},open('out/'+c['out']+'.json','w')); print(c['out'],round(D,2))
