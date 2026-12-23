"""Package only current assets and inspection evidence. Original assets, working materials and local paths stay out."""
from checkreport import *
import datetime as dt
label='林雪歌_基础校服'
target=O/(label+'_交付包.zip')
manifest=O/'SHA256SUMS.txt'
portable=Path(sys.executable).resolve().parents[1]/'portable'
def paths():
    paths=[O/'00_打开说明.md',main,viewer]
    rules=[(O/'对照版本',{'.blend':1}),(O/'交换文件',{'.fbx':1,'.glb':1}),(O/'贴图',{'.png':8}),(O/'UV参考',{'.png':14,'.csv':1}),(O/'预览',{'.png':7,'.mp4':1}),(A,{'.png':7,'.md':1,'.csv':5,'.json':2})]
    from collections import Counter
    for d,rule in rules:
        these=sorted(k for k in d.iterdir() if k.is_file() and k.suffix.lower() in rule and not k.name.startswith(('~','.')))
        assert Counter(x.suffix.lower() for x in these)==rule,(these,rule)
        paths.extend(these)
    refs=sorted([i.relative_to(O).as_posix() for i in paths])
    return refs
def links(root,rel):
    counts={}
    for f in rel:
        if not f.endswith('.md'):continue
        p=root/f;s=p.read_text('utf8')
        links=re.findall(r'\]\(([^)]+)\)',s)
        assert len(links)>8
        for ref in links:
            if ref.startswith('https://'):
                assert ref=='https://github.com/riel-gab/hairmesh/blob/main/docs/workflow.md'
                continue
            file=(p.parent/ref).resolve()
            assert file.is_relative_to(root.resolve()) and file.exists(),ref
            name=file.relative_to(root.resolve()).as_posix()
            assert name in rel or (file.is_dir() and any(i.startswith(name+'/') for i in rel)),name
        counts[f]=len(links)
    assert len(counts)==2
    return counts
def makezip():
    assert not target.exists() and not manifest.exists()
    refs=paths()
    print(links(O,refs),flush=True)
    for rel in refs:
        p=O/rel
        assert p.resolve().is_relative_to(O.resolve())
        if p.suffix in ('.md','.txt','.csv','.json','.html'):
            content=p.read_text('utf-8-sig')
            assert not any(i in content for i in ('Gemini WorkSpace','CodexWS','C:\\Users','Administrator\\','file:///','\uFFFD')),rel
        if p.suffix=='.png':
            with Image.open(p) as image:image.verify()
    checks=[sha(O/ref)+'  '+ref for ref in refs]
    manifest.write_bytes(('\n'.join(checks)+'\n').encode('utf8'))
    with zipfile.ZipFile(target,mode='x',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for ref in [manifest.name]+refs:
            p=O/ref
            z.write(p,label+'/'+ref,compress_type=zipfile.ZIP_STORED if p.suffix in ('.mp4','.blend') else zipfile.ZIP_DEFLATED)
    print('written',target,target.stat().st_size,flush=True)
def testzip(folder='unzip'):
    out=portable/folder
    assert out.resolve().parent==portable.resolve() and not out.exists(),out
    refs=paths()+[manifest.name]
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert set(z.namelist())=={label+'/'+v for v in refs} and len(z.namelist())==len(refs)
        assert all(not Path(v).is_absolute() and '..' not in Path(v).parts for v in z.namelist())
        z.extractall(path=out)
    root=out/label
    hashes={line[66:]:line[:64] for line in (root/manifest.name).read_text('utf8').splitlines()}
    assert set(hashes)==set(paths())
    hashes[manifest.name]=sha(manifest)
    for f in refs:
        assert sha(root/f)==hashes[f]==sha(O/f),f
    a=links(root,refs)
    saved=dict(package=target.name,bytes=target.stat().st_size,uncompressed=sum((root/r).stat().st_size for r in refs),sha256=sha(target),crc_ok=True,files=len(refs),hashes_verified=len(hashes),links=a)
    savejson(C/'parcel.json',saved)
    print('PASS',saved,flush=True)
if __name__=='__main__':
    makezip()
    testzip()
