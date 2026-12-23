from paths import *
import zipfile,hashlib
from PIL import Image
def sha(f):
 return hashlib.sha256(f.read_bytes()).hexdigest()
def scan():
 info={}
 for p in GU.glob('顾安涯_Tripo直出/*.zip'):
  code=('h' if '头' in p.name else 'b')+('1' if '高模' in p.name else '0')
  info[code]=dict(file=p.name,sha256=sha(p),items=[])
  with zipfile.ZipFile(p) as z:
   for name in z.namelist():
    if name.lower().endswith(('.fbx','.jpg','.png')):
     dst=(TMP/code).with_suffix(Path(name).suffix.lower())
     dst.write_bytes(z.read(name))
     info[code]['items'].append([name,sha(dst),list(Image.open(dst).size) if dst.suffix!='.fbx' else None])
 for p in [GU/'顾安涯（校服）.png']+[ref(i,v) for i in range(1,5) for v in ('正面','侧面','背面_双扣修正' if i>=3 else '背面','三视图')]:
  info[str(p.relative_to(BASE))]=[list(Image.open(p).size),sha(p)]
 return info
if __name__=='__main__':
 info=scan()
 print([(k,v if type(v)==list else v['items'][-1][-1]) for k,v in info.items()][:8])
 f=D/'00_输入指纹.json'
 if f.exists(): assert readj(f)==info,'Inputs changed'
 else: writej(f,info)

