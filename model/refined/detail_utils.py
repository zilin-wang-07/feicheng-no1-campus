"""Metric mesh and shader helpers, for Blender 4.5."""
from math import sin, cos, tau
import bpy
from mathutils import Vector


def rgb(code):
    return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(code))+(1.,)


def mat(name, color, rough=.5, metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=rgb(color)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    return m


def group(name):
    c=bpy.data.collections.new('细化 · '+name)
    bpy.context.scene.collection.children.link(c)
    return c


class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.ids=[];self.mats={};self.sm=[]
    def add(self,m,vs,fs,smooth=False):
        start=len(self.v)
        self.v.extend(vs)
        idx=self.mats.setdefault(m,len(self.mats))
        for face in fs:
            self.f.append(tuple(start+i for i in face))
            self.ids.append(idx)
            self.sm.append(smooth)
    def face(self,m,vs):
        self.add(m,vs,[range(len(vs))])
    def box(self,m,x,y,z,w,d,h,a=0):
        c,s=cos(a),sin(a)
        vs=[(x+u*c-v*s,y+u*s+v*c,z+dz) for dz in (-h/2,h/2) for u,v in
            ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        self.add(m,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def bar(self,m,a,b,r,n=8,rt=None):
        a,b=Vector(a),Vector(b)
        z=(b-a).normalized()
        u=z.orthogonal().normalized()
        v=z.cross(u)
        vs=[p+(cos(i*tau/n)*u+sin(i*tau/n)*v)*rad for p,rad in ((a,r),(b,r if rt is None else rt)) for i in range(n)]
        self.add(m,vs,[(i,(i+1)%n,n+(i+1)%n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
    def finish(self,name,layer,bevel=0):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.ids)
        me.polygons.foreach_set('use_smooth',self.sm)
        me.update()
        o=bpy.data.objects.new(name,me)
        layer.objects.link(o)
        if bevel:
            b=o.modifiers.new('收边','BEVEL')
            b.width=bevel;b.segments=2;b.harden_normals=True
        return o


class Graph:
    def __init__(self,m):
        self.tree=m.node_tree
        self.bs=next(n for n in self.tree.nodes if n.type=='BSDF_PRINCIPLED')
        self.out=next(n for n in self.tree.nodes if n.type=='OUTPUT_MATERIAL')
        self.pos=self.node('NewGeometry',-2050,780).outputs['Position']
    def node(self,name,x,y,label=''):
        a=self.tree.nodes.new('ShaderNode'+name)
        a.location=(x,y);a.label=label
        return a
    def put(self,dest,value):
        if isinstance(value,bpy.types.NodeSocket):
            self.tree.links.new(value,dest)
        else:
            if dest.is_linked:self.tree.links.remove(dest.links[0])
            if dest.type=='RGBA' and isinstance(value,(int,float)):value=(value,value,value,1.)
            dest.default_value=value
    def source(self,channel):
        s=self.bs.inputs[channel]
        if s.is_linked:return s.links[0].from_socket
        return s.default_value if s.type=='VALUE' else tuple(s.default_value)
    def assign(self,**kwargs):
        for k,val in kwargs.items():self.put(self.bs.inputs[k.replace('_',' ')],val)
    def noise(self,scale,detail,x,y,co=None,label=''):
        q=self.node('TexNoise',x,y,label)
        self.put(q.inputs[0],self.pos if co is None else co)
        q.inputs['Scale'].default_value=scale
        q.inputs['Detail'].default_value=detail
        q.inputs['Roughness'].default_value=.61
        return q.outputs['Fac']
    def span(self,v,l,h,a,b,x,y,label=''):
        q=self.node('MapRange',x,y,label);q.clamp=True
        for i,p in enumerate((v,l,h,a,b)):self.put(q.inputs[i],p)
        return q.outputs[0]
    def mix(self,a,b,t,x,y,op='MIX',label=''):
        q=self.node('MixRGB',x,y,label);q.blend_type=op
        for i,p in enumerate((t,a,b)):self.put(q.inputs[i],p)
        return q.outputs[0]
    def calc(self,a,b,op,x,y):
        q=self.node('Math',x,y);q.operation=op
        self.put(q.inputs[0],a);self.put(q.inputs[1],b)
        return q.outputs[0]
    def scale(self,v,f,x,y):
        q=self.node('VectorMath',x,y);q.operation='MULTIPLY'
        self.put(q.inputs[0],v);self.put(q.inputs[1],f)
        return q.outputs[0]
    def bump(self,height,dist,strength,x,y,normal=None):
        q=self.node('Bump',x,y)
        for k,v in (('Height',height),('Distance',dist),('Strength',strength)):self.put(q.inputs[k],v)
        if normal is not None:self.put(q.inputs['Normal'],normal)
        return q.outputs[0]
    def place(self,x,y):
        self.bs.location=x,y
        self.out.location=x+355,y
