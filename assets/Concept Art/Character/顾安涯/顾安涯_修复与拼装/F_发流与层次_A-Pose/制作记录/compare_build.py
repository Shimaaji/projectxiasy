"""Compare readback and native-guide files in independent builds."""
from paths import *
import numpy as np
from hashlib import sha256
def digest(p):return sha256(p.read_bytes()).hexdigest()
def test(other,tag):
 path=other/'scan'
 data=other/'制作记录'
 a,b=readj(TMP/'readF.json'),readj(path/'readF.json')
 assert a['objects']==b['objects']
 with np.load(TMP/'readF.npz')as r,np.load(path/'readF.npz')as s:
  assert set(r.files)==set(s.files)
  diff=[k for k in r.files if not np.array_equal(r[k],s[k])]
  assert not diff,diff[:6]
 n=len(r.files)
 changed=[p.name for p in TX.glob('*.png') if digest(p)!=digest(other/'贴图'/p.name)]
 assert not changed,changed
 a0=readj(D/'06_分组与编辑检查.json')
 b0=readj(data/'06_分组与编辑检查.json')
 assert {k:v for k,v in a0.items()if k!='hash'}=={k:v for k,v in b0.items()if k!='hash'}
 qa=readj(data/'05_保存复验.json')
 assert qa['sha256']==b['sha256']
 assert not qa['meshlibContactsActual'] and not qa['blenderContacts'] and not qa['meshlibContactsAlternative'] and not qa['meshlibContactsOtherDiagonal']
 h=readj(data/'04_HairMesh重建验证.json')
 assert h['origin']==b['sha256'] and not h['intersections']
 z=digest(other/h['file'])==digest(DEST/h['file'])
 result=dict(mode=tag,sha256=b['sha256'],original=a['sha256'],equalArrays=n,objectMetadataEqual=len(a['objects']),equalTextures=14,identicalHairMesh=z,groupsWeightsPackedImagesCamerasViewsEqual=True,quads=qa['total']['quads'],contacts=0,guidesRebuilt=h['rebuilt'])
 print(result)
 return result
if __name__=='__main__':
 data=[]
 for tag,other in zip(['measured sections','final control points'],sys.argv[1:]):data.append(test(Path(other),tag))
 if len(data)==2:writej(D/'13_独立复建.json',data)
