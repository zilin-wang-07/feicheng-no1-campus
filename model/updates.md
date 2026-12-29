# v1.1.0 · 从校园外景到 1405 教室

如果只想查看或修改模型，可直接打开 [v1.1.0 发行页](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/tag/v1.1.0) 的教学楼内景工程。[九个内景机位](interior/README.md)与[原片的 18 个镜头](refined/README.md)分别位于场景 01 和 02。

## 准备

从仓库根目录运行下面的命令。建议使用 Blender 4.5 LTS，自带 Python 和 NumPy。如终端找不到 `blender`，请替换为本机可执行文件路径。

1. 下载 [v1.0.0 的 feicheng.blend](https://github.com/zilin-wang-07/feicheng-no1-campus/releases/download/v1.0.0/feicheng.blend)，按原名放在 `assets/`。这份工程包含外景几何、24 张已打包的图像和原有动画。仅下载源码无法复建。
2. 两个构建命令均要求输出文件尚不存在。再次运行时请换新文件名，并同步调整后续命令的输入路径。
3. 只有重建第二阶段时需要本机中文字体。默认从 Windows 字体目录读取黑体、楷体和仿宋。其他系统或缺少这些字体时，可在第二阶段构建命令末尾追加 `--font "本机中文字体.ttf"`，用一份可用的中文字体替代三种字形。请确认字体覆盖所需的汉字、符号和数学标记。更换字体会改变排印效果。

## 第一阶段 · 写实外景

[构建脚本](refined/build.py)依次细化前庭、光照和远景、钟楼、教学楼南窗、运动场与校门。保留生成的 `build/refined.blend`，第二阶段从它继续构建。

```sh
blender -b --factory-startup --disable-autoexec assets/feicheng.blend --python-exit-code 1 -P model/refined/build.py -- --output build/refined.blend
blender -b --factory-startup --disable-autoexec build/refined.blend --python-exit-code 1 -P model/refined/verify.py
```

[外景验证](refined/verify.py)检查六组新增网格、门口线缆和雪层显隐，调用[南窗检查](refined/check_rooms.py)验证 120 组窗洞、60 间示意教室及昼夜灯光，再检查原片时间轴。成功后输出 `PASS: refinement layers and v1.0.0 timeline`。

## 第二阶段 · 教室与走廊

[内景构建脚本](interior/build.py)将四层一间示意教室替换为详细内景，并打开相邻走廊空间。墙体与南窗见 [shell.py](interior/shell.py)，课桌、方凳和书本见 [desks.py](interior/desks.py)，走廊与门分别见 [hall.py](interior/hall.py) 和 [door.py](interior/door.py)。

```sh
blender -b --factory-startup --disable-autoexec build/refined.blend --python-exit-code 1 -P model/interior/build.py -- --output build/interior.blend
blender -b --factory-startup --disable-autoexec build/interior.blend --python-exit-code 1 -P model/interior/verify.py
```

[内景验证](interior/verify.py)检查网格、30 张双人桌、60 个方凳、4 台风扇、门窗视线、走道和九个内景机位。随后切换到场景 02，调用[原片验证](verify.py)检查相机切换、季节、落款、足球和贴图。全部通过后输出 `PASS: both scenes`。

## 渲染静帧

下面依次渲染外景示例、全部九个内景机位，以及内景工程中场景 02 的两个外景镜头。可追加 `--cpu` 使用处理器。预览脚本只写 PNG 文件，不保存对工程的临时设置。

```sh
blender -b --factory-startup --disable-autoexec build/refined.blend --python-exit-code 1 -P model/refined/preview.py -- --folder build/exterior --width 2240 --samples 64 --frames 36 196 268 336 735 1056 1248
blender -b --factory-startup --disable-autoexec build/interior.blend --python-exit-code 1 -P model/interior/render.py -- --folder build/room --width 1920 --samples 64
blender -b --factory-startup --disable-autoexec build/interior.blend --python-exit-code 1 -P model/interior/render.py -- --outside --folder build/campus --width 2240 --samples 64 --frames 268 1056
```

从 v1.0.0 复建只需原工程和仓库脚本，无需个人照片、外部缓存或先行渲染。不同设备、字体和 Blender 构建版本可能导致输出字节不同。下载文件使用发行校验清单，本地复建结果使用对应阶段的场景检查脚本。
