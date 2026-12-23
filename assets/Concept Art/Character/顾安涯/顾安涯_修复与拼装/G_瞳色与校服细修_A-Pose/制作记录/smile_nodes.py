import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wear_g import *
def build(reuse=True):
 if not reuse:atlas('B',replace=True)
 changed=install('lips')
 p=changed['15 微笑'];p['唇形说明']='唇心对准面中。左嘴角略高。嘴角与唇心可以按顶点组选取。'
if __name__=='__main__':build(False);test_ready()