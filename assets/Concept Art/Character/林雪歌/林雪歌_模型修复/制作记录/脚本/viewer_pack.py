from artsuite import *
import base64,gzip,hashlib
from render import pal
from pathlib import Path
DATA=D/'审模数据';DATA.mkdir(exist_ok=True)
VIEWER=O/'林雪歌_审模.html'
FAMILIES=['Raw','Eye','Skin','Hair','Fabric','SkinBody','Leather','Metal','Clip']
def geometry():
    manifest=[];offset=0
    def part(data,v,f,normal,uv,diagonal,faceId,aux):
        nonlocal offset
        per=np.column_stack([v[f.ravel()],normal[f.ravel()],uv.reshape(-1,2),aux.reshape(-1,4),np.repeat(diagonal,3),np.repeat(faceId,3)]).astype('<f')
        assert per.shape==(len(f)*3,14) and np.isfinite(per).all()
        data['bmin']=v.min(0).tolist();data['bmax']=v.max(0).tolist()
        data.update(verts=len(v),start=offset,count=len(per),cid=len(manifest)+1,color=pal(len(manifest)))
        manifest.append(data);offset+=len(per)
        writer.write(per.tobytes())
    paths={k:texfile(k) for k in sheets}
    paths['Shadow']=T/'07_面部方向阴影_SDF.png'
    with gzip.open(DATA/'scene.bin.gz','wb',compresslevel=5) as writer:
        for kind in ['main','alt']:
            m=reopened(kind)
            batch=np.load(D/('package_'+kind+'.npz'));rows=json.loads((D/f'package_{kind}.json').read_text('utf-8'))
            if kind=='main':primary=m
            for row,p in zip(rows,m.parts):
                if kind=='alt' and row['atlas']!='Extra':
                    old=primary.get(p.name)
                    assert np.array_equal(old.v,p.v) and np.array_equal(old.q,p.q) and np.array_equal(old.uv,p.uv)
                    continue
                key=str(row['id'])+'_'
                v=(p.v*.00135).astype('f')
                sp=p.params['split'];f=p.q.ravel()[sp]
                uv=p.uv.reshape(-1,2)[sp]
                nor=batch[key+'N'] if key+'N' in batch else norm(v,f)
                extra=np.zeros((*f.shape,4),'f')
                if row['family']=='Skin':
                    extra[:,:,:2]=batch[key+'uvFace_SDF'].reshape(-1,2)[sp]
                    extra[:,:,2]=batch[key+'attr正脸'].reshape(-1)[f]
                elif row['family']=='Hair':
                    extra[:,:,:3]=batch[key+'attrFlow'][f]
                    extra[:,:,3]=batch[key+'attr发根到发梢'].ravel()[f]
                diag=((np.roll(sp,1,1)-np.roll(sp,-1,1))%2==0).argmax(1)
                info=dict(title=row['name'],group=row['group'],atlas=row['atlas'],fam=FAMILIES.index(row['family']),quads=len(p.q),tris=0,role='A' if row['atlas']=='Pony' else 'B' if row['atlas']=='Extra' else 'both')
                part(info,v,f,nor,uv,diag,sp[:,0]//4,extra)
        for i,s in enumerate(['j','k']):
            v,f,u,z,q,uv=n.Q(s)
            v=v*.001
            if i==0:v=(v+[.08549,0.,0.])*.286+[.0008,-.015,.939]
            v=(v*1.35).astype('f')
            pi=np.repeat(np.arange(len(z)),z-2)
            base=np.cumsum(z)-z;faces=q[base[pi,None]+np.minimum(z[pi,None]-1,np.arange(4))]
            order=(f[:,:,None]==faces[:,None]).argmax(2)
            assert (faces[np.arange(len(f))[:,None],order]==f).all()
            diag=((np.roll(order,1,1)-np.roll(order,-1,1))%2==0).argmax(1)
            diag[z[pi]==3]=-1
            atlas=['RawHead','RawBody'][i]
            info=dict(title=['直出 | 头部与发型','直出 | 身体与服装'][i],group='Tripo 四边面原件',atlas=atlas,fam=0,quads=int((z==4).sum()),tris=int((z==3).sum()),role='C')
            extra=np.zeros((*f.shape,4),'f')
            paths[atlas]=next((D/('quad_head' if i==0 else 'quad_body')).rglob('*.jpg'))
            part(info,v,f,norm(v,f),u,diag,pi,extra)
    assert len(manifest)==88
    savejson(DATA/'model.json',dict(parts=manifest,images={k:str(path) for k,path in paths.items()}))
    print('draw vertices',offset,'data MB',round((DATA/'scene.bin.gz').stat().st_size/1.e6,3))
def assemble():
    folder=Path(__file__).parent
    st=json.loads((DATA/'model.json').read_text('utf-8'))
    js="'use strict';\n"+(folder/'contactui.js').read_text('utf-8')+'\n'+(folder/'review.js').read_text('utf-8')
    template=(folder/'review.html').read_text('utf-8')
    def encode(f):return base64.b64encode(Path(f).read_bytes()).decode('ascii')
    textures={k:dict(label=Path(v).name,size=Image.open(v).width,src='data:image/'+('png' if v.endswith('.png') else 'jpeg')+';base64,'+encode(v)) for k,v in st['images'].items()}
    z=encode(DATA/'scene.bin.gz')
    contacts={mode:json.loads((D/f'contact_{tag}.json').read_text('utf-8')) for mode,tag in [('A','main'),('B','alt')]}
    scene=json.dumps(dict(parts=st['parts'],images=textures,contacts=contacts),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    h=template.replace('/*BROWSER*/',js).replace('%SCENE%',scene).replace('%GZIP%',z)
    output=VIEWER.with_suffix('.writing')
    output.write_text(h,encoding='utf-8')
    output.replace(VIEWER)
    print('Viewer',VIEWER.stat().st_size,hashlib.sha256(VIEWER.read_bytes()).hexdigest())
if __name__=='__main__':
    if 'fast' not in sys.argv:geometry()
    if 'geo' not in sys.argv:assemble()