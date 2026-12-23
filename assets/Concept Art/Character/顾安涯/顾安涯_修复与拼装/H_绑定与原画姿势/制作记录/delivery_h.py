"""Shared package naming and locations for scene publication and QA."""
from basis_h import *
OUT=Path(os.environ.get('GU_RELEASE',TMP.parent/'成果'))
EVIDENCE=OUT/'制作记录'/'核验'
ART=OUT/'对照'
FILM=OUT/'预览'
ACTIVE=OUT/'动作'
POSES={
 'A':OUT/'顾安涯_H_绑定母版_A-Pose.blend',
 'P':OUT/'顾安涯_H_原画托腮.blend',
 'G':ACTIVE/'顾安涯_H_01_抬手与浅笑.blend',
 'T':ACTIVE/'顾安涯_H_02_转身与回摆.blend'}
TITLE={'A':'校服 · 绑定母版','P':'原画 · 托腮浅笑','G':'抬手与浅笑','T':'转身与回摆'}
def mkdir():
 for d in [OUT,ART,ACTIVE,EVIDENCE,ART/'原画参考',OUT/'贴图',FILM]:d.mkdir(parents=True,exist_ok=True)
def assets():
 import shutil
 mkdir()
 for p in (G/'贴图').glob('*.png'):
  if p.name=='B_眉眼与表情.png':p=TMP/'染色'/p.name
  shutil.copyfile(p,OUT/'贴图'/p.name)
 for k in ['顾安涯（校服）.png','顾安涯_全身A-Pose_正面.png','顾安涯_全身A-Pose_三视图.png']:
  src=GU/k if k.startswith('顾安涯（') else G/'对照'/'原画参考'/k
  shutil.copyfile(src,ART/'原画参考'/k)
 shutil.copyfile(TMP/'proportions.json',EVIDENCE/'身段比例.json')
 shutil.copyfile(TMP/'lip_combo.json',EVIDENCE/'唇形参数.json')
if __name__=='__main__':assets()
