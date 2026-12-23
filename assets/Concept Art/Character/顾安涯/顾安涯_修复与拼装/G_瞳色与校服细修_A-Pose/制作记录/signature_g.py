from paths import *
import hashlib,numpy as np
def sha(a):
 return hashlib.sha256(a).hexdigest()
def build():
 info=readj(TMP/'readG.json')['objects']
 stamp={t:{} for t in ('coordinates','faceLoops','triangulation','UV','attributes','textures','meshmeta','artifacts')}
 with np.load(TMP/'readG.npz',allow_pickle=False) as data:
  for name,meta in info.items():
   i=meta['id']
   for t,code in [('coordinates','v'),('faceLoops','q'),('triangulation','f')]:
    stamp[t][name]=sha(data[code+i].tobytes())
   stamp['meshmeta'][name]=sha(json.dumps(meta,ensure_ascii=False,sort_keys=True).encode('utf8'))
   for j,n in enumerate(meta['uvs']):stamp['UV'][name+'/'+n]=sha(data['u'+str(j)+'_'+i].tobytes())
   for key in data.files:
    if key.startswith('a'+i+'_'):stamp['attributes'][name+'/'+key.split('_',1)[1]]=sha(data[key].tobytes())
 for p in sorted(TX.glob('*.png')):stamp['textures'][p.name]=sha(p.read_bytes())
 for p in [D/'分束预览数据.js',DEST/'顾安涯_G_发束引导.hairmesh']:
  # JS embeds the file hash, so check the actual vertex data separately above.
  if p.suffix=='.js':
   src=p.read_text('utf8').replace(readj(TMP/'readG.json')['sha256'],'HASH')
   stamp['artifacts'][p.name]=sha(src.replace('\r\n','\n').encode('utf8'))
  else:stamp['artifacts'][p.name]=sha(p.read_bytes())
 print('verified array counts',{k:len(v)for k,v in stamp.items()})
 writej(D/'04_构建校验.json',stamp)
if __name__=='__main__':build()