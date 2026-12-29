# v1.1.0 · 校园和教学楼

[新版发行页](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/tag/v1.1.0) 提供 [campus-tour.mp4](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/campus-tour.mp4)、[feicheng-1405.blend](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/feicheng-1405.blend)、[campus-gallery.zip](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.1.0/campus-gallery.zip)。工程已包含内外景，下载后直接用 Blender 4.5 LTS 打开。导览视频由静帧剪辑而成，无声。解压画廊后可离线使用内景导览和外景对比页。

从仓库根目录执行 `python tools/verify_assets.py` 可检查已下载的文件，`--all` 要求两个版本合计八个附件齐全。可在完整解压后用 FFmpeg 重新生成视频。

```sh
python tools/make_tour.py --exterior "写实优化版/效果图" --interior "教学楼内景版/效果图" --output campus-tour.mp4
```

## v1.0.0 · 成片与模型

[返回项目首页](../README.md)　·　[下载发行附件](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/tag/v1.0.0)

把需要的附件按原文件名放到本目录。单独观看只需下载对应的 MP4，打开 Blender 场景只需 `feicheng.blend`。影片的调色、淡入淡出和立体声混音在后期完成。

从仓库根目录执行以下命令，校验已下载的文件。只用到 Python 3 标准库。

```sh
python tools/verify_assets.py
```

## 导出无声视频

以下命令需安装 FFmpeg。在仓库根目录运行，直接复制现有 H.264 视频流，保持画质与帧数，保留原视频。

```sh
ffmpeg -n -i assets/campus.mp4 -map 0:v:0 -c:v copy -an campus-silent.mp4
ffmpeg -n -i assets/snow.mp4 -map 0:v:0 -c:v copy -an snow-silent.mp4
```

如需独立音轨，可将正片的 AAC 无损封装成 M4A。

```sh
ffmpeg -n -i assets/campus.mp4 -map 0:a:0 -c:a copy campus.m4a
```
