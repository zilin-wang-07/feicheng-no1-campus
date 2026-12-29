"""Reload test for the two-scene release. Does not change or save the file."""
from pathlib import Path
import runpy
import bpy
from mathutils import Vector
import numpy as np

indoor=bpy.context.scene
assert indoor.name=='01 · 1405 教室与走廊' and indoor.frame_current==1
orig=bpy.data.scenes['02 · 校园原片 18 镜头']
assert (indoor.frame_start,indoor.frame_end)==(1,9)
assert (indoor.render.resolution_x,indoor.render.resolution_y)==(2400,1600)
assert not bpy.utils.blend_paths(absolute=True,packed=False,local=False)
assert len(bpy.data.images)==len([im for im in bpy.data.images if im.packed_file])==24
assert not len(bpy.data.fonts)
assert '00 · 1405 教室导览' in bpy.data.texts
assert len(indoor.timeline_markers)==9
root=bpy.data.collections['1405 · 教学楼四层']
assert len(root.children)==9
faces=0
checked=set()
# The RNA all_objects iterator is invalidated when a temporary mesh is
# unlinked. Snapshot the references before validating any mesh copies.
objects=tuple(root.all_objects)
for ob in objects:
    assert ob.type=='MESH' and not ob.hide_render,ob.name
    assert ob.name in orig.objects and ob.name in indoor.objects
    m=ob.data
    if m in checked:continue
    checked.add(m)
    assert len(m.vertices)>0 and len(m.polygons)>0 and len(m.materials)>0,ob.name
    v=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('co',v)
    assert np.isfinite(v).all()
    idx=np.empty(len(m.polygons),dtype='i')
    m.polygons.foreach_get('material_index',idx)
    assert 0<=idx.min()<=idx.max()<len(m.materials),ob.name
    other=m.copy()
    changed=other.validate(verbose=False,clean_customdata=False)
    bpy.data.meshes.remove(other)
    assert not changed,ob.name
    faces+=len(m.polygons)
print('Geometry OK:',len(root.all_objects),'objects,',len(checked),'meshes,',faces,'polygons.')

n_desk=n_stool=0
for r in range(1,7):
    m=indoor.objects['第 %d 排 · 拼木桌面与凳面'%r].data
    for f in m.polygons:
        if f.normal.z<.999:continue
        if len(f.vertices)==24 and abs(f.center.z-.765)<.0001:n_desk+=1
        if len(f.vertices)==16 and abs(f.center.z-.444)<.0001:n_stool+=1
assert (n_desk,n_stool)==(30,60)
assert sum(ob.name.startswith('吸顶扇 · 斜轴与防护网') for ob in root.all_objects)==4
print('Furniture:',n_desk,'double desks,',n_stool,'stools, 4 fans')
base=Vector((27.75,91.9,11.08))
def ray(pt,dir,length):
    result=indoor.ray_cast(bpy.context.evaluated_depsgraph_get(),base+Vector(pt),Vector(dir),distance=length)
    hit,co,normal,index,ob,matrix=result
    assert hit,pt
    return ob.name,co-base
for cx in (1.01,8.58):
    for x,z in ((cx+.1515,1.374),(cx,2.65)):
        for y,dy in ((7.37,1),(8.01,-1)):
            name,co=ray((x,y,z),(0,dy,0),1.)
            assert '观察窗玻璃' in name and abs(co.y-7.70)<.01,(name,co)
for x in (2.26,3.90,5.68,6.42):
    name,co=ray((x,8.584,1.94),(0,-1,0),1.1)
    assert '内窗' in name and 7.61<co.y<7.79,(name,co)
for x in (2.12,3.83,5.99,7.9):
    name,co=ray((x,.65,1.78),(0,-1,0),1.2)
    assert '双轨窗' in name and -.4<co.y<-.26,(name,co)
for x,y in ((1.19,.739),(8.843,.754),(6.86,1.63),(7.16,4.49),(6.62,9.2),(.11,9.26)):
    name,co=ray((x,y,1.25),(0,0,-1),1.3)
    assert abs(co.z)<.01,(x,y,name,co)
print('Sightlines OK: two doors, inner and exterior glazing, floor and aisles.')
for marker in indoor.timeline_markers:
    indoor.frame_set(marker.frame)
    assert indoor.camera==marker.camera
    c=indoor.camera
    ray(c.location-base, c.matrix_world.to_quaternion()@Vector((0,0,-1)),40)
print('OK: 9 interior cameras. No external assets or font dependencies.')
bpy.context.window.scene=orig
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
assert dg.scene==orig and bpy.context.scene==orig
original_test=Path(__file__).resolve().parents[1]/'verify.py'
runpy.run_path(str(original_test),run_name='__main__')
print('PASS: both scenes')
