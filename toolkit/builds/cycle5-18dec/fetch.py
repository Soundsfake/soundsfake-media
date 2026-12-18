import json,sys,subprocess
M={'gSXAMQEpp2brTjm4BpGt':'yt43/assets/v1.mp4','bz6Zf0n5wMxWzGBEmSMR':'yt43/assets/v2.mp4','ymWDzBHBuyhUSSw6B1BO':'yt43/assets/v3.mp4','Wz7uOrSM1WkA8voQv9q1':'ytmusic.mp3',
'jtaXT7sIORDy4IETKXo4':'yt44/assets/v1.mp4','af1WsVykJHAaW6LGUALo':'yt44/assets/v2.mp4','FNHcR3nRTLFvqCIH47lQ':'yt44/assets/v3.mp4',
'FFnSvtRlvOBkzpAO0C5h':'yt45/assets/v1.mp4','LUW00q6Nw7KTsqTMWwGP':'yt45/assets/v2.mp4','6Rm098wOXuswY22HjxmZ':'yt45/assets/v3.mp4',
'Me7YxIYSfJTWyxXSmrRc':'ep43/assets/v2.mp4','olG6wMQOEqC63OISChaA':'ep43/assets/v3.mp4','Pvrb9HQhsLRh9t3pOAHd':'ep43/assets/i1e.png',
'rHY6zbDMKG9Vq8kdQwj7':'ep44/assets/v2.mp4','jvmbIasdcc1mmHgYKriK':'ep44/assets/v3.mp4','Kriy6tvaDbxMHBEQ6Tud':'ep44/assets/v1.mp4',
'iG7jh71eETSgKlDRfyKK':'ep45/assets/v1.mp4','YVoMcEDL9EuwOnPFiGVN':'ep45/assets/v2.mp4','srFqioHQUCV2AOykyMjF':'ep45/assets/v3.mp4'}
for f in sys.argv[1:]:
    d=json.load(open(f))
    for g in d.get('generations',[]):
        out=M.get(g['id'],'?'+g['id'])
        if g['status']=='completed' and g.get('content_url'):
            subprocess.run(['curl','-s','-o',out,g['content_url']]); print(out,'OK')
        else: print(out,g['status'],g.get('error_message','')[:80])
