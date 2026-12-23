"""Gu Anya I. Rebuild in a NEW, empty output directory. No changes to G, H or I.
Run using a normal Python interpreter, not Blender's text editor.
"""
import os,sys,argparse,shutil,subprocess,hashlib,json
from pathlib import Path
from catalog_i import KEYS,AP,namefile
HERE=Path(__file__).resolve().parent
DATA=HERE/'数据'
HREF='473df97be031913f6a5a8a286478edc89bc39e618a3a1807603c9dfef71bf120'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--blender',default=shutil.which('blender'))
 ap.add_argument('--h',type=Path,default=HERE.parent.parent/'H_绑定与原画姿势')
 ap.add_argument('--out',required=True,type=Path)
 ap.add_argument('--resample',action='store_true',help='Regenerate body, contact guide and gait samples with external Python')
 ap.add_argument('--check',action='store_true',help='Validate all six .blend files in separate Blender processes')
 ap.add_argument('--scan',type=int,choices=[1,2,4,8,16],help='Full-body triangle intersections at this many subdivisions per frame')
 args=ap.parse_args()
 src=args.h.resolve();infile=src/'顾安涯_H_绑定母版_A-Pose.blend'
 if not args.blender or not Path(args.blender).is_file():ap.error('请指定 Blender 可执行文件。')
 if (not infile.is_file() or sha(infile)!=HREF or not (src/'制作记录'/'animate_h.py').exists()):ap.error('H 绑定母版或制作脚本与本次版本不匹配。')
 root=args.out.resolve()
 if any(root.is_relative_to(d) for d in (src,HERE.parent,src.parent/'G_瞳色与校服细修_A-Pose')):ap.error('请在 G、H、I 版本目录以外选空目录。')
 if root.exists() and (not root.is_dir() or any(root.iterdir())):ap.error('输出目录必须为空。')
 tmp=root/'scan';tmp.mkdir(exist_ok=False,parents=True);dst=root/'成果'
 env=dict(os.environ,GU_RELEASE=str(dst),GU_SCRIPT=str(HERE),GUA_WORK=str(root),GU_H=str(src),GU_SOURCE=str(src.parent.parent),
          GU_PREV=str(src.parent/'G_瞳色与校服细修_A-Pose'),GU_PY=sys.executable,NUMBA_CACHE_DIR=str(tmp/'numba'),
          PYTHONPATH=os.pathsep.join([str(HERE),str(src/'制作记录')]),PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONIOENCODING='utf-8',
          OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='4')
 for k in ('NO_DIST','SOLE_ONLY','RESTORED'):env.pop(k,None)
 def run(*cmd):subprocess.run(list(map(str,cmd)),cwd=root,env=env,check=True)
 def blender(file,script,*args):
  run(args0,'-b','--factory-startup','--disable-autoexec','-noaudio','--python-exit-code','5',file,'-P',HERE/(script+'.py'),'--',*args)
 args0=Path(args.blender).resolve()
 for item in ('knee.npz','rig.json','soles.npz','heels.npz'):shutil.copyfile(DATA/item,tmp/item)
 if args.resample:
  run(sys.executable,'-B',HERE/'sample_i.py',*KEYS)
  import numpy as np
  diff={}
  for k in KEYS:
   f='scene_'+k+'.npz';row={}
   with np.load(DATA/f)as a,np.load(tmp/f)as b:
    assert set(a.files)==set(b.files)
    for key in a.files:
     v,w=a[key],b[key]
     assert v.shape==w.shape
     if v.dtype.kind=='f':row[key]=float(abs(v-w).max())
     else:assert np.array_equal(v,w),(k,key)
   diff[k]=row
  (tmp/'resample.json').write_text(json.dumps(diff,indent=1),'utf-8')
 else:
  for k in KEYS:
   f='scene_'+k+'.npz';shutil.copyfile(DATA/f,tmp/f)
 blender(infile,'assemble_i')
 blender(tmp/'test.blend','package_b')
 for i,k in enumerate(['rest',*KEYS]):
  p=dst/namefile(k)
  assert p.exists()
  if args.check:blender(p,'portable_b',tmp/f'proof_{k}.json',f'{i:02d}'if i else 'rest')
  if args.scan:blender(p,'scan_b','all',args.scan,'saved',k)
 if args.scan:
  issues={k:sum(bool(t['hits'])for t in json.loads((tmp/('all_'+k+'.json')).read_text('utf-8'))) for k in ['rest',*KEYS]}
  print('Samples with intersections',issues,flush=True)
 if sha(infile)!=HREF:raise RuntimeError('Source changed')
 print(dst,flush=True)
if __name__=='__main__':main()
