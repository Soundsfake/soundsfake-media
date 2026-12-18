import json,sys,subprocess
# usage: grab.py status.json id=path ...
d=json.load(open(sys.argv[1]))
M=dict(a.split('=',1) for a in sys.argv[2:])
links={l['generation_id']:l['download_url'] for l in d.get('generation_links',[])}
words={m['generation_id']:m.get('words') for m in d.get('media',[])}
st={g['id']:g['status'] for g in d.get('generations',[])}
for gid,out in M.items():
    if gid in links:
        subprocess.run(['curl','-s','-L','-o',out,links[gid]],check=True)
        if words.get(gid): json.dump({'words':words[gid]},open(out+'.words.json','w'))
        print('OK',out)
    else: print('MISSING',gid,st.get(gid))
