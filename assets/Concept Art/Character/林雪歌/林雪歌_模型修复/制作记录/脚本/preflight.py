from parcel import *
import review_test
from playwright.sync_api import sync_playwright
def verify_release():
    result=doc('parcel')
    assert sha(target)==result['sha256']
    root=portable/'unzip'/label
    assert result['links']==links(root,paths())
    for path in paths()+[manifest.name]:
        assert sha(root/path)==sha(O/path)
    orig=json.loads((W/'原件校验.json').read_text('utf-8-sig'))
    assert len(orig)==8 and all(sha(Path(q['Path'])).upper()==q['Hash'].upper() for q in orig)
    result['original_hashes_match']=len(orig)
    result['portable']={}
    for k in ('main','alt'):
        a,b=(doc(f'portable_{run}_{k}') for run in ('single','unzip'))
        assert a['hash']==b['hash']==sha(main if k=='main' else alt)
        assert a['external_files']==0 and b['external_files']==7
        assert a['controllers']==b['controllers']==(6 if k=='main' else 1)
        assert a['scenes']==b['scenes'] and len(a['scenes'])==2
        assert all(q['sha256']==sha(root/'贴图'/f)==a['textures'][f]['sha256'] for f,q in b['textures'].items())
        deltas=[]
        for s in ['01','02']:
            x,y=[np.array(Image.open(C/f'portable_{run}_{k}_{s}.png').convert('RGBA')).astype('i') for run in ('single','unzip')]
            assert x.shape==y.shape and (x[:,:,3]>0).sum()>10000
            d=np.abs(x-y)
            deltas.append(dict(scene=s,identical=bool(np.array_equal(x,y)),max=int(d.max()),mean=float(d.mean()),resolution=list(x.shape[:2][::-1])))
            print('compare',k,deltas[-1],flush=True)
            assert d.mean()<.005
        result['portable'][k]=dict(scenes=b['scenes'],renders_single_vs_unzip=deltas,sha256=b['hash'],curves=b['controllers'],packed_equal=len(b['textures']),autoexec=b['scripts'])
    review_test.VIEWER=root/viewer.name
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True)
        p,e,r=review_test.page_open(b,(1536,950),offline=True)
        def click(sel):
            p.locator(sel).click()
            p.wait_for_function('()=>!scheduled && $("splash").hidden')
            assert p.evaluate('()=>gl.getError()')==0
        checks=[]
        for key,count,allfaces,contacts in [('C',2,46533,0),('B',80,86452,107),('A',85,89475,120)]:
            click('[data-v="'+key+'"]')
            click('[data-look="2"]')
            q=p.evaluate('()=>[S.ver,parts().length,parts().reduce((n,p)=>n+p.quads,0)]')
            assert q==[key,count,allfaces],q
            if contacts:
                click('#inspection')
                assert p.evaluate('()=>listContact().length')==contacts
                p.locator('#zone').select_option(value='眼眶与眼部叠层')
                click('#nextContact')
                assert p.evaluate('()=>parts().filter(visible).length')==2
                click('#endInspection')
            checks.append([*q,contacts])
        click('#reset');click('[data-look="1"]');click('#mesh')
        assert p.evaluate('()=>!!S.pin&&!!fromMap(S.pin.u,S.pin.v)')
        review_test.capture(p,'offline_unzip')
        click('[data-look="3"]');click('#capeflag')
        assert p.evaluate('()=>!parts().filter(isCape).some(visible)')
        assert not e and not r
        result['offline_browser']=dict(version=b.version,network='disabled',requests=r,errors=e,versions_meshes_quads_pairs=checks,uv_lookup=True,cape_hide=True,sha256=sha(review_test.VIEWER))
        b.close()
    print('Verified zip, originals, portable render and offline viewer',result['offline_browser'],flush=True)
    savejson(W/'交付复核.json',result)
if __name__=='__main__':verify_release()
