"""Like-for-like views and common-scale cross sections of the high mesh and
the editable locks. Colours are stable across views and keyed by original area."""
from guide_geodesic import done,tint,ridges
from guide_strips import *
from locknames import lockname
from preview_gu import sync_playwright,EDGE
from scipy.spatial import cKDTree
import gc
import json
LOCK=PIC/'发束'
def groups(m):
 return {k:a for k,a in m.items() if a['mat']=='hair' and a['kind']!='inner'}
def splitmesh(m):
 use=groups(m)
 sel=list(use)+['20 贴头发底','01 头型与颈部']
 v,q,t=m.flatten(sel);v=unplace(v,'h');f=tris(q)
 tags=np.array([a['high_id'] for a in use.values()]+[41,40])
 c=tags[t[f[:,0]]]
 return v,f,c
def geometry(tag='stack'):
 if tag=='saved':
  from after_gu import load_saved
  _,m=load_saved()
  source=Model().load('final')
  for k,a in source.items():
   assert len(a['v'])==len(m[k]['v'])
   a['v']=m[k]['v'].copy()
   assert np.array_equal(a['q'],m[k]['q'])
  m=source
 else:m=Model().load(tag)
 return m
def snapshots(v,f,c,id):
 N=norm(v,f)
 col=tint(c);col[c==41]=[65,73,71]
 for tag,angles,w,h,centre,H in [('line',[(0.,0.),(90.,0.),(180.,0.)],574,996,(0.,18.,494.),1044.),
   ('close',[(0.,0.),(50.,0.),(0.,90.)],617,611,(0.,-3.,825.),408.),
   ('end',[(180.,0.),(140.,0.)],780,466,(0.,109.,133.),334.)]:
  for mode in ['colour','clay']:
   pieces=[]
   for az,el in angles:
    a=ridges(v,f,N,az,el,w,h,centre,H,col if mode=='colour' else None,False)
    pieces.append(a)
   dst=TEMP/f'{tag}_{id}_{mode}.png'
   cv2.imencode('.png',np.hstack(pieces)[:,:,::-1])[1].tofile(str(dst))
def sheet():
 with sync_playwright() as p:
  host=p.chromium.launch(executable_path=EDGE,headless=True)
  for tag,heading,sub,w,h,target in [('line','全长走向','正面　　左侧　　背面',1722,996,'07 对应发束'),
    ('close','发根与刘海','正面　　斜侧　　头顶',1851,611,'08 对应发根'),
    ('end','发尾轮廓','背面　　斜后方',1560,466,'09 对应发尾')]:
   for mode in ['colour','clay']:
    page=host.new_page(viewport=dict(width=w+126,height=h*2+229))
    page.goto(TEMP.as_uri()+'/')
    title='同色对应同一组走向' if mode=='colour' else '同机位素模'
    # All pictures are separate rasterizations of the two real meshes.
    html=f"""<!doctype html><meta charset=utf-8><style>
    *{{margin:0; box-sizing:border-box}}body{{width:{w+126}px;max-height:{h*2+229}px;overflow:hidden;font:21px/1.4 'Microsoft YaHei UI',sans-serif;color:#25463e;background:#f6f6f6}}
    header{{height:103px;padding:0 42px;display:flex;gap:24px;align-items:center;border-bottom:2px solid #647467}}
    h1{{font:600 38px/1.25 SimSun,serif;letter-spacing:.15em}}strong{{font-weight:500;font-size:25px;letter-spacing:.18em}}
    span{{color:#907541;margin-left:auto;letter-spacing:.16em}}
    div{{display:flex;align-items:center;height:{h}px}}
    div+div{{border-top:1px solid #a8b5ac}}
    label{{writing-mode:vertical-rl;letter-spacing:.28em;display:block;background:#375346;color:#faf9f3;padding:28px 13px;margin:0 31px;line-height:1.2;font-size:27px;border-radius:3px}}
    div+div label{{background:#987943}}img{{display:block;width:{w}px;height:{h}px}}footer{{height:108px;display:flex;align-items:center;justify-content:space-between;padding:22px 44px;border-top:1px solid #b6c0b7;font-size:22px;color:#526259;letter-spacing:.05em}}
    </style><header><h1>顾安涯</h1><strong>{heading}</strong><span>{sub}</span></header>
    <div><label>高模取束</label><img src="{tag}_source_{mode}.png"></div>
    <div><label>四边面</label><img src="{tag}_low_{mode}.png"></div>
    <footer>{title}　 ·　融合区按高模沟线推定。耳前长束沿肩领转至胸前，同组包含相应分梢。<span>GU ANYA　/　{mode.upper()}</span></footer>"""
    page.set_content(html);page.evaluate('async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))}')
    page.screenshot(path=str(LOCK/(target+('' if mode=='colour' else ' 素模')+'.png')))
    page.close()
  host.close()
if __name__=='__main__':
 if '--high' in sys.argv:snapshots(*done(),'source')
 snapshots(*splitmesh(geometry('saved' if '--saved' in sys.argv else 'stack')),'low')
 sheet()
