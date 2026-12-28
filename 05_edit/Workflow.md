# 摄制与复验

以下命令在解压后的项目根目录执行，路径以该目录为基准。`blender` 表示本机安装的 Blender 5.2.6 LTS 正式应用。需要时将该命令替换为应用内可执行文件的完整路径。请在工作副本中重建或输出，保留原始校验包。

## 只看或修改工程

剪辑源 [Cut.json](Cut.json) 给出 14 个 Scene 的顺序与包含首尾的全局帧号。每个 Scene 引用同一套产品，摄影机独立。`01_project/UVOA.blend` 使用 Cycles CPU，1280 × 720，20 samples，24 fps，RGB16 PNG。视图为 Khronos PBR Neutral，显示为 sRGB，曝光 0、Gamma 1。模型和材质均在文件内。不能单独移动 `01_project` 而遗漏相邻缓存。

改动刷束可选 FLEX 进入 Pose Mode，查看每根骨骼的 X 和 Z 旋转曲线。查看握柄和刷头的转移轨迹，可选 GRIP、SPINDLE、REFILL 三个控制空物体。S04 与 S12 以同轴直线行程完成拔出和回装。吸合位置由环形保持件和钢质配对面示意，动画不解算磁力。

水面读取器位于 S08、S09、S10 的相机与水面集合。停止显示相邻段的关键帧已写在对象上。显示全部缓存段会出现时段叠加。检查原生流体请另开 `03_cache/Bath/Rinse.blend`，不要在原件中释放烘焙。

## 分卷与原件

正式工程的逐帧图用 14 个卷交接。只看工程、审片、成片或重渲某一帧时，无需额外取卷。下列完整检查中的 `check`、`inspect-master`、`seal.py master` 以及整包归档都需要先按 [分卷索引](../04_render/Readme.md) 取回全套图片。审片图和台架检查可先做。

如需在独立目录制作一份包含正式成片的单文件审片页，在项目根目录执行 `python3 -B 05_edit/review.py --master-out ../UVOA-screen.html`。生成时需要 Pillow、FFmpeg 和 FFprobe，观看时可离线打开。

## 核对原件

以下命令在系统终端运行。工程与工作台架可以直接用 Blender 正式版打开，不需要向应用加载脚本。Python 工具使用 3.10 或更新版本，加 `-B` 避免在工程中写入缓存。初次打开请保持脚本自动执行关闭。

```sh
python3 -B 05_edit/delivery.py check-core
python3 -B 05_edit/readback.py
python3 -B 05_edit/inlet.py
python3 -B 05_edit/delivery.py validate
```

第一条对照摘要校验核心包。第二条核对 104 个对象的目录、各镜摄影机位置和转向、七段水面文件、台架与镜头时间、刷束强度和行程。输入是从交付工程回读的 [摄影机表](../02_assets/CameraPath.csv)、[对象表](../02_assets/Controls.csv) 与 [刷束表](../03_cache/TuftMode.csv)。第三条直接读取原生网格烘焙，检验进水与分流。第四条调用 FFmpeg 与 FFprobe，核对全长审片、14 个分镜视频、42 张与审片源帧对应的独立核对图，以及 14 张全尺寸样图。要检查实际工程的表现，请按下一节独立渲染。

取齐 14 卷后，再运行 `python3 -B 05_edit/delivery.py check` 校验全部交付文件。完整解卷与缺失卷恢复方法见 [原图目录](../04_render/Readme.md)。

## 从原生工程重渲

在 Blender 5.2.6 LTS 正式应用中打开 [UVOA.blend](../01_project/UVOA.blend)。以冲洗为例，在窗口顶部选择名为 `S08 Jet` 的场景，输入帧号 786，按 F12。画面应显示水柱撞入刷束，并从刷板两侧分流。切换到 `S09 Divide` 看 F798，再切换到 `S10 Drop` 看 F924。焦距和机位可对照 [摄影机表](../02_assets/CameraPath.csv)。

也可以在终端使用 [native.py](native.py) 调用独立应用。它只传入普通命令行参数，开启后台、断网与禁用自动脚本选项。默认 2 个线程。若 `blender` 不在环境变量 PATH 内，请在命令末尾加 `--blender` 和用引号括起的可执行文件完整路径。输出目录须是项目外的新目录。

```sh
python3 -B 05_edit/native.py proof contact 432 769 1020
python3 -B 05_edit/native.py 786 798 924 --out ../uv-rinse
python3 -B 05_edit/native.py proof contact 432 769 1020 --out ../uv-camera
```

第一条只显示计划。第二条渲染冲洗的三个位置。第三条每镜抽查 4 帧，共 56 个不同位置。`proof` 是 14 个代表帧，`contact` 是各镜首中尾。S05、S08、S11 的代表帧与首中尾中的一帧相同，所以另选 F432、F769 和 F1020。见 [逐帧复渲记录](../08_preview/NativeFrames.json)。

可改用 `S04` 表示整镜，或 `922-925` 表示包含首尾的闭区间。生成的目录按分镜保存图片，另附 `Rendered.json`。工具剔除会暴露本机目录的 PNG 文本及其他非画面元数据，保留原始像素块与色彩信息。更换硬件可能出现浮点、压缩或抗锯齿差异，默认只报告摘要差别。在相同条件下严格逐字节核对可加 `--strict`。没有逐帧原图时也可以使用核心包中的摘要表比较。

