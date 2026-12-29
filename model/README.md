# 校园模型重建

**v1.1.0**　[新版工程复建与验证](updates.md) · [1405 教室的九个机位](interior/README.md)

## v1.0.0 基础工程

直接查看或编辑时，用 Blender 4.5 LTS 打开 `assets/feicheng.blend`。工程包含 18 个镜头，默认停在第 1152 帧的文化路雪景。模型按米计量，校门中点为原点，X 轴向东，Y 轴向北。

## 复建步骤

从仓库根目录运行以下命令。需要 Blender 4.5 LTS，已在 4.5.15 上测试。Blender 自带所需的 Python 和 NumPy。若终端找不到 `blender`，请用本机 Blender 可执行文件路径替换它。

1. 把下载的完整工程放到 `assets/feicheng.blend`。脚本从工程内读取 24 张贴图和已转换为网格的楼名、楼号与长廊铭文，无需另外安装中文字库。校名石上的校名和落款由脚本中的轮廓生成。
2. 运行 [rebuild.py](rebuild.py) 生成新的场景。下列命令在内存中完成建模和检查，不保存文件。

   ```sh
   blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P model/rebuild.py
   ```

3. 如需保存，指定一个尚不存在的输出文件。可用 `--source` 指向其他目录的发布版工程。若要修改题字内容，编辑相应脚本并加上 `--font` 和本机中文字体文件路径。

   ```sh
   blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P model/rebuild.py -- --source assets/feicheng.blend --output build/campus.blend
   ```

4. 重新打开并验证保存的工程。第二条命令可渲染一张校名石的雪夜预览。

   ```sh
   blender -b --factory-startup --disable-autoexec --python-exit-code 1 build/campus.blend -P model/verify.py
   blender -b build/campus.blend -o //renders/gate-#### -F PNG -f 1248
   ```

## 从哪里修改

| 范围 | 入口 |
| --- | --- |
| 日间建筑、内嵌端窗、南门奖牌和校名 | [教学楼](day/mainhall.py) · [校门](day/entry.py) · [落款和方印](winter/inscription.py) |
| 运动场、看台及足球 | [跑道](day/stadium.py) · [看台](day/grandstand.py) · [草坪和球体](day/football.py) · [皮革配色](winter/ball.py) |
| 材质、镜头与光照 | [材质细节](day/surfaces.py) · [镜头](day/cinema.py) · [照明](day/lighting.py) |
| 第 1105–1392 帧的雪景 | [时段切换](winter/winter.py) · [雪地](winter/snow_ground.py) · [覆雪](winter/snow_caps.py) · [树枝](winter/frost_trees.py) · [飘雪](winter/fall.py) |

日间模块按构建顺序共享网格和材质函数，请通过主入口运行。重建只生成场景和相机动画。视频的调色、淡入淡出、环境声混音与编码在后期完成。尺寸和部分背面依据实拍估算，方印内细纹仅按可辨认的轮廓复原。
