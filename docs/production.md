[返回项目首页](../README.md)

# 从实拍到校园模型

## 校园空间

校园分为文化路北侧的教学区和南侧的运动场。模型以校门中点为原点，向东为 X 正向，向北为 Y 正向。底图决定大致范围，实拍用来判别楼层、窗洞、材质和遮挡。相邻住宅与东侧的运动场归入校外环境。

利用前庭铺地四角、教学楼两端、屋顶中心和门廊地面拟合航拍相机，再比较其他地标的位置。以 1080 × 538 像素的参考构图为例，校门中心、雕塑基座、旗台和钟塔笔尖的投影偏差约为 1、4、7 和 8 像素。这些地标也参与过建模，偏差仅反映构图的一致性。尺度未经现场测量，室内、背立面和部分周边建筑有简化。

| 部位 | 在模型中的处理 |
| --- | --- |
| [教学楼](../gallery/04.jpg) | 六层主体。两端为内嵌窗，窗框和玻璃分开建模，用镀膜反射表现绿色。楼号为白色薄圆牌。 |
| [校名石](../gallery/gate.jpg) | 按照片描摹校名与左侧竖排“中石署”。[落款与方印](../gallery/inscription.jpg)可以单独编辑。印内不清晰的笔画按可见形状近似。 |
| [运动场](../gallery/stand.jpg) | 西看台保留彩色露天踏步、中央主席台、独立白棚、栏杆和两侧通道，按日常状态展示。 |
| [中线草坪](../gallery/12.jpg) | 草叶、填充颗粒与足球缝线采用实体几何。球面由暖白六边形和石墨灰五边形组成。 |
| [雪夜](../gallery/16.jpg) | 从第 1105 帧开始切换到冬季树枝、积雪、车辙和脚印，分层制作近景与远处的飞雪。 |

## 光线与材质

场景用 Blender Cycles 渲染，采用 AgX 色彩管理。日间以天空和暖色斜射光照亮外墙，入夜后转向门灯与教室窗光。地面反射表现雨后湿润的铺地。楼体表面结合颜色变化、粗糙度和法线细节。风化痕迹、光照和积雪厚度是视觉估算。

工程内嵌 24 张图像。其中七组 PBR 材质各含三张图，另有天空、雨痕和奖牌图集。雨痕由 ImageGen 生成。奖牌正面取自校门实拍，只保留映射到 17 块牌面及采样边缘的纹理。原照片与视频仅用于校对，未作为独立素材发布。

| Poly Haven 素材 | 用途 |
| --- | --- |
| [Kloppenheim 06 Pure Sky](https://polyhaven.com/a/kloppenheim_06_puresky) | 天空及间接光照 |
| [White Plaster 02](https://polyhaven.com/a/white_plaster_02) | 外墙与釉面砖 |
| [Concrete Wall 007](https://polyhaven.com/a/concrete_wall_007) | 看台与台基 |
| [Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02) | 广场石板及混凝土 |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | 文化路 |
| [Rubberized Track](https://polyhaven.com/a/rubberized_track) | 跑道及天桥 |
| [Grass Path 2](https://polyhaven.com/a/grass_path_2) | 草坪磨耗和色差 |
| [Rusty Metal 02](https://polyhaven.com/a/rusty_metal_02) | 钢梁、窗框和杆件 |

以上 Poly Haven 素材采用 [CC0](https://polyhaven.com/license)。该说明仅适用于表中的素材。

## 声音与剪辑

Sound 生成了校园环境声，后期用 Python、NumPy 和 FFmpeg 调整。白天从环境声里提取几声鸟鸣，单独调整响度与方位。操场用连续的树梢风声衔接，足球静止时只保留远景声音。雪夜降低了脚步瞬态和高频底噪。正片综合响度约 −31.1 LUFS，雪夜短片约 −35.6 LUFS。两者都不含音乐。

## 项目参考

建模与镜头的早期参考包括 [紫金港校园项目](https://github.com/huahuo359/zijingang-atlas) 和 [PhysStudio](https://github.com/zju3dv/PhysStudio)。本项目的校区布局和建筑细节以肥城一中实拍为依据。
