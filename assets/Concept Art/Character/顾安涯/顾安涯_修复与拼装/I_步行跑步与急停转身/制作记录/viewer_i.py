"""Build the portable viewer from the actual whole-frame results. No fetched assets."""
from catalog_i import *
import argparse,json
PAGE='顾安涯_I_动作与穿模对照.html'
TMP=stage()
def make(preview=False):
 shots=[]
 for i in range(9):
  f,=list((release()/'预览').glob(f'{i:02}_*.mp4'))
  shots.append(f.relative_to(release()).as_posix())
 data=[]
 for k in KEYS:
  p=TMP/('all_'+k+'.json')
  if preview and not p.exists():p=TMP/('accept_'+k+'.json')
  rows=json.loads(p.read_text('utf-8'))
  assert not any(q['hits']for q in rows)
  if not preview:assert len(rows)==(NFR[k]-1)*16+1
  gaps=[[round(e[0],3) for e in q['pairs']]for q in rows if float(q['t']).is_integer()]
  assert len(gaps)==NFR[k]
  data.append(dict(tag=TAG[k].replace('_','  '),name=CN[k],file=namefile(k),marks=marks(k),gap=gaps))
 template=Path(__file__).with_name('viewer_i.html.in').read_text('utf-8')
 source=template.replace('/*DATA*/null',json.dumps(dict(films=shots,clips=data,ap=AP),separators=(',',':'),ensure_ascii=False))
 (release()/PAGE).write_text(source,'utf-8')
if __name__=='__main__':
 opt=argparse.ArgumentParser()
 opt.add_argument('--preview',action='store_true')
 make(opt.parse_args().preview)
