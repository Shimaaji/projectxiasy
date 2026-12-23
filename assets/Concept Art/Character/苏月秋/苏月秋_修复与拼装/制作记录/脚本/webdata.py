"""Offline geometry. Ordinary meshes use their saved Blender corners and true polygon borders."""
from base import *
import csv,gzip,io,hashlib,base64
from reference_boards import reference
V=D/'web';V.mkdir(exist_ok=True)
dtype=np.dtype([('p','<f4',3),('n','<i2',3),('uv','<u2',2),('extra','<i2',4),('tag','<u2')]);assert dtype.itemsize==32
FAMILIES=['Fabric','Skin','SkinBody','Hair','Leather','Clip','Metal','Eye']
def transform(k,v):
    if k=='b':return v*1.34
    if k=='h':return (v+[.00845,0.,0.])*.346*1.34+[0,-.01608,1.13632]
    if k=='H':return (v+.001*np.load(D/'lock-measure.npz')['shift'])*.346*1.34+[0,-.01608,1.13632]
    if k in 'Kk':return (v-[.048,0,0])*.401*1.34
    if k=='p':return v*.375
    assert k=='a'
    t=json.loads((C/'水彩盒_轴线.json').read_text('utf8'))
    from propslib import matrix
    return ( (v-np.mean(t['原合页轴'],axis=0)*.001)@matrix(2,t['校正平转角'])+[0,0,.084])*.207
def signed(a):return np.rint(np.clip(a,-1,1)*32767).astype('<i2')
def diagonal(sp):
    # Barycentric component facing the inner diagonal of a quad.
    skip=(np.roll(sp,1,axis=1)-np.roll(sp,-1,axis=1))%2==0
    assert np.all(skip.sum(1)==1)
    return np.argmax(skip,axis=1)
def origin(r):
    if r['kind']!='body':return dict(bag='k',folio='p',case='a')[r['kind']]
    return 'h' if int(r['group'][:2])<=4 and r['mat']!='Neck' else 'b'
