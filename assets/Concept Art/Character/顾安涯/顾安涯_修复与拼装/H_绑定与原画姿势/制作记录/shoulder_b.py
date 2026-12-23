"""Support the hair above the moving sleeve and the back of the jacket."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_h import *
def corrected(r,z,u):
 set_prop(r,'肩背托发',1.,'向后摆臂或挺胸时，内外层长发一起避让。转头时保持发层间距。')
 def t(k,q):return ('ROT',r,k,'ROT_'+q,'LOCAL_SPACE','QUATERNION')
 def shape(k,name,v,formula,variables):
  o=ob[k]
  if not o.data.shape_keys:o.shape_key_add(name='A-Pose · 发束',from_mix=False)
  i,j=z['weights'][k];src=u['base'][i:j]
  pt=o.shape_key_add(name=name,from_mix=False)
  pt.data.foreach_set('co',np.ascontiguousarray(src+v,dtype='f').ravel())
  driver(pt,'value','mixv*('+formula+')',dict(variables,mixv=prop_var(r,'肩背托发')))
  o.data.update()
 with np.load(TMP/'reserve.npz')as A:
  for k in A.files:
   shape(k,'转头 · 分层',A[k],'min(1.,max(0.,(abs(a*b+c*d)-.044)*6.95))',dict(a=t('head','W'),b=t('head','Y'),c=t('neck','W'),d=t('neck','Y')))
 with np.load(TMP/'guard.npz')as A:
  for n in A.files:
   k,part=n.split('|')
   d=A[n]
   if part=='lean':
    vars=dict(a=t('upper_chest','W'),b=t('upper_chest','X'),c=t('chest','W'),d=t('chest','X'),e=t('spine','W'),f=t('spine','X'))
    formula='min(.17,max(0.,a*b+.64*c*d+.42*e*f-.0115))';label='背部 · 让位'
   else:
    side='L'if part=='left' else 'R';bone='upper_arm.'+side
    vars=dict(w=t(bone,'W'),x=t(bone,'X'),z=t(bone,'Z'))
    formula='min(.23,max(0.,x*w-.058-.34*abs(z)))';label='袖后 · 托发.'+side
   v=np.zeros((len(d),3));v[:,1]=d
   shape(k,label,v,formula,vars)
