# 来源与授权依据

随片没有从第三方作品取得的模型、贴图、声音、视频、字体或字标文件。因此没有对应的第三方素材购买凭证、素材作者署名或分许可文件。随包列出替代核对依据，便于逐项确认来源。

| 项目 | 可查证材料 |
|---|---|
| 原创造型 | 打开 `01_project/UVOA.blend` 的产品集合，按 `02_assets/Controls.csv` 中的对象名核对握柄、D 形接口、内孔、底座、字标和刷毛网格。`02_assets/Tufts.csv` 对应 24 束设计位置。 |
| 色彩与照明 | 21 种材质均使用 Blender 普通节点，灯卡、摄影机与布景均保留在各原生 Scene 中，无外部环境图。 |
| 动画与仿真 | `03_cache/Bath` 为按本片尺寸建立的 FLIP 工程及烘焙。`03_cache/Surface` 与 `03_cache/TuftMode.csv` 为本片派生数据。`08_preview/NativeAudit.json` 记录重开工程后的测量结果，`05_edit/readback.py` 复核关键表格与全长时序。 |
| 影像 | `08_preview/Proof` 的 14 张样图来自本片摄影机。`08_preview/ProxyFrames.csv` 提供 1,440 个审片源帧的文件摘要。`08_preview/Match` 保存 42 张低分辨率复渲图。`08_preview/NativeFrames.json` 列出直接用正式应用重渲的高清原图摘要。 |
| 可见文字 | 正片字形为程序造型。联系表编号由自定义点阵绘制。审片网页由浏览器调用系统界面字体，不打包字体文件。 |
| 后期 | `05_edit/Cut.json` 和 `delivery.py` 是顺剪与编码源文件。网页模板和组装程序与其同目录。没有外部剪辑软件工程、采购字幕或另行混入的影像。 |

## 工具与标注

独立使用的 Blender、Python、NumPy、FFmpeg、FFprobe、Pillow 等制作工具均不随包分发。需要自行使用与设备相符的安装版本。项目不授予这些软件自身的再分发权。核对项不含其可执行文件或源代码。

| 独立工具 | 核验入口与使用范围 |
|---|---|
| Blender 5.2.6 LTS、bpy | [Blender 许可说明](https://www.blender.org/about/license/) 分别列出 GNU GPL 软件、使用其 Python 接口的脚本，以及作者制作的 .blend、图像和影片。制作时使用本地应用和工具。交付的源工程为两份原生 .blend 及相对缓存。内部生成工具只用于制作端。包内无 Blender 软件、插件或使用其 Python 接口的脚本。`native.py` 在系统终端使用公开命令行参数调用单独安装的应用，不在应用中执行代码。 |
| Python 3、NumPy | [Python 软件基金会许可与版本记录](https://docs.python.org/3/license.html) 和 [NumPy BSD 三条款许可](https://numpy.org/doc/stable/license.html)。本项目在制作端用其运行工具及计算网格、动画和点位。未嵌入解释器或依赖库。 |
| Pillow 12.2.0 | 本地包元数据标记为 MIT-CMU，见 [发行版](https://pypi.org/project/pillow/12.2.0/) 和 [许可文本](https://github.com/python-pillow/Pillow/blob/main/LICENSE)。仅用于图像核验、联系表、离线审片中的 JPEG 制作。 |
| FFmpeg、FFprobe 6.0 | [FFmpeg 许可与构建说明](https://ffmpeg.org/legal.html)。基础为 LGPL 2.1 或更新版，具体取决于编译选项。本次本地构建包含 `--enable-gpl`、`--enable-version3`、`--enable-libx264`、`--enable-libzimg` 与 `--enable-nonfree`。`ffmpeg -L` 及 `ffprobe -L` 标明本机构建不可再分发，包内不含二进制程序。复剪只需具备 libx264 与 zscale 的自备环境，无须启用 nonfree。 |

表中链接供核对软件许可。断网打开原工程、观看视频和检查本地文件均无需访问这些地址。

项目制作标识为 PaperKiteLab，生成式 AI 参与过程已披露。第三方素材署名项为空。交易双方如另有作品署名、匿名展示、保密或交付约定，按生效文件执行。工作记录与文件摘要是本包的来源自述及完整性证据，不是第三方登记、商标检索报告或已签署证书。

