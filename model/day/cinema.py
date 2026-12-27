group('00  光线与分镜  /  24 fps')
w=bpy.data.worlds.new('雨后 · 层云')
sc.world=w;w.use_nodes=True
tn=w.node_tree;N=tn.nodes.new;L=tn.links.new
bg=tn.nodes.get('Background')
hd=N('ShaderNodeTexEnvironment');hd.location=(-370,260)
hd.image=bpy.data.images['kloppenheim_06_puresky.hdr']
co=N('ShaderNodeTexCoord');co.location=(-990,260)
mapping=N('ShaderNodeMapping');mapping.location=(-700,230)
mapping.inputs['Rotation'].default_value[2]=.38
L(co.outputs['Generated'],mapping.inputs[0]);L(mapping.outputs[0],hd.inputs[0])
L(hd.outputs[0],bg.inputs['Color']);time_switch(bg.inputs[1],'default_value',.4,.038)
sun=bpy.data.lights.new('暖阳','SUN')
time_switch(sun,'energy',4.8,0.0);sun.angle=.035;sun.color=(1,.792,.59)
time_switch(sun,'color',(1,.79,.57),(.4,.6,1))
sun.color=(1,.55,.292);sun.keyframe_insert('color',frame=1008)
sun.color=(1,.79,.57);sun.keyframe_insert('color',frame=430)
lamp=bpy.data.objects.new('西南 · 下午日光',sun);col.objects.link(lamp)
lamp.location=(-50,-40,32)
lamp.rotation_euler=Vector((.86,.56,-.64)).to_track_quat('-Z','Y').to_euler()
# Aerial perspective for distant town, leaving HDR sky visible
sc.use_nodes=True
sc.view_layers[0].use_pass_z=True
ct=sc.node_tree;ct.nodes.clear();N=ct.nodes.new;L=ct.links.new
rl=N('CompositorNodeRLayers');rl.location=(-780,120)
def op(typ,X,val,x,y):
    k=N('CompositorNodeMath');k.operation=typ;k.location=(x,y);L(X,k.inputs[0])
    if isinstance(val,(float,int)):k.inputs[1].default_value=val
    else:L(val,k.inputs[1])
    return k.outputs[0]
zz=rl.outputs['Depth'];D=op('MULTIPLY',zz,-.00044,-545,-15)
q=op('EXPONENT',D,0,-345,-15)
f=op('MULTIPLY',q,-1,-145,-15)
a=op('ADD',f,1,55,-15)
d=op('LESS_THAN',zz,4400,-330,-240)
g=op('MULTIPLY',a,d,275,-30)
mix=N('CompositorNodeMixRGB');mix.location=(506,200);mix.inputs[2].default_value=(.54,.63,.72,1);L(g,mix.inputs[0]);L(rl.outputs['Image'],mix.inputs[1])
time_switch(mix.inputs[2],'default_value',(.54,.63,.72,1),(.072,.10,.16,1))
out=N('CompositorNodeComposite');out.location=(751,200);L(mix.outputs[0],out.inputs[0])
shots=[
('文化路 · 校门',72,(6.5,-19.7,1.58),(3.5,-18.8,1.74),(2.95,-.25,3.24),(2.82,-.25,3.24),29,29,7.1),
('掠过钟塔 · 前庭',90,(-50,-41,35),(-28,-37,35),(-14,62,13.3),(-8,62,13.2),26.5,25.5,0),
('金色晨光 · 广场',68,(-14,7.8,2.5),(-9.6,8.7,3.13),(-1.2,34,5.82),(-1.13,34,5.95),27,28,0),
('雨后 · 教学楼',70,(18.5,36.3,.25),(14.2,38.6,.3),(0,89.1,7.38),(0,89.1,7.65),18.6,18.4,0),
('笔尖 · 钟塔',70,(9,50,13.9),(10,36,16.1),(-37,17,21.36),(-37,17,21.71),28,26,0),
('凌霄 · 长廊',60,(-18.6,28.3,1.57),(-18.8,31.4,1.74),(-28.6,34.7,2.03),(-28.6,36.2,2.04),32,32,5.6),
('文化路 · 天桥',56,(1.35,-56.75,22.75),(6.14,-53.6,25.5),(30.2,-25.2,5.22),(30.2,-23.4,5.10),36.4,34,0),
('文化路南 · 跑道',68,(51.3,-207,1.17),(46.4,-204.5,1.52),(31.8,-146,4.3),(29.8,-151,4.1),30,28,0),
('西看台 · 主席台',72,(49.4,-119.2,1.41),(48.0,-124.8,1.83),(22.7,-130.0,4.56),(22.7,-130.6,4.68),28.2,28.8,0),
('露天看台 · 台阶与棚架',72,(33.25,-157.8,12.44),(34.2,-152.6,9.79),(20.7,-141.3,4.47),(20.7,-139.1,4.82),22.4,22.3,0),
('从中线看西看台',72,(99.5,-141,1.65),(95.6,-134,3.93),(18,-130,6.91),(18,-130,6.79),21,20.3,0),
('课间 · 足球',54,(90.62,-130.61,.233),(90.87,-130.41,.189),(92,-130.415,.159),(92,-130.378,.156),43,41,3.8),
('文化路两侧 · 航拍',88,(-346,-184,291),(-331,-116,261),(9,-6,1),(15,-7,1),29,27,0),
('日落 · 回望',96,(185,-79,68),(158,-92,62),(-7,42,42),(-8,49,41),26,26,0),
('入夜 · 灯火',96,(-3.6,-19.6,1.45),(-1,-17.8,1.36),(1.11,0,3.28),(1.14,0,3.27),28,26,0)]
sc.frame_start=1
frame=1
sc['说明']='文化路本部，外景概念复原。1单位=1米。相机绑定时间轴标记。'
cams=[]
for idx,(name,n,p0,p1,q0,q1,f0,f1,dof) in enumerate(shots):
    data=bpy.data.cameras.new(name);data.clip_start=.045;data.clip_end=5000
    data.passepartout_alpha=1.0
    cam=bpy.data.objects.new('%02d  |  '%(idx+1)+name,data);col.objects.link(cam);cams.append(cam)
    if dof:data.dof.use_dof=True;data.dof.aperture_fstop=dof
    prev=None
    for j in (0,1):
        P=Vector((p0,p1)[j]);Q=Vector((q0,q1)[j]);fr=frame+j*(n-1)
        cam.location=P;rot=(Q-P).to_track_quat('-Z','Y')
        prev=rot.to_euler('XYZ',prev) if prev else rot.to_euler()
        cam.rotation_euler=prev
        cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr)
        data.lens=(f0,f1)[j];data.keyframe_insert('lens',frame=fr)
        if dof:data.dof.focus_distance=(Q-P).length;data.dof.keyframe_insert('focus_distance',frame=fr)
    for block in [cam,data]:
        for fc in block.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    marker=sc.timeline_markers.new('%02d '%(idx+1)+name,frame=frame);marker.camera=cam
    frame+=n
sc.frame_end=frame-1
sc.camera=cams[0];sc.frame_set(151)
for ar in bpy.context.screen.areas:
    if ar.type=='VIEW_3D':
        v=ar.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=6
        v.clip_end=4000;v.clip_start=.04;v.overlay.show_overlays=False
        v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
        v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.show_shadows=True
        v.shading.studiolight_rotate_z=.55
