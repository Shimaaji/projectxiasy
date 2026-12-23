from ink import *
from rails import rail_meta
def zh(p):
    table={'Jacket':'10 | 湖青外套 · 翻领与双袖','Cape':'12 | 披肩 · 兜帽与内衬','Skirt':'09 | 百褶裙 · 内外层','Legs':'08 | 双腿与短袜','Collar':'11 | 衬衫领尖','Tie':'11 | 领带与结','BowL':'11 | 蝴蝶结.L','BowR':'11 | 蝴蝶结.R','Buckle':'11 | 象牙扣与挂环','PocketL':'10 | 嵌线口袋.L','PocketR':'10 | 嵌线口袋.R','Button15':'10 | 黄铜扣 · 上','Button16':'10 | 黄铜扣 · 下','Yoke':'11 | 衣领内侧','Shirt':'11 | 衬衫前襟'}
    if p.name in table:return table[p.name]
    if p.mat=='Hand':return p.name.replace('06 |','07 |')
    return p.name
def group(p):
    return {'Hand':'07 · 双手','Legs':'08 · 腰腿与短袜','Snow':'06 · 雪花发饰','SnowBase':'06 · 雪花发饰','Buckle':'11 · 领结与衬衫'}.get(p.mat,p.group.replace('08 · 乐福鞋','13 · 乐福鞋').replace('04 · 后发与发旋','04 · 发壳与扎发'))
def family(p):
    return {'Eye':'Eye','Face':'Skin' if p.mat=='Face' else 'Eye','Hair':'Clip' if p.mat in ['Snow','SnowBase'] else 'Hair','Pony':'Hair','Extra':'Hair','Cloth':'Metal' if p.mat in ['Brass','Buckle'] else 'Fabric','Lower':'SkinBody' if p.mat in ['Legs','Hand'] else 'Leather'}[sheet(p)]
def tags(p):
    V=p.v;x,y,z=V.T; X=abs(x)
    if p.mat=='Face':
        return {'颈部过渡':np.unique(p.q[p.ids==899]),'表情 · 眼周':np.where((z>1024)&(z<1066)&(y<-54)&(X>12))[0],'表情 · 唇周':np.where((z>991)&(z<1013)&(X<17)&(y<-62))[0],'耳朵':np.unique(p.q[~np.isin(p.ids,[2,872,873,899])])}
    if p.mat=='Jacket':
        return {'袖.L':np.where(x>133)[0],'袖.R':np.where(x<-133)[0],'袖口':np.where((X>180)&(p.attrs['袖向'][:,2]>-28.))[0],'前襟':np.where((X<73.)&(y<-53.))[0]}
    if p.mat=='Skirt':
        return {'腰口':np.where(z>615)[0],'下摆':np.where(z<499)[0]}
    if p.mat=='Hand':
        return {k:np.unique(p.q[np.isin(p.ids,[i,i+2])]) for i,k in zip([2,5,8,11,14],['拇指','食指','中指','无名指','小指'])}
    if p.mat=='Cape':
        return {'内衬':np.unique(p.q[p.ids!=2]),'兜帽与肩部':np.where((z>915.)|((z>818.)&(y>65)))[0],'下摆':np.where(z<779.)[0]}
    if p.mat=='Legs':
        return {'短袜':np.unique(p.q[np.isin(p.ids,[22,23,711,713])]),'腿.L':np.where(x>0)[0],'腿.R':np.where(x<=0)[0]}
    if p.mat in ['Crown','Hair']:
        d=p.attrs['发根到发梢'][:,0];return {'根':np.where(d<.16)[0],'梢':np.where(d>.77)[0]}
    return {}
def segments(p):
    i,j=edgepairs(p.q)
    a=p.uv.reshape(-1,2);b=np.roll(p.uv,-1,axis=1).reshape(-1,2)
    sel=(lens(a[i]-b[j])>1.e-7)|(lens(a[j]-b[i])>1.e-7)
    return np.sort(np.c_[p.q.ravel()[i[sel]],p.q.ravel()[j[sel]]],axis=1)
def record(m,kind):
    meta=[];out={}
    for i,p in enumerate(m.parts):
        k=str(i)+'_'
        name=zh(p)
        if p.group=='08 · 乐福鞋': name=name.replace('08 |','13 |')
        info=dict(id=i,name=name,group=group(p),src=p.source,orig=p.name,tag=p.params.get('tag',''),mat=p.mat,family=family(p),atlas=sheet(p),image=texfile(sheet(p)).name,quad=len(p.q),line=p.params.get('line',.63))
        assert len(name.encode('utf8'))<63,name
        out[k+'V']=(p.v*.00135).astype('f');out[k+'Q']=p.q.astype('i')
        out[k+'split']=p.params['split'].astype('i')
        out[k+'seams']=segments(p).astype('i')
        uvs={'UVMap':p.uv}
        for t,u in p.uv2.items():
            if t!='Tripo 4K':uvs[t]=u
        info['uvs']=list(uvs)
        for t,u in uvs.items():
            assert u.shape==(*p.q.shape,2),(name,t,u.shape,p.q.shape)
            out[k+'uv'+t]=u.astype('f')
        attrs={};V=tags(p)
        if 'TripoID' in p.attrs:
            v=p.attrs['TripoID'][:,0];native=p.params['native']
            attrs['TripoID']=('POINT','INT',v.astype('i'))
            attrs['TripoFace']=('FACE','INT',np.maximum(-1,native['kept_faces']).astype('i')+1)
            attrs['补线']=('FACE','INT',np.asarray(native['edits'],'i'))
            V['原始点']=np.where(v>0)[0];V['补线点']=np.where(v==0)[0]
            if 'TripoJoin' in p.attrs:
                join=p.attrs['TripoJoin'][:,0].astype('i')
                attrs['TripoJoin']=('POINT','INT',join)
                V['合缝 · 双编号']=np.where(join>0)[0]
        attrs['UV分区']=('FACE','INT',p.params['chart'].astype('i'))
        if p.mat=='Face':attrs['正脸']=('POINT','FLOAT',p.attrs['正脸'].ravel())
        if p.mat in ['Hair','Crown']:
            for key in ['Flow','Radial','发根到发梢']:
                attrs[key]=('POINT','FLOAT_VECTOR' if p.attrs[key].shape[1]==3 else 'FLOAT',p.attrs[key])
        if '着色法向' in p.attrs:out[k+'N']=p.attrs['着色法向'].astype('f')
        if p.params.get('guided'):
            rails,rows,weights=rail_meta(p)
            rails=(rails*.00135).astype('f')
            info['guide']=len(rails[0])
            out[k+'rails']=rails
            for a in range(4):
                attrs['rail.%i'%a]=('POINT','INT',(rows+len(rails[0])*a).astype('i'))
                attrs['rest.%i'%a]=('POINT','FLOAT_VECTOR',rails[a,rows])
                attrs['weight.%i'%a]=('POINT','FLOAT',weights[:,a].astype('f'))
        info['attrs']={}
        for key,(dom,fmt,arr) in attrs.items():
            info['attrs'][key]=[dom,fmt];out[k+'attr'+key]=arr
        info['groups']=[]
        for t,v in V.items():
            if len(v):
                out[k+'grp'+t]=np.asarray(v,'i')
                info['groups'].append(t)
        meta.append(info)
    np.savez(D/('package_'+kind+'.npz'),**out)
    savejson(D/('package_'+kind+'.json'),meta)
    print(kind,len(meta),sorted(set(i['group'] for i in meta)))
if __name__=='__main__':
    m=Model.read('dressed')
    for k in ['main','alt']:record(game_model(k,m=m),k)