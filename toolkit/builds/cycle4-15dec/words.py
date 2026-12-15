import json,subprocess
for d,f,sp in [('ep40','w40.txt',1.1),('ep41','w41.txt',1.08),('ep42','w42.txt',1.1),('yt40','wyt40.txt',1.1),('yt41','wyt41.txt',1.1),('yt42','wyt42.txt',1.1)]:
    w=[]
    for i,p in enumerate(open(f).read().strip().split('|')):
        t,a,b=p.split(); w.append({'i':i,'text':t,'start':float(a)/sp,'end':float(b)/sp})
    json.dump({'words':w},open(d+'/assets/words_fast.json','w'))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',d+'/assets/vo.mp3','-filter:a',f'atempo={sp}','-ar','48000',d+'/assets/vo_fast.wav'],check=True)
    print(d,len(w),' '.join(f"{x['i']}:{x['text']}" for x in w))
