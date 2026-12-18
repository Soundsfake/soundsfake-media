import subprocess,sys
from PIL import Image
# usage: strip2.py out.jpg clip1 clip2 ...  (rows = clips, 12 frames at 0.5s)
fs=sys.argv[2:]; W,H=120,213
S=Image.new('RGB',(W*12,H*len(fs)))
for r,f in enumerate(fs):
    for k in range(12):
        t=k*0.5
        subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(t),'-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','/tmp/s.png'],check=True)
        S.paste(Image.open('/tmp/s.png').convert('RGB'),(k*W,r*H))
S.save(sys.argv[1],quality=80)
