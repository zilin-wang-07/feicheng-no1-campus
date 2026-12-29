"""Insert a furnished, daylight classroom into the 18-shot campus file."""
from pathlib import Path
from mathutils import Vector
import argparse,sys,importlib
import bpy
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
sys.dont_write_bytecode=True
import kit,shell
from shell import BASE

PARTS=[('shell','墙体与南窗'),('hall','走廊与内窗'),('door','前后门与班牌'),('boards','讲台、板书与黑板报'),
       ('ceiling','照明与风扇'),('desks','课桌与方凳'),('props','球拍、桌面与窗台'),('clock','数码万年历'),
       ('finishes','漆面修补与五金')]
SHOTS=[
 ('午后教室',(1.06,6.586,1.59),(6.95,2.46,1.39),21.7),
 ('讲台与黑板',(8.958,2.29,1.56),(0,3.92,1.468),23.8),
 ('窗边书桌',(2.65,4.426,1.23),(6.05,1.05,1.03),32),
 ('四层北廊',(9.14,8.91,1.606),(-2.72,9.255,.539),21.5),
 ('班牌与前门',(.438,9.738,1.607),(1.015,7.804,1.827),31.5),
 ('电子万年历',(4.21,9.356,1.614),(4.746,7.815,2.251),31.4),
 ('后墙板报',(5.605,2.480,1.497),(9.46,4.146,1.753),23.6),
 ('走廊窗台',(8.626,8.885,1.407),(6.644,8.116,.944),32),
 ('圆的切线',(4.88,3.945,1.51),(.109,3.811,1.543),29.5)
]

def layer(name,root):
    c=bpy.data.collections.new(name);root.children.link(c);return c

def light(col,name,pos,target,w,h,power,tint,kind='AREA'):
    d=bpy.data.lights.new('内景 · '+name,kind)
    if kind=='AREA':
        d.shape='RECTANGLE';d.size=w;d.size_y=h
    else:d.shadow_soft_size=w
    d.energy=power;d.color=tint
    ob=bpy.data.objects.new(d.name,d);col.objects.link(ob)
    ob.location=BASE+Vector(pos)
    if target:ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    ob.visible_glossy=False
    return ob

def lights(scene):
    col=layer('内景 · 室内补光',scene.collection)
    for x in (1.95,3.78,5.72,7.86):
        for y in (1.22,3.8,6.38):
            light(col,'格栅灯',(x,y,2.805),(x,y,0),1.16,.24,7.2,(.921,.96,1.))
    for y in (2.30,5.30):
        light(col,'黑板灯',(.86,y,2.635),(.15,y,1.48),.146,1.11,12,(1,.951,.855))
    for x in (-1.275,3.54,7.59,11.534):
        light(col,'北廊灯泡',(x,9.127,3.003),None,.109,.32,43,(.898,.944,1.),'POINT')
    for x in (3.015,6.965):
        light(col,'窗外散射光',(x,-.77,2.16),(x+.87,4.5,1.08),3.28,2.34,258,(.735,.871,1.))
    for x in (-.65,2.99,7.27,11.48):
        light(col,'北侧借光',(x,11.78,2.12),(x+.05,9.25,1.28),2.48,1.92,36,(.849,.941,1))
    return col

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--font',type=Path,help='Optional local CJK font file for all three lettering styles')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if a.font:
        if not a.font.is_file():
            p.error('找不到指定字体文件')
        kit.font_override=a.font.resolve()
    assert not a.output.exists() and a.output.suffix=='.blend','请选择新的工程文件名'
    sc=bpy.context.scene
    assert len(sc.timeline_markers)==18 and sc.frame_end==1392 and '写实修订' in sc
    sc.frame_set(196)
    root=layer('1405 · 教学楼四层',sc.collection)
    for i,(name,title) in enumerate(PARTS,1):
        print('PART',i,name,flush=True)
        col=layer('1405 · %02d '%i+title,root)
        importlib.import_module(name).apply(col)
        for ob in col.all_objects:
            if not ob.parent:ob.location+=BASE
    kit.clean_fonts()
    sc['局部修订']='东翼四层 1405 为实拍参考重建。其他教室保留外景示意布置。'
    sc.name='02 · 校园原片 18 镜头'
    sc.render.filepath='//校园序列/FC_'
    # The two scenes reference the same geometry. Interior cameras and lamps
    # are isolated so the original camera cuts and day/night keys keep working.
    si=bpy.data.scenes.new('01 · 1405 教室与走廊')
    for layer0 in sc.collection.children:si.collection.children.link(layer0)
    for ob in sc.collection.objects:si.collection.objects.link(ob)
    si.world=sc.world
    si.unit_settings.system='METRIC'
    si['说明']='根据 926–931 实拍建立，无人物。逐帧换机位，1 至 9。场景 02 为原 18 个镜头。'
    si.frame_start=1;si.frame_end=len(SHOTS);si.render.fps=24
    si.render.engine='CYCLES'
    si.render.resolution_x=2400;si.render.resolution_y=1600;si.render.resolution_percentage=100
    si.render.image_settings.file_format='PNG';si.render.image_settings.color_mode='RGB'
    si.render.filepath='//内景渲染/1405_'
    si.cycles.samples=128;si.cycles.use_denoising=True;si.cycles.adaptive_threshold=.014
    si.cycles.max_bounces=9;si.cycles.diffuse_bounces=5;si.cycles.glossy_bounces=4;si.cycles.transparent_max_bounces=12
    si.cycles.filter_width=1.23;si.cycles.sample_clamp_indirect=4.5
    si.view_settings.view_transform='AgX'
    si.view_settings.look='AgX - Medium High Contrast'
    si.view_settings.exposure=.22
    cc=layer('内景 · 九个观察机位',si.collection)
    for frame,(title,pos,tgt,mm) in enumerate(SHOTS,1):
        name='内景 %02d · '%frame+title
        d=bpy.data.cameras.new(name);d.lens=mm;d.clip_start=.021;d.clip_end=2500
        ob=bpy.data.objects.new(name,d);cc.objects.link(ob);ob.location=BASE+Vector(pos)
        ob.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        mark=si.timeline_markers.new(name,frame=frame);mark.camera=ob
        if frame==1:si.camera=ob
    lights(si)
    bpy.context.window.scene=si;si.frame_set(1)
    for ar in bpy.context.screen.areas:
        if ar.type=='VIEW_3D':
            v=ar.spaces.active
            v.camera=si.camera;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=13
            v.shading.type='SOLID';v.shading.color_type='MATERIAL'
            v.shading.light='STUDIO';v.shading.show_cavity=True;v.overlay.show_overlays=False
            v.clip_start=.02;v.clip_end=2600
    t=bpy.data.texts.new('00 · 1405 教室导览')
    t.write((here/'README.md').read_text(encoding='utf8'))
    bpy.context.view_layer.update()
    print('TOTAL',len(root.all_objects),len(si.objects),len(bpy.data.materials),len(si.timeline_markers),si.camera.name)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True,relative_remap=False)

if __name__=='__main__':main()
