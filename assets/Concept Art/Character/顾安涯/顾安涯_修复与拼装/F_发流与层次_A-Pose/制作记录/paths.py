from pathlib import Path
import os,sys,json
D=Path(__file__).resolve().parent
DEST=D.parent
GU=Path(os.environ.get('GU_SOURCE',str(DEST.parent.parent)))
BASE=GU.parent
REF=BASE/'基础校服_建模参考'/'顾安涯'
XIA=BASE/'夏拾言（主角）'
XREP=XIA/'夏拾言_修复与拼装'
TEMP=Path(os.environ.get('GUA_WORK',str(D/'work')))
TMP=TEMP/'scan'
TX=DEST/'贴图'
PIC=DEST/'对照'
TMP.mkdir(exist_ok=True,parents=True)
def writej(p,data):
 p.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
def readj(p):
 return json.loads(p.read_text(encoding='utf8'))
def ref(k,side='正面'):
 return next(REF.glob(f'{k:02}_*/*_{side}.png'))