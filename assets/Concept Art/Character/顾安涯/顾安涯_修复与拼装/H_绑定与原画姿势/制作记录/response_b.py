"""Exercise facial controls in combination, as well as motion-amplitude controls at intermediate levels."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assay_h import *
def facial(r,which):
 rows=[]
 for b in [0.,.45,1.]:
  for j,a in enumerate(np.linspace(0.,1.,25)):
   for k,u in enumerate([0.,.5,1.]):
    rows.append(dict(label=[a,b,((j+2*k)%5)/4.,u]))
 def apply(r,row):
  for ch,val in zip(FACE,row['label']):r[ch]=float(val)
  r.update_tag();frame(1);bpy.context.view_layer.update()
 return run('face'+which,1,probes=rows,apply_sample=apply)
def power(r,which):
 # Delivered actions use the baked branch by default. Measure the offsets through actual constraint output.
 names=list(dict.fromkeys(AREAS.values()))
 P=configuration(s)
 group=np.array([names.index(next(ch for key,ch in AREAS.items() if k.startswith(key)))for k in P])
 pred=np.load(TMP/('Y'+str('GT'.index(which)+1)+'.npy'))
 rows=[]
 for f in range(1,len(pred)+1):
  for values in [[1.,1.,0.,0.],[0.,0.,1.,1.],[.5]*4]:
   rows.append(dict(label=[f]+values))
 err=[]
 def apply(r,row):
  f,*v=row['label']
  for key,val in zip(names,v):r[key]=float(val)
  r.update_tag();frame(f);bpy.context.view_layer.update()
  e=base_delta(r,P)-pred[f-1]*np.asarray(v)[group,None];err.append(float(length(e).max()*1000.))
 result=run('power'+which,1,probes=rows,apply_sample=apply)
 report={'file':Path(bpy.data.filepath).name,'types':names,'samples':len(rows),'max_error_mm':max(err),'controls':len(P)}
 writej(TMP/('slider'+which+'.json'),report)
 print(report)
 assert max(err)<.002
 return result
if __name__=='__main__':
 which=sys.argv[-1];r=ob[RIG]
 if which in 'AP':facial(r,which)
 else:power(r,which)
