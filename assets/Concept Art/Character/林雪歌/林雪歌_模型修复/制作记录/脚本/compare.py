from meshlib import *
from render import Preview
import cv2
def compare(a,b):
    a=np.array(a);b=np.array(b)
    out=np.full((*a.shape,3),[245,247,248],dtype='u1')
    out[a]=[213,111,57];out[b]=[11,181,170];out[a&b]=[68,84,96]
    return Image.fromarray(out)
def iou(a,b):
    return float((a&b).sum()/(a|b).sum())
def outer(a):
    c=cv2.findContours(a.astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
    return cv2.drawContours(np.zeros(a.shape,'u1'),c,-1,1,-1)>0
def msk(r,a,e,size,scale,ctr):
    return np.asarray(r.draw(a,e,size,scale,ctr,shade=0,bg=(0,0,0)))[:,:,0]>0
def bench(tag,model=None):
    head=tag=='head';key='h' if head else 'b'
    if model is None:model=Model.read(tag)
    rs={}
    for s in [key,key.upper()]:
        g=load(s)
        if head:
            for v,_,_ in g.values():v[:,0]+=.072
        rs[s]=Preview(g)
    r=Preview(model.renderdata())
    ctr=(.04,0,.5) if head else (0,0,.5)
    scale=1.155 if head else 1.06
    size=(1386,1386) if head else (1080,1590)
    stats=[]
    ims=[]; imh=[]
    for a,e in [(a,e) for e in [0,23,-18] for a in range(0,360,30)]+[(0,90)]:
        m=msk(r,a,e,size,scale,ctr)
        for s,p in rs.items():
            old=msk(p,a,e,size,scale,ctr)
            stat=dict(source=s,az=a,el=e,iou=iou(old,m),iou_outer=iou(outer(old),outer(m)))
            stats.append(stat)
            if (a,e) in [(0,0),(30,0),(90,0),(180,0),(270,0),(330,0),(120,23),(0,90)]:
                img=compare(old,m);img.thumbnail((565,625),Image.Resampling.LANCZOS)
                (ims if s==key else imh).append(title(img,('%d° / %d°    %.2f%%'%(a,e,stat['iou_outer']*100)),16))
    for s in [key,key.upper()]:
        sel=[r for r in stats if r['source']==s]
        print(tag,s,'outer',np.mean([p['iou_outer'] for p in sel]),'gaps',np.mean([p['iou'] for p in sel]),'worst',min(sel,key=lambda p:p['iou_outer']))
        print([(p['az'],round(p['iou_outer'],4),round(p['iou'],4)) for p in sel if p['el']==0 and p['az']%90==0])
    savejson(C/(tag+'_outlines.json'),stats)
    grid(ims,4,gap=2).save(C/(tag+'_low.jpg'),quality=98,subsampling=0)
    grid(imh,4,gap=2).save(C/(tag+'_high.jpg'),quality=98,subsampling=0)
    for h in [*rs.values(),r]: h.close()
if __name__=='__main__':
    for tag in sys.argv[1:]:bench(tag)