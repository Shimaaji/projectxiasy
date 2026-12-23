"""Build a single offline inspection page. No web services, fonts or external code."""
from boards_h import *
from reel_h import filenames
page='顾安涯_H_动作与对照.html'
def generate():
 data=dict(
  image={k:rel(k) for k in list(source)+['ref','detail','g']+actions},
  movies=['预览/'+n for n in filenames],
  boards=[boardpath(i).relative_to(OUT).as_posix() for i in range(len(boardnames))],
  labels=[n.split('_',1)[1]for n in boardnames],
  rig={k:overlay(k) for k in ['body','hair','cloth']},
  scene={k:p.relative_to(OUT).as_posix() for k,p in POSES.items()})
 for cat in ['image','movies','boards','scene']:
  items=data[cat]
  for path in (items.values() if isinstance(items,dict) else items):assert (OUT/path).is_file(),path
 text=(W/'viewer.h.html').read_text(encoding='utf8').replace('__MODEL_DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')))
 (OUT/page).write_text(text,encoding='utf8')
 print('Offline',page)
if __name__=='__main__':generate()
