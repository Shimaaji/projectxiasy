"""Play every H / I clip from the actual published library through its supplied switcher, including source and in-place variants."""
from pathlib import Path
import json,sys,os,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inspect_j_b import *
def check():
 rig=ob[RIG]
 ns={'__name__':'switcher_check'}
 exec(bpy.data.texts['04  同步播放范围与开关.py'].as_string(),ns)
 ledger=[]
 actions=[a for a in bpy.data.actions if not a.name.startswith(('源 J','J '))]
 assert len(actions)==16
 data=stage()/'legacy_summary.json'
 for i,a in enumerate(actions):
  choose(rig,a);ns['sync']()
  live=a.name.startswith('源')
  assert all(bool(rig[q])==live for q in SWITCH)
  rate=1 if live else 2
  lo,hi=map(round,a.frame_range)
  label='legacy%02d'%i
  ts=np.arange(lo*rate,hi*rate+1,dtype=int)/float(rate)
  scan(label,ts,int(os.getenv('GU_WORKERS','3')))
  ans=json.loads((stage()/(label+'.json')).read_text('utf-8'))
  hits=[ev for ev in ans if ev['hits']]
  minim=[]
  for j in range(2):
   v=min(ans,key=lambda r:r['pairs'][j][0])
   minim.append([v['t'],round(v['pairs'][j][0],6)])
  ledger.append(dict(action=a.name,live=live,timeline=[s.frame_start,s.frame_end],keys=[lo,hi],rate=rate,samples=len(ts),contacts=len(hits),first=hits[:1],minima=minim))
  data.write_text(json.dumps(ledger,ensure_ascii=False,indent=1),'utf-8')
 print('legacy',sum(t['samples']for t in ledger),sum(t['contacts']for t in ledger),flush=True)
if __name__=='__main__':check()
