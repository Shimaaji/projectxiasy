import os,sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animate_h import *
from still_h import tests
def render_test(args):
 z=readj(archive);r=ob[RIG]
 ready(int(args[0]),gpu=True)
 tests['start']=((845,938),((22,-54,1473),368,0,2.,0,3220))
 tests['motion']=((810,1440),((0,-8,820),1742,0,4.35,0,6000))
 for unit in args[1:]:
  clip,nums,which=unit.split('_')
  if clip=='A':rest(r,z)
  elif clip=='P':rest(r,z,True)
  else:action(r,z,int(clip))
  for num in nums.split(','):
   frame(float(num));dg=bpy.context.evaluated_depsgraph_get()
   print('blink actual',num,r['轻眨眼'],ob[HEAD].data.shape_keys.key_blocks[1].value,'teeth',r['微露齿'],ob[LIP].data.shape_keys.key_blocks[1].value)
   for k in which.split(','):
    shoot(TMP/f'ck{clip}_{num}_{k}.png',*tests[k])
if __name__=='__main__':render_test(sys.argv[sys.argv.index('--')+1:])