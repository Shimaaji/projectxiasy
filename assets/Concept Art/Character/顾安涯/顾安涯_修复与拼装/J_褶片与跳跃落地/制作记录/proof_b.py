from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base_b import *
from faults_b import capture
if __name__=='__main__':
 ver,k,*want=sys.argv[sys.argv.index('--')+1:]
 activate(k)
 capture(k,ver,False,want)