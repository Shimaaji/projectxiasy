from pathlib import Path
import bpy,sys,hashlib,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_gu import render,stage,PORT,TEMP,PIC,D,writej
s=stage()
s.render.threads_mode='FIXED';s.render.threads=7
td=PIC/'分色检查';td.mkdir(exist_ok=True)
master=bpy.data.node_groups['顾安涯 | 总控 · 局部光向与画面']
key=master.nodes['光从右上方照来']
switch=master.nodes['原画光色'].outputs[0]
assert switch.default_value==s['原画光色']==1.
ref={};check={}
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False)
 a=np.empty(len(im.pixels),'f');im.pixels.foreach_get(a)
 a=a.reshape(int(im.size[1]),int(im.size[0]),4)[::-1,:,:3].copy()
 bpy.data.images.remove(im)
 assert np.isfinite(a).all() and np.std(a)>.08
 assert not np.any((a[:,:,0]>.72)&(a[:,:,1]<.035)&(a[:,:,2]>.72)),p
 return a
def light(title,xyz,value=1.,ee=False):
 for slot,x in zip(key.inputs,xyz):slot.default_value=x
 s['原画光色']=value;s.update_tag();bpy.context.view_layer.update()
 assert abs(switch.default_value-value)<1.e-6 and master.animation_data.drivers[0].driver.is_valid
 if ee or title=='Cycles无合成':
  s.render.use_compositing=False
  for effect in s.compositor_effects:effect.enable_for_render=False
  s.render.engine='CYCLES' if not ee else 'BLENDER_EEVEE'
  s.eevee.taa_render_samples=12
 p=td/(title+'.png')
 render(s,p,(846,960),((0.,0.,(1629.35-303.)/1.338),582./1.338,0.,0.),9)
 ref[title]=a=read(p)
 check[title]=dict(direction=xyz,value=value,shaderFloat=switch.default_value,engine=s.render.engine,hash=hashlib.sha256(p.read_bytes()).hexdigest(),
  mean=np.mean(a,axis=(0,1)).tolist(),diffFromBaseline=float(np.absolute(a-ref['基准']).mean()))
usual=(.72,-.65,.69)
light('基准',usual)
light('左窗',(-.81,-.42,.31))
light('反打',(-.15,.96,.39))
light('斜顶',(.36,-.11,.97))
light('基础光色',usual,0.)
light('过渡',usual,.5)
light('Cycles无合成',usual)
light('EEVEE',usual,ee=True)
light('EEVEE基础光色',usual,0.,ee=True)
light('EEVEE左窗',(-.81,-.42,.31),ee=True)
for k in ['左窗','反打','斜顶','基础光色','过渡','EEVEE','EEVEE基础光色','EEVEE左窗']:
 assert check[k]['diffFromBaseline']>1.e-4 and len(set(l['hash'] for l in check.values()))==len(check)
for k1,k2 in [('EEVEE','EEVEE基础光色'),('EEVEE','EEVEE左窗'),('过渡','基础光色'),('基准','左窗')]:
 print(k1,k2,float(np.absolute(ref[k1]-ref[k2]).mean()))
 assert np.absolute(ref[k1]-ref[k2]).mean()>1.e-4
s['原画光色']=1.;s.update_tag();bpy.context.view_layer.update()
for slot,x in zip(key.inputs,usual):slot.default_value=x
render(s,td/'EEVEE全身.png',(941,1672),PORT['front'][1:],6)
read(td/'EEVEE全身.png')
delta=float(np.absolute(ref['Cycles无合成']-ref['EEVEE']).mean())
print('RAW MAE LINEAR',delta)
writej(D/'15_明暗试验.json',dict(excludingCompositorRGBMAE=delta,source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),magentaPixels=0,unit='Absolute deltas over linear RGB floats from the saved renders with identical framing. EEVEE excludes the compositor.',cases=check))