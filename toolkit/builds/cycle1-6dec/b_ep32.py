from gen import build
build(dict(dir='ep32', out='ep32_v1.mp4', ep=32,
  keep_before={13:0.18, 32:0.14, 44:0.2, 51:0.15, 53:0.1},
  shots=[dict(w=0, clip='v1.mp4', **{'in':3.0,'out':6.0}, z0=1.2, z1=1.35, punch=False),
         dict(w=13, clip='v2.mp4', **{'in':0.0,'out':6.0}, z0=1.05, z1=1.2),
         dict(w=32, clip='v2.mp4', **{'in':3.6,'out':6.0}, z0=1.3, z1=1.5),
         dict(w=44, clip='v1.mp4', **{'in':0.0,'out':6.0}, z0=1.1, z1=1.3)],
  pills=[(0,'HIDING IN A BUMP','RED'),(13,'IT CURLS BACK IN','BLK'),(25,'AND KEEPS GROWING','RED'),(32,'WALLED OFF LIKE A SPLINTER','YEL'),
         (44,'THEN... PULL','RED'),(51,'AND PULL','RED'),(53,'IT KEEPS COMING','GRN')],
  emph={'bump','hair','long.','curls','growing...','sideways,','splinter,','swells.','pulls.','keeps','coming.'},
  glue={('this','long.'),('your','skin,'),('the','surface.'),('a','splinter,'),('the','tip...'),('keeps','coming.')},
  sfx=[('sfx_squirm.mp3',('w',46,0.3),-16)],
  card=('NHS · American Academy of Dermatology',"RECONSTRUCTION · don't dig at it yourself",'REAL CONDITION'), card_w=44,
  follow='FOLLOW FOR EPISODE 33', follow_w=53))
