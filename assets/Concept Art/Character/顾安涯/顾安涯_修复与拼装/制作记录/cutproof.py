"""Back projection and three true section curves of the saved locks.
The x axis is reversed to agree with the rear camera. All the diagrams use
the same transverse scale. Colours are for inspection, independent of the UV."""
from stack_check import *
from guide_geodesic import ridges
from pagecheck import *
from after_gu import load_saved
def hue(k):
 if k.startswith(('25 ','27 ')):return '#e0a054'
 if k.startswith('28 '):return '#88a9cb'
 if k.endswith(' 00'):return '#689683'
 j=int(k.split(' ')[-1][:2]);return ['','#a4bea8','#62978f','#9bbeb2','#72a48f','#b7c8a7','#829f97'][j]
def back(table):
 v=[];f=[];col=[];n=0
 for k,(p,q,*_) in table.items():
  v.append(p);f.append(q+n);n+=len(p)
  col.extend([list(bytes.fromhex(hue(k)[1:]))]*len(q))
 v=np.vstack(v);f=np.vstack(f)
 img=ridges(v,f,norm(v,f),180.,0.,736,1040,(0.,0.,487.),1082.,np.asarray(col,float),False)
 save('back_section',img)
def graph(table,z):
 def x(v):return 469.-v*1.436
 def y(v):return 109.-(v-125.)*1.436
 svg=['<svg viewBox="0 0 938 225" xmlns="http://www.w3.org/2000/svg">']
 u=50./(K*.49*1000.)
 for i in range(-4,5):
  xi=x(i*u)
  svg.append(f'<path d="M{xi} 5V216" fill="none" stroke="#dedfd7" stroke-width="1"/>')
 for y0 in [0,1,-1]:
  yi=y(125.+y0*u)
  svg.append(f'<path d="M37 {yi}H911" fill="none" stroke="#dedfd7" stroke-width="1"/>')
 for k,(v,f,low,hi,group) in table.items():
  e=slice3(v,f[(low<z)&(hi>=z)],z,2,True)[:,:,:2]
  if not len(e):continue
  pieces=sh.get_parts(sh.line_merge(sh.multilinestrings(e.round(6))))
  for p in pieces:
   assert p.is_closed,(k,z,p.length)
   xy=' '.join(f'{x(a):.3f},{y(b):.3f}' for a,b in p.coords)
   outline='#725328' if k.startswith(('25 ','27 ')) else '#465e7a' if k.startswith('28 ') else '#2b5649'
   svg.append(f'<polygon points="{xy}" fill="{hue(k)}" stroke="{outline}" stroke-width="1.48" stroke-linejoin="round"/>')
 svg.append(f'<g fill="#647369" font-size="16"><text x="4" y="26">背</text><text x="4" y="199">前</text><text x="444" y="197">5 cm</text></g><path d="M415 204v7h{1.436*u}v-7" fill="none" stroke="#697965" stroke-width="1.7"/></svg>')
 return ''.join(svg)
def make():
 r=readj(D/'13_横切面层次.json');j,m=load_saved(); assert r['sha256']==j['sha256']
 for k,a in m.items():
  if k not in r['rear']['objects']:continue
  a.update(guide=True,high_id=j['objects'][k]['flowRegion'])
 table=make_table(m,'rear');assert len(table)==24
 back(table)
 layout="""<!doctype html><html lang=zh-CN><meta charset=utf-8><style>
 *{box-sizing:border-box;margin:0}body{background:#f6f6f6;width:1840px;height:1240px;overflow:hidden;color:#28473e;font:20px/1.5 'Microsoft YaHei UI',sans-serif;padding:0 44px}
 header,small,article,section,footer,h2{display:flex;align-items:center}
 header{height:104px;gap:26px;border-bottom:1.5px solid #adb7ac}
 h1{font:600 41px/1 STZhongsong,SimSun,serif;letter-spacing:.15em}
 h2{font-weight:400;font-size:24px;letter-spacing:.086em}
 header h2{border-left:1px solid #afb7ab;padding-left:24px}
 small{margin-left:auto;font-size:19px;gap:11px}
 b{width:20px;height:20px;border-radius:50%;margin-left:20px;display:inline-block}
 article{gap:31px}section{height:1040px;width:984px;flex-direction:column;justify-content:space-evenly}
 figure{width:736px;height:1040px;position:relative}
 figure img{width:100%;display:block}
 aside{position:absolute;width:677px;display:flex;align-items:center;gap:0;left:12px}
 aside:after{content:'';border-top:2px dashed #f8f7eb;width:634px;height:1px;filter:drop-shadow(0 0 1px #183c2a) drop-shadow(0 0 1px #183c2a)}
 i{display:inline-flex;width:42px;height:42px;justify-content:center;align-items:center;background:#294a3f;border-radius:50%;color:#fafaf3;font:23px/1 Georgia,serif;letter-spacing:0}
 div{border:1px solid #cdd4cb;background:#fbfbf8;border-radius:9px;width:100%;height:317px;padding:14px 21px 0}
 div h2{gap:14px}
 div small:before{content:"离地";font:16px/1.1 "Microsoft YaHei UI";color:#637166}div small{font:19px/1.4 Consolas;color:#65756c;letter-spacing:.01em}
 div span{margin-left:16px;letter-spacing:0;font-size:18px;color:#786737}
 svg{display:block;margin:6px auto 0;width:938px}
 footer{height:96px;gap:20px;border-top:1.5px solid #b6bfb9;font-size:19px;letter-spacing:.03em;color:#4f6158}
 footer em{margin-left:auto;font:16px/1 Consolas;letter-spacing:.15em;color:#896b39}
 </style><header><h1>顾安涯</h1><h2>后发的前后层次</h2><small><b style="background:#77a698"></b>主束 13<b style="background:#88a9cb"></b>枕下和耳后 4<b style="background:#e0a054"></b>外弧和细梢 7</small></header><article><figure><img src="back_section.png">"""
 cards=''
 for name,z,title in [('A',429,'肩背'),('B',211,'腰间'),('C',59,'发梢')]:
  rec=next(a for a in r['rear']['sections'] if a['z']==z)
  top=520+(487.-z)*1040./1082.-21
  layout+=f'<aside style="top:{top:.2f}px"><i>{name}</i></aside>'
  cards+=f'<div><h2><i>{name}</i>{title}<small>{rec["height_cm"]:.1f} cm</small><span>前后相叠的宽度占 {rec["doubleOrMore_pct"]:.2f}%</span></h2>{graph(table,z)}</div>'
 layout+='</figure><section>'+cards+'</section></article><footer>按背面左右排列，截面上方朝背。每个色块代表一束。比例按同一高度有两束及以上遮挡的宽度除以后发总投影宽度计算。<em>GU ANYA　/　SECTION</em></footer></html>'
 with sync_playwright() as p:
  host=launch(p);pg=host.new_page(viewport=dict(width=1840,height=1240))
  pg.goto(TEMP.as_uri()+'/');pg.set_content(layout)
  pg.evaluate("async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))}")
  pg.screenshot(path=str(PIC/'发束'/'10 后发横切.png'));host.close()
if __name__=='__main__':make()
