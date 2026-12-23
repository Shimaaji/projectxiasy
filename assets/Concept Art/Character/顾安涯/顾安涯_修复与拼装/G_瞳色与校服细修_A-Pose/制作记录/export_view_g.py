"""Export the 115 *saved* meshes as a local inspection buffer.
All triangles use Blender's loop indices. Edges come from original quad rings.
No CDN, no renderer dependencies and no runtime environment needed in the browser.
"""
from flow_core import *
def keyshade(k):
 if k.startswith('22 贴'):return [222,128,81]
 if k.startswith('23 耳'):return [61,169,162]
 if k.startswith('26 耳'):return [220,92,137]
 if k.startswith('26 '):return [141,118,181]
 if k.startswith('22 眉'):return [169,168,90]
 if k.startswith('24 '):return [178,114,83]
 if k.startswith('22 '):
  pal=[[229,207,142],[223,175,119],[204,143,121],[228,188,94],[194,193,130],[168,193,136],[203,196,144]]
  return (np.array(pal[int(k[7])-1])*(1.03 if '分梢' in k else .94)).tolist()
 if k.startswith(('21 ','25 ','27 ','28 ')):return [142,157,171] if k.startswith('21 ') else [117,135,150]
 if k.startswith('20 '):return [97,89,76]
 return [211,204,190]
def zone(k):
 group={'01':'01 头型与颈部','02':'02 腰腿与足弓','03':'04 双手与戒指','04':'04 双手与戒指','05':'05 上装与衬衣','06':'06 百褶裙','07':'05 上装与衬衣','08':'05 上装与衬衣','09':'05 上装与衬衣','10':'07 校徽与胸袋','14':'08 白棉短袜','11':'09 鞋面内衬','12':'10 鞋底与鞋跟','13':'11 便士带与围缝'}
 return group.get(k[:2],'12 眉眼与表情')
import base64,zlib
from pathlib import Path
def pack_preview():
 info=readj(TMP/'readG.json')
 geo=readj(D/'06_分组与编辑检查.json')
 assert geo['hash']==info['sha256']
 meta={n:k for k,vals in geo['groups'].items()for n in vals}
 store=bytearray()
 meshes=[]
 m=load('G',False)
 err=[];maxd=0.
 colors={'face':[208,198,174],'legs':[214,204,182],'hands':[215,204,182],'iris':[136,130,138],
 'brow':[145,132,112],'lash':[97,87,77],'smalllash':[119,107,88],'lid':[159,141,120],'coat':[148,163,151],
 'smile':[149,111,90],'nose':[187,160,141],'skirt':[121,145,137],'ivory':[222,219,207],'loafer':[85,89,85],'brass':[203,163,82],'rib':[217,190,160],'sock':[206,218,228],'leather':[118,105,93],'rubber':[87,97,97],'lowheel':[134,114,94],'saddle':[158,102,85],'stay':[119,132,143],'moc':[201,156,102],'pocket':[101,130,117],'crest':[77,97,88],'embroidery':[231,194,109],'pearl':[239,219,199],'silver':[95,103,109]}
 with np.load(TMP/'readG.npz') as npz:
  for i,(k,a) in enumerate(m.items()):
   id=info['objects'][k]['id'];q=a['q']
   p=proj(a['v'])*[1,1,-1]
   f=npz['f'+id]
   assert len(p)<65536 and len(q)*2==len(f)
   n=norm(p,f)
   assert np.isfinite(n).all()
   # Position stored relative to per-mesh bounds for sub-pixel precision.
   lo=p.min(0);hi=p.max(0);ext=np.maximum(hi-lo,1.e-9)
   pos=np.clip(((p-lo)/ext*65535.).round(),0,65535).astype('<u2')
   n8=np.rint(np.clip(n,-1.,1.)*127.).astype('i1')
   delta=np.max(length(p-(pos.astype('d')/65535.*ext+lo)))*MM
   err.append(float(delta))
   # Keep the original 4-corner indices, so the wire view never displays the diagonal.
   assert min(f.ravel())>=0 and max(f.ravel())<len(p)
   info0=geo['curves'].get(k,{})
   a0=info0.get('length_mm',None)
   mesh=dict(name=k,id=i+1,zone=meta.get(k,zone(k)),kind=a['mat'],n=len(p),q=len(q),lo=lo.round(7).tolist(),ext=ext.round(7).tolist(),
    color=[round(v)for v in keyshade(k)] if k in meta else colors.get(a['mat'],[173,173,154]),mm=a0,base=len(store))
   meshes.append(mesh)
   for codes in [pos,n8,f.astype('<u2'),q.astype('<u2')]:
    store.extend(codes.tobytes())
    if len(store)%2:store.append(0)
 blob=zlib.compress(store,8)
 out=dict(meshes=meshes,hash=info['sha256'],data=base64.b64encode(blob).decode('ascii'))
 (D/'分束预览数据.js').write_text('window.GuModel = '+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
 assert len(meshes)==115 and max(err)<.025
 check={'meshes':len(meshes),'quads':sum(g['q'] for g in meshes),'vertices':sum(g['n'] for g in meshes),'maxPositionErrorMM':max(err),'zlibBytes':len(blob),'sha256':info['sha256']}
 print(check)
 writej(D/'08_交互网格核对.json',check)
if __name__=='__main__':pack_preview()