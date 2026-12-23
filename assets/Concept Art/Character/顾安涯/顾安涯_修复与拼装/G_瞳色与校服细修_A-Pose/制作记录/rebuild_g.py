"""Build in a fresh, user-selected directory. Never save over a source Blend or over the distributed project."""
from pathlib import Path
import argparse,hashlib,os,sys,subprocess,shutil,json,tempfile,time
HERE=Path(__file__).resolve().parent
DIST=HERE.parent
PROG=Path('D:/Program Files/Blender Foundation/Blender 5.3/blender.exe')
FNAME='顾安涯_F_校服_A-Pose.blend'
GNAME='顾安涯_G_校服_A-Pose.blend'
F_SHA='057235d4c7f97ee525c3792b33c44e21a6ee4e7becd3ca3439e6379905b345cd'
PREREQ=('00_输入指纹.json','01_夏拾言鞋袜尺寸.json','E_发束索引.json','服装与手部绘制坐标.npz','F_选区.npz')
ARR=('buttons','details','feet','hands','lips','pleats','suit')
def sha(p):
 with p.open('rb')as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def rebuild():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('new_folder',type=Path,help='Directory that does not yet exist')
 ap.add_argument('--blender',type=Path,default=PROG)
 ap.add_argument('--source',type=Path,default=DIST.parent.parent,help='Character folder containing F and source archives')
 ap.add_argument('--regenerate',action='store_true',help='Recompute the numerical stages. Otherwise read the supplied plain NPZ arrays and G textures.')
 ap.add_argument('--pictures',action='store_true',help='Also generate PNG proofs, relighting checks, 6 x 72 rotations and the static HTML')
 args=ap.parse_args()
 dest=args.new_folder.resolve();gu=args.source.resolve()
 F=gu/'顾安涯_修复与拼装'/'F_发流与层次_A-Pose'
 orig=F/FNAME
 master=dest/GNAME
 if dest.exists() or dest.is_relative_to(DIST) or dest.is_relative_to(F):ap.error('Choose a NEW path outside the source editions.')
 if not args.blender.is_file():ap.error('Use --blender with a Blender executable.')
 if not orig.is_file() or sha(orig)!=F_SHA:ap.error('Expected original F A-Pose, SHA256 '+F_SHA)
 if not args.regenerate and not (HERE/'构建数据').is_dir():ap.error('Use --regenerate, or restore the complete 构建数据 folder.')
 dest.mkdir(parents=True)
 work=dest/'制作记录';tx=dest/'贴图';pic=dest/'对照'
 for f in [work,tx,pic]:f.mkdir()
 for p in HERE.iterdir():
  if p.is_file() and (p.suffix in ['.py','.css','.html'] or p.name in PREREQ or p.name in ('查看页.js','分束视图.js','requirements.txt','复建说明.md')):shutil.copy2(p,work/p.name)
 shutil.copy2(F/'顾安涯_F_发束引导.hairmesh',dest/'顾安涯_G_发束引导.hairmesh')
 if args.pictures and (DIST/'00_使用说明.md').is_file():shutil.copy2(DIST/'00_使用说明.md',dest)
 if args.pictures:shutil.copytree(DIST/'对照'/'原画参考',pic/'原画参考')
 else:
  (pic/'原画参考').mkdir()
  p=DIST/'对照'/'原画参考'/'顾安涯_全身A-Pose_正面.png'
  shutil.copy2(p,pic/'原画参考'/p.name)
 now=time.perf_counter()
 with tempfile.TemporaryDirectory(prefix='GuG_build_',ignore_cleanup_errors=True) as location:
  scratch=Path(location)
  temp=scratch/'scan';temp.mkdir()
  (scratch/'render').mkdir()
  env=dict(os.environ,GU_SOURCE=str(gu),GU_F=str(F),GUA_WORK=str(scratch),PYTHONUTF8='1',PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1',NUMBA_CACHE_DIR=str(scratch/'codecache'),OMP_NUM_THREADS='6',OPENBLAS_NUM_THREADS='4',MKL_NUM_THREADS='4',NUMBA_NUM_THREADS='6')
  def run(a):
   print('+',round(time.perf_counter()-now,1),' '.join(str(x) for x in a[1:]),flush=True)
   subprocess.run([str(o) for o in a],cwd=work,env=env,check=True)
  def blender(src,prog,*args):
   run([args_path,'-b','--factory-startup','--disable-autoexec','-noaudio','--python-exit-code','5',src,'-P',work/(prog+'.py'),'--',*args])
  def py(prog,*args):
   run([sys.executable,work/(prog+'.py'),*args])
  args_path=args.blender.resolve()
  blender(orig,'extract_source','readF')
  if args.regenerate:
   for k in 'ACIJLMN':
    f=next((F/'贴图').glob(k+'_*.png'));shutil.copy2(f,tx/f.name)
   for cmd in ('hair_g 4096','iris_g','shoe_uv','shadefields_g 384','foot_material 4096','drape_g','fabric_g','insignia_g','yarn_g','hem_g','skirt_dye_g','palm_g','sleeve_g','smile_g 0'):
    py(*cmd.split())
  else:
   for name in ARR:
    f=HERE/'构建数据'/(name+'.npz');shutil.copy2(f,temp/f.name)
   for f in (DIST/'贴图').glob('*.png'):shutil.copy2(f,tx/f.name)
  assert len(list(tx.glob('*.png')))==17
  blender(orig,'master_g')
  blender(master,'extract_source','readG')
  blender(master,'verify_g');blender(master,'groups_g')
  for k in ['after_g','inspect_g','export_view_g']:py(k)
  if (work/'signature_g.py').is_file():
   py('signature_g')
  assert sha(orig)==F_SHA
  if args.pictures:
   blender(orig,'proof_g')
   blender(master,'proof_g')
   blender(master,'turn_g');py('verify_turn_g')
   iso=scratch/'single';iso.mkdir()
   shutil.copy2(master,iso/GNAME)
   blender(iso/GNAME,'f12_g');blender(iso/GNAME,'light_g')
   blender(iso/GNAME,'controls_g');blender(iso/GNAME,'camera_g');blender(iso/GNAME,'holes_g')
   py('boards_g');py('viewer_g');py('check_page_g')
  if (HERE/'04_构建校验.json').exists() and (work/'04_构建校验.json').exists():
   source=json.loads((HERE/'04_构建校验.json').read_text('utf8'))
   result=json.loads((work/'04_构建校验.json').read_text('utf8'))
   changes={tag:[k for k in set(values)|set(result[tag])if values.get(k)!=result[tag].get(k)]for tag,values in source.items()}
   print('Differences relative to the supplied package',changes)
   (work/'复建差异.json').write_text(json.dumps(changes,ensure_ascii=False,indent=1),encoding='utf8')
 print(master,sha(master),round(time.perf_counter()-now,2),'seconds')
if __name__=='__main__':rebuild()