def sqlist(v):return [v.min(0).tolist(),v.max(0).tolist()]
def emit(name,packed,split=0):
    x=packed.view('u1').reshape(-1,32)
    if name in ('model','before'):
        # Separate runs for the alternate locks. The roots intentionally match positions and UVs.
        flags=np.zeros(len(x),'u1')
        if split:flags[split:]=1
        values=np.ascontiguousarray(np.c_[x[:,:30],flags]).view('V31').ravel()
        a,j,k=np.unique(values,return_index=True,return_inverse=True)
        ids=np.argsort(j);vin=x[j[ids]].copy();vin[:,30:]=0
        inv=np.argsort(ids)[k].reshape(-1)
        diff=np.diff(inv,prepend=0).astype('i')
        dd=(diff<<1)^(diff>>31)
        assert dd.min()>=0 and dd.max()<=65535
        tags=x[::3,30]
        assert np.array_equal(np.repeat(tags,3),packed['tag'])
        check=vin[np.cumsum((dd>>1)^-(dd&1))]
        check[:,30]=np.repeat(tags,3)
        assert np.array_equal(check,x)
        b=np.array([len(x),len(vin)],'<u4').tobytes()+vin.T.tobytes()+dd.astype('<u2').view('u1').reshape(-1,2).T.tobytes()+tags.tobytes()
    else:
        b=x.T.tobytes()
    chunk=gzip.compress(b,compresslevel=5,mtime=0)
    (V/(name+'.gz')).write_bytes(chunk)
    print(name,len(packed),'vertices',len(chunk)//1024,'KiB',flush=True)
def writegeo():
    source=json.loads((D/'package.json').read_text('utf8'))
    original=source['entries'];e=original+source['portrait']
    data_by_key={r['key']:r for r in original}
    data=dict(np.load(D/'package.npz'));m=dict(np.load(D/'livegeom.npz'))
    with (T/'部件选区'/'部件与颜色.csv').open(encoding='utf-8-sig') as file:
        cols={r['网格名称']:r for r in csv.DictReader(file)}
    objects=[];parts=[];offset=0
    for oid,r in enumerate(e):
        key=r['key'];v=m[key+'p'];q=data[key+'q']
        sp=m[key+'split'];s=sp.ravel()
        indices=m[key+'vidx'][s]
        assert np.array_equal(q.ravel()[s],indices) and np.max(abs(v-data[key+'v']))<.0000002
        assert (sp//4==sp[:,0:1]//4).all() and len(sp)==2*len(q)
        tag=diagonal(sp)
        codes=data.get(key+'attr.补线',np.full(len(q),4)).ravel()
        corners=np.zeros(len(s),dtype)
        corners['p']=v[indices]
        corners['n']=signed(m[key+'n'][s])
        corners['uv']=np.rint(m[key+'uv'][s]*65535)
        if r['family']=='Skin':
            corners['extra'][:,:2]=signed(data[key+'uv.Face_SDF'].reshape(-1,2)[s])
            corners['extra'][:,2]=signed(data[key+'attr.正脸'].ravel()[indices])
        if r['family']=='Hair':
            corners['extra'][:,:3]=signed(data[key+'attr.Flow'][indices])
            corners['extra'][:,3]=signed(data[key+'attr.RootTip'].ravel()[indices])
        corners['tag']=np.repeat(tag+codes[sp[:,0]//4]*4,3)
        parent=data_by_key.get(r.get('equivalent'),r)
        part=cols[parent['name']]
        oid=int(parent['key'][1:-1])
        stat={k:r[k] for k in ['name','group','vertices','faces','source','strap','hinge','guide']}
        stat.update(id=oid+1,off=offset,count=len(corners),atlas=int(r['image'][:2]),rgb=part['色值'],layer=part['PSD 图层组'],type=origin(r),family=FAMILIES.index(r['family']),bounds=sqlist(v),ops=np.bincount(codes,minlength=5)[:5])
        objects.append(stat)
        parts.append(corners);offset+=len(corners)
    emit('model',np.concatenate(parts),sum(len(a) for a in parts[:len(original)]))
    print('H tris',sum(o['count']//3 for o in objects[:len(original)] if o['type']=='h'))
    sn=[]
    for i,key in enumerate('hbkpa'):
        r=raw(key);v=transform(key,r['v']);tri=r['tri'];ind=tri.ravel()
        c=np.zeros(len(ind),dtype)
        c['p']=v[ind];c['n']=signed(norm(v,tri)[ind])
        if key!='h':c['uv']=np.rint(r['uv'][r['loops'].ravel()]*65535)
        loops=r['loops'];start=np.r_[0,np.cumsum(r['sizes'])]
        poly=np.searchsorted(start,loops[:,0],side='right')-1
        assert np.all((loops>=start[poly,None])&(loops<start[poly+1,None]))
        q=r['sizes'][poly]==4
        hide=np.full(len(tri),3)
        hide[q]=diagonal(loops[q])
        c['tag']=np.repeat(hide,3)
        sn.append(dict(type=key,off=offset-sum(g['count'] for g in objects),count=len(c),atlas=0 if i==0 else i+8,faces=len(r['sizes']),vertices=len(v),tri=len(tri),quads=int((r['sizes']==4).sum()),bounds=sqlist(v)))
        offset+=len(c);parts.append(c)
    emit('before',np.concatenate(parts[len(e):]))
    high=[]
    for key in 'HK':
        r=np.load(D/(key+'view.npz'))
        v=transform(key,r['v']);c=np.zeros(len(v),dtype)
        c['p']=v;c['n']=signed(r['n']);c['tag']=3
        c['extra'][:,:3]=signed(r['c']/255.)
        f=r['f'].astype('<i4')
        # Morton order preserves triangles and improves GPU cache locality.
        mid=v[f].mean(1);pos=np.rint((mid-mid.min(0))/np.ptp(mid,axis=0)*1023).astype('u4')
        morton=np.zeros(len(f),'u4')
        for sh in range(10):
            for j in range(3):
                morton|=((pos[:,j]>>sh)&1)<<(3*sh+j)
        f=f[np.argsort(morton)]
        _,first=np.unique(f.ravel(),return_index=True)
        order=np.argsort(first)
        assert len(order)==len(v)
        f=np.argsort(order).astype('<i4')[f]
        c=c[order]
        emit('proxy'+key,c)
        delta=np.diff(f.astype('<i4').ravel(),prepend=np.int32(0)).astype('<i4')
        diff=((delta<<1)^(delta>>31)).astype('<u4')
        assert np.array_equal(np.cumsum((diff>>1).astype('i')^-(diff.astype('i')&1)),f.ravel())
        (V/('index'+key+'.gz')).write_bytes(gzip.compress(diff.view('u1').reshape(-1,4).T.tobytes(),compresslevel=6,mtime=0))
        high.append(dict(type=key.lower(),vertices=len(v),count=f.size,full=len(np.load(D/(key+'high.npz'))['tri']),bounds=sqlist(v)))
    savejson(V/'geo.json',dict(objects=objects[:len(original)],natural=objects[len(original):],low=sn,high=high))

def webpic(name,im,limit,q=92,lossless=False):
    if not isinstance(im,Image.Image):im=Image.open(im)
    im.thumbnail((limit,limit),Image.Resampling.LANCZOS)
    im.convert('RGB').save(V/(name+'.webp'),quality=q,method=4,lossless=lossless)
def pictures():
    titles=[None]
    for i,fn in enumerate(sorted(T.glob('*_BaseColor.png')),1):
        webpic('t'+str(i),fn,2048,96,i<=2)
        titles.append(fn.name)
        print(fn.name,flush=True)
    for j,k in enumerate('bkpa',9):webpic('t'+str(j),tex(k),1600,94)
    # An 8-bit copy of the directional threshold map is sufficient for WebGL.
    sdf=np.asarray(Image.open(T/'09_面部方向阴影_SDF.png'))
    Image.fromarray(np.rint(sdf/257.).astype('u1')).save(V/'sdf.png')
    lib=[]
    for p in sorted([*P.glob('*.jpg'),*(P/'对照与检查').glob('*.jpg')]):
        idx=int(p.name[:2]);assert idx==1+len(lib)
        webpic('p'+str(idx),p,1980,87)
        lib.append(p.stem)
    print(len(lib),'still plates',flush=True)
    refs={}
    for key,i in zip(('all','head','body','bag','folio','case'),(1,2,3,6,7,8)):
        refs[key]=[]
        for j,name in enumerate(('正面','侧面','背面')):
            im=reference(i,name)
            name='r'+str(i)+'_'+str(j)
            webpic(name,im,1390,94)
            refs[key].append(name)
    savejson(V/'media.json',dict(titles=titles,refs=refs,lib=lib))
def b64(p):
    return base64.b64encode(p.read_bytes()).decode('ascii')
def assemble():
    geo=json.loads((V/'geo.json').read_text('utf8'))
    media=json.loads((V/'media.json').read_text('utf8'))
    media['cuts']=json.loads((V/'cuts.json').read_text('utf8'))
    gaps=json.loads((C/'装配间距_静态.json').read_text('utf8'))['measures']
    ear=json.loads((C/'耳廓避让.json').read_text('utf8'))['after']
    media['gaps']=[]
    for r in [{'test':name+'耳外缘与后发',**ear[key]['closest']} for name,key in [('左','L'),('右','R')]]+gaps:
        media['gaps'].append({k:r[k] for k in ('test','a','b','distance_mm','start_mm','end_mm')})
    assets={p.stem:b64(p) for p in sorted(V.iterdir()) if p.suffix in ('.png','.webp','.gz')}
    for key in ['indexH','proxyH','indexK','proxyK','model','before','t1','t12','sdf','r8_2','p20','p23']:assert key in assets
    src=Path(__file__).parent
    content=(src/'review.html').read_text('utf-8-sig')
    for token,val in {'STYLE':(src/'review.css').read_text('utf-8-sig'),'LOGIC':(src/'measures.js').read_text('utf-8-sig')+'\n'+(src/'review.js').read_text('utf-8-sig'),'RENDER':(src/'webgl.js').read_text('utf-8-sig'),'MANIFEST':json.dumps({**geo,**media},ensure_ascii=False,separators=(',',':')),'FILES':json.dumps(assets,separators=(',',':'))}.items():
        assert content.count('@@'+token+'@@')==1,token
        content=content.replace('@@'+token+'@@',val)
    to=O/'苏月秋_离线审模.html'
    to.write_text(content,'utf8')
    print(len(assets),'files',round(to.stat().st_size/2**20,2),'MiB')
if __name__=='__main__':
    for op in sys.argv[1:] or ('writegeo','pictures','assemble'):globals()[op]()

