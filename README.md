# UVOA 01《一束清流》

一支虚构电动牙刷的 60 秒静音产品广告。从亮起的按键切入，拔下刷头，看清轴端和对应的插口，再将刷头翻至水柱下。冲洗结束，扁孔重新对正，刷头直压落座。

**观看成片**　打开 [正式视频](07_output/UVOA_01_master.mp4)，1280 × 720，24 fps，60.00 秒，无声。可直接从 [发布页](https://github.com/averygu/uvoa-rinse-4655/releases/tag/v1.0.0) 下载同一文件。建议先完整播放，再按下表核对动作。

![F786，水柱撞入刷束，从刷板两侧分流](08_preview/Proof/S08/UVOA_0786.png)

**逐帧审片**　将项目包解压到单独目录，双击 [离线审片](08_preview/UVOA-01.html)。可输入 1 至 1440 的帧号定位动作、切换半速、逐帧前后查看，并放大每镜的原尺寸样图预览。若设备不方便打开 HTML，可直接播放 [审片视频](08_preview/UVOA_01_proxy.mp4)。

**进入工程**　使用 Blender 5.2.6 LTS 打开 [UVOA.blend](01_project/UVOA.blend)。每镜一个 Scene。在界面上方切换 Scene，按数字小键盘 0 进入摄影机视图，按 F12 渲染当前帧。几何编辑可用实体视图，灯卡和透明水面须看 Cycles 渲染。无需开启脚本自动执行。重新渲染整段动画前请换输出目录，避免改动原件。

## 建议核对的镜头

| 位置 | 查看内容 |
|---|---|
| [S02 · F156](08_preview/Proof/S02/UVOA_0156.png) | F127 至 F135 键帽压住，F156 已回弹，指示灯点亮。 |
| [S04 · F356](08_preview/Proof/S04/UVOA_0356.png) | 轴向脱开。先观察间隙，再看刷头离轴。 |
| [S05 · F456](08_preview/Proof/S05/UVOA_0456.png) 和 [S06 · F531](08_preview/Proof/S06/UVOA_0531.png) | 削平轴端、盲孔、回转止口和对应的银色环面。 |
| [S08 · F786](08_preview/Proof/S08/UVOA_0786.png) 和 [S09 · F798](08_preview/Proof/S09/UVOA_0798.png) | 进水撞入刷束，从斜侧和端面两种角度看分流。 |
| [S10 · F924](08_preview/Proof/S10/UVOA_0924.png) | 水膜和脱离的水滴。左下角有一枚水滴可在相邻帧继续追踪。 |
| [S12 · F1110](08_preview/Proof/S12/UVOA_1110.png) | 两道橙线已经对正，刷头还差 6.21 毫米。F1136 完全落座。可对照 [F1164 核对图](08_preview/Match/S12/UVOA_1164.png)。 |
| [S14 · F1387](08_preview/Proof/S14/UVOA_1387.png) | 机身、波纹标记和立体字形。 |

## 范围与状态

14 个镜头，14 台有动画的摄影机。全片 24 fps，F1 至 F1440，长度 60.00 秒。广告使用同一套可编辑产品。刷毛分为 24 簇，888 根独立造型的单丝。24 根活动骨骼和固定床骨骼驱动束尖。S08 至 S10 播放同一段 252 帧的 FLIP 烘焙。

这次交付的 [清单](manifest.json) 标为 master。工程包包含成片、可编辑工程、台架缓存、审片小样和完整校验表。无需另外下载 1,440 张原图就可打开成片、检查工程和重渲。

**只查核心包**　在项目根目录运行 `python3 -B 05_edit/delivery.py check-core`。此步用 Python 标准库检查工程、缓存、成片、权利附件及分卷清单，可在取回原图前执行。逐帧回读的记录保存在 [成片检查结果](07_output/Inspection.json)。

**直接重渲**　装有 Blender 5.2.6 LTS 的电脑可在终端运行 `python3 -B 05_edit/native.py 786 --out ../uv-check`。如需指定 Blender 程序位置，请加 `--blender` 和可执行文件的完整路径。输出到项目外的新目录。可对照 [56 个实测位置](08_preview/NativeFrames.json)。这次实测使用独立的正式应用，关闭了自动脚本，在同一台制作机上重新打开源工程，每镜比对四个不同位置。移除 PNG 中的路径与耗时元数据后，56 个文件均与正式原图逐字节一致。跨硬件和软件版本可能出现细小差异。

**查找控制项**　按 [对象目录](02_assets/Controls.csv) 搜索 `REFILL`、`SWITCH`、`FLEX`。可按 [机位表](02_assets/CameraPath.csv) 对照每帧摄影机与水流缓存的位置。只需系统 Python 即可用 `python3 -B 05_edit/readback.py` 核对表格、用 `python3 -B 05_edit/inlet.py` 检查进水及分流。

## 按镜头取原图

14 卷分别存放在本仓库同一版发布文件中。需要整套帧时，在有足够可用空间的项目副本中执行以下命令。第一条命令会访问 GitHub，读取本项目公开卷包，核对摘要并恢复缺失的 PNG。第二条命令离线核对全部已交付文件。

```sh
python3 -B 05_edit/assemble.py --download
python3 -B 05_edit/delivery.py check
```

也可直接在 [分卷索引](04_render/Readme.md) 选择镜头，按说明离线解压。例如复核水流只需 S08 至 S10。三个镜头共 252 帧。原片复剪源为 [Cut.json](05_edit/Cut.json) 及 [delivery.py](05_edit/delivery.py)，无外部剪辑工程。

本片采用概念化的驱动、吸合结构和慢镜水流。外观及动作没有经过实物制造验证，不表示任何医疗或清洁功效。画面、工程、程序与制作说明使用 AI 辅助完成。

## 文件入口

- [资产和坐标](02_assets/Inventory.md)　[冲洗台架与刷束响应](03_cache/Readme.md)　[原生复核结果](08_preview/NativeAudit.json)
- [逐镜顺序](shotlist.csv)　[剪辑源](05_edit/Cut.json)　[重渲和复算](05_edit/Workflow.md)
- [联系表上半片](08_preview/Contact/A.jpg)　[联系表下半片](08_preview/Contact/B.jpg)　[视频核对](08_preview/Decoded.json)
- [创作说明](rights/Creation.md)　[素材清单](rights/BOM.csv)　[来源依据](rights/Provenance.md)　[交付与授权附件](rights/Attachment.md)
- [文件校验](Checksums.sha256)　[生产设定样帧记录](08_preview/FrameTiming.csv)

