from ink import *
from render import Preview
from seamscheck import reopened
from native import Q,tex
def raw():
    body=Q('k');head=Q('j')
    vp=(head[0]*.001+[.08549,0,0])*.286+[.0008,-.015,.939]
    return Preview({0:(vp,*head[1:3]),1:(body[0]*.001,*body[1:3])},lambda i:tex('jk'[i]))
def split(m,colors=True):
    return preview(m) if colors else Preview({i:(p.v*.001,p.q.ravel()[p.params['split']]) for i,p in enumerate(m.parts)})
def backs(m):
    pr=split(m,False)
    stage=[]
    results={}
    for j,(ctr,scale,sz) in enumerate([((.032,0.,1.077),.411,(760,768)),((0.,0.,.732),.665,(880,681)),((0.,0.,.563),1.27,(500,852))]):
        ims=[];counts={}
        for az,el in [(a,b) for b in [0,-16,24] for a in range(0,360,30)]:
            img=pr.draw(az,el,sz,scale,ctr,mode='clay',red=True,shade=.71,bg=(238,240,243),aa=1)
            px=np.asarray(img).astype(int)
            mask=(px[:,:,0]-px[:,:,1]>37)
            count=int(mask.sum())
            counts[f'{az}/{el}']=count
            if count>0:
                un=pr.draw(az,el,sz,scale,ctr,mode='mask',shade=0.,bg=(0,0,0))
                hit,rep=np.unique(np.array(un)[:,:,0][mask],return_counts=True)
                stage.append((count,j,az,el,{m.parts[i-1].name:int(r) for i,r in zip(hit,rep) if i>0}))
            if (el==0 and az%60==0) or (az in [0,90,180] and el in [-16,24]):
                img.thumbnail((363,353));ims.append(title(img,'%.0f   %.0f    %d'%(az,el,count),14))
        results[j]=counts
        grid(ims,4, gap=2).save(C/('sides_'+str(j)+'.jpg'),quality=94)
    savejson(C/'visibleBackfaces.json',dict(counts=results,back=stage))
    print('largest',sorted(stage,key=lambda x:-x[0])[:5])
    pr.close()
if __name__=='__main__':
    backs(reopened() if 'shape' not in sys.argv else game_model(m=Model.read('dressed')))