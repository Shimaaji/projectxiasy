from pathlib import Path
from ink import *
from render import Preview,ctx,gl
from align import field,sample
S=D/'stills'
def neutral():
    # Use the supplied mesh positions directly with a common framing, incl. the high scans.
    for (id,stem,views,center,scale) in [
        ('h','final_head',[(0,0),(90,0),(180,0),(33,5)],(0,0,.5),1.095),
        ('k','bag3',[(0,0),(-90,0),(180,0),(-35,7)],(0,0,.5),1.115),
        ('b','model',[(0,0),(180,0),(41,5)],(0.,0.,.5),1.085),
        ('p','canvases',[(0,0),(90,0),(44,6)],(0.,0.,.5),1.12),
        ('a','watercolor',[(0,43),(68,21)],(0.,-.045,.145),.84)]:
        m=Model.read(stem)
        orig=raw(id)
        v=orig['v']
        if id=='h':v=v+[.00845,0.,0.]
        if id=='a':
            from propslib import matrix
            t=json.loads((C/'水彩盒_轴线.json').read_text('utf8'))
            v=(v-np.mean(t['原合页轴'],axis=0)*.001)@matrix(2,t['校正平转角'])+[0,0,.084]
        models=[('low',{0:(v,orig['tri'])},None)]
        parts=[p for p in m.parts if (id!='h' or p.params.get('head')) and (id!='b' or not p.params.get('head')) and (id!='k' or p.params.get('strap')!='wear')]
        stage={}
        for i,p in enumerate(parts):
            coords=p.v/1000.
            if id=='h':coords=(coords-[0.,-.012,.848])/.346
            stage[i]=(coords,p.q.ravel()[p.params['split']])
        models.append(('edit',stage,None))
        tally={}
        if id in 'hk':
            data=np.load(D/(id.upper()+'high.npz'))
            pts=data['v']
            if id=='h':pts=pts+.001*np.load(D/'lock-measure.npz')['shift']
            models.insert(1,('high',{0:(pts,data['tri'],None,data['n'])},None))
        for leader,geo,tex in models:
            prev=Preview(geo);tally[leader]=int(sum(len(g[1]) for g in geo.values()))
            for j,(az,el) in enumerate(views):
                w=1330 if id=='a' else 1200
                im,dep=prev.draw(az,el,(w,1170),scale,center,mode={k:(240,233,220) for k in geo},shade=1.,bg=(255,255,255),aa=1,depth=True)
                img=im.convert('RGBA');img.putalpha(Image.fromarray(((dep>-2.)*255).astype('uint8')))
                img.save(S/(leader+id+str(j)+'.png'))
            prev.close()
        print(id,tally,flush=True)
def topology(parts,tag,ang,el,ctr,height,w=1700,h=1600,aa=2):
    program=ctx.program(vertex_shader="""#version 330
        in vec3 position; in vec3 normal;
        uniform vec3 center; uniform vec3 factor; uniform mat3 view; uniform float offset;
        out vec3 N;
        void main() {
            gl_Position = vec4((view * (position-center))*factor,1.);
            gl_Position.z += offset;
            N=view * normal;
        }""",fragment_shader="""#version 330
        in vec3 N; out vec4 result;
        uniform vec3 tint; uniform float weight;
        void main(){
            vec3 n=normalize(N);
            if(!gl_FrontFacing)n=-n;
            float p=.824+.152*dot(n,normalize(vec3(.66,.78,.9)))+.051*abs(n.z);
            result=vec4(tint*mix(p,1.,weight),1.);
        }""")
    fb=ctx.simple_framebuffer((w*aa,h*aa),components=4)
    fb.use();fb.clear(1,1,1,0,depth=1.)
    ctx.enable_only(gl.DEPTH_TEST)
    program['view'].write(view(ang,el).T.astype('f').tobytes());program['center'].value=ctr;program['factor'].value=(2*h/(height*w),2/height,-.74)
    va=[]
    for j,p in enumerate(parts):
        v=p.v*.001
        n=p.attrs['法向']
        # Draw true quad edges. Use the Blender face tessellation for depth only.
        f=p.q.ravel()[p.params['split']]
        e=np.c_[p.q.ravel(),np.roll(p.q,-1,1).ravel()]
        vbo=ctx.buffer(np.column_stack((v,n)).astype('f').tobytes())
        tb=ctx.buffer(f.astype('i').tobytes());eb=ctx.buffer(e.astype('i').tobytes())
        fmt=[(vbo,'3f 3f','position','normal')]
        ta=ctx.vertex_array(program,fmt,index_buffer=tb)
        ea=ctx.vertex_array(program,fmt,index_buffer=eb)
        va.append([ta,ea,vbo,tb,eb])
        program['offset'].value=0.;program['weight'].value=0.
        c=(.97,.85,.74) if p.mat in ['Face','Leg','Hand','Neck'] else (.92,.905,.83) if j%2 else (.854,.92,.874)
        program['tint'].value=c;ta.render()
    program['offset'].value=-.000115;program['weight'].value=1.
    ctx.line_width=1.85
    for i,p in enumerate(parts):
        program['tint'].value=(.36,.215,.17) if 'native' in p.params else (.09,.277,.237)
        va[i][1].render(mode=gl.LINES)
    img=Image.frombytes('RGBA',fb.size,fb.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    img.resize((w,h),Image.Resampling.LANCZOS).save(S/(tag+'.png'))
    for a in va:
        for x in a:x.release()
    ctx.line_width=1.;fb.release();program.release()
def wireviews():
    main=Model.read('model')
    topology(main.parts,'topfull',-19,1,(0.,0.,.594),1.27,1620,2920)
    topology(main.parts,'tophead',15,3,(.01,-.026,1.065),.333,1800,1700)
    topology([p for p in main.parts if p.mat=='Face' or p.name.startswith('02')],'topface',-15,0,(0,-.017,1.06),.198,1910,1400)
    topology(main.parts,'tophands',17,2,(.273,-.057,.632),.172,1640,1660)
    topology(main.parts,'topcollar',12,6,(0,-.062,.9),.252,1600,1220)
    topology([p for p in Model.read('bag3').parts if p.params.get('strap')!='wear'],'topbag',-26,7,(0,-.05,.5),1.135,1860,1950)
    topology(Model.read('watercolor').parts,'toppaint',-15,35,(.0,-.056,.13),.724,1790,1240)
if __name__=='__main__':
    for task in sys.argv[1:]:globals()[task]()
