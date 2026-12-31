"""prep.py src.mp3 outprefix speed [drop_a drop_b]: speed up, cut words a..b inclusive at the silences, write vo wav + words json"""
import sys,json,subprocess,numpy as np
sys.path.insert(0,'/home/claude/remake/engine')
import sf_engine as E
src,out,sp=sys.argv[1],sys.argv[2],float(sys.argv[3])
W=[w for w in json.load(open(src+'.words.json'))['words'] if w.get('type','word')=='word' and not w['text'].startswith('[') and not w['text'].endswith(']')]
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',src,'-filter:a',f'atempo={sp}','-ar','48000','/tmp/x.wav'],check=True)
w=[dict(text=x['text'],start=x['start']/sp,end=x['end']/sp) for x in W]
vo=E.decode('/tmp/x.wav')
if len(sys.argv)>4:
    a,b=int(sys.argv[4]),int(sys.argv[5])
    def quiet(t0,t1):
        seg=np.abs(vo[int(t0*48000):int(t1*48000)]).mean(1); k=480; c=np.convolve(seg,np.ones(k)/k,'same'); return t0+np.argmin(c)/48000
    c0=quiet(w[a-1]['end']-.05,w[a]['start']+.05); c1=quiet(w[b]['end']-.05,w[b+1]['start']+.05)
    print('cut',round(c0,2),round(c1,2),[x['text'] for x in w[a:b+1]])
    f=240; L=vo[:int(c0*48000)].copy(); R=vo[int(c1*48000):].copy()
    L[-f:]*=np.linspace(1,0,f)[:,None]; R[:f]*=np.linspace(0,1,f)[:,None]
    vo=np.concatenate([L,R]); d=c1-c0
    w=w[:a]+[dict(x,start=x['start']-d,end=x['end']-d) for x in w[b+1:]]
E.write_wav(out+'.wav',vo); json.dump({'words':w},open(out+'.json','w'))
_,_,w2,_=E.tighten(vo,w,keep=.14)
print(out,round(w2[-1]['end'],2),' '.join(f"{i}:{x['text']}@{x['start']:.1f}" for i,x in enumerate(w2)))
