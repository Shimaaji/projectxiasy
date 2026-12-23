"""Compare Eevee renders made by an isolated copy containing only the .blend."""
from base import *
from packlayers import digest
def compare():
    src=O/'苏月秋_四边面修复.blend'
    dest=D/'only-blend'/src.name
    assert list(dest.parent.iterdir())==[dest] and digest(src)==digest(dest)
    before=D/'orbit_stand';after=D/'orbit_embedded'
    stats={}
    def match(section,pairs):
        same=0;delta=[]
        for a,b in pairs:
            if digest(a)==digest(b):same+=1;continue
            x=np.asarray(Image.open(a));y=np.asarray(Image.open(b))
            assert x.shape==y.shape and x.shape[-1]==4
            if np.array_equal(x,y):same+=1;continue
            e=np.abs(x.astype('i2')-y)
            if not e.any():same+=1
            else:delta.append(dict(file=b.name,changed_pixels=int((e>0).any(2).sum()),max=int(e.max()),mean=float(e.mean())))
        stats[section]=dict(matched_rgba=same,frames=same+len(delta),differing=delta)
        print(section,same,'identical',len(delta),'differences',delta[:1])
    for stem in ['full','face','bag']:
        pairs=[(before/(stem+f'{i:03}.png'),after/(stem+f'{i:03}.png'))for i in range(360)]
        match(stem,pairs)
    still=[p for p in (D/'isolated-views').glob('*.png')]
    assert len(still)>=5
    match('props_and_head',[(D/'stills'/b.name,b) for b in still])
    video=next(P.glob('*.mp4'))
    frames=json.loads((C/'转台校验.json').read_text('utf8'))
    assert frames['frames']==360
    savejson(C/'内嵌贴图_单文件复测.json',dict(source_sha256=digest(src),movie_sha256=digest(video),method='Rendered the standalone Blender file with no sibling texture directory. Byte-identical PNG or identical 8-bit RGBA pixels count as a match. Compared to the in-project frames. Final video encoded from the standalone run.',checks=stats))
if __name__=='__main__':compare()

