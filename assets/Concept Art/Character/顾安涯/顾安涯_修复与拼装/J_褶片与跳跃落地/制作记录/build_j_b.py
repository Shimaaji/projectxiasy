"""Add J Actions without touching the H or I curves in the input. Run on the I A-pose."""
import sys,os,bpy,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pleat_b import *
import assemble_i as clips
import catalog_i as previous
from catalog_j import KEYS,NFR,title,marks,stage,namefile,release,CN,TAG
def extend(items):
 r=ob[RIG];P=configuration(s)
 live_mode(r,False)
 ledger={}
 old=clips.title,clips.marks
 clips.title=title;clips.marks=marks
 try:
  for kind in items:
   assert title(kind)not in bpy.data.actions
   D=samples(kind);n=len(D['q'])
   assert list(P)==D['lkeys'][2:]and n==NFR[kind]
   print('building',kind,n,flush=True)
   a=clips.create(r,kind,D)
   choose(r,a);s.frame_end=n
   F=gather(s,r,1,n)
   Y=cohere(P,solve(P,F,30.,False),0)
   err=np.max(np.linalg.norm(Y-D['Y'],axis=-1))*1000.
   print('spring deviation (mm)',kind,err,flush=True)
   assert err<.05
   ledger[kind]=float(err)
   b=clips.frozen(r,a,P,Y,kind)
   b['用途']='身体、落地接触、长发和服装惯性均已写入动作。关闭两个实时开关即可自由拖帧。'
   choose(r,b);frame(1)
   print('recorded',b.name,len(action_bag(b).fcurves),list(b.frame_range),flush=True)
 finally:clips.title,clips.marks=old
 return ledger
def activate(kind,fixed=False,src=False,live=False):
 if kind in previous.KEYS:return clips.activate(kind,fixed,src,live)
 r=ob[RIG]
 choose(r,bpy.data.actions[title(kind,src,fixed)])
 live_mode(r,live)
 s.frame_start=1;s.frame_end=NFR[kind]
 s.timeline_markers.clear()
 for i,label in marks(kind):s.timeline_markers.new(label,frame=i)
 frame(1)
 return r
def build(jname,items):
 if FOLD not in ob[piece['skirt']].modifiers:install_fold()
 ledger=extend(items)
 writej(stage()/(jname+'_delta.json'),ledger)
 activate(items[0])
 bpy.context.preferences.filepaths.save_version=0
 save(stage()/(jname+'.blend'))
if __name__=='__main__':
 name,*args=sys.argv[sys.argv.index('--')+1:]
 build(name,args or KEYS)