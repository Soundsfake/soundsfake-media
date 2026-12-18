import json,subprocess,sys
d,sp=sys.argv[1],float(sys.argv[2])
W=[w for w in json.load(open(f'{d}/assets/vo.mp3.words.json'))['words'] if w.get('type','word')=='word']
w=[{'i':i,'text':x['text'],'start':x['start']/sp,'end':x['end']/sp} for i,x in enumerate(W)]
json.dump({'words':w},open(f'{d}/assets/words_fast.json','w'))
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{d}/assets/vo.mp3','-filter:a',f'atempo={sp}','-ar','48000',f'{d}/assets/vo_fast.wav'],check=True)
print(d,len(w),round(w[-1]['end'],1),' '.join(f"{x['i']}:{x['text']}" for x in w))
