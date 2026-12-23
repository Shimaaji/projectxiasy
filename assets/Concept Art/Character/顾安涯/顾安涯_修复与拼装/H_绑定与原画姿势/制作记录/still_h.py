import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_h import *
from look_h import tests
tests['hero']=((1026,1824),((0,0,827),1748,2.7,5.86,0,5880))
tests['card']=((1140,1410),((7,-28,1314),733,2.7,2.15,0,4380))
tests['angle']=((924,1122),((11,-70,1460),438,-32,4,0,3240))
tests['other']=((924,1122),((11,-70,1460),438,32,4,0,3240))
def still(args):
 z=readj(archive);r=ob[RIG]
 label,what,config,n=args[:4]
 if what=='pose':pose(r,z['pose'])
 elif what=='A':pose(r,None)
 else:frame(float(what))
 for option in args[4:]:
  if option=='off':
   for k in z['weights']:
    for m in ob[k].modifiers:
     if m.type=='NODES':m.show_render=False
  elif '='in option:
   k,f=option.split('=');s[k]=float(f);s.update_tag()
 ready(int(n),gpu=True)
 for k in config.split(','):shoot(TMP/f'{label}_{k}.png',*tests[k])
if __name__=='__main__':still(sys.argv[sys.argv.index('--')+1:])
