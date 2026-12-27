"""Reassign the existing ball's leather by panel normal. Topology and scuffs stay in place."""
import bpy
from mathutils import Vector
def rgb(code):
    return tuple(((int(code[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def build():
    o=next(o for o in bpy.context.scene.objects if '橘蓝足球' in o.name)
    mesh=o.data
    centers=[(p.center.normalized(),len(p.vertices)==45) for p in mesh.polygons if len(p.vertices) in (45,54)]
    print('Panels',len(centers),sum(x[1] for x in centers))
    assert len(centers)==32 and sum(x[1] for x in centers)==12
    def leather(material,name,base,wear):
        material.name='旧球 · '+name
        material.diffuse_color=rgb(base)
        for node in material.node_tree.nodes:
            if node.type=='VALTORGB' and node.location.y<400:
                for k,e in enumerate(node.color_ramp.elements):
                    e.color=tuple(x*(.82 if not k else 1.17) for x in rgb(base)[:3])+(1.,)
            if node.type=='MIX_RGB':
                node.inputs[2].default_value=rgb(wear)
            if node.type=='BSDF_PRINCIPLED':
                node.inputs['Base Color'].default_value=rgb(base)
    new={}
    for idx,mat in enumerate(list(mesh.materials)):
        if '橘色皮革' in mat.name:
            n=int(mat.name[-1])-1
            black=mat.copy()
            leather(black,'石墨灰五边形 '+str(n+1),('636669','5f6266','686b6c','66696b')[n],'96938e')
            new[idx]=len(mesh.materials);mesh.materials.append(black)
            leather(mat,'暖白六边形 '+str(n+1),('dfdfd9','e4e4df','deddd9','d6d8d6')[n],'a49f95')
        elif '靛蓝' in mat.name:leather(mat,'深灰滚边','414549','797878')
        elif '深色印花' in mat.name:leather(mat,'石墨印花','51565a','928f8a')
        elif '奶白饰线' in mat.name:leather(mat,'白色饰线','eceae1','9c978f')
        elif '旧线迹' in mat.name:leather(mat,'旧线迹','777775','777775')
        elif '擦痕' in mat.name:leather(mat,'擦痕','a4a196','a4a196')
    for face in mesh.polygons:
        if face.material_index not in new:continue
        n=face.center
        if max(centers,key=lambda x:n.dot(x[0]))[1]:face.material_index=new[face.material_index]
    o.name='01  |  黑白足球 · 原有皮革与气嘴'
    mesh.update()
