import json,subprocess,sys
SP={'ep43':1.1,'ep44':1.1,'ep45':1.1,'yt43':1.08,'yt44':1.08,'yt45':1.08}
for d in (sys.argv[1:] or SP):
    sp=SP[d]; w=[]
    for i,p in enumerate(open(f'w{d}.txt').read().strip().split('|')):
        t,a,b=p.rsplit(' ',2); w.append({'i':i,'text':t,'start':float(a)/sp,'end':float(b)/sp})
    json.dump({'words':w},open(d+'/assets/words_fast.json','w'))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',d+'/assets/vo.mp3','-filter:a',f'atempo={sp}','-ar','48000',d+'/assets/vo_fast.wav'],check=True)
    print(d,len(w),round(w[-1]['end'],1),' '.join(f"{x['i']}:{x['text']}" for x in w))
