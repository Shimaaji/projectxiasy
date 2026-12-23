# 夏拾言 · 美术资产

## 当前角色工程

| 角色 | 继续制作 | 查看动作 | 使用说明 |
| --- | --- | --- | --- |
| 夏拾言 · I 服装物理 | [A-Pose 母版](Concept%20Art/Character/夏拾言（主角）/夏拾言_修复与拼装/I_服装物理/夏拾言_I_服装物理_A-Pose.blend) | [走跑坐与衣料回弹](Concept%20Art/Character/夏拾言（主角）/夏拾言_修复与拼装/I_服装物理/03_服装互动对照.html) | [版本与预览](Concept%20Art/Character/夏拾言（主角）/夏拾言_修复与拼装/00_当前版本.md) |
| 顾安涯 · K 校服材质修复 | [主动作库](Concept%20Art/Character/顾安涯/顾安涯_修复与拼装/K_校服材质修复/顾安涯_K_动作库_A-Pose.blend) | [三组动作预览](Concept%20Art/Character/顾安涯/顾安涯_修复与拼装/00_当前版本.md) | [工程与帧号](Concept%20Art/Character/顾安涯/顾安涯_修复与拼装/K_校服材质修复/00_使用说明.md) |
| 林雪歌 · 绑定与动作 | [A-Pose 母版](Concept%20Art/Character/林雪歌/林雪歌_绑定与动作/林雪歌_A-Pose_绑定母版.blend) | [动作预览](Concept%20Art/Character/林雪歌/林雪歌_绑定与动作/动作预览.html) | [工程说明](Concept%20Art/Character/林雪歌/林雪歌_绑定与动作/00_使用说明.md) |
| 苏月秋 · 绑定与动作 | [A-Pose 母版](Concept%20Art/Character/苏月秋/苏月秋_绑定与动作/苏月秋_A-Pose_绑定母版.blend) | [动作预览](Concept%20Art/Character/苏月秋/苏月秋_绑定与动作/动作预览.html) | [工程说明](Concept%20Art/Character/苏月秋/苏月秋_绑定与动作/00_使用说明.md) |

使用 Blender 5.3.1 打开工程。首次检出请安装 Git LFS，在仓库根目录运行 `git lfs pull` 获取已上传的大文件。离线预览请用浏览器打开本地 HTML，保留相邻素材目录。

- **概念与参考**　[角色与道具](Concept%20Art/Character/) · [校服建模参考](Concept%20Art/Character/基础校服_建模参考/) · [场景](Concept%20Art/Level%20and%20Environment/) · [UI](Concept%20Art/UI/)
- **版本与用途**　同一版的母版、站姿与各动作工程分别用于编辑和检查。顾安涯 K 版文件名中的 H、I、J 标明动作来源。预览沿用原视频，工程链接已切换到 K 版。
- **重建与绘制**　保留 Tripo 原始素材、[林雪歌静态底模与分层贴图](Concept%20Art/Character/林雪歌/林雪歌_模型修复/)和[苏月秋静态底模、画具与分层贴图](Concept%20Art/Character/苏月秋/苏月秋_修复与拼装/)。苏月秋绑定包还自带同一底模的副本，供独立重建使用。
- **外部参考**　夏拾言目录中「人工智能+能工智人」为独立参考工程。原包缺少场景效果图、角色 A-Pose 和两张角色效果图，并引用原作者本机的库路径。四名角色的现用工程可独立打开。

## 找回历史版本

本地 `design` 的完整快照为 `7851b37dd8e528c3e0fcf70e2a06c8d4a62172d4`。首次交付时的旧工程、制作脚本、校验清单和旧交付包均可从该提交取回。保留对应的 Git LFS 对象，备份时一并保存 `.git/lfs`。

在仓库根目录运行以下命令，可将夏拾言 H 版单独导出为 ZIP。可替换末尾路径取回其他版本。请使用新的压缩包文件名，解压到独立目录。

```powershell
git archive --format=zip -0 --output="../夏拾言_H_耳廓避让.zip" 7851b37dd8e528c3e0fcf70e2a06c8d4a62172d4 -- "assets/Concept Art/Character/夏拾言（主角）/夏拾言_修复与拼装/H_耳廓避让"
```

后续定版时，将新版和入口说明一同提交。确认新版能独立打开后，再清理上版工程。只需查阅旧文件时，导出对应目录即可。
