"""Packaging and proof checks used after completing the build, from the production tree."""
from base import *
from packlayers import digest, archive, FOLDER
import re, argparse, csv, zipfile
MASTER = O/'苏月秋_四边面修复.blend'
VIEW = O/'苏月秋_离线审模.html'
MOVIE = P/'00_苏月秋_全身面部与试背_360度.mp4'
MAIN = O/'苏月秋_校服与画具_交付包.zip'
LAYERS = O/'苏月秋_分层贴图.zip'
PREFIX = '苏月秋_修复与拼装'
def read(path):
    return json.loads(path.read_text('utf-8-sig'))
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
def record(tag):
    return read(C/(tag+'.json'))
def links(docs,root=O):
    n=0
    for file in docs:
        for rel in re.findall(r'\]\(([^)]+)\)',file.read_text('utf-8-sig')):
            page=(file.parent/rel).resolve()
            assert page.is_relative_to(root.resolve()) and page.exists(),(file,rel)
            n+=1
    return n
def audit():
    files=[O/'00_打开说明.md',MASTER,VIEW]
    for part in [O/'交换文件',T,P,W]:
        files.extend(sorted(p for p in part.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'))
    assert len({p.relative_to(O).as_posix().casefold() for p in files})==len(files)
    assert all(p.resolve().is_relative_to(O.resolve()) and not p.is_symlink() for p in files)
    assert all(p.suffix.lower() in {'.py','.md','.js','.html','.css','.jpg','.png','.npz','.csv','.json','.blend','.mp4','.glb','.fbx'} for p in files)
    for p in files:
        if p.suffix=='.py': compile(p.read_text('utf-8-sig'),str(p),'exec')
        if p.suffix=='.json':read(p)
        if p.suffix in ('.jpg','.png'):
            with Image.open(p) as im:
                if p.parent.name=='透明底':assert 'A' in im.getbands()
                im.verify()
    assert len(list(P.rglob('*.jpg')))==23
    assert len(list((P/'透明底').glob('*.png')))==12
    assert len(rows(W/'分件索引.csv'))==208
    nd=links([p for p in files if p.suffix=='.md'])
    original=record('原件SHA256')
    assert len(original)==record('原件复核')['matches']==7
    for f in original:assert digest(Path(f['Path']))==f['Hash'].lower()
    refs=rows(C/'参考图来源.csv')
    assert len(refs)==36
    for f in refs:assert digest(L.parent/f['相对 Character 的参考图路径'])==f['SHA256']
    print('Sources',len(original),'references',len(refs),'links',nd,'files',len(files),flush=True)
    check=record('工程回读')
    base=read(W/'构建数据'/'manifest.json')
    still=record('内嵌贴图_单文件复测')
    assert digest(MASTER)==check['sha256']==base['source_sha256']==still['source_sha256']==record('人物_独立审计')['source']['sha256']
    assert check['mesh_data']==208 and len(check['guides'])==7 and len(check['packed'])==9
    for filename,v in check['packed'].items():assert digest(T/filename)==v['hash']
    for filename,h in base['hashes'].items():assert digest(O/filename)==h
    for tag,counts in zip(('人物','试背','道具','独立头部'),[(84,98882,125),(128,141920,213),(114,70048,126),(50,48669,83)]):
        g=record('成品_'+tag+'_几何与接触')
        assert (len(g['objects']),g['totals']['quads'],len(g['cross']))==counts
        assert not any(v for k,v in g['totals'].items() if k not in ('boundary','vertices','quads'))
    assert all(v['overlaps']==v['negative']==0 and 0<=v['min_uv']<v['max_uv']<=1 for v in record('成品_八套UV').values())
    hinge=record('水彩盒_工程内开合')
    assert not hinge['contacts'] and len(hinge['observations'])==182
    assert sum(r['matched_rgba'] for r in still['checks'].values())==sum(r['frames'] for r in still['checks'].values())==1109
    assert digest(MOVIE)==still['movie_sha256']
    web=record('审模页_离线交互')
    fit=record('审模页_视口尺寸')
    assert web['sha256']==fit['sha256']==digest(VIEW)
    assert not any([fit['console_errors'],fit['external'],web['consoleErrors'],web['externalRequests']])
    assert (len(web['views']),len(web['interactions']),len(web['plates']),len(fit['viewports']))==(34,18,23,10)
    assert all(not r['overflow'] and not r['check_overlay']['bad'] for r in fit['viewports'])
    psd=record('PSD_原生图层回读')['files']
    assert len(psd)==8
    for r in psd:
        assert digest(FOLDER/r['file'])==r['sha256'] and r['channelCompositeDifferentPixels']==r['previewDifferentPixels']==0
    all_ex=record('交换文件_逐面回读')
    for group in all_ex.values():
        for name,size,h in group['embedded']['maps']:
            texfile=T/(name+'.png')
            assert digest(texfile)==h and texfile.stat().st_size==size
    ex=[group[k] for group in all_ex.values() for k in ('fbx','glb')]
    assert len(ex)==12
    for e in ex:
        assert digest(O/'交换文件'/e['name'])==e['sha256']
        assert e['meshes']==e['verified']['verified']
        assert e['verified']['max_distance_mm']<0.00027 and e['verified']['max_uv']<3e-8
    print('Verified master, texture hashes, grids, viewer, turntable, PSDs and all 12 exchange files',flush=True)
    return files
def extraction(package,where,prefix):
    with zipfile.ZipFile(package) as stream:
        names=stream.namelist()
        assert len(set(n.casefold() for n in names))==len(names)
        assert all(n.startswith(prefix+'/') and (where/n).resolve().is_relative_to((where/prefix).resolve()) for n in names)
        assert not (where/prefix).exists()
        stream.extractall(where)
    path=where/prefix
    manifest=(path/'SHA256SUMS.txt').read_text('utf-8').splitlines()
    assert len(manifest)+1==len(names)
    for line in manifest:
        expected,key=line.split('  ',1)
        assert (path/key).resolve().is_relative_to(path.resolve())
        assert digest(path/key)==digest(O/key)==expected,key
    print('Extracted and matched',len(manifest),prefix,flush=True)
    return len(manifest)
def main():
    if not __debug__:raise RuntimeError('requires assertions')
    ap=argparse.ArgumentParser()
    ap.add_argument('--package',action='store_true')
    ap.add_argument('--extract',type=Path)
    cfg=ap.parse_args()
    files=audit()
    if cfg.package:
        if MAIN.exists() or MAIN.is_symlink():raise FileExistsError(MAIN)
        archive(MAIN,files,PREFIX)
    if cfg.extract:
        path=cfg.extract.resolve()
        path.mkdir(exist_ok=False,parents=True)
        n1=extraction(MAIN,path,PREFIX)
        n2=extraction(LAYERS,path,'苏月秋_绘制源文件')
        assert n1==len(files) and n2==21
        assert links(list((path/PREFIX).rglob('*.md')),path/PREFIX)>0
        print('All main archive links OK',flush=True)
        report=''.join(digest(p)+'  '+p.relative_to(O).as_posix()+'\n' for p in (MASTER,VIEW,MOVIE,MAIN,LAYERS))
        (O/'SHA256SUMS.txt').write_bytes(report.encode('utf8'))
        print(report,flush=True)
if __name__=='__main__':main()
