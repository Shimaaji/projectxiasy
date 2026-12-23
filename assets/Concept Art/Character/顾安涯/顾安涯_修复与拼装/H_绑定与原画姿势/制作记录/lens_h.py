"""Saved character rendering. All views are physical cameras observing the current Blender scene."""
import sys,bpy,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from delivery_h import *
from animate_h import *
from still_h import tests
# Targets in millimetres and heights at the target plane. Positive azimuth looks from the character's left.
shots={
 'AP':((1620,2880),((0,0,824),1764)),
 'APs':((1344,2480),((0.,-4.,824),1756,90,0)),
 'APb':((1464,2600),((0.,-4.,824),1756,180,0)),
 'APw':((1428,2560),((0.,0.,824),1756,-31.,2.)),
 'portrait':((1728,2160),((0.,-12,1486),363,0.,2.2,0.,2670)),
 'beauty':((1600,1880),((0.,-36.,1472),403,2.3,2.2,0.,3340)),
 'hand':((1560,1740),((8.,-53.,1388),344,-33.,3.3,0.,3060)),
 'straight':((1424,1680),((0.,-16.,1505),319)),
 'face30':((1480,1650),((0.,-29.,1498),334,36,3)),
 'faceN':((1480,1650),((0.,-29.,1498),334,-36,3)),
 'eyes':((1810,893),((0,-73.,1486),81.2)),
 'lip':((1560,764),((.2,-73.,1424.),43.2,1.,2.)),
 'main':((2160,3840),((0,0,827),1748,2.7,5.86,0,5880)),
 'art':((1580,1830),((5,-30,1308),761,2.7,2.15,0,4380)),
 'p1':((1215,2160),((0.,0.,825),1754,0.,0.)),
 'p2':((1215,2160),((0.,0.,825),1754,54.,0.)),
 'p3':((1215,2160),((0.,0.,825),1754,90.,0.)),
 'p4':((1215,2160),((0.,0.,825),1754,180.,0.)),
 'p5':((1215,2160),((0.,0.,825),1754,-57.,0.)),
 'p6':((1215,2160),((0.,0.,825),1754,-90.,0.)),
 'angle':((1140,1320),((9.,-48.,1455.),458.,-36.,4.,0.,3520)),
 'other':((1140,1320),((9.,-48.,1455.),458.,36.,4.,0.,3520)),
 'act':((1080,1920),((0.,0.,827.),1756.,2.7,5.86,0,5880)),
 'glance':((1200,1500),((6.,-36.,1398.),571.,2.7,2.15,0.,4410)),
 'step':((960,1664),((0.,-6.,820),1752.,0.,4.35,0.,6000.)),
 'retour':((960,1664),((0.,-6.,820),1752.,180.,3.45,0.,6350.)),
 'silk':((1040,1080),((0.,53.,974.),795.,155.,.4,0.,4620.)),
 'hair':((1150,1620),((0.,40.,1180.),1036.,180.,0.)),
 'side':((1260,1660),((37.,-42.,1264.),855.,77.,1.,0.,4520.)),
 'shoes':((1320,933),((0.,-10.,192.),452.,5.,7.,0.,4820.))}
def dir_for(kind,key,off):return TMP/'renders'/kind/(key+('_off' if off else ''))
def scene_entry():
 return next(k for k,path in POSES.items()if path.name==Path(bpy.data.filepath).name)
def prepare_camera():
 c=s.camera.copy();c.data=c.data.copy();s.collection.objects.link(c)
 s.camera=c;c.hide_set(False);c.hide_render=False
 return c
def render(k,items,quality=8):
 r=ob[RIG];cam=prepare_camera()
 ready(quality,gpu=True)
 s.cycles.use_denoising=False
 s.render.dither_intensity=.42
 s.cycles.use_adaptive_sampling=False
 for rec in items:
  key,which,*opts=rec.split(':')
  dim,angle=shots[key]
  if which=='all':frames=range(1,s.frame_end+1)
  elif '-' in which:
   lo,hi=map(int,which.split('-'));frames=range(lo,hi+1)
  else:frames=[int(x)for x in which.split(',')]
  off='off'in opts;folder=dir_for(k,key,off)
  for power in dict.fromkeys(AREAS.values()):r[power]=0. if off else 1.
  r.update_tag()
  for f in frames:
   dest=folder/f'{f:04d}.png'
   if 'use'in opts and dest.exists():continue
   for val in opts:
    if '='in val:
     prop,number=val.split('=')
     if prop in r:r[prop]=float(number);r.update_tag()
     elif prop in s:s[prop]=float(number);s.update_tag()
   frame(f)
   shoot(dest,dim,angle)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 render(scene_entry(),args[1:],int(args[0]))
