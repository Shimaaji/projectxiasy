"""Recreate the D A-pose in a working copy with Python 3.12. The .npz is numeric and opened without pickle."""
from tune_d import custom,prep
from finish_c import *
from seed_c import source as base_model
from drape_b import drapemap
from hashlib import sha256
import os,sys
def reconstruct():
 assert sha256((D/'C_编辑基准.npz').read_bytes()).hexdigest()=='479d77a156cb9f56353ab098c99439cfa833820500601ff53ff8095c3c1bbd5a'
 TX.mkdir(exist_ok=True)
 b=base_model()
 b.dump('final',False)
 m=fitted()
 drifts(m,False)
 silhouette(m)
 key_blocks(m)
 inspect_all(m)
 refresh(m)
 m.dump('fineline',False)
 m=custom()
 prep(m)
 drapemap(b[CNAME])
 print('D',len(m),'meshes',sum(len(a['q']) for a in m.values()),'quads. Intermediate files in',TMP)
if __name__=='__main__':
 if (DEST/'顾安涯_D_校服_A-Pose.blend').exists():
  raise SystemExit('在单独的工作目录中运行。复制制作记录和对照下的原画参考目录即可。已有的工程保持原样。')
 reconstruct()
