from pathlib import Path
import bpy,pickle,sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene_gu import *
import scene_gu
# Load a separate mesh pickle into the assembly only for the preview scene.
loader=pickle.load
def candidate(fd):
 if str(fd.name).endswith('final.pkl'):
  with open(TMP/'study.pkl','rb') as fp:return loader(fp)
 return loader(fd)
scene_gu.pickle.load=candidate
build(TEMP/'study.blend')
