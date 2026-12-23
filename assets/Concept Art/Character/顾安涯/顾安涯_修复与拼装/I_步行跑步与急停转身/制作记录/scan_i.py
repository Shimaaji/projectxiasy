"""Read evaluated loop triangles directly from Blender. All triangles are checked on every sample."""
from pathlib import Path
import sys,os,struct,json,time,math
WI=Path(__file__).resolve().parent
H=Path(os.environ.get('GU_H',WI.parent.parent/'H_绑定与原画姿势'))
sys.path[:0]=[str(WI),str(H/'制作记录')]
from mesh_scan import once
from clear_i import Pairs
import numpy as np
def worker(dest):
 stem=dest.name.split('__job')[0]
 cfg=json.loads((dest.parent/(stem+'.cfg')).read_text('utf-8'))
 nv,nf=cfg['nv'],cfg['nf']
 starts=np.array([k[0] for k in cfg['ranges'].values()])
 rest=np.load(dest.parent/(stem+'.npy'))
 pairs=Pairs(rest,starts)
 nocs=cfg.get('dist',True)
 fp=sys.stdin.buffer
 with dest.open('w',encoding='utf-8')as out:
  while True:
   line=fp.read(8)
   if not line:break
   t=struct.unpack('d',line)[0]
   V=np.frombuffer(fp.read(nv*12),dtype=np.float32).reshape(nv,3)*1000.
   T=np.frombuffer(fp.read(nf*12),dtype=np.int32).reshape(nf,3)
   if not np.isfinite(V).all():raise ArithmeticError(t)
   issues=once(V,T,starts,list(range(len(starts))))
   gaps=pairs.check(V,T)if nocs else []
   row=dict(t=t,hits=issues,pairs=gaps)
   out.write(json.dumps(row,ensure_ascii=False)+'\n');out.flush()
if __name__=='__main__':worker(Path(sys.argv[1]))
