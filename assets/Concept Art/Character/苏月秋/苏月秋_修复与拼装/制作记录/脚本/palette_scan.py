from propslib import *
from render import Preview
def panels():
    s=getsrc('p')
    uv=raw('p')
    for name,label in [('Folio',[5,6]),('FolioBase',[0,3,4,5,6,7,8,12,13])]:
        ok=np.isin(s.vcomp[s.f[:,0]],label)
        out=Preview({0:(s.v*.001,s.f[ok],s.triuv[ok])},lambda i:tex('p'))
        im=out.draw(0,0,(2330,3130),1.05,(0,0,.5),mode='tex',bg=(0,0,0),shade=0.,aa=1)
        im.save(D/(name+'UV.png'))
        im.thumbnail((427,550));im.save(D/(name+'UV.jpg'))
        out.close()
def scan():
    s=getsrc('a')
    q=s.v[s.vcomp==28].mean(0);r=s.v[s.vcomp==29].mean(0)
    ang=np.rad2deg(np.arctan2((r-q)[1],(r-q)[0]))
    v=(s.v-.5*(q+r))@matrix(2,-ang)
    k=v[s.vcomp==27];w,a=np.linalg.eigh(np.cov((k-k.mean(0)).T))
    angle=np.rad2deg(np.arctan2(a[2,1],a[1,1]))
    savejson(C/'水彩盒_轴线.json',dict(原合页轴=[q,r],校正平转角=-ang,盒盖主轴斜角=angle,绘制开角=180-angle,底框范围=[v[s.vcomp==22].min(0),v[s.vcomp==22].max(0)]))
    for lab,ctr,pick,L in [('palette',[0,-.17,0],list(range(23))+[34,35],False),('paletteLid',[0,.17,0],[27,53],True),('paletteWood',[0,.17,0],[27],True)]:
        z=v@matrix(0,-angle) if L else v
        m=np.isin(s.vcomp,pick)
        print(lab,'corners',np.rint([z[m].min(0),z[m].max(0)]))
        ok=m[s.f[:,0]]
        render=Preview({0:(z*.001,s.f[ok],s.triuv[ok])},lambda i:tex('a'))
        im=render.draw(0,90 if lab!='paletteWood' else -90,(3200,1440),.405,ctr,mode='tex',shade=0.,bg=(0,0,0))
        im.save(D/(lab+'UV.png'));im.thumbnail((750,474));im.save(D/(lab+'UV.jpg'),quality=97)
        render.close()
if __name__=='__main__':panels();scan()

