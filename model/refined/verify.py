"""Blender background test. Read only, also runs the v1.0.0 compatibility checks."""
import bpy
import numpy as np
import runpy
from pathlib import Path

folder=Path(__file__).resolve().parent
scene=bpy.context.scene
assert scene.render.engine=='CYCLES'
assert scene.render.resolution_percentage==100
assert scene['写实修订'].split('、')==['plaza','atmosphere','tower','facade','field','entrance']
assert scene.frame_current==196 and scene.render.filepath.replace('\\','/')=='//renders/FC_'
assert bpy.data.texts.get('00 · 写实优化版说明')
assert len([m for m in scene.timeline_markers if m.camera])==18
layers=[c for c in scene.collection.children if c.name.startswith('细化 · ')]
assert len(layers)==6
mesh_count=faces=0
for c in layers:
    for o in tuple(c.objects):
        if o.type!='MESH':
            continue
        me=o.data
        arr=np.empty(len(me.vertices)*3,dtype=np.float32)
        me.vertices.foreach_get('co',arr)
        assert np.isfinite(arr).all(), o.name
        assert len(me.polygons)>0 and len(me.materials)>0
        assert all(mat and mat.use_nodes for mat in me.materials),o.name
        indices=np.empty(len(me.polygons),dtype=np.int32)
        me.polygons.foreach_get('material_index',indices)
        assert 0<=indices.min()<=indices.max()<len(me.materials),o.name
        # Inspect a temporary copy to leave mesh data intact.
        copy=me.copy()
        changed=copy.validate(verbose=False,clean_customdata=False)
        bpy.data.meshes.remove(copy)
        assert not changed, o.name
        mesh_count+=1
        faces+=len(me.polygons)
print('Verified detail collections, meshes, faces:',len(layers),mesh_count,faces)
wire=scene.objects['南门 · 日景双线']
snow=scene.objects['校门外 · 路缘卷雪']
light=scene.objects['校名 · 暖色侧光'].data
for fr in (1,196,1008,1009,1056,1104,1105,1201,1297,1392):
    scene.frame_set(fr)
    assert wire.hide_render==(fr>=1105) and wire.hide_viewport==wire.hide_render
    assert snow.hide_render==(fr<1105) and snow.hide_viewport==snow.hide_render
    assert abs(light.energy-(118 if 1009<=fr<=1104 else 0))<.01
runpy.run_path(str(folder/'check_rooms.py'),run_name='__main__')
baseline=folder.parent/'verify.py'
runpy.run_path(str(baseline),run_name='__main__')
print('PASS: refinement layers and v1.0.0 timeline')
