from paths import *
from playwright.sync_api import sync_playwright
EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
def screenshot(items,n=3,h=620,name='preview'):
 with sync_playwright() as p:
  r=p.chromium.launch(executable_path=EDGE,headless=True)
  width=int(h*.59)
  pg=r.new_page(viewport=dict(width=width*n,height=(h+22)*((len(items)+n-1)//n)))
  pg.goto((PIC/'轮廓').as_uri()+'/')
  pg.set_content('<style>*{margin:0}body{display:grid;grid-template-columns:repeat(%d,1fr);text-align:center;font:14px/22px sans-serif}img{width:100%%;height:%dpx;display:block;object-fit:contain}</style>'%(n,h)+''.join(f'<div><img src="{p.as_uri()}">{p.stem}</div>' for p in items))
  pg.screenshot(path=str(TEMP/(name+'.png')));r.close()

