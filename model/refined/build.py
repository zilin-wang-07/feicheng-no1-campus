"""Apply the local refinement layers to the complete, packed v1.0.0 model."""
import sys
import bpy
from pathlib import Path
import argparse
import importlib

folder=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(folder))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path)
    p.add_argument('--layers',nargs='+',default=['plaza','atmosphere','tower','facade','field','entrance'])
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    scene=bpy.context.scene
    assert len(scene.timeline_markers)==18 and scene.frame_end==1392
    assert not scene.get('写实修订')
    assert len([im for im in bpy.data.images if im.packed_file])==24
    if args.output:
        assert args.output.suffix=='.blend' and not args.output.exists(), '请选择新的 .blend 文件名'
    for name in args.layers:
        print('APPLY',name,flush=True)
        scene.frame_set(268)
        importlib.import_module(name).apply()
        bpy.context.view_layer.update()
    scene.frame_set(196)
    scene['写实修订']='、'.join(args.layers)
    scene.name='肥城一中 · 雨后与雪夜 · 写实优化'
    scene.render.filepath='//renders/FC_'
    scene.render.resolution_percentage=100
    scene.cycles.samples=96
    scene.cycles.adaptive_threshold=.019
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=max(7,scene.cycles.max_bounces)
    scene.cycles.transparent_max_bounces=max(10,scene.cycles.transparent_max_bounces)
    scene.cycles.transmission_bounces=max(6,scene.cycles.transmission_bounces)
    scene.cycles.diffuse_bounces=3
    scene.cycles.glossy_bounces=4
    scene.cycles.filter_width=1.08
    scene['说明']='文化路校园外景。保留原 18 个镜头，24 fps。教室内景、结构尺度与材料细节为视觉推算。'
    original=bpy.data.texts.get('读我 · 肥城一中')
    if original:
        for line in original.lines:
            line.body=line.body.replace('户外场景，不含室内。','外景用模型，含窗后的示意教室。')
    t=bpy.data.texts.new('00 · 写实优化版说明')
    t.write((folder/'README.md').read_text(encoding='utf8'))
    print('TOTAL',len(scene.objects),len(bpy.data.materials),sum(len(m.polygons) for m in bpy.data.meshes))
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True,relative_remap=False)

if __name__=='__main__':
    main()
