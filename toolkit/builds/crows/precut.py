import subprocess, json, sys
D='/mnt/user-data/uploads/Downloads/sf_crow_'
G='eq=contrast=1.15:saturation=0.72:brightness=-0.03,vignette=PI/5'
specs={ # name: (id, in, out, cx, hfrac, top)
 'A1':('289129',25.8,31.5,0.42,1.0,0.0),
 'A2':('72582',14.0,20.0,0.40,1.0,0.0),
 'B':('128853',8.0,13.5,0.45,1.0,0.0),
 'C':('189421',0.0,8.0,0.55,1.0,0.0),
 'D':('27278',0.0,5.5,0.58,0.5,0.0),
 'E1':('21944',0.0,6.0,0.50,1.0,0.0),
 'E2':('138891',2.0,10.0,0.50,1.0,0.0),
 'F':('128853',0.0,7.5,0.35,1.0,0.0),
 'G':('161884',0.0,7.0,0.38,1.0,0.0),
 'H':('135783',0.0,6.0,0.38,1.0,0.0),
 'I':('149575',1.0,7.0,0.60,0.6,0.0),
 'J':('182946',2.0,10.0,0.52,1.0,0.0),
 'K':('135785',0.0,7.0,0.50,1.0,0.0),
 'E3':('138891',20.0,28.0,0.30,1.0,0.0),
 'L':('289129',30.0,37.5,0.42,1.0,0.0),
}
only=sys.argv[1:]
for n,(i,a,b,cx,hf,top) in specs.items():
    if only and n not in only: continue
    f=D+i+'.mp4'
    W,H=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split(','))
    ch=int(H*hf)//2*2; cw=int(ch*9/16)//2*2
    x=max(0,min(W-cw,int(W*cx-cw/2))); y=int(H*top)
    g=G+(',eq=saturation=0.5' if n=='H' else '')+(',eq=brightness=-0.05' if n in('L','A2') else '')
    vf=f'crop={cw}:{ch}:{x}:{y},scale=1080:1920:flags=lanczos,fps=30,{g}'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',f,'-vf',vf,'-an','-c:v','libx264','-crf','16','-preset','veryfast',f'cuts/{n}.mp4'],check=True)
    print(n,cw,ch,x)
