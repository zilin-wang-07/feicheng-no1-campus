"""Render specified cameras in-memory. Never save preview overrides to the blend."""
from pathlib import Path
import argparse
import bpy
import sys
from mathutils import Vector

DETAILS = {
    'study': (1056, (26.13, 85.86, 14.57), (23.49, 92.6, 13.04), 30.5),
    'gate': (36, (2.07, -4.88, .85), (4.78, -.17, .823), 38),
    'class': (1056, (17.52, 85.11, 14.73), (14.24, 91.1, 13.04), 28.5),
}

def render():
    parser=argparse.ArgumentParser()
    parser.add_argument('--frames',type=int,nargs='+',default=[])
    parser.add_argument('--details',choices=DETAILS,nargs='+',default=[])
    parser.add_argument('--width',type=int,default=1600)
    parser.add_argument('--samples',type=int,default=32)
    parser.add_argument('--folder',required=True,type=Path)
    parser.add_argument('--cpu',action='store_true')
    opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not (opts.frames or opts.details):
        parser.error('需要指定 --frames 或 --details')
    opts.folder.mkdir(exist_ok=True,parents=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    if not opts.cpu:
        engine=bpy.context.preferences.addons['cycles'].preferences
        for backend in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
            try:
                engine.compute_device_type=backend
                engine.refresh_devices()
                if not any(d.type==backend for d in engine.devices):
                    continue
                for d in engine.devices:
                    d.use=d.type==backend
                    if d.use:print('Render:',d.name,backend,flush=True)
                sc.cycles.device='GPU'
                break
            except (TypeError,RuntimeError):
                continue
    sc.render.use_persistent_data=True
    sc.render.resolution_x=opts.width
    sc.render.resolution_y=round(opts.width*1088/2560)
    sc.render.resolution_percentage=100
    sc.cycles.samples=opts.samples
    sc.cycles.use_denoising=True
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.adaptive_threshold=.018
    sc.cycles.adaptive_min_samples=min(opts.samples,8)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8'
    for fr in opts.frames:
        sc.frame_set(fr)
        print('Shot',fr,sc.camera.name,sc.view_settings.look,sc.view_settings.exposure,flush=True)
        sc.render.filepath=str((opts.folder/('%04d.png'%fr)).resolve())
        bpy.ops.render.render(write_still=True)
    # The two preview sets use identical transient camera transforms.
    for name in opts.details:
        fr,pos,target,mm=DETAILS[name]
        sc.frame_set(fr)
        marker=max((m for m in sc.timeline_markers if m.frame<=fr),key=lambda m:m.frame)
        old=marker.camera
        lens=bpy.data.cameras.new(name)
        lens.lens=mm
        cam=bpy.data.objects.new('临时近景 · '+name,lens)
        sc.collection.objects.link(cam)
        cam.location=pos
        cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        marker.camera=cam
        sc.camera=cam
        sc.render.filepath=str((opts.folder/(name+'.png')).resolve())
        bpy.ops.render.render(write_still=True)
        marker.camera=old
        sc.camera=old
        bpy.data.objects.remove(cam,do_unlink=True)
        bpy.data.cameras.remove(lens)
if __name__=='__main__':
    render()
