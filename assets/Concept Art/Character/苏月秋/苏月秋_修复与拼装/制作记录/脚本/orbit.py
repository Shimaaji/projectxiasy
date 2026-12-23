from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).parent))
from shoot import *
ORBIT=os.environ.get('SYQ_ORBIT','orbit')
def orbit(indices):
    (D/ORBIT).mkdir(exist_ok=True)
    for name,scene,w,h,sz,ctr,aa,el in [
       ('full',2, .9792,1.71,1670,(0,0,.804),0,0),
       ('face',2, .472,.516,1375,(.001,-.011,1.374),0,3),
       ('bag',3, 1.118,1.281,1340,(0,.133,1.064),152,4)]:
        for frame in indices:
            tag=ORBIT+'/'+name+str(frame).zfill(3)
            if (D/(tag+'.png')).exists():continue
            shoot(tag,scene,frame+aa,el,ctr,w,h,sz,16,True)
if __name__=='__main__':
    orbit([0,37,90,145,181,234,271,319]+list(range(360)))
