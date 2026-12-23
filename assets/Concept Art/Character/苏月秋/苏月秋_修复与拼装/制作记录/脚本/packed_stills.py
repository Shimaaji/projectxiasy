"""Re-render independent assets and the separate loose-hair head in the isolated copy."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import panels
(panels.D/'isolated-views').mkdir(exist_ok=True)
def still(name,*args):
    panels.shoot('isolated-views/'+name,*args,samples=40)
panels.still=still
panels.loosehair()
panels.gear()
