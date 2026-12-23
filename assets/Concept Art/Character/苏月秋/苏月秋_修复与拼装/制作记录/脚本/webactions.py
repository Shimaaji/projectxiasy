"""Exercise the additional head state, intersection lines and pins with the real offline page."""
from webqa import *
import math
def raster(t):
    return t.evaluate("""()=>{
        const cv=$('tracecanvas'),r=cv.getBoundingClientRect(),b=cam.getBoundingClientRect(),a=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;
        let n=0,left=0,red=0,cyan=0,x0=cv.width,x1=-1,y0=cv.height,y1=-1;
        for(let i=0;i<a.length;i+=4){
            if(a[i+3]<72)continue;
            let j=i/4,x=j%cv.width,y=Math.floor(j/cv.width);
            if(a[i]-a[i+1]>65)red++;
            if(a[i+1]-a[i]>65)cyan++;
            if(x<cv.width*.5)left++;
            n++;x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1)
        }
        return {n,left,red,cyan,pixelBounds:[x0,y0,x1,y1],maxDifference:Math.max(Math.abs(r.x-b.x),Math.abs(r.y-b.y),Math.abs(r.width-b.width),Math.abs(r.height-b.height)),mode:checkView.mode,visible:visible().length,pairs:checkView.list.length,selection:checkView.key};
    }""")
def pair(t,key):
    t.select_option('#pair',value=key);ready(t);assert t.evaluate('checkView.key')==key
def checkactions(t,state,pixels,css):
    result={}
    sample(t,'head','high');click(t,css('angle',1))
    def hair():
        return dict(view=state(t),locks=t.evaluate('all.slice(18,20).map(p=>[p.name,p.off,p.layer])'),raster=pixels(t),camera=t.evaluate('[st.center,st.az,st.el,st.span]'))
    first=hair()
    assert first['locks'][0][0].endswith('垂发.L')
    click(t,css('fall','fitted'));second=hair();shot(t,'fitted')
    assert first['camera']==second['camera'] and first['raster'][0]['hash']==second['raster'][0]['hash']
    assert first['raster'][1]['hash']!=second['raster'][1]['hash'] and second['locks'][0][0].endswith('长鬓发.L')
    click(t,css('fall','loose'));restored=hair();shot(t,'natural')
    assert first==restored
    result['head']={'natural':first,'fitted':second,'restored':True}
    click(t,'#trace');t.locator('#pair').wait_for(state='visible');ready(t)
    test=raster(t);assert test['pairs']==83 and test['left']==0 and test['red']>100 and test['maxDifference']<.5,test
    result['head_lines']=test
    click(t,'#apart');pair(t,'g左耳外缘与后发')
    click(t,'#justpair');click(t,'#framepair')
    result['ear']=test=raster(t);shot(t,'leftpinna')
    assert test['visible']==2 and test['cyan']>5 and not test['left']
    click(t,'#endcheck');assert state(t)['visible']==50
    sample(t,'all')
    assert t.evaluate("all[18].name.endsWith('长鬓发.L')")
    sample(t,'wear');click(t,'#trace')
    result['wear']=test=raster(t);assert test['pairs']==213 and test['red']>100 and test['maxDifference']<.5,test
    click(t,'#apart');pair(t,'g贴肩衬带右与开衫')
    assert '1.024' in t.locator('#tracenote').text_content()
    click(t,'#justpair');click(t,'#framepair');shot(t,'shoulder')
    result['strap']=test=raster(t)
    assert test['visible']==2 and test['cyan']>5 and test['mode']==1
    click(t,'#endcheck');assert state(t)['visible']==128
    sample(t,'case');click(t,'#trace')
    result['case']=test=raster(t);assert test['pairs']>5 and test['red']>100
    pair(t,'c159_160')
    check=[]
    for a in ['123.96','0','180']:
        click(t,css('open',a));az=float(a)
        actual=t.evaluate('traceData(checkView.row)');points=np.array(actual)
        pivot=np.array([0.,0.,.017388])
        if az==123.96:off=points-pivot
        phi=math.radians(123.96-az);c=math.cos(phi);s=math.sin(phi)
        expected=off@np.array([[1,0,0],[0,c,s],[0,-s,c]])+pivot
        diff=abs(expected-points).max()
        q=raster(t)
        assert diff<1.e-8 and q['red']>40 and q['maxDifference']<.5,q
        check.append({'angle':az,'error_m':float(diff),'overlay':q})
        if a=='180':shot(t,'lidtrace')
    assert len(set(tuple(c['overlay']['pixelBounds']) for c in check))==3
    result['lid_traces']=check
    click(t,'#endcheck')
    return result
if __name__=='__main__':
    from webproof import state,pixels,css
    with sync_playwright() as pw:
        web,t,err,urls=page(pw,1440,900)
        try:
            ready(t);print(checkactions(t,state,pixels,css));assert not err and not urls
        except Exception:
            shot(t,'curvefault');print(state(t),raster(t));raise
        finally:web.close()

