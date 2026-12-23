"""Offline, explicit headless Blender rebuild from approved numerical geometry and images.

blender -b --factory-startup --disable-autoexec --python-exit-code 5 -P rebuild.py -- --out PATH.blend
Pass --check instead to read back the open .blend without writing to the package.
"""
import os,sys,hashlib,tempfile,shutil,json,argparse
from pathlib import Path
import bpy
home=Path(__file__).resolve().parent
src=home.parent/'构建数据'
root=home.parents[1]
def hashfile(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def run():
    if not bpy.app.background:raise SystemExit('请用 Blender 后台命令运行，以免影响当前编辑。')
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(home))
    ap=argparse.ArgumentParser()
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--out',type=Path)
    mode.add_argument('--check',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    manifest=json.loads((src/'manifest.json').read_text('utf8'))
    for key,want in manifest['hashes'].items():
        path=(root/key).resolve()
        if not path.is_relative_to(root.resolve()):raise ValueError(key)
        if not path.is_file() or hashfile(path)!=want:raise ValueError('基准文件缺失或已更改  '+key)
    if args.check:
        target=Path(bpy.data.filepath)
        if not bpy.data.filepath or not target.is_file():raise ValueError('请在 -P 之前传入要检查的 .blend 路径')
        with tempfile.TemporaryDirectory(prefix='SYQ_QA_') as path:
            cache=Path(path)
            for key in ('package.npz','package.json'):shutil.copyfile(src/key,cache/key)
            os.environ['SYQ_CACHE']=str(cache)
            import verify
            verify.C=cache
            verify.geometry()
            verify.palette()
            test=json.loads((cache/'工程回读.json').read_text('utf8'))
            lid=json.loads((cache/'水彩盒_工程内开合.json').read_text('utf8'))
            info={k:v['check']['quads'] for k,v in test['scenes'].items()}
            assert test['mesh_data']==208 and info=={'人物':98882,'试背':141920,'道具':70048,'独立头部':48669}
            assert lid['samples']==182 and not lid['contacts']
            print('VERIFIED',info,'images',len(test['packed']),'guides',len(test['guides']),'hinge',lid['samples'])
            print('SHA256',test['sha256'])
    else:
        target=args.out.resolve()
        if target.suffix.lower()!='.blend':raise ValueError('输出文件名应以 .blend 结尾')
        if target.exists() or target.is_symlink():raise FileExistsError('请指定新文件名，不会覆盖已有文件  '+str(target))
        target.parent.mkdir(exist_ok=True,parents=True)
        os.environ['SYQ_CACHE']=str(src)
        os.environ['SYQ_BUILD_FILE']=str(target)
        from build import build
        build()
        assert target.is_file()
        print('REBUILT',target,hashfile(target))
if __name__=='__main__':run()

