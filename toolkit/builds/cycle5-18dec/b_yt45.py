from gen import build
build(dict(style='yt', music='/home/claude/remake/shared/music/D_curious_doc_n.mp3', dir='yt45', out='yt45_v1.mp4', ep=None,
  shots=[dict(w=0, clip='v1.mp4', **{'in':0.0,'out':3.0}, z0=1.0, z1=1.08, punch=False),
         dict(w=8, clip='v1.mp4', **{'in':3.0,'out':6.0}, z0=1.15, z1=1.25),
         dict(w=13, still='i1.png', s0=1.05, s1=1.3, c0=(0.5,0.5), c1=(0.5,0.55)),
         dict(w=21, clip='v2.mp4', **{'in':0.0,'out':1.8}, z0=1.1, z1=1.2),
         dict(w=24, still='i2.png', s0=1.15, s1=1.3, c0=(0.4,0.5), c1=(0.45,0.5)),
         dict(w=26, clip='v3.mp4', **{'in':0.0,'out':2.5}, z0=1.0, z1=1.1),
         dict(w=36, clip='v3.mp4', **{'in':2.5,'out':4.5}, z0=1.15, z1=1.25),
         dict(w=43, clip='v3.mp4', **{'in':4.0,'out':6.0}, z0=1.05, z1=1.1)],
  pills=[(0,'HOW SEA OTTERS SLEEP','BLK'),(13,'A KELP SEATBELT','BLK'),(21,'HOLDING PAWS','BLK'),(26,'AN ARMPIT POCKET','BLK'),(36,'A FAVOURITE ROCK','BLK')],
  emph={'kelp,','seatbelt.','paw.','pocket','rock,'},
  card=('Monterey Bay Aquarium · IFAW · Discover','RECONSTRUCTION · AI visuals, real behaviour','REAL ANIMALS'), card_w=36,
  follow='FOLLOW FOR MORE WEIRD ANIMALS', follow_w=43))
