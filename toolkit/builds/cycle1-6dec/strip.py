import subprocess, sys
from PIL import Image
out=sys.argv[1]; vids=sys.argv[2:]
ts=[0,0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0,4.5,5.0,5.8]
rows=[]
for v in vids:
    fr=[]
    for t in ts:
        p=f'/tmp/_f.png'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',v,'-frames:v','1','-vf','scale=120:213',p])
        fr.append(Image.open(p).copy())
    rows.append(fr)
c=Image.new('RGB',(120*len(ts),213*len(rows)))
for r,fr in enumerate(rows):
    for i,im in enumerate(fr): c.paste(im,(i*120,r*213))
c.save(out,quality=80)
