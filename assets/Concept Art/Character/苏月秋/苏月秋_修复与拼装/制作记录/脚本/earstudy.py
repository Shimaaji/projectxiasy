from base import *
from render import Preview
entries=json.loads((D/'package.json').read_text('utf8'))['entries']
live=dict(np.load(D/'livegeom.npz'))
traces=json.loads((D/'web'/'cuts.json').read_text('utf8'))
lines=np.load(D/'cuts_mm.npy')*.001
def use(ids,coat=True):
    g={};texs={}
    for i in ids:
        r=entries[i-1];k=r['key']
        v=live[k+'p']
        tri=live[k+'vidx'][live[k+'split']]
        uv=live[k+'uv'][live[k+'split']]
        n=np.zeros_like(v);n[live[k+'vidx']]=live[k+'n']
        g[i]=v,tri,uv,n
        if coat and r['image'] not in texs:texs[r['image']]=Image.open(T/r['image'])
    return Preview(g,lambda i:texs[entries[i-1]['image']]) if coat else Preview(g)
def contact(pic,dep,az,el,center,scale,pair,ghost=True):
    cam=view(az,el)
    w,h=pic.size
    draw=ImageDraw.Draw(pic)
    for rec in traces:
        if rec['scene']!='body' or {rec['a'],rec['b']}!=set(pair):continue
        a=rec['start'];b=a+rec['n']*2
        x,y,z=((lines[a:b]-center)@cam.T).T
        r=np.column_stack([w/2+x*h/scale,h/2-y*h/scale,z])
        for t in r.reshape(-1,2,3):
            xa,ya,za=t.mean(0)
            if not (0<=xa<w and 0<=ya<h):continue
            vis=dep[int(ya),int(xa)]-za<.00025
            if vis or ghost:draw.line(t[:,:2].ravel().tolist(),fill='#e02722' if vis else '#0c7d98',width=3)
    return pic
def study():
    g=use(range(1,51))
    result=[]
    for sign in (1,-1):
        for az,el in [(90,6),(68,-5),(115,-14)]:
            center=[sign*.102,-.02,1.404]
            height=.112
            for ids in (range(1,51),[1,17],[1]):
                im,dep=g.draw(az*sign,el,(700,660),height,center,pick=list(ids),mode='tex',shade=.46,bg=(244,244,240),depth=True)
                if len(ids)<=2:im=contact(im,dep,az*sign,el,center,height,[1,17])
                im.thumbnail((377,361))
                result.append(im)
    grid(result,3,gap=3).save(D/'ears-close.jpg',quality=94,subsampling=0)
    g.close()
if __name__=='__main__':study()
