# 肥城一中 · 从文化路到 1405 教室

**山东省肥城第一中学文化路校园的 Blender 三维复原**

[新版导览视频](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/campus-tour.mp4)　·　[完整 Blender 工程](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/feicheng-1405.blend)　·　[离线画廊](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/campus-gallery.zip)　·　[58 秒原版主片](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/campus.mp4)　·　[新版复建步骤](model/updates.md)

[![1405 教室，南窗照亮双人课桌和后墙的黑板报](gallery/room.jpg)](gallery/room.jpg)

## v1.1.0 · 教室与走廊

[新版发行页](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/tag/v1.1.0) 收录写实外景和教学楼四层内景。打开工程后，按左右方向键在 **1–9 帧**切换教室、讲台、班牌、电子钟和走廊等[九个视角](model/interior/README.md)。切换到场景 **02** 可查看校园的 18 个动画镜头。贴图已打包，查看无需安装额外字体。

| 文件 | 内容 | 大小 |
| --- | --- | ---: |
| [campus-tour.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/campus-tour.mp4) | 50 秒无声静帧导览，20 个画面，1920 × 1080，24 fps。第 10 秒进入教学楼 | 12.4 MiB |
| [feicheng-1405.blend](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/feicheng-1405.blend) | Blender 4.5 LTS 完整工程，含两个场景、写实外景和无人教室 | 130.7 MiB |
| [campus-gallery.zip](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/campus-gallery.zip) | 49 张 PNG 和两份离线导览。完整解压后打开 HTML，查看 20 组外景对比与 9 张内景图 | 148.1 MiB |

| 四层北廊 | 双侧黑板与讲台 |
| :---: | :---: |
| [![走廊内窗与水磨石地面](gallery/hall.jpg)](gallery/hall.jpg) | [![从后排看讲台与前门](gallery/board.jpg)](gallery/board.jpg) |

教室按六张实拍复原，布置了 30 张双人课桌、60 个方凳和 4 台吸顶扇。窗外连接原校园，走廊里能透过观察窗看到讲台。门牌保留“1405”和“高三·21班”，电子钟按照片固定显示，板报和课件采用示意内容。房间在东翼的位置、家具数量和尺寸依据照片估算。

| 南门与伸缩门 | 雨后教学楼 |
| :---: | :---: |
| [![新版南门](gallery/entrance.jpg)](gallery/entrance.jpg) | [![新版铺装与倒影](gallery/rain.jpg)](gallery/rain.jpg) |

[外景优化](model/refined/README.md)包括两翼的 120 组窗洞、钟楼环窗、雨后铺装、看台、跑道与雪地。新版脚本可在原工程上分两阶段复建。导览视频使用[剪辑脚本](tools/make_tour.py)生成。

## 原版主片 · 从雨后到雪夜

[下载主片 MP4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/campus.mp4)　·　[打开镜头画廊](gallery/README.md)　·　[下载 Blender 工程](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/feicheng.blend)　·　[查看复建步骤](model/README.md)

[![从文化路上方望向前庭，铅笔钟塔在左，教学楼在广场尽头](gallery/hero.jpg)](gallery/hero.jpg)

短片从文化路校门出发，越过铅笔钟塔，沿凌霄长廊走到过街天桥。到了南操场，镜头从西看台降到草叶的高度，停在中线旁的一只旧足球上。第 46 秒，画面回到校门外。这一次，梧桐枝上已经积了雪。

项目用实拍照片和视频校对校园外观，用 Python 在 Blender 中生成建筑、植被、运动场和冬季场景。**18 个镜头都在同一份可编辑工程里**。你可以沿时间轴走完这段路，也可以移开相机，从自己熟悉的位置重新看一遍校园。

| 雨后的前庭 | 从中线看西看台 | 文化路雪夜 |
| :---: | :---: | :---: |
| [![湿润石板上的教学楼倒影](gallery/04.jpg)](gallery/04.jpg) | [![从球场中线望向主席台和两翼梯座](gallery/11.jpg)](gallery/11.jpg) | [![雪中的校门、灯笼与教学楼](gallery/18.jpg)](gallery/18.jpg) |

## v1.0.0 观看与下载

[v1.0.0 发行页](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/tag/v1.0.0) 提供以下五个文件。**只看主片，下载第一项即可。** GitHub 的源码压缩包包含建模脚本、说明和预览图，视频与 `.blend` 工程需单独下载。

| 文件 | 内容 | 大小 |
| --- | --- | ---: |
| [**campus.mp4**](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/campus.mp4) | 58 秒完整主片，含西看台、足球特写和最后 12 秒雪景，带立体声环境音 | 294.7 MiB |
| [feicheng.blend](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/feicheng.blend) | Blender 4.5 LTS 工程，含全部机位、灯光、动画与内嵌贴图 | 86.1 MiB |
| [windows.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/windows.mp4) | 7 秒无声近景，可观察教学楼两端玻璃随视角变化的反光 | 21.0 MiB |
| [grandstand.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/grandstand.mp4) | 11.83 秒西看台与跑道短片，无声 | 46.7 MiB |
| [snow.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/snow.mp4) | 12 秒文化路雪夜短片，带环境声 | 90.9 MiB |

