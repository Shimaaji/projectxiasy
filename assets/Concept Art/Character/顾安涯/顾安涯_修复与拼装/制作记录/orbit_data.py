"""Local browser comparison. A boundary-preserving proxy is embedded only
for the high surface. The editable side uses the Blender readback without
any simplification or retessellation."""
from bands_compare import *
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
import gzip,base64,struct,hashlib,sys
LAY=PIC/'发束'
VIEWER=DEST/'顾安涯_发束对照.html'
def proxy(record):
 i=record['index']
 dst=TMP/f'view_{i}.npz'
 if not dst.exists():
  a=np.load(TMP/f'split_{i}.npz')
  v,f=unplace(a['v']/K,'h'),a['f']
  m=mn.meshFromFacesVerts(f.astype(np.int32),v.astype(np.float32));n=m.topology.numValidFaces()
  assert n==len(f)
  setting=mr.DecimateSettings();setting.packMesh=True;setting.touchBdVerts=False
  setting.maxDeletedFaces=int(n*.93);setting.maxError=.36
  setting.maxTriangleAspectRatio=24.;setting.subdivideParts=4 if n>580000 else 1
  r=mr.decimateMesh(m,setting)
  vs=mn.getNumpyVerts(m).copy();fs=mn.getNumpyFaces(m.topology).copy()
  assert len(vs)>10 and fs.max()<len(vs) and fs.min()>=0
  np.savez(dst,v=vs,f=fs)
  print(i,n,'to',len(fs),flush=True)
 a=np.load(dst)
 return a['v'],a['f']
def prep():
 fc=0
 for r in readj(D/'10_高模顺发分区.json')['parts']:
  v,f=proxy(r);fc+=len(f)
 print('preview',fc)
def garment():
 dst=TMP/'view_body.npz'
 if not dst.exists():
  a=np.load(TMP/'b_high.npz');v=unplace(place(a['v'].astype(float),'b'),'h')
  f=a['f'].astype('i')
  m=mn.meshFromFacesVerts(f,v.astype(np.float32))
  del v,f
  s=mr.DecimateSettings();s.packMesh=True;s.maxDeletedFaces=int(m.topology.numValidFaces()*.951)
  s.maxError=1.25;s.subdivideParts=11
  mr.decimateMesh(m,s)
  np.savez(dst,v=mn.getNumpyVerts(m),f=mn.getNumpyFaces(m.topology))
 a=np.load(dst)
 return a['v'],a['f']
def bundle():
 from after_gu import load_saved
 reader,m=load_saved()
 results=readj(D/'10_高模顺发分区.json')
 raw=bytearray()
 info={'sha':reader['sha256'],'scale':K*.49*1000,'items':[],'high':results['triangles']}
 def put(name,source,code,v,f,colour,q=None,**meta):
  n=norm(v.astype(float),f.astype(np.int64))
  assert np.isfinite(n).all()
  item={'n':name,'s':source,'code':code,'rgb':colour,'nv':len(v),'nf':len(f),'nq':len(q) if q is not None else 0,**meta}
  def pack(p,d,key):
   raw.extend(bytes((-len(raw))%4));item[key]=len(raw)
   raw.extend(np.ascontiguousarray(p,dtype=d).tobytes())
  # Position data are the original float32 coordinates in registered head
  # space, and indices on the right are Blender's own render triangles.
  pack(v,'<f4','pv');pack(np.rint(n*32767.),'<i2','pn')
  dtype='<u2' if len(v)<65536 else '<u4'
  pack(f,dtype,'pf')
  if q is not None:
   e,_=edges(q)
   pack(e,dtype,'pe');item['ne']=len(e)
  info['items'].append(item)
 colors={}
 for rec in results['parts']:
  c=int(rec['index']);col=rec['colour'] if c!=40 else [202,188,163]
  v,f=proxy(rec)
  put(rec['name'],0,c,v,f,col,original=rec['faces'])
  colors[c]=col
 v,f=garment();put('校服原始高模',0,42,v,f,[118,128,108])
 mats={'face':(40,[202,188,163]),'lash':(43,[90,69,73]),'iris':(43,[121,99,132]),'smile':(43,[139,96,85]),'brow':(43,[115,93,84]),'lid':(43,[152,123,107]),'nose':(43,[163,122,99]),'smalllash':(43,[115,93,84]),'tear':(43,[134,99,84])}
 for name,a in m.items():
  item=reader['objects'][name];typ=item['kind']
  if typ=='hair':
   code=item.get('flowRegion',41)
   col=colors.get(code,[80,90,84])
   if '分梢' in name or name.startswith(('25 ','26 ','27 ')):col=np.clip(.682*np.array(col)+[86,83,78],0,254).round().astype(int).tolist()
   if name.startswith('28 '):col=(.74*np.array(col)).round().astype(int).tolist()
  else:code,col=mats.get(typ,(42,[121,133,108] if typ!='skirt' else [101,111,92]))
  q=a['q'] if typ=='hair' else None
  put(name,1,code,unplace(a['v'],'h'),a['f'],col,q=q,rows=item.get('longitudinal',0),cross=item.get('circumference',0))
 info['size']=len(raw)
 info['digest']=hashlib.sha256(raw).hexdigest()
 (TMP/'browse.bin').write_bytes(gzip.compress(raw,compresslevel=5,mtime=0))
 writej(TMP/'browse.json',info)
 print('raw',len(raw),'packed',(TMP/'browse.bin').stat().st_size,'items',len(info['items']))
def generate():
 data=json.dumps(readj(TMP/'browse.json'),ensure_ascii=False,separators=(',',':'))
 code=(D/'发束对照模板.html').read_text(encoding='utf8')
 data64=base64.b64encode((TMP/'browse.bin').read_bytes()).decode()
 VIEWER.write_text(code.replace('/*DATA*/',data).replace('~PACK~',data64),encoding='utf8')
 print(VIEWER.name, VIEWER.stat().st_size)
if __name__=='__main__':
 if 'assemble' not in sys.argv:bundle()
 if (D/'发束对照模板.html').exists():generate()
