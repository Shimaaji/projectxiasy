from meshlib import *
import trimesh
def sliced(p,axis,h):
    m=trimesh.Trimesh(vertices=p.v,faces=tris(p.q),process=False)
    return trimesh.intersections.mesh_plane(m,np.eye(3)[axis],np.eye(3)[axis]*h)
def diagram(m,colors,axes=(1,2),lims=(-130,130,570,720),pos=[0,40,75,100],scale=2,save='plot',cols=2):
    z=3-sum(axes)
    x0,x1,y0,y1=lims
    imgs=[]
    for h in pos:
        im=Image.new('RGB',(round((x1-x0)*scale)+20,round((y1-y0)*scale)+20),'#f9fafb');d=ImageDraw.Draw(im)
        def conv(x,y):return ((x-x0)*scale+10,(y1-y)*scale+10)
        for x in range(x0,x1+1,20):
            d.line([conv(x,y0),conv(x,y1)],fill='#e2e6ea')
        for y in range(y0,y1+1,20):
            d.line([conv(x0,y),conv(x1,y)],fill='#e2e6ea')
        for p in m.parts:
            if p.name not in colors: continue
            a=sliced(p,z,h)
            for seg in a:d.line([conv(*pt[list(axes)]) for pt in seg],fill=colors[p.name],width=2)
        imgs.append(title(im,h,17))
    grid(imgs,cols,gap=2).save(C/(save+'.png'))
def waist(m):
    diagram(m,dict(Jacket='#3689ab',Legs='#ee7777',Skirt='#4d4d50'),scale=2)
    diagram(m,dict(Jacket='#3689ab',Collar='#685499',Cape='#68aa28',Shirt='#ee7777',Tie='#353250'),lims=(-130,130,720,1000),scale=1.88,pos=[4,20,60,158],save='plotup')
if __name__=='__main__':waist(Model.read('directk'))
