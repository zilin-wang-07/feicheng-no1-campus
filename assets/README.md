# 成片与模型

[返回项目首页](../README.md)　·　[下载发行附件](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/tag/v1.0.0)

把需要的附件按原文件名放到本目录。单独观看只需下载对应的 MP4，打开 Blender 场景只需 `feicheng.blend`。影片的调色、淡入淡出和立体声混音在后期完成。

从仓库根目录执行以下命令，校验已下载的文件。只用到 Python 3 标准库。若要检查完整的一组五个文件，追加 `--all`。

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
