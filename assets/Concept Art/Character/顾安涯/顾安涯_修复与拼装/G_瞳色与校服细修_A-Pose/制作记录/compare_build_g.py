"""Compare a tested numerical and quick rebuild against the final master. Pass two fresh build folders, both already rendered."""
from paths import *
import hashlib
def hashfile(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def record(quick,numeric):
 original=readj(D/'04_构建校验.json')
 rendered=readj(D/'14_默认相机复验.json')
 result=dict(sha256=rendered['sha256'],decoder='F12 single-file copy. Default front, RGBA, same Blender/CPU and resolution.',arrayCount={k:len(v) for k,v in original.items()})
 for k,p in [('cached',quick),('regenerated',numeric)]:
  here=p/'制作记录'
  a=readj(here/'04_构建校验.json')
  b=readj(here/'14_默认相机复验.json')
  verify=readj(here/'05_保存复验.json')
  groups=readj(here/'06_分组与编辑检查.json')
  assert a==original
  assert b['sha256']==groups['hash']==verify['sha256']==hashfile(p/'顾安涯_G_校服_A-Pose.blend')
  delta=readj(here/'复建差异.json');assert not any(delta.values())
  assert b['sha256RGBA']==rendered['sha256RGBA'] and b['channelDifferences']==0
  for tag in ['objects','textures','total','cameras','materials','uv','meshlibContactsActual','meshlibContactsAlternative','meshlibContactsOtherDiagonal']:
   assert verify[tag]==readj(D/'05_保存复验.json')[tag],tag
  for tag in ['groups','fringeVisibleWithOtherLayersHidden','curves','images','cameras','views']:
   assert groups[tag]==readj(D/'06_分组与编辑检查.json')[tag],tag
  result[k]=dict(rebuiltBlend=b['sha256'],actualRGBA=b['sha256RGBA'],changedChannels=b['channelDifferences'],difference=delta)
 print(result)
 writej(D/'13_独立复建.json',result)
if __name__=='__main__':record(*map(Path,sys.argv[1:]))