主片采用 **2560 × 1088** 宽画幅，24 fps，H.264 视频与 48 kHz AAC 立体声。西看台和雪夜的镜头也已收录在主片中。

## 按时间找镜头

下表中的帧号可以直接输入 Blender 时间轴。点击场景名称可查看代表画面，[完整分镜表](gallery/README.md)列出了每个镜头的起止时间和静帧位置。

| 主片时间 | 镜头 | 画面 | 代表帧 |
| --- | :---: | --- | ---: |
| 0–9.58 秒 | 01–03 | [文化路校门、钟塔与广场雕塑](gallery/02.jpg) | 105 |
| 9.58–17.92 秒 | 04–06 | [教学楼倒影、铅笔塔尖与凌霄长廊](gallery/04.jpg) | 268 |
| 17.92–23.08 秒 | 07–08 | [过街天桥与南操场弯道](gallery/07.jpg) | 467 |
| 23.08–32.08 秒 | 09–11 | [主席台、露天梯座与中线全景](gallery/09.jpg) | 597 |
| 32.08–34.33 秒 | 12 | [草丝、胶粒与足球缝线](gallery/12.jpg) | 800 |
| 34.33–46 秒 | 13–15 | [俯瞰文化路两侧、日落与晚自习灯光](gallery/13.jpg) | 866 |
| 46–50 秒 | 16 | [雪压梧桐](gallery/16.jpg) | 1152 |
| 50–54 秒 | 17 | [校名石与钟塔](gallery/17.jpg) | 1248 |
| 54–58 秒 | 18 | [灯笼映雪](gallery/18.jpg) | 1344 |

## 校园是怎样复原的

### 从一张俯瞰图确定空间关系

[![文化路分隔教学区与南操场，过街天桥将两边连接起来](gallery/13.jpg)](gallery/13.jpg)

画面左侧是文化路以北的教学区，右侧是南操场，两者由过街天桥相连。远处的住宅和东侧另一处运动场只作为周边环境。模型以校门中点为原点，**1 个 Blender 单位代表 1 米**，X 轴正向朝东，Y 轴正向朝北。

校区范围标注和卫星底图用于确定大致边界。建模时先用前庭铺地的四角、教学楼两端、屋顶中心与门廊地面匹配相机，再对照校门、雕塑、旗台和钟塔在画面中的相对位置。楼层、窗洞、遮挡关系和表面材质以实拍为准。

这些对照能检验画面构图。实际尺寸未经现场测量，背立面、室内和部分周边建筑经过简化。模型适合外景展示、镜头设计与建模学习，不能用作测绘或施工依据。

### 从校名石走到教学楼

| 校名石上的落款 | 教学楼东端窗 |
| :---: | :---: |
| [![校名左侧竖排的中石署与下方方印](gallery/inscription.jpg)](gallery/gate.jpg) | [![嵌入墙体的窗框及带绿色反光的玻璃](gallery/east.jpg)](gallery/east.jpg) |

- **校名石**　按照片描出“肥城第一中学”的字形。左侧“中石署”自上而下排列，三字和下方的方印各自为独立曲线，可分别微调。印内看不清的细纹按可辨轮廓近似处理。
- **教学楼**　六层立面的窗框、窗帘和空调外机分别建模。两端玻璃嵌在墙体内，绿色来自镀膜窗片的反射。白色搪瓷圆牌和蓝色楼号也分开制作。可对照[西端窗](gallery/west.jpg)与[东端窗](gallery/east.jpg)。
- **前庭与长廊**　近景树叶有折面和弯曲的轮廓。花坛内的草丛、垂下的凌霄枝条和路边落叶按位置改变疏密，铺地上的积水则保留了树冠与窗格的倒影。

### 西看台与中线上的足球

[![西看台全景，白色棚架覆盖中央主席台，两翼为彩色露天梯座](gallery/stand.jpg)](gallery/stand.jpg)

西看台按日常使用时的样子复原。中央主席台上方是一座独立白棚，两翼各有 11 排彩色混凝土梯座，通行台阶穿插其间。靠近看台可以看到棚下桁架、不锈钢栏杆、排水格栅和踏步边缘的小块磨损。

[第 12 镜](gallery/12.jpg)贴近草地。足球由截角二十面体生成，20 块暖白六边形和 12 块石墨灰五边形沿接缝向内收折，另有气嘴、擦痕和缝隙中的内衬。中线附近单独生成了草丝与填充胶粒，把几何细节集中在相机贴近地面的区域。

### 同一座校门的两种光线

| 第 36 帧 · 雨后 | 第 1248 帧 · 雪夜 |
| :---: | :---: |
| [![日间的文化路校门](gallery/01.jpg)](gallery/01.jpg) | [![积雪中的校名石与钟塔](gallery/17.jpg)](gallery/17.jpg) |

