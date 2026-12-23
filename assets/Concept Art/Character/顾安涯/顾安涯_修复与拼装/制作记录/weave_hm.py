from flow_gu import *
from hair_project import make,run
from native_gu import native
def go(tag,just=False):
 m=Model().load(tag)
 path=DEST/'顾安涯_发束引导.hairmesh'
 pr=make(m)
 path.write_text(json.dumps(pr,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 if just:return
 b=run(path,False);print('quads',sum(len(a['q']) for a in b.values()))
 missing=[k for k,a in m.items() if a.get('guide') and k not in b]
 print('missing',missing)
 for k,a in b.items():m[k]=a
 m.dump('hmtest',False)
 test(m)
if __name__=='__main__':go('stack','make' in sys.argv)
