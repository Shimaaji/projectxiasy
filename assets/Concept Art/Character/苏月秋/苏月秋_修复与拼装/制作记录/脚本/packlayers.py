from base import *
import zipfile,hashlib
FOLDER=O/'分层贴图'
HOWTO="""# 苏月秋的分层绘制源文件

八张 PSD 对应“贴图”中的同名 BaseColor PNG。人物使用 01 至 05，书包、画夹、水彩盒分别用 06、07、08。头发、校服、书包为 4096 × 4096，其余为 2048 × 2048。使用 8 位 RGB，嵌入 sRGB。09 是独立的 16 位灰度面部方向阈值图。

## 改色

打开一个部件组，选中黄色标记的“底色”层，锁定透明像素后填色。建议先小幅调整。上面的明暗层会保留绘制细节。左右眼睛同属一个组，可用部件选区分别限制范围。

- 在 01 中可分别隐藏“双颊红晕”“腮红排线”和“鼻尖与高光”。
- 在 02 中可调“双眼虹膜”的底色、瞳孔与高光。兔子发夹的脸和耳朵独立。
- 在 03 中各主发束同用 #EAC0AC 作底。若整体改发色，请连同“补充分束与飞丝”一起改。发圈与绕绳独立。
- 在 04 中关闭“开衫袖口与口袋 / 颜料笔触与干笔边缘”可以查看估算的干净针织底色。直出的颜料和布纹已经合在一起，底色按相邻曲面估算。
- 在 06 中修改包身时，分别检查前袋、主仓、两侧插袋、滚边和肩带。独立摆放和试背的肩带有各自的图岛。
- 在 08 中二十格颜料逐格分组。合页运动保存在 Blender 工程。

组使用“穿透”混合。每一绘制步骤存成对底色的逐通道明暗差，分别使用线性加深、线性减淡。只有一侧有变化时直接使用一层。请保留图层顺序和混合模式，调整双层步骤的整体效果时可成组隐藏。大幅改色可能使亮暗部分饱和，需配合调整该组。底色已覆盖 UV 岛外围留白。

## 查找部件

顶层含两个默认隐藏的辅助层。部件分色对应“贴图/部件选区/部件与颜色.csv”。需要按色建立选区时打开分色层，容差设 0，取消连续，按整个部件取色，随后隐藏。选区只包含岛内像素，手绘边缘请延展到岛外，避免缩小采样出现接缝。UV 边线可按需显示。

## 输出和回读

隐藏两个参考层，按原尺寸导出 sRGB PNG。保留原贴图，建议另存工程副本。在 Blender 的图像编辑器中选中对应图像，使用“图像 → 替换”打开新 PNG，确认后重新打包资源并另存工程。工程有内嵌图，单独覆盖外部 PNG 不会自动替换已打包的图。

交付前重新打开了八张 PSD，分别检查合成预览和各个图层的实际通道。按上述 8 位 sRGB 混合方式重新计算后，与原 PNG 的差异像素均为零。还为每张图集做了一处改动测试，示例见“20_分层贴图试改.jpg”。测试色未写回成品。未在 Photoshop 或其他商业绘画软件中实测，部分软件的色彩管理和穿透组处理可能不同。
"""
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def archive(dst,files,prefix):
    entries={prefix+'/'+p.relative_to(O).as_posix():p for p in files}
    hashes={n:digest(p) for n,p in entries.items()}
    assert len(hashes)==len(files)
    with zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for n,p in entries.items():
            z.write(p,n,compress_type=zipfile.ZIP_STORED if p.suffix.lower() in ('.mp4','.jpg','.png','.blend') else zipfile.ZIP_DEFLATED)
        z.writestr(prefix+'/SHA256SUMS.txt',''.join(v+'  '+n.split('/',1)[1]+'\n' for n,v in hashes.items()))
    with zipfile.ZipFile(dst) as z:
        assert len(z.namelist())==len(entries)+1
        for n,h in hashes.items():
            with z.open(n) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
    print(dst.name,len(files),'files + hashes',dst.stat().st_size,'bytes',digest(dst),flush=True)
    return {'file':dst.name,'bytes':dst.stat().st_size,'sha256':digest(dst),'files_verified':len(files)}
if __name__=='__main__':
    (FOLDER/'00_分层绘制说明.md').write_text(HOWTO,'utf-8-sig')
    data=json.loads((C/'PSD_原生图层回读.json').read_text('utf8'))['files']
    for row in data:assert digest(FOLDER/row['file'])==row['sha256']
    proofs=[next((P/'对照与检查').glob('20_*')),C/'PSD_原生图层回读.json']
    archive(O/'苏月秋_分层贴图.zip',sorted(FOLDER.glob('*'))+sorted((T/'部件选区').glob('*'))+proofs,'苏月秋_绘制源文件')

