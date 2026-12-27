"""Append three photographed winter viewpoints to the existing daylight film."""
import bpy,sys,os,math,random,importlib,runpy
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
here=Path(__file__).resolve().parent;root=here.parent
if sys.path[0]!=str(here):sys.path.insert(0,str(here))
import ball,snow_ground,snow_caps
s=bpy.context.scene
assert s.frame_end==1104
s.frame_set(1104);s.frame_end=1392
ball.build()
import inscription
inscription.build()
print('BALL DONE',flush=True)
def collection(name,parent):
    c=bpy.data.collections.new(name)
    parent.children.link(c)
    return c
winter=collection('04  雪落文化路  /  1105–1392',s.collection)
lightcol=collection('灯光与分镜',winter)
def linear(k):
    if k.animation_data:
        for f in k.animation_data.action.fcurves:
            for key in f.keyframe_points:key.interpolation='LINEAR'
def set_at(o,key,fr,value):
    setattr(o,key,value);o.keyframe_insert(data_path=key,frame=fr)
def visible(o,a=1105,b=1392):
    for key in ('hide_render','hide_viewport'):
        for f,val in [(a-1,True),(a,False),(b,False),(b+1,True)]:set_at(o,key,f,val)
def shut(o):
    for key in ('hide_render','hide_viewport'):
        set_at(o,key,1104,False);set_at(o,key,1105,True)
def key_socket(sock,val):
    set_at(sock,'default_value',1104,sock.default_value)
    set_at(sock,'default_value',1105,val)
for obj in list(s.objects):
    if obj.name.startswith(('悬铃木 · 冠与枝','校门西 · 雪松','远景 · 成荫')) and abs(obj.location.x)<130 and -65<obj.location.y<17:shut(obj)
    if obj.name.startswith(('凌霄 · 花穗','凌霄 · 新梢与半开的花蕾')):shut(obj)
    if obj.name.startswith('灯笼 · '):
        for key in ('hide_render','hide_viewport'):
            for f,val in ((1200,True),(1201,True),(1296,True),(1297,False),(1392,False)):set_at(obj,key,f,val)
s.frame_set(1104)
# Winter sky and depth-based atmospheric attenuation start at a hard cut.
print('HIDDEN',flush=True)
nt=s.world.node_tree
bkg=next(n for n in nt.nodes if n.type=='BACKGROUND')
sky=nt.nodes.new('ShaderNodeMixRGB');sky.name='雪夜低云';sky.location=(0,-480)
nt.links.new(bkg.inputs[0].links[0].from_socket,sky.inputs[1])
sky.inputs[2].default_value=(.44,.526,.683,1)
sky.inputs[0].default_value=0;key_socket(sky.inputs[0],.91)
nt.links.new(sky.outputs[0],bkg.inputs[0])
key_socket(bkg.inputs[1],.079)
haze=next(n for n in s.node_tree.nodes if n.type=='MIX_RGB')
key_socket(haze.inputs[2],(.043,.064,.088,1))
co=next(n for n in s.node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and -.00050<n.inputs[1].default_value<-.0001)
key_socket(co.inputs[1],-.0084)
glow=next(n for n in s.node_tree.nodes if n.type=='GLARE')
key_socket(glow.inputs['Strength'],.235);key_socket(glow.inputs['Threshold'],1.08)
# The clock numerals and school windows retain warm and cool pools at night.
for m in bpy.data.materials:
    if not m.use_nodes:continue
    p=m.node_tree.nodes.get('Principled BSDF')
    if not p:continue
    if m.name.startswith('课室入夜 · ') and m.name[-1].isdigit() and p.inputs['Emission Strength'].default_value>.01:
        key_socket(p.inputs['Emission Strength'],.55 if m.name[-1] in '04' else .095)
        key_socket(p.inputs['Emission Color'],(.36,.79,.96,1))
    if '钟塔夜光' in m.name:
        key_socket(p.inputs['Emission Color'],(1.,.018,.045,1))
        key_socket(p.inputs['Emission Strength'],4.5)
    if '警示灯带' in m.name:key_socket(p.inputs['Emission Strength'],9.)
for ob in list(s.objects):
    if ob.type!='LIGHT' or ob.data.type=='SUN':continue
    if ob.name.startswith(('文化路 · 路灯','校门 · 柱墙照明','柱廊 · 泛光','广场灯','天空冷光','雕塑灯')):
        li=ob.data
        set_at(li,'energy',1104,li.energy)
        set_at(li,'energy',1105,li.energy*(.18 if '路灯' not in ob.name else .065))
