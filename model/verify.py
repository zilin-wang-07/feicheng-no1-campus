"""Run on the delivered blend in background mode."""
import bpy
s=bpy.context.scene
assert s.render.fps==24 and s.frame_end==1392 and s.frame_start==1
assert s.render.resolution_x==2560 and s.render.resolution_y==1088
winter=next(c for c in s.collection.children if '雪落文化路' in c.name)
adds=[o for o in winter.all_objects if o.type!='CAMERA']
trees=[o for o in adds if '近景悬铃木' in o.name]
assert len(trees)==1
mrks=sorted(s.timeline_markers,key=lambda x:x.frame)
assert [a.frame for a in mrks]==[1,73,163,231,301,371,431,487,555,627,699,771,825,913,1009,1105,1201,1297]
for i,a in enumerate(mrks):
    for f in [a.frame,mrks[i+1].frame-1 if i<17 else 1392]:
        s.frame_set(f)
        assert s.camera==a.camera
        if f<=1104:assert all(o.hide_render for o in adds)
        else:
            layers=[o for o in adds if o.name.startswith('飞雪 · ') and not o.hide_render]
            assert len(layers)==26 and all(str(i+1) in o.name for o in layers)
            assert not trees[0].hide_render
        assert all(o.hide_render != (1009<=f<=1104 or f>=1297) for o in s.objects if o.name.startswith('灯笼 · '))
    if i>14:print(a.name,a.frame,'layers',len(layers))
assert not bpy.utils.blend_paths(absolute=True,packed=False,local=False)
assert '校名 · 款' not in s.objects
inscriptions=[s.objects[f'校名落款 · {i:02d} {title}'] for i,title in enumerate(('中','石','署','方印'),1)]
assert len([o for o in s.objects if o.name.startswith('校名落款 · ')])==4
assert all(o.type=='CURVE' and not o.hide_render and not o.hide_viewport and o.location.x<9.45 for o in inscriptions)
assert all(a.location.z>b.location.z for a,b in zip(inscriptions,inscriptions[1:]))
assert all(o.name in s.objects for o in [s.objects['校名 · '+ch] for ch in '肥城第一中学'])
assert all(o.location.y+o.data.extrude>=-.799 for o in inscriptions)
stamp=inscriptions[-1]
assert .066<stamp.dimensions.x<.075 and abs(stamp.dimensions.x-stamp.dimensions.y)<.002
assert .055 < inscriptions[-2].location.z-stamp.location.z-(inscriptions[-2].dimensions.y+stamp.dimensions.y)*.5 < .09
print('Gate:',[o.name for o in inscriptions],'Seal (mm)',round(1000*stamp.dimensions.x,2),round(1000*stamp.dimensions.y,2))
assert not any('橘蓝足球' in o.name for o in s.objects)
ball=next(o for o in s.objects if '黑白足球' in o.name)
colors=[ball.data.materials[f.material_index].name for f in ball.data.polygons if len(f.vertices) in (45,54)]
assert sum('石墨灰' in m for m in colors)==12 and sum('暖白' in m for m in colors)==20
print('BLACK/WHITE',len(colors),'panels')
print('Packed images',len([i for i in bpy.data.images if i.packed_file]))
print('OK',len(mrks),'shots;',len(adds),'winter elements;',s.frame_end/24,'seconds')

assert len([i for i in bpy.data.images if i.packed_file]) == 24
assert bpy.data.images["plaques.png"].packed_file
