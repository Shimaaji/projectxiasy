"""Rebuild the four H files from the read-only G A-Pose in a separate working folder."""
from pathlib import Path
import argparse,os,subprocess,sys,shutil,hashlib,json
def main():
 p=argparse.ArgumentParser(description='从顾安涯 G 校服版独立复建 H。请指定一个尚不存在的工作目录。')
 p.add_argument('--blender',type=Path,required=True)
 p.add_argument('--work',type=Path,required=True)
 p.add_argument('--previous',type=Path)
 p.add_argument('--reprobe',action='store_true',help='重新读取本地三个比例样本，仅测量边界与骨架。')
 p.add_argument('--proof',action='store_true',help='重新打开复建后的工程，按交付检查计划采样。')
 args=p.parse_args()
 W=Path(__file__).resolve().parent
 G=(args.previous or W.parent.parent/'G_瞳色与校服细修_A-Pose').resolve()
 B=args.blender.resolve();D=args.work.resolve();GW=G/'制作记录'
 gu=G.parent.parent
 master=G/'顾安涯_G_校服_A-Pose.blend'
 if not B.is_file():raise FileNotFoundError(B)
 if not master.is_file():raise FileNotFoundError(master)
 if hashlib.sha256(master.read_bytes()).hexdigest()!='3baf4337278ce446b2375fa4e986f186a99d7c13c6c0fe178b24ba65afebba67':raise ValueError('所选 G 版本与制作输入不同')
 if D.exists():raise FileExistsError('请指定尚不存在的目录，避免覆盖已有结果。'+str(D))
 if D.is_relative_to(G) or D.is_relative_to(W.parent):raise ValueError('请使用交付目录与原版目录之外的工作位置。')
 D.mkdir(parents=True)
 T=D/'scan';T.mkdir()
 O=D/'成果'
 py=Path(sys.executable).resolve()
 env=dict(os.environ)
 env.update(GU_PREV=str(G),GU_SOURCE=str(gu),GUA_WORK=str(D),GU_RELEASE=str(O),GU_SCRIPT=str(W),GU_PY=str(py),PYTHONPATH=os.pathsep.join([str(W),str(GW)]),PYTHONUTF8='1',PYTHONIOENCODING='utf8',PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='6')
 def invoke(*cmd):
  print('>',*[str(q) for q in cmd],flush=True)
  subprocess.run([str(q) for q in cmd],cwd=D,env=env,check=True)
 def blender(inp,script,*args):
  invoke(B,'-b','--factory-startup','--disable-autoexec','-noaudio','--python-exit-code','5',inp,'-P',W/script,'--',*args)
 def run(script,*args):invoke(py,'-u',W/script,*args)
 def scan(name):return T/(name+'.blend')
 blender(master,GW/'extract_source.py','readG')
 run('face_h.py')
 blender(master,'facial_b.py','h2','face','6','save')
 blender(scan('h2'),GW/'extract_source.py','readH')
 blender(scan('h2'),'source_sel.py')
 if args.reprobe:
  X=gu.parent/'夏拾言（主角）';L=gu.parent/'林雪歌'
  for path,key in [(X/'夏拾言_修复与拼装/I_服装物理/夏拾言_I_服装物理_A-Pose.blend','X'),(X/'参考工程/工程文件-人工智能+能工智人/人工智能+能工智人-主干5.3.blend','A'),(L/'林雪歌_绑定与动作/林雪歌_A-Pose_绑定母版.blend','L')]:
   if not path.is_file():raise FileNotFoundError(path)
   blender(path,'probe_ref.py',key)
  run('figure_h.py')
 else:shutil.copyfile(W/'核验/身段比例.json',T/'proportions.json')
 run('field_h.py')
 run('lids_h.py')
 run('oral_h.py','23')
 run('reserve_h.py')
 run('record_h.py')
 blender(scan('h2'),'animate_h.py')
 blender(scan('tape'),'switch_check.py')
 run('delivery_h.py')
 blender(scan('handles'),'assemble_h.py')
 assert len(list(O.rglob('*.blend')))==4
 if args.proof:
  sys.path.insert(0,str(W));os.environ.update(env)
  from delivery_h import POSES
  for k,path in POSES.items():
   isolated=T/'portable'/k/path.name;isolated.parent.mkdir(parents=True)
   shutil.copyfile(path,isolated)
   blender(isolated,'quality_b.py','check','render','isolated')
   blender(path,'quality_b.py','render','normal')
   blender(path,'assay_h.py','final'+k+':s:'+('1' if k in 'AP' else '4'))
  a=POSES['A']
  blender(a,'assay_h.py','finalLG:1:1:live','finalLT:2:1:live','dry1:1:1:rigid','dry2:2:1:rigid')
  blender(a,'practice_b.py','probe','finaljoint')
  for k in 'AP':
   blender(POSES[k],'practice_b.py','pose','final'+k)
   blender(POSES[k],'embedded_b.py','match'+k)
  for j in [1,2]:blender(a,'embedded_b.py','action'+str(j))
  for k,inp in POSES.items():blender(inp,'response_b.py',k)
  run('proof_h.py')
 print('复建完成',O)
if __name__=='__main__':main()
