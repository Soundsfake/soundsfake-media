import json, sys, subprocess
def make(d, txt, url, sp=1.1):
    w=[]
    for i,p in enumerate(txt.strip().split('|')):
        t,a,b=p.split(); w.append({'i':i,'text':t,'start':float(a)/sp,'end':float(b)/sp})
    json.dump({'words':w},open(d+'/assets/words_fast.json','w'))
    subprocess.run(['curl','-s','-o',d+'/assets/vo.mp3',url],check=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',d+'/assets/vo.mp3','-filter:a',f'atempo={sp}','-ar','48000',d+'/assets/vo_fast.wav'],check=True)
    print(d, len(w), ' '.join(f"{x['i']}:{x['text']}" for x in w))
