"""Read-only checks of both release archives, their expanded copies, and local source files."""
import hashlib,json,re,zipfile
from pathlib import Path
W=Path(__file__).resolve().parents[1]
O=W.parent
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(meta,base,expected_count):
    data=json.loads((W/meta).read_text('utf8'))
    archive=O/data.get('package',data.get('zip'))
    assert archive.is_file() and digest(archive)==data['sha256'] and archive.stat().st_size==data['bytes']
    manifest=(base/'SHA256SUMS.txt').read_text('utf8')
    entries={line[66:]:line[:64] for line in manifest.splitlines()}
    assert len(entries)==len(manifest.splitlines())==expected_count-1
    entries['SHA256SUMS.txt']=digest(base/'SHA256SUMS.txt')
    with zipfile.ZipFile(archive) as z:
        roots=set(p.split('/')[0] for p in z.namelist());assert len(roots)==1
        first=next(iter(roots))
        assert len(z.infolist())==expected_count and set(z.namelist())=={first+'/'+p for p in entries}
        for name,sha in entries.items():
            assert '..' not in Path(name).parts and (base/name).resolve().is_relative_to(base.resolve())
            with z.open(first+'/'+name) as f:v=hashlib.file_digest(f,'sha256').hexdigest()
            assert v==sha==digest(base/name),name
            if name.endswith('.md'):
                for link in re.findall(r'\]\(([^)]+)\)',(base/name).read_text('utf8')):
                    if link.startswith('https://'):continue
                    resolved=((base/name).parent/link).resolve()
                    assert resolved.is_relative_to(base.resolve()) and resolved.exists(),link
    print(archive.name,len(entries),'files, SHA-256',data['sha256'])
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O to execute assertions.')
    verify('交付复核.json',O,53)
    verify('分层交付复核.json',O/'分层贴图',20)
    for i in ('01','02'):
        q=json.loads((W/'检查'/('checkpoint_'+i+'.json')).read_text('utf8'))
        assert digest(W/q['name'])==q['sha256']
    originals=json.loads((W/'原件校验.json').read_text('utf-8-sig'))
    assert len(originals)==8
    for q in originals:
        assert digest(O.parent/'林雪歌_Tripo直出'/Path(q['Path']).name).upper()==q['Hash'].upper()
    print('PASS. Two checkpoints and eight Tripo sources also match.')
