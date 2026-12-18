from gen import build
build(dict(style='yt', music='/home/claude/remake/shared/music/D_curious_doc_n.mp3', dir='yt43', out='yt43_v1.mp4', ep=None,
  shots=[dict(w=0, clip='v1.mp4', **{'in':0.0,'out':3.2}, z0=1.0, z1=1.08, punch=False),
         dict(w=6, clip='v1.mp4', **{'in':3.2,'out':6.0}, z0=1.15, z1=1.3),
         dict(w=16, clip='v2.mp4', **{'in':0.0,'out':2.8}, z0=1.0, z1=1.08),
         dict(w=22, still='i3.png', s0=1.2, s1=1.05),
         dict(w=26, clip='v2.mp4', **{'in':0.6,'out':2.8}, z0=1.3, z1=1.4),
         dict(w=35, clip='v3.mp4', **{'in':0.0,'out':4.6}, z0=1.0, z1=1.12),
         dict(w=44, still='i1.png', s0=1.1, s1=1.35, c0=(0.5,0.45), c1=(0.5,0.42))],
  pills=[(0,'SYDNEY 2000 · PARALYMPICS','BLK'),(6,'10 OF 12 HAD NO DISABILITY','BLK'),(26,'WON BY 15+ EVERY GAME','BLK'),(35,'ONE WAS A JOURNALIST','BLK'),(44,'GOLD STRIPPED','BLK')],
  emph={'gold','Ten','twelve','no','disability','fifteen','undercover','journalist.','banned'},
  card=('NBC Sports · Irish Times · Sports Illustrated (2000)','RECONSTRUCTION · AI visuals, real story','TRUE STORY'), card_w=44,
  follow='FOLLOW FOR MORE TRUE STORIES', follow_w=50))
