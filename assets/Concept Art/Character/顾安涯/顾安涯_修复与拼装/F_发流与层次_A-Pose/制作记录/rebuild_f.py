"""Rebuild the F master outside its delivery directory from the original E mesh.
No existing file in source or in the target folder is replaced. Output must be new.
"""
from pathlib import Path
import argparse,os,sys,subprocess,shutil,hashlib,json
def main():
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('output',type=Path,help='a NEW build directory')
 cli.add_argument('--source',type=Path,default=None,help='顾安涯 directory containing 顾安涯_Tripo直出 and 顾安涯_修复与拼装')
 cli.add_argument('--blender',default='blender')
 cli.add_argument('--resolve',action='store_true',help='refit 51 strands using measured sections and hairline targets')
 cli.add_argument('--guides',type=Path,help='root containing the hairmesh add-on, for optional native import checks')
 arg=cli.parse_args()
 here=Path(__file__).resolve().parent
 root=(arg.source or Path(os.getenv('GU_SOURCE',here.parent.parent.parent))).resolve()
 base=root/'顾安涯_修复与拼装'/'E_原画光色_A-Pose'
 src=base/'顾安涯_E_校服_A-Pose.blend'
 if hashlib.sha256(src.read_bytes()).hexdigest()!='29c86d5bda8916e66e32743d5d3dcb0a0b51d90d50d2d0649d168ec8ad1e5b00':raise ValueError('E 源版本不匹配')
 target=arg.output.resolve()
 if target.exists():raise FileExistsError('请选择未创建的输出目录 '+str(target))
 target.mkdir(parents=True);d=target/'制作记录';d.mkdir()
 for pattern in ['*.py','E_发束索引.json','00_输入指纹.json','11_发束布线.json','*标线.json','*.npz']:
  for u in here.glob(pattern):shutil.copy2(u,d/u.name)
 tex=target/'贴图';tex.mkdir()
 for p in (base/'贴图').glob('*.png'):
  if p.name[0] in 'ABDEFGHKLM':shutil.copyfile(p,tex/p.name)
 for sub in ['test','scan','对照']:(target/sub).mkdir()
 reference='顾安涯_全身A-Pose_正面.png'
 (target/'对照'/'原画参考').mkdir()
 shutil.copyfile(base/'对照'/'原画参考'/reference,target/'对照'/'原画参考'/reference)
 env=dict(os.environ,GU_SOURCE=str(root),GU_E=str(base),GU_A=str(base.parent),GUA_WORK=str(target),NUMBA_CACHE_DIR=str(target/'cache'),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='4',OMP_NUM_THREADS='6',NUMBA_NUM_THREADS='6')
 if arg.guides:env['HAIRMESH_SRC']=str(arg.guides.resolve())
 blender=[arg.blender,'-b','--factory-startup','--disable-autoexec','-noaudio','--python-exit-code','5']
 def run(cmd):
  print('Step',*cmd,flush=True)
  subprocess.run(cmd,cwd=d,env=env,check=True)
 def bl(f,k,*args):run(blender+([str(f)] if f else [])+['-P',str(d/k)]+(['--']+list(args) if args else []))
 def py(s):run([sys.executable]+s.split())
 bl(src,'extract_source.py','readE')
 if arg.resolve:
  for cmd in ['contacts_f.py test2 init','temple_f.py top13','anchors_f.py top13 root3 init','overlap_f.py wrap2','final_shape.py fit3 1 init','line_f.py fan7 skip','refine_f.py fan7 arc3 1.02 init','return_f.py arc3 plane3 1.12 1.4 init','ridge_end.py plane3 bridge2 1']:
   py(cmd)
 py('restore_shape.py '+('check' if arg.resolve else 'load'))
 py('charts_f.py bridge2')
 py('rays_f.py hull rays 768')
 py('radiance_f.py')
 py('paint_f.py 4096')
 bl(src,'install_f.py','painted')
 bl(target/'test'/'surface.blend','shader_f.py','F11')
 bl(target/'test'/'F11.blend','publish_f.py')
 file=target/'顾安涯_F_校服_A-Pose.blend'
 bl(file,'extract_source.py','readF')
 bl(file,'verify_f.py')
 bl(file,'verify_gu.py')
 py('after_gu.py');py('delta_f.py')
 if arg.guides:
  py('hair_project.py')
  bl(None,'hair_verify.py')
 print('Model',file,flush=True)
if __name__=='__main__':main()
