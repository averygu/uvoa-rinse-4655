# 逐帧原图

共 14 卷。解压后为 1,440 张 1280 × 720 RGB 16 位 PNG。每镜一个目录，连续全局编号。四秒镜头包含 96 帧。拍摄时使用 Blender 5.2.6 LTS、Cycles CPU、20 samples 和 Khronos PBR Neutral，显示空间为 sRGB。原图与 BT.709 观看视频的样值含义不同。

| 分卷 | 画面 | 全局帧 | 时长 |
|---|---|---:|---:|
| [S01 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S01.zip) | 逐光 | 0001–0096 | 4.00 秒 |
| [S02 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S02.zip) | 开关 | 0097–0192 | 4.00 秒 |
| [S03 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S03.zip) | 刷束 | 0193–0288 | 4.00 秒 |
| [S04 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S04.zip) | 拔出 | 0289–0408 | 5.00 秒 |
| [S05 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S05.zip) | 扁轴 | 0409–0504 | 4.00 秒 |
| [S06 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S06.zip) | 插口 | 0505–0600 | 4.00 秒 |
| [S07 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S07.zip) | 转向 | 0601–0696 | 4.00 秒 |
| [S08 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S08.zip) | 水柱落下 | 0697–0786 | 3.75 秒 |
| [S09 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S09.zip) | 左右分流 | 0787–0870 | 3.50 秒 |
| [S10 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S10.zip) | 余滴 | 0871–0948 | 3.25 秒 |
| [S11 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S11.zip) | 对位 | 0949–1044 | 4.00 秒 |
| [S12 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S12.zip) | 落座 | 1045–1164 | 5.00 秒 |
| [S13 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S13.zip) | 点亮 | 1165–1260 | 4.00 秒 |
| [S14 · 下载 ZIP](https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/UVOA-01-S14.zip) | UVOA 01 | 1261–1440 | 7.50 秒 |

## 离线取用

先下载需要的 ZIP 置于单独文件夹，保留原始文件名。卷内路径已包含 `04_render`，例如 `04_render/S08/UVOA_0786.png`。手动解压的目标是项目根目录，须避免嵌套两层 `04_render`。有本地修改请保留原件，另用新副本。

也可在项目根目录运行以下命令。示例把离线包放在与项目同级的 frames 文件夹。只处理 S08 至 S10 时，脚本校验三卷、拒绝错误摘要及额外路径，已存在的相同帧直接沿用。去掉 `--only S08 S09 S10` 即为恢复全片。默认不联网。

```sh
python3 -B 05_edit/assemble.py --dir ../frames --only S08 S09 S10
```

## 直接获取

可选联网模式只从同一发布版本下载所选分卷。每次只暂存一卷，无需提供账号。中断后可重跑。若检测到已有图片与交付版不符，程序会停止并指出文件，请先保存修改，改用新的工程副本。

```sh
python3 -B 05_edit/assemble.py --download --only S08 S09 S10
```

完整工程核验须在所有原图恢复后运行 `python3 -B 05_edit/delivery.py check`。[Volumes.json](Volumes.json) 记录准确字节数、首末帧和 SHA-256，[压缩包校验表](VolumeHashes.sha256) 供离线核对。每张 PNG 的 SHA-256 另见项目根部 [Checksums.sha256](../Checksums.sha256)。