从第 **1105 帧**起，镜头切换到冬季。最后三个镜头各长 4 秒，依次拍摄梧桐、校名石和灯笼。路面上的轮胎沟槽、鞋跟、前掌和脚印边缘被挤出的积雪都由地表网格塑形。每个镜头将飞雪按远近分成三层、共 26 组，分别控制下落速度、横向漂移和虚化程度。

## 材质、摄影与声音

工程使用 **Cycles** 渲染与 **AgX** 色彩管理。v1.0.0 工程含 5,558 个场景对象、336 份网格数据和 483 个材质。网格数据中约有 241 万个多边形，统计时共享同一网格的实例只计一次。

- **材质**　七组 PBR 材质各有颜色、粗糙度和法线贴图，另有 HDR 天空、雨痕和校门奖牌图集，共 24 张内嵌图像。外墙按实际比例投射纹理，再叠加釉砖色差、灰缝、竖向雨痕与墙脚返潮。
- **摄影**　日间用天空环境光与暖色斜阳，长廊和日落镜头局部加入体积散射。远处街区利用深度通道合成薄霭。入夜后，门灯、灯笼和教室窗光照亮前庭。
- **声音**　全片无配乐。白天保留零星鸟鸣与远处脚步，操场的几个机位用连续的树梢风声衔接。雪夜收低环境音和脚步声。声音由 Sound 生成，经 Python、NumPy 和 FFmpeg 混音，主片综合响度约为 −31.1 LUFS。

## 在 Blender 中查看和修改 v1.0.0

### 直接打开

1. 用 Blender 4.5 LTS 打开下载的 `feicheng.blend`。贴图已打包，查看场景无需另装字体或运行脚本。
2. 工程默认停在第 **1152 帧**。要从头看，请跳到第 **1 帧**。若当前不在相机视图，按小键盘 `0` 切换。时间轴上的 18 个标记会自动切换相机。
3. 选定帧后按 `F12` 渲染静帧。要看完整调色、淡入淡出和环境声，请播放发布的 `campus.mp4`。

### 从脚本复建

需要修改楼体、看台或季节效果时，下载仓库源码，把发布版工程放在 `assets/feicheng.blend`。复建脚本从中读取贴图及已转换为网格的文字，随后重新生成场景和相机动画。**仅下载源码无法完成复建。**

以下命令从仓库根目录执行，已用 Blender 4.5.15 LTS 测试。请确保终端能找到 `blender`，或替换为本机可执行文件路径。

```sh
# 生成新工程，输出文件名必须尚未使用
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P model/rebuild.py -- --output build/campus.blend

# 重新打开并检查相机切换、季节显隐、贴图、落款与足球拼片
blender -b --factory-startup --disable-autoexec --python-exit-code 1 build/campus.blend -P model/verify.py
```

省略第一条命令中从 `-- --output` 开始的部分，即可只在内存中构建和检查。复建脚本使用 Blender 自带的 Python 和 NumPy。自定义字体、其他输入路径和单帧命令见[建模说明](model/README.md)。

### 按部位查找代码

| 想修改的内容 | 主要入口 |
| --- | --- |
| 场景生成与检查 | [复建入口](model/rebuild.py) · [自动检查](model/verify.py) |
| 校门和教学区 | [校门](model/day/entry.py) · [落款与方印](model/winter/inscription.py) · [教学楼](model/day/mainhall.py) · [长廊](model/day/pergola.py) |
| 过街天桥和操场 | [天桥](model/day/bridge.py) · [跑道](model/day/stadium.py) · [西看台](model/day/grandstand.py) · [足球与草丝](model/day/football.py) · [足球配色](model/winter/ball.py) |
| 植被、材质与摄影 | [树木](model/day/trees.py) · [表面细节](model/day/surfaces.py) · [日间分镜](model/day/cinema.py) · [照明](model/day/lighting.py) · [光学效果](model/day/optics.py) |
| 冬季场景 | [季节切换与雪夜分镜](model/winter/winter.py) · [车辙与脚印](model/winter/snow_ground.py) · [覆雪](model/winter/snow_caps.py) · [树枝](model/winter/frost_trees.py) · [飞雪](model/winter/fall.py) |

## 文件校验与素材来源

把已下载的附件保留原名放入 `assets/`，在仓库根目录运行 `python tools/verify_assets.py`。脚本按 [SHA-256 清单](assets/SHA256SUMS)逐项校验，`OK` 表示一致，`SKIP` 表示本地没有该项。如需确认两个版本共八个附件都已下载且校验通过，运行 `python tools/verify_assets.py --all`。导出无声主片或单独音轨的方法见[文件说明](assets/README.md)。

校园以肥城一中实拍照片、影像和校区标注为复原依据。校门奖牌图集只保留 17 块牌面所需的纹理区域，实拍原件和参考影片未随仓库发布。天空与七组材质来自 Poly Haven，雨痕贴图由 ImageGen 生成。[实景核对与素材清单](docs/production.md)列出了各项来源及适用的授权范围。

项目早期参考了[紫金港校园项目](https://github.com/huahuo359/zijingang-atlas)和 [PhysStudio](https://github.com/zju3dv/PhysStudio)。

[查看全部静帧](gallery/README.md)　·　[查看最新发行页](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/tag/v1.1.0)