## 从原图重剪或重新渲染

### 使用交付原图

先取齐 14 卷，确认 1,440 张图片在 `04_render/S01` 至 `04_render/S14`，再运行下列命令。仅复剪时无需重渲。输出目录必须是项目外的**新目录**。如已使用过 `../uv-edited`，请同步改为另一个新名称。复剪程序不覆盖原片。

```sh
python3 -B 05_edit/delivery.py master --dest ../uv-edited
python3 -B 05_edit/delivery.py inspect-master --dest ../uv-edited
```

结果为新目录中的 `UVOA_01_master.mp4` 和该次导出的 `delivery.json`。第二条命令校对新成片与这份摘要，检查输入序列，以及视频的尺寸、帧数、帧率和解码结果。保留原交付件中的 `07_output/Inspection.json`，这份独立逐帧对照报告仅对应交付的原版。

### 使用修改后的工程

保留原件，从副本修改。将修改后的工程保存在副本的原相对位置，保持各镜名称、范围、24 fps、1280 × 720、RGB16 PNG、7 段缓存与文件名不变。`--edited` 用于明确允许源工程或水面缓存变化。它不修改原图和成片。没有改动原始工程时可省略这个选项。导出整片前可单独试一镜。

```sh
python3 -B 05_edit/native.py S04 --edited --out ../uv-revised-shot
python3 -B 05_edit/native.py all --edited --out ../uv-render
python3 -B 05_edit/delivery.py master --source ../uv-render --dest ../uv-recut
python3 -B 05_edit/delivery.py inspect-master --source ../uv-render --dest ../uv-recut
```

生成整片需要 14 个子目录的所有 1,440 张 RGB16 图片。缺帧、位深错误或镜头目录中有多余 PNG 会中止生成。新输出使用单独目录，不与已有的渲染结果混用。

后期使用 Python 3.10 或更新版本、FFmpeg 与 FFprobe，制作环境为 FFmpeg 6.0，需要 libx264 和 zscale。镜头间采用硬切，无重定时、声音或外加字体。封装前已逐镜比对工程的场景表和剪辑清单。复剪工具检查场景编号、起止帧连续性、中点、样帧、片长以及核定剪辑表的规范化摘要。单独改动配置内容会被拦截。只需复剪时，保持相对位置复制 `05_edit/delivery.py`、`05_edit/Cut.json` 和完整的 `04_render/S01` 至 `S14` 原图目录即可。这个精简副本直接使用前文以 `../uv-edited` 为目标的两条 `master --dest` 与 `inspect-master --dest` 命令，不依赖建模模块。执行整包校验时仍须保留完整工程。程序顺次读取 PNG，将 sRGB 转为 BT.709，再编码为 H.264。原始 16 位样值保留在 PNG 中。需要自由改变时长或镜头顺序时，可在剪辑软件中按每秒 24 帧导入各镜的原图序列。

### 原版清单与存档

`seal.py master` 是制作端生成版本清单的命令，需要与本版成片完全对应的逐帧检验报告。**复剪不运行这条命令**，也不要把原版报告复制到新版本中。未改动的完整原件可以在全部原图恢复并通过 `delivery.py check` 后，使用 `python3 -B 05_edit/seal.py pack ../UVOA-01-master.zip` 整包存档。目录外须有足够的可用空间，目标文件不能已存在。

## 预览与修改

已交的 512 × 288 审片是同工程另行以 6 次采样、RGB8 输出的预览。高清审片页可按前文单独生成。若自行在工作副本中用上述小样参数渲染了完整的 1,440 张帧图，保留与正式原图相同的 S01 至 S14 目录和全局帧号。以下第一条从这个外部目录生成 15 个小样视频，第二条复建逐镜首中尾联系表。两条均使用独立的新工作目录。制作联系表需要 Pillow。工作版预览不覆盖本包中用于验证原工程的图像、复渲记录和摘要。

```sh
python3 -B 05_edit/delivery.py proxy --source ../uv-proxy --dest ../uv-review
python3 -B 05_edit/delivery.py boards --source ../uv-proxy --dest ../uv-review
```

## 改动冲洗动作

原生计算台架 [Rinse.blend](../03_cache/Bath/Rinse.blend) 和 [完整缓存](../03_cache/Readme.md) 已经随包提供。只调整取景、打光、表面材质或按键动作时，可以保留已烘焙结果，无需重新解算。

另做水流设计时，在项目副本中打开台架，选中 Rinse 域，检查其缓存路径对应副本的 `//bath`。请勿在交付原件中清空缓存。用副本中的域设置释放副本的烘焙，调整 Round inlet 的位置、发水时间或障碍物，再使用全部烘焙。台架帧为 1 至 252。若改了水流，现有七段 Alembic 和已写入骨骼的刷束响应不会自动替换。应在新版本配套更新水面、可见性、刷束形变与新版本校验资料，不能沿用原版检查结论。已交台架与摄制工程分别保留可编辑源数据。详见 [单位和轴向](../02_assets/Inventory.md)。
