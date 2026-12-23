from hair_project import *
import contextlib,io
def probe():
 m=Model().load('tails')
 keys=['25 中分发旋 01.R','25 中分发旋 01.L']
 for sc in [3.5,3.,2.75,2.47,2.29,2.12,1.99,1.85,1.67,1.55,3.7,3.97,4.27,4.6,5.,5.3,5.55,6.]:
  p=make(m,keys)
  for x in p['items']:
   if 'conv' in x:x['conv']['step']=sc
  path=TEMP/'spacing.hairmesh'
  path.write_text(json.dumps(p,ensure_ascii=False),encoding='utf8')
  with contextlib.redirect_stdout(io.StringIO()) as log:r=run(path,False)
  print(sc,list(r),str(log.getvalue().split('non-quads')[-1]).strip(),flush=True)
if __name__=='__main__':probe()
