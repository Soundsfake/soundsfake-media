import json,subprocess,sys
sp=1.1
for d,f in [('ep37','w37.txt'),('ep38','w38.txt'),('ep39','w39.txt'),('yt37','wyt37.txt')]:
    txt=open(f).read().strip()
    w=[]
    for i,p in enumerate(txt.split('|')):
        t,a,b=p.split(); w.append({'i':i,'text':t,'start':float(a)/sp,'end':float(b)/sp})
    json.dump({'words':w},open(d+'/assets/words_fast.json','w'))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',d+'/assets/vo.mp3','-filter:a',f'atempo={sp}','-ar','48000',d+'/assets/vo_fast.wav'],check=True)
    print(d,len(w),' '.join(f"{x['i']}:{x['text']}" for x in w))
