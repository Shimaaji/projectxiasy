from base import *
from importlib import metadata
import hashlib,re
env=sorted([item.name+'=='+item.version for item in metadata.distributions()],key=str.lower)
(W/'脚本'/'制作环境.txt').write_text('# Python 3.12.16, Windows x64. Blender Python is separate.\n'+'\n'.join(env)+'\n','utf8')
text=r"""# 林雪歌　制作过程索引

从[四边面精修工程](../林雪歌_四边面精修.blend)继续编辑。基础模型与分层绘制源文件分开交付，主工程自带贴图。

[模型打开说明](../00_打开说明.md)　｜　[验收记录](验收/00_验收记录.md)　｜　[分层绘制说明](../分层贴图/00_绘制说明.md)　｜　[图层开关对照](../分层贴图/00_图层开关对照.png)

| 交付包 | 包含内容 | 核验 |
| --- | --- | --- |
| [林雪歌_基础校服_交付包.zip](../林雪歌_基础校服_交付包.zip) | 两份工程、审模网页、交换文件、PNG、UV 参考、预览和验收资料 | [53 个文件及独立目录试开结果](交付复核.json) |
| [林雪歌_分层贴图.zip](../林雪歌_分层贴图.zip) | 七份分层 PSD、七份备用 PNG、部件表、说明与检验记录 | [20 个文件及 SHA-256](分层交付复核.json) |

## 回查原件

本目录里的两份工程都保留了清理前的问题，供定位或比对。实际继续修改请使用上一级的精修版。

- [01　三角面输入的第一次四边化](01_四边面_清理前.blend) 保留最初头部 87 件与身体 49 件。合计 223,763 个四边面，身体内置原始 49 张图，头部没有 UV。可按 Tripo 分件号找原始细节。[重开记录](检查/checkpoint_01.json)
- [02　补充四边面的初始拆分](02_新版四边面_保留原UV与全部顶点.blend) 是切换到新底稿后、清理前的存档。按连通性拆成 67 个物件，四边化后共 89,227 面，带头部与身体两张原始 4K 图。头、身各自的 TripoID 从 1 计数，共有 51,622 个原点，每个原编号只出现一次。对原点编号和接缝两侧 UV 进行双向查找，头部 29,319 组、身体 28,249 组不同的编号与 UV 配对全部一致。[重开记录](检查/checkpoint_02.json)及[原 UV 核对](检查/checkpoint_02_originalUV.json)
- 两份原始四边面包中各有一套 UV 与基础色。精修工程重展了 UV，绘制时使用精修版图集。需要按原 UV 查 Tripo 贴图时，可用 02 或[审模网页](../林雪歌_审模.html)的「Tripo 原件」。

## 后续制作线索

- 查看静态网格交接可先读[主版接触表](验收/主版_跨物件接触.csv)。[物件索引](验收/主版_物件索引.csv)给出每件的部位、UV、顶点组和引导线。角色正面朝 −Y，标识 .L 和 .R 依角色自身左右。
- 早期检查和重开结果在「检查」，以「验收」内的表和最终哈希为准。缓存中的 package_main 与 package_alt 留有装配用属性，reopened_main 与 reopened_alt 对应成品重开后的三角划分、点位、UV 和四边面。
- 「脚本」保存本次制作时的本地工作文件。常用入口包括 delivery.py、build.py、controllers.py、toon.py、verify.py、paintbake.py、paintfile.py 和 viewer_pack.py。部分脚本会重写同名文件，实验时请在副本中操作。成品打开和使用不依赖这些脚本。
- 如需只读核验，可用 Python 3.11 或更新版运行[包与原件检查](脚本/check_archives.py)。校验会对比两个压缩包、本地交付文件、两份回查存档和八份 Tripo 原件。开始自行修改工程后，哈希预期会随之变化。
- 制作使用 Blender 5.3.1、独立的 Python 3.12.16 [环境](脚本/制作环境.txt)及 Node.js 24。PSD 交叉验证使用 ag-psd 34.2.8 与 pngjs 7.0.0。[独立解压后的图层校验](检查/psd_second_unzip.json)
- 本次生成的逐帧图、高模采样、单校服解压副本、旧测试版和中间缓存已移至本机临时目录 `D:\CodexWS\Temp\lxg_mesh_01a28ee1\过程缓存`。[迁移条目](缓存归档明细.json)记录相对于「缓存」的原位置。临时目录不作为长期存档。若重新提取单校服高模，可从原始 ZIP 解到「缓存/costume」，再运行 source.py 的 C 项。分层制作临时数据位于同级的「分层工作」目录。交付包、四份 Blender 工程和 PSD 均可独立读取。
"""
for link in re.findall(r'\]\(([^)]+)\)',text):
    assert (W/link).exists(),link
(W/'00_制作过程.md').write_text(text,'utf8')
print('Working records OK')
