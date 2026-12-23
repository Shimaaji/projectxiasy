// Independent decoder and byte compositing check, run from a separate temporary Node environment.
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto'), assert = require('node:assert/strict');
const from = require('node:module').createRequire(path.resolve('package.json'));
const ag = from('ag-psd'), PNG = from('pngjs').PNG;
const staging=path.dirname(process.cwd()), src = process.argv[2] || path.join(staging,'分层源文件');
const root=path.resolve(__dirname,'..','..'), work=path.join(root,'制作记录','检查');
ag.initializeCanvas(()=>{throw new Error('Unexpected canvas')},(width,height)=>({width,height,data:new Uint8ClampedArray(width*height*4)}));
const map={'01':'Face','02':'Eye','03':'Hair','04':'Pony','04B':'Extra','05':'Cloth','06':'Lower'};
const summary=[];
function loadPng(where,name){return PNG.sync.read(fs.readFileSync(path.join(where,name)));}
function check(file){
  const stream=fs.readFileSync(path.join(src,file)), tag=map[file.split('_')[0]];
  const sd=JSON.parse(fs.readFileSync(path.join(work,tag+'_psd.json'),'utf8'));
  assert.equal(crypto.createHash('sha256').update(stream).digest('hex'),sd.sha256);
  const psd=ag.readPsd(stream,{useImageData:true,skipThumbnail:true});
  const name=file.replace(/\.psd$/,'.png'),png=loadPng(path.join(root,'贴图'),name);
  assert.equal(psd.width,png.width); assert.equal(psd.height,png.height);
  assert.equal(psd.children.length,sd.groups+2);
  assert.equal(psd.children.at(-1).children.filter(c=>c.hidden).length,2);
  const merged=psd.imageData.data;
  assert.deepEqual(Buffer.from(merged.buffer,merged.byteOffset,merged.byteLength),png.data);
  function mix(hide){
    const target=Buffer.alloc(png.width*png.height*4);
    let count=0;
    function draw(l){
      if(l.hidden || hide.includes(l.name)) return;
      assert.equal(l.opacity,1);assert(l.name&&!l.name.includes('?'));
      if(l.children){assert.equal(l.blendMode,'pass through');for(const c of l.children)draw(c);return;}
      const img=l.imageData,data=img.data,m=l.blendMode;
      assert(['linear dodge','linear burn','normal'].includes(m),m);
      const func=(m==='linear burn'?1:m==='linear dodge'?2:0);
      count++;
      let k=0;
      for(let j=0;j<img.height;j++){
        let p=((j+l.top)*png.width+l.left)*4;
        for(let i=0;i<img.width;i++,k+=4,p+=4){
          const alpha=data[k+3];if(alpha===0)continue;
          for(let ch=0;ch<3;ch++){
            const old=target[p+ch],v=data[k+ch];
            const active=func===0?v:func===1?Math.max(0,old+v-255):Math.min(255,old+v);
            target[p+ch]=alpha===255?active:Math.round((active*alpha+old*(255-alpha))/255);
          }
          target[p+3]=255;
        }
      }
    }
    for(const child of psd.children)draw(child);
    let ref=hide.length?loadPng(path.join(staging,'切换'),name).data:png.data;
    assert(target.equals(ref),file+' result mismatch');
    return count;
  }
  const visible=mix([]),other=mix(sd.switch_layers);
  assert.equal(visible,sd.detail_layers+1);
  assert(other<visible);
  console.log(file,'OK',visible,other);
  summary.push({file,sha256:sd.sha256,visible_incl_backdrop:visible,variant_visible:other,preview_equal:true,from_layers_equal:true,switched_equal:true});
}
for(const file of fs.readdirSync(src).filter(n=>n.endsWith('.psd')).sort()){
  check(file);
  if(global.gc)global.gc();
}
assert.equal(summary.length,7);
fs.writeFileSync(path.join(work,process.argv[2]?'psd_second_unzip.json':'psd_second.json'),JSON.stringify(summary,null,1),'utf8');