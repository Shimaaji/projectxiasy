from cloth_d import *
from drape_b import drapemap
def prep(m):
 inspect_all(m)
 thickness(m)
 nape_report(m)
 refresh(m)
 m.dump('finald',False)
 relight(m,source())
 m.dump('styled',False)
 scarf(m[CNAME])
if __name__=='__main__':prep(custom())

