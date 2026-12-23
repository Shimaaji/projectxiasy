"""Rebuild Gu Anya J from the adjacent I library and H / I script folders, in a new directory."""
from pathlib import Path
import argparse,shutil,subprocess,os,sys,hashlib,json
from catalog_j import KEYS,namefile
HERE=Path(__file__).resolve().parent
DATA=HERE/'数据'
EXPECTED='26eccdf605e0f69b26f49a14ceef25d822d397909f6a51eb3bb8d6707b0e4a8e'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 args=argparse.ArgumentParser(description=__doc__)
 args.add_argument('--out',required=True,type=Path)
 args.add_argument('--blender',default=shutil.which('blender'))
 args.add_argument('--i',type=Path,default=HERE.parent.parent/'I_步行跑步与急停转身')
 args.add_argument('--h',type=Path,default=HERE.parent.parent/'H_绑定与原画姿势')
 args.add_argument('--resample',action='store_true',help='Solve the motion and contact envelopes anew')
 args.add_argument('--check',action='store_true',help='Check each saved file in a separate process')
 args.add_argument('--scan',type=int,choices=[1,2,4,8,16],help='Subdivisions per frame for all 5 new clips')
 args.add_argument('--measure',action='store_true',help='Evaluate skirt widths before and after correction')
 p=args.parse_args()
 I=p.i.resolve();H=p.h.resolve();root=p.out.resolve();src=I/'顾安涯_I_动作库_A-Pose.blend'
 if not p.blender or not Path(p.blender).is_file():args.error('请指定 Blender 5.3 的可执行文件。')
 if not src.is_file()or sha(src)!=EXPECTED:args.error('I 动作库与本次修整的输入不符。')
 if not (H/'制作记录/animate_h.py').exists()or not(I/'制作记录/assemble_i.py').exists():args.error('需要 H 和 I 的制作脚本。')
 if any(root.is_relative_to(d)for d in (H,I,HERE.parent)):args.error('请在版本目录外选择新的输出目录。')
 if root.exists()and(not root.is_dir()or any(root.iterdir())):args.error('请使用新建或空的输出目录。')
 tmp=root/'scan';tmp.mkdir(exist_ok=False,parents=True)
 dst=root/'成果';dst.mkdir()
 BL=Path(p.blender).resolve()
 env=dict(os.environ,GU_RELEASE=str(dst),GU_SCRIPT=str(HERE),GUA_WORK=str(root),GU_H=str(H),GU_I=str(I),GU_PY=sys.executable,
  GU_SOURCE=str(I.parent.parent),GU_PREV=str(I.parent/'G_瞳色与校服细修_A-Pose'),NUMBA_CACHE_DIR=str(tmp/'numba'),
  PYTHONPATH=os.pathsep.join([str(HERE),str(I/'制作记录'),str(H/'制作记录')]),PYTHONDONTWRITEBYTECODE='1',
  PYTHONUTF8='1',PYTHONIOENCODING='utf-8',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='4')
 for k in ('GU_H_WORK','GU_I_WORK','NO_DIST','SOLE_ONLY','RESTORED'):env.pop(k,None)
 def run(*cmd):subprocess.run(list(map(str,cmd)),cwd=root,env=env,check=True)
 def blender(file,script,*options):
  run(BL,'-b','--factory-startup','--disable-autoexec','-noaudio','--python-exit-code','5',file,'-P',HERE/(script+'.py'),'--',*options)
 if p.resample:
  for item in ['rig.json','soles.npz']:shutil.copyfile(I/'制作记录/数据'/item,tmp/item)
  shutil.copyfile(DATA/'weights.npz',tmp/'weights.npz')
  run(sys.executable,'-B',HERE/'sample_j.py',*KEYS)
  import numpy as np
  errors={}
  for k in KEYS:
   fn='scene_'+k+'.npz'
   errors[k]={}
   with np.load(DATA/fn)as a,np.load(tmp/fn)as b:
    assert set(a.files)==set(b.files)
    for field in a.files:
     x,y=a[field],b[field]
     assert x.shape==y.shape
     if x.dtype.kind=='f':
      e=float(np.max(abs(x-y)));errors[k][field]=e;assert e<1.e-7,(k,field,e)
     else:assert np.array_equal(x,y),(k,field)
  (tmp/'resample.json').write_text(json.dumps(errors,indent=1),'utf-8')
 else:
  for k in KEYS:
   fn='scene_'+k+'.npz';shutil.copyfile(DATA/fn,tmp/fn)
 blender(src,'build_j_b','library')
 blender(tmp/'library.blend','publish_j_b')
 for i,k in enumerate(['rest',*KEYS,'run']):
  candidate=dst/namefile(k)
  assert candidate.is_file()
  if p.check:blender(candidate,'portable_j_b',tmp/('proof_'+k+'.json'),k if k in ['run','rest']else f'{i:02}')
  if p.scan and k in KEYS:
   blender(candidate,'inspect_j_b','accepted',p.scan,'saved',k)
   records=json.loads((tmp/('accepted_'+k+'.json')).read_text('utf-8'))
   print(k,len(records),'samples,',sum(bool(t['hits'])for t in records),'with intersections',flush=True)
 if p.measure:
  blender(src,'base_b','source','inspect')
  blender(dst/namefile('rest'),'switch_b','run',*KEYS)
  run(sys.executable,'-B',HERE/'measure_j.py')
 print('Output',dst,flush=True)
if __name__=='__main__':main()