"""Non-destructive hair revision pass. Rebuild hair charts, cast and occlusion."""
from flow_gu import *
import pack_gu,ambient_gu,paint_gu,unwrap_gu
def bake(tag='flow',ao=True,atlas=True):
 m=Model().load(tag);name='C_发色'
 unwrap_gu.generate(m,'C')
 stats=pack_gu.pack(m,name)
 for a in m.values():
  if a['mat']=='hair':pack_gu.decorate(a)
 m.dump('weave',False)
 if ao:
  ambient_gu.surface_lookup(m);ambient_gu.ao(m)
 m.dump('final',False)
 if atlas:paint_gu.atlas(m,name,4096,TX/(name+'.png'))
 p=D/'03_UV检查.json'
 if p.exists():writej(p,[stats if rec['texture']==name else rec for rec in readj(p)])
if __name__=='__main__':bake(sys.argv[1] if len(sys.argv)>1 else 'flow')

