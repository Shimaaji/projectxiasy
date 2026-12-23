from painttest import *
import zipfile,csv,re
def cat(name):return json.loads((C/(name+'.json')).read_text('utf8'))
PZ=O/'林雪歌_分层贴图.zip'
def book():
    total=[];evidence=[];source=cat('psd_in_blender')
    ag={r['file']:r for r in cat('psd_second')}
    with (DEST/'图层目录.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow(['源文件','分组','绘制项','下级图层','类型','文档左上角 X','文档左上角 Y','右下角 X','右下角 Y'])
        for key in sorted(sheets,key=lambda s:sheets[s][1].split('_')[0]):
            file=path(key,DEST);s=cat(key+'_psd');calc=cat(key+'_psdcomposite')
            assert file.read_bytes()[:4]==b'8BPS'
            assert digest(file)==calc['sha256']==s['sha256']==ag[file.name]['sha256']
            assert s['rgb_sha']==digest(texfile(key))
            assert calc['rounded_difference']==0 and calc['truncated_peak']<=1
            assert source[file.name]['difference']==s['reassembled_difference']==s['preview_difference']==s['psdpreview_difference']==0
            assert all(ag[file.name][k] for k in ['from_layers_equal','switched_equal','preview_equal'])
            number=file.name.split('_')[0];replacement=next((DEST/'备用PNG').glob(number+'_*.png'))
            assert digest(replacement)==digest(texfile(key,altDir))
            psd=PSDImage.open(file)
            for group in list(psd)[1:-1]:
                for part in group:
                    for sub in (part if part.is_group() else [part]):
                        mode={'NORMAL':'正常','LINEAR_DODGE':'线性减淡（添加）','LINEAR_BURN':'线性加深'}[sub.blend_mode.name]
                        writer.writerow([file.name,group.name,part.name,sub.name if part.is_group() else '',mode,*sub.bbox])
            total.append('| ['+sheets[key][1]+']('+file.name+') | '+str(s['size'])+'² | '+str(s['groups'])+' | '+str(s['passes'])+' | '+str(s['detail_layers'])+' | ['+'、'.join(off[key])+'](备用PNG/'+replacement.name+') |')
            evidence.append(dict(**s,variant=replacement.name,variant_sha=digest(replacement),blender_linear_sample_differences=source[file.name]['difference'],second_decoder=ag[file.name],float_compositing=calc))
    assert sum(q['passes'] for q in evidence)==115 and sum(q['detail_layers'] for q in evidence)==153
    savejson(DEST/'合成比对.json',evidence)
    md="""# 林雪歌　分层贴图

此包与基础校服的两份 Blender 工程共用 UVMap，可以单独保存。默认颜色与模型包里的基础色 PNG 一致。只想换一种效果时，可直接使用表格最后一列的备用 PNG。

![同一模型上的图层开关对照](00_图层开关对照.png)

## 选择需要修改的图

| 源文件 | 分辨率 | 部件组 | 绘制项 | 实际绘制层 | 备用 PNG 关闭的项目 |
| --- | ---: | ---: | ---: | ---: | --- |
"""+"\n".join(total)+"""

主版使用 01、02、03、04、05、06。原马尾对照版把 04 换成 04B，二者马尾 UV 不同。07 是独立的 16 位脸部方向阴影控制图，原样放在模型包的贴图目录，按非颜色数据读取。

## 修改方法

1. 用支持 PSD 图层的绘画软件打开，保留 sRGB 颜色空间、8 位 RGB、原始尺寸和图层位置。图层按部件编组。共 115 个绘制项，其中 38 项的暗部和亮部分层，实际有 153 个绘制图层。此数不含画布底色和辅助图层。
2. 常用细节带黄色标记。可以调整整个组的不透明度，或单独调整线性加深的暗部与线性减淡的亮部。改变光影强弱时，建议先缩小画布看整体，再放大看纹理。
3. 若准备换发型，在 01 里降低「刘海暖影」或使用去暖影 PNG。剪短马尾时用 04 的「独立卷梢」组调整挑染。去掉 05 披肩下摆的横带时，帽檐、衣料和包边仍保留。眼睛改用动态眼神光时可以关闭 02 的主高光和下缘星点。
4. 「绘制参考」里的 UV 线框和部件 ID 默认关闭。红色线是岛边界。按[部件色值](部件色值.csv)选择 ID 色时关闭相邻和抗锯齿，避免遗漏分开的 UV 岛。边缘外多画几像素，缩放后不容易露出底色。[逐层索引](图层目录.csv)按文件、部件组和绘制项记录混合方式和像素范围。
5. 导出前关闭 ID 与线框，保留画布底色。建议将 PNG 另存到工作目录。在 Blender 工程副本中打开图像编辑器，选中对应的内置图，用「图像」菜单里的「替换」指向新文件，确认效果后打包并另存。已交付的工程不会自动读取外面修改的 PSD。

## 核验

从七份 PSD 的可见层重新合成，按最接近的 8 位值取整后与 Blender 所用的七张颜色图逐像素相同。用另一套 PSD 解析器复核了默认组合和七个开关组合，备用 PNG 也匹配。Blender 5.3.1 分别读入 PSD 合成图和原 PNG，所读取的线性采样值相同。

[合成比对数据](合成比对.json)记录了文件哈希、每组开关影响的像素数及浮点合成误差。若软件直接截断浮点数，个别色值可能相差 1 个灰阶。尚未在 Photoshop 客户端中手工打开和回存。软件不支持图层混合时，请使用模型包的 PNG 或这里的备用 PNG。
"""
    (DEST/'00_绘制说明.md').write_text(md,encoding='utf8')
    return md
def ship():
    assert not PZ.exists()
    md=book()
    files=sorted(p.relative_to(DEST).as_posix() for p in DEST.rglob('*') if p.is_file())
    assert len(files)==19,(len(files),files)
    links=re.findall(r'\]\(([^)]+)\)',md)
    assert len(links)==18 and all(i in files for i in links)
    manifest='SHA256SUMS.txt'
    (DEST/manifest).write_bytes(('\n'.join(digest(DEST/p)+'  '+p for p in files)+'\n').encode('utf8'))
    files.append(manifest)
    with zipfile.ZipFile(PZ,'x',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for item in files:z.write(DEST/item,PZ.stem+'/'+item)
    test=HOME/'复核解压'
    assert not test.exists()
    with zipfile.ZipFile(PZ) as z:
        assert z.testzip() is None and set(z.namelist())==set(PZ.stem+'/'+i for i in files)
        z.extractall(test)
    root=test/PZ.stem
    hashes={line[66:]:line[:64] for line in (root/manifest).read_text('utf8').splitlines()}
    for item in files:
        assert digest(root/item)==digest(DEST/item)
        if item!=manifest:assert hashes[item]==digest(DEST/item)
    data=dict(zip=PZ.name,sha256=digest(PZ),bytes=PZ.stat().st_size,crc=True,verified_files=len(files),links=len(links),psd=7,variants=7,passes=115,art_layers=153)
    print(data,flush=True);savejson(W/'分层交付复核.json',data)
if __name__=='__main__':ship()
