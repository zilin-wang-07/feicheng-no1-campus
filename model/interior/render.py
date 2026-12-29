"""Render review PNGs without changing the saved Blender project."""
import argparse,sys,bpy
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--folder',type=Path,required=True)
p.add_argument('--samples',type=int,default=96)
p.add_argument('--width',type=int,default=2100)
p.add_argument('--frames',type=int,nargs='+',default=list(range(1,10)))
p.add_argument('--cpu',action='store_true')
p.add_argument('--outside',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
args.folder.mkdir(exist_ok=True,parents=True)
sc=next(s for s in bpy.data.scenes if s.name.startswith('02 ·' if args.outside else '01 ·'))
bpy.context.window.scene=sc
bpy.context.view_layer.update()
assert bpy.context.evaluated_depsgraph_get().scene==sc
sc.cycles.device='CPU'
if not args.cpu:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for engine in ('CUDA','OPTIX','METAL','HIP','ONEAPI'):
        try:
            prefs.compute_device_type=engine
            prefs.refresh_devices()
            if not any(d.type==engine for d in prefs.devices):continue
            for d in prefs.devices:
                d.use=d.type==engine
            sc.cycles.device='GPU'
            print('Device',engine,flush=True);break
        except (TypeError,RuntimeError):continue
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.render.resolution_x=args.width
sc.render.resolution_y=round(args.width*(.425 if args.outside else 2/3))
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.cycles.samples=args.samples;sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.adaptive_min_samples=min(10,args.samples)
for f in args.frames:
    sc.frame_set(f)
    print('SHOT',f,sc.camera.name,sc.view_settings.exposure,flush=True)
    sc.render.filepath=str((args.folder/('%02d.png'%f)).resolve())
    bpy.ops.render.render(write_still=True,scene=sc.name)
