from native import *
def slicelines(p,z,axis=2):
    import trimesh
    a=trimesh.Trimesh(p.v,tris(p.q),process=False)
    uu=np.eye(3)[axis]; sl=a.section(uu,z*uu)
    return sorted(sl.discrete,key=lambda x: -len(x)) if sl is not None else []
def slabs(p,zz,axis=2,limit=6):
    for z in zz:
        out=[]
        for r in slicelines(p,z,axis)[:limit]:
            r=np.delete(r,axis,1)
            out.append(tuple(np.rint(np.r_[r.min(0),r.max(0)]).astype(int).tolist()))
        print(z,*out)
def printsec(p,xx,axis=0,dim=2,lo=0,hi=1000,other=(-1000,1000),rounding=1):
    for x in xx:
        sec=slicelines(p,x,axis)
        print('---',p.name,x)
        for pts in sec[:6]:
            i=3-axis-dim
            pts=pts[(pts[:,dim]>lo)&(pts[:,dim]<hi)&(pts[:,i]>other[0])&(pts[:,i]<other[1])]
            if not len(pts):continue
            rows=[]
            for pt in pts:
                val=tuple(np.round(pt[[dim,i]],rounding).tolist())
                if not rows or rows[-1]!=val:rows.append(val)
            print(' '.join(str(a)+','+str(b) for a,b in rows)[:1100])
def pic(m,tag,which=None,angles=[(0,0),(65,0),(180,0),(-45,25)],sz=(440,440),ctr=None,sc=None,mode='id',shade=.8,red=True,cols=2,aa=2):
    from render import Preview
    pick=lambda p:which is None or (which(p) if callable(which) else p.name in which)
    data=m.renderdata(pick)
    pts=np.vstack([x[0] for x in data.values()]);mid=(np.min(pts,0)+np.max(pts,0))/2.
    if ctr is None:ctr=mid
    if sc is None:sc=np.ptp(pts,0).max()*1.08
    r=Preview(data)
    if callable(mode):mode={i:mode(m.parts[i]) for i in data}
    grid([r.draw(a,b,sz,sc,ctr,mode=mode,red=red,aa=aa,shade=shade) for a,b in angles],cols,gap=2).save(D/(tag+'.jpg'),quality=96,subsampling=0)
    r.close()
if __name__=='__main__':
    m=Model.read('h0');p=m.get('h0');p.v[:,0]+=8.45
    slabs(p,[420,430,440,450,460,470,490,510,530,550,570,600,630,660,695,720,780,810,860])
    printsec(p,[0,96],lo=455,hi=653,other=(-330,-100),rounding=0)
    m=Model.read('b0')
    pic(m,'bsolop',which=['b0','b2','b7','b5','b6','b8','b9','b1','b3','b10','b15','b16','b22','b4'],sz=(420,598))
    pic(m,'bhand',['b1'],sz=(380,380))
    pic(m,'bunder',['b2','b7','b4','b10','b15','b16','b22'],sz=(405,560))
    for i in ['b0','b4','b2','b7','b1']:
        p=m.get(i)
        for rr in rimloops(p.q):
            v=p.v[rr]; print(i,len(v),np.rint(np.r_[v.min(0),v.max(0)]).astype(int))

