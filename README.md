# 肥城一中 · 文化路校园

[![雨后的前庭、铅笔钟塔与教学楼](gallery/hero.jpg)](gallery/README.md)

[下载 58 秒短片](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/campus.mp4)　·　[下载 Blender 工程](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/feicheng.blend)　·　[浏览 18 个镜头](gallery/README.md)　·　[复建模型](model/README.md)

从文化路校门出发，经过钟塔、前庭和凌霄长廊，沿天桥走到南侧的跑道。第 46 秒，镜头回到飘雪的文化路。最后三个镜头从梧桐枝头移到校名石，再望向亮灯的教学楼。

| 雨后 · 教学楼 | 午后 · 西看台 | 雪夜 · 文化路 |
| :---: | :---: | :---: |
| [![教学楼](gallery/04.jpg)](gallery/04.jpg) | [![西看台](gallery/09.jpg)](gallery/09.jpg) | [![雪夜的校名石](gallery/17.jpg)](gallery/17.jpg) |

## 影片与工程

从 [v1.0.0 发行页](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/tag/v1.0.0) 下载需要的文件。仓库的源码压缩包只含代码、说明和预览图。

| 文件 | 内容 | 大小 |
| --- | --- | ---: |
| [campus.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/campus.mp4) | 轻声版正片，58 秒，含最后 12 秒雪夜 | 309.1 MB |
| [feicheng.blend](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/feicheng.blend) | Blender 4.5 LTS 可编辑工程，含 24 张嵌入贴图 | 90.2 MB |
| [snow.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/snow.mp4) | 文化路雪夜，12 秒，独立淡入 | 95.3 MB |
| [grandstand.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/grandstand.mp4) | 西看台和跑道，11.83 秒，无声 | 49.0 MB |
| [windows.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/windows.mp4) | 教学楼两端玻璃反射近景，7 秒，无声 | 22.0 MB |

四段影片均为 2560 × 1088、24 fps。正片和雪夜短片以树叶、远处的脚步、鸟鸣和风声为主，没有配乐。需要无声素材时，可按[文件说明](assets/README.md)直接分离音轨。

## 打开场景

1. 用 Blender 4.5 LTS 打开 `feicheng.blend`。默认画面是第 1152 帧的梧桐雪景。
2. 按小键盘 `0` 切换相机视图，移动时间轴选镜头。第 597 帧可看西看台，第 800 帧可看草叶与足球，第 1248 帧可看校名石和钟塔。
3. 按 `F12` 渲染当前帧。若要从脚本重新生成模型，先把工程放进仓库的 `assets/` 目录，再按[建模说明](model/README.md)运行。

[![西看台展开全景](gallery/stand.jpg)](gallery/stand.jpg)

## 复原依据

项目依据文化路本部的实拍照片、影像和校区范围标注复原。实拍与卫星底图存在差异时，优先采用实拍。背面、部分尺度、周边街区和方印细纹均有估算，适用于外景展示。工程没有包含实拍原件或参考影片。

[实景核对与素材来源](docs/production.md)　·　[文件校验值](assets/SHA256SUMS)　·　[镜头与静帧索引](gallery/README.md)
