"""Make a platform variant of a cycle-5 episode with one extra spoken line at the end.
usage: python3 ext.py ep43 ig43 'SEND THIS TO SOMEONE' GRN
"""
import json, os, shutil, subprocess, sys, types
base, line, pill, col = sys.argv[1:5]
tail = sys.argv[5] if len(sys.argv) > 5 else None
SP = 1.1
new = f'{base}_{line[:2]}'
os.makedirs(new + '/assets', exist_ok=True)
for f in os.listdir(base + '/assets'):
    if f not in ('vo_fast.wav', 'words_fast.json'):
        dst = f'{new}/assets/{f}'
        if not os.path.exists(dst): os.symlink(os.path.abspath(f'{base}/assets/{f}'), dst)
# audio: original fast VO + 0.3 s gap + line at x1.1
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'lines/assets/{line}.mp3','-filter:a',f'atempo={SP}','-ar','48000','-ac','2',f'/tmp/{line}_fast.wav'],check=True)
dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{base}/assets/vo_fast.wav']))
gap = 0.3
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{base}/assets/vo_fast.wav','-i',f'/tmp/{line}_fast.wav','-filter_complex',
  f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=pad_dur={gap}[a];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[b];[a][b]concat=n=2:v=0:a=1',
  f'{new}/assets/vo_fast.wav'],check=True)
W = json.load(open(f'{base}/assets/words_fast.json'))['words']
n0 = len(W)
off = dur + gap
L = [w for w in json.load(open(f'lines/assets/{line}.mp3.words.json'))['words'] if w.get('type','word') == 'word']
for k, w in enumerate(L):
    W.append({'i': n0 + k, 'text': w['text'], 'start': off + w['start']/SP, 'end': off + w['end']/SP})
json.dump({'words': W}, open(f'{new}/assets/words_fast.json','w'))
# capture the original cfg
import gen
cap = {}
real = gen.build
gen.build = lambda cfg: cap.update(cfg)
sys.modules['gen'] = gen
exec(open(f'b_{base}.py').read(), {'__name__': 'x'})
cfg = cap
cfg['dir'] = new
cfg['out'] = f'{new}_v1.mp4'
if tail:
    shutil.copy(tail, f'{new}/assets/tail.png')
cfg['shots'] = cfg['shots'] + [dict(w=n0, still='tail.png' if tail else 'i1e.png', s0=1.15, s1=1.3, c0=(0.5,0.45), c1=(0.5,0.42), punch=True)]
cfg['pills'] = cfg['pills'] + [(n0, pill, col)]
print('extra words from', n0, [w['text'] for w in W[n0:]])
real(cfg)
