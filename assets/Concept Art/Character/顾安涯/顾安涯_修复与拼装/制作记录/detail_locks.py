"""Show the same saved mesh from three additional angles. Changes to the
rendering camera and visibility remain in this throwaway process."""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).parent))
from proof_gu import *
s=stage()
p=Path(bpy.data.filepath)
assert hashlib.sha256(p.read_bytes()).hexdigest()==readj(D/'05_保存复验.json')['sha256']
pict(s,PRE/'18 发梢斜后.png',2020,884,((0.,67.,754.),151.,207.,2.),10)
pict(s,PRE/'19 额发与耳前.png',1440,1548,((0.,-6.,1067.),292.,26.,2.7),11)
pict(s,PRE/'20 肩后.png',1392,1810,((0.,55.,931.),591.,145.,4.5),10)
for ob in s.objects:
 if ob.type=='MESH':ob.hide_render=ob['分类']!='hair'
pict(s,LOCK/'11 发梢仰视.png',2100,954,((0.,69.,738.),167.,157.,-13.),11)
pict(s,LOCK/'12 背面全长.png',1490,2116,((0.,39.,936.),552.,180.,0.),11)
pict(s,LOCK/'13 发束转折.png',1950,958,((0.,74.,765.),167.,176.,9.),11)
pict(s,LOCK/'14 从正面看内层.png',1520,1920,((0.,29.,938.),555.,0.,0.),10)