cuts=[
 ('16  |  文化路 · 雪压梧桐',1105,(-7,-24,1.86),(-6.16,-24.1,1.91),(-13.3,-1,4.47),(-12.64,-1.0,4.04),23.4,24.,6.9,8.5),
 ('17  |  迎风 · 校名石与钟塔',1201,(15.6,-7.1,1.68),(14.87,-6.58,1.85),(-1.8,2.72,4.7),(-1.6,2.55,5.09),20.5,21.,8.,5.8),
 ('18  |  校门 · 灯笼映雪',1297,(2.16,-19.82,1.36),(.25,-18.34,1.46),(.03,0,2.08),(-.3,0,2.13),30.,31.8,21.,7.2)]
for name,a,p1,p2,q1,q2,mm1,mm2,focus,fs in cuts:
    print('CAMERA',name,flush=True)
    cam=bpy.data.cameras.new(name);cam.clip_end=4400;cam.clip_start=.025
    cam.dof.use_dof=True;cam.dof.aperture_fstop=fs;cam.dof.aperture_blades=8;cam.dof.focus_distance=focus
    o=bpy.data.objects.new(name,cam);lightcol.objects.link(o)
    for fr,p,q,f in ((a,p1,q1,mm1),(a+95,p2,q2,mm2)):
        set_at(o,'location',fr,p)
        set_at(o,'rotation_euler',fr,(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler())
        set_at(cam,'lens',fr,f)
    linear(o);linear(cam)
    marker=s.timeline_markers.new(name,frame=a);marker.camera=o
def lamp(name,loc,power,color,rad,target=None):
    d=bpy.data.lights.new('雪夜 · '+name,'AREA' if target else 'POINT')
    d.energy=power;d.color=color
    o=bpy.data.objects.new(d.name,d);lightcol.objects.link(o)
    o.location=loc
    if target:
        o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        d.shape='DISK';d.size=rad
    else:d.shadow_soft_size=rad
    return o
warm=(1,.582,.247);blue=(.20,.632,1.)
lamp('马路南侧高灯',(-12,-19.5,6.6),1800,warm,2.5,(-8,-12,0))
lamp('近树雪冠',(-10.6,-22,5.03),256,(1.,.767,.488),1.4,(-6,-19,2.8))
lamp('西梧桐路灯',(-20.2,-5.34,6.94),1780,warm,.31)
lamp('路灯延伸',(-43,-5.34,6.94),1150,warm,.4)
lamp('钟楼冷光',(-28.9,-.95,7.77),2250,blue,.32)
lamp('梧桐边光',(-3.,-1.4,5.3),1360,(.24,.64,1.),3.2,(-16,-5,.0))
lamp('校名石下照',(14.48,-3.77,6.6),720,(.72,.875,1.),1.5,(7,-1.65,1.7))
lamp('门前照明',(9.22,-3.9,5.5),690,(.437,.783,1.),1.45,(1.5,-2.65,0))
lamp('门房青光',(8.87,1.46,2.26),132,(.37,.83,1.),.45)
lamp('门厅青光',(-.54,88,3.25),875,(.36,.88,1.),2.,(0,77,1.5))
lamp('校门暖光',(-6.28,-10.7,7.7),556,(1.,.654,.353),2.,(-2,0,.3))
for x in [-3.61,-1.135,1.135,3.61]:
    o=lamp('灯笼红光',(x,-.27,3.54),38,(1.,.023,.015),.4)
    set_at(o.data,'energy',1296,0);set_at(o.data,'energy',1297,38)
lamp('红色侧光',(-9.25,-3.46,1.98),114,(1.,.066,.035),1.3,(-7.2,-5.13,.02))
last=lamp('檐下暖光',(-4.2,-7.36,5.24),1260,(1.,.477,.176),3.8,(-2.1,-5.3,0))
set_at(last.data,'energy',1296,0);set_at(last.data,'energy',1297,1260)
for side in (-1,1):
    last=lamp('门墩侧灯',(side*6.5,-2.65,.92),69,(1.,.018,.032),.65)
    set_at(last.data,'energy',1296,0);set_at(last.data,'energy',1297,69)
for side in (-1,1):
    for i in (0,2,4):lamp('路桩反光',(side*(6.1+1.8*i),-3.96,.55),14.,(1,.026,.025),.25)
def material(name,color,r=.61,metal=.0,lum=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1);m.diffuse_color=(*color,1)
    p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
    if lum:
        p.inputs['Emission Color'].default_value=(*color,1)
        p.inputs['Emission Strength'].default_value=lum
    return m
pole=material('雪夜 · 灰色灯杆',(.175,.206,.232),.37,.57)
dark=material('雪夜 · 引线',(.11,.09,.07),.72)
ice=material('雪夜 · 檐角雪',(.74,.779,.84),.85)
def shaft(name,points,rad,m):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=2
    d.bevel_depth=rad;d.bevel_resolution=2
    p=d.splines.new('POLY');p.points.add(len(points)-1)
    for v,pt in zip(p.points,points):v.co=(*pt,1)
    d.materials.append(m)
    o=bpy.data.objects.new(name,d);lightcol.objects.link(o)
def globe(x,y,z,m):
    vs=[];fs=[]
    for j in range(13):
        for i in range(24):
            a=i*pi/12;t=pi*j/12;k=j*24+i;l=j*24+(i+1)%24
            vs.append((x+.245*cos(a)*sin(t),y+.18*sin(a)*sin(t),z+.103*cos(t)))
            if j:fs.append((k,l,l-24,k-24))
    me=bpy.data.meshes.new('灯罩');me.from_pydata(vs,[],fs);me.materials.append(m)
    o=bpy.data.objects.new('路灯罩',me);lightcol.objects.link(o)
for x,y,z,c in [(-20.2,-5.34,6.94,warm),(-43,-5.34,6.94,warm),(-28.9,-.95,7.77,blue)]:
    shaft('文化路 · 灯杆',[(x,y+1,0),(x,y+1,z-.45),(x,y+.83,z-.12),(x,y+.52,z+.05),(x,y,z+.1)],.058,pole)
    globe(x,y,z,material('雪夜 · 灯芯',c,.39,.06,63))
    shaft('灯顶 · 雪',[(x-.162,y,z+.089),(x+.162,y,z+.089)],.046,ice)
for n in range(2):
    shaft('校门 · 架空线',[(-20.2+30.1*t/80.,-.382-.288*sin(t*pi/80),6.08+.523*t/80.-.88*sin(t*pi/80)+.08*n) for t in range(81)],.012,dark)
    if n:shaft('线缆 · 积雪',[(-20.2+30.1*t/80.,-.382-.288*sin(t*pi/80),6.175+.523*t/80.-.88*sin(t*pi/80)) for t in range(81)],.009,ice)
for o in list(lightcol.objects):
    if o.type!='CAMERA':visible(o)
for mod,n in [('snow_ground','雪面 · 车辙与足迹'),('snow_caps','建筑 · 薄雪'),('frost_trees','树木 · 冬枝与积雪')]:
    print('BEGIN',mod,flush=True)
    if not (here/(mod+'.py')).exists():
        if '--draft' not in sys.argv:raise FileNotFoundError(mod)
        continue
    col=collection(n,winter);importlib.import_module(mod).build(col)
    for obj in list(col.all_objects):
        if '近景悬铃木' in obj.name:obj.location=(0,.13,-.05)
        visible(obj)
    print('WINTER',mod,len(col.all_objects),flush=True)
if (here/'fall.py').exists():
    import fall
    fall.build(collection('随风飘雪 · 近中远三层',winter),cuts,visible)
elif '--draft' not in sys.argv:raise FileNotFoundError('fall')
s.name='肥城一中 · 雨过天晴与雪夜'
s.render.fps=24
guide=bpy.data.texts.new('雪夜 · 镜头与时间线')
guide.write('肥城一中 · 雪夜   /   24 fps   /   58 秒\n\n原版 15 个镜头与运镜保留。第 771 至 824 帧的球改成磨旧的黑白皮革。\n雪景位于 04 雪落文化路，路面、积雪、树、飘雪和照明可单独编辑。\n\n1105–1200    文化路树下，参考实拍 895、900\n1201–1296    迎风望向校名石，参考实拍 894、896、897、898\n1297–1392    校门正面，参考实拍 893、899\n\n实拍为不同天气和时刻，积雪厚度、雪速和光照为视觉估算。片头及段落淡入淡出在视频编码阶段完成。')
s['雪景']='第 1105–1392 帧 · 文化路、校门石与灯笼。依据雪景文件夹 893 至 900 实拍复原。'
s['说明']='文化路本部外景。单位为米。时间轴切换 18 个镜头，帧率 24 fps。'
s.frame_set(1152);bpy.context.view_layer.update()
print('OBJECTS',len(s.objects),'POLYS',sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
