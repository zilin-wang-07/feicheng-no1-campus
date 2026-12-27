"""Central flag terrace. Nominal 2.40 x 1.60 m flag in a 30 x 20 construction grid.
Star construction follows 国旗制法说明, https://www.hmo.gov.cn/2026/08/21/ARTIWKE1rlCR6FZJ8iOxTHXP260821.shtml
"""
import bpy
from math import pi, tau, sin, cos, atan2
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

col = bpy.data.collections.new("中轴  |  升旗台 · 迎风")
bpy.context.scene.collection.children.link(col)

def mat(name, code, rough, metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    c=tuple(((int(code[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
    m.diffuse_color=c
    p.inputs['Base Color'].default_value=c
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    return m

red=mat('旗面 · 朱红','EA1420',.48)
gold=mat('旗面 · 星黄','FFDE00',.48)
granite=mat('旗台 · 花岗岩','B4A697',.43)
stone=mat('旗台 · 紫褐石','784A41',.32)
edge=mat('旗台 · 浅色磨边','D7CCC1',.32)
steel=mat('旗杆 · 不锈钢','BEC4C9',.21,.81)
cap=mat('旗杆 · 铜球','D9A447',.23,.68)
cord=mat('旗绳 · 棉','CEC5B5',.73)

def create(name,verts,faces,mats,ids,rounding=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    for m in mats: data.materials.append(m)
    data.polygons.foreach_set('material_index',ids)
    data.update()
    ob=bpy.data.objects.new(name,data)
    col.objects.link(ob)
    ob.location=(0,65,0)
    if rounding:
        mod=ob.modifiers.new('磨边','BEVEL')
        mod.width=rounding
        mod.segments=2
        mod.harden_normals=True
    return ob

v,f,ids=[],[],[]
def box(x,y,z,w,d,h,k):
    s=len(v)
    v.extend((x+a*w*.5,y+b*d*.5,z+c*h*.5) for c in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)))
    f.extend(tuple(s+i for i in face) for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    ids.extend([k]*6)

for i in range(5):
    w=6.5-.33*i
    d=4.8-.49*i
    box(0,0,.16*i+.057,w-.052,d-.052,.114,1 if i>0 else 0)
    box(0,0,.16*i+.137,w,d,.046,0 if i<4 else 2)
for s in [-1,1]:
    box(2.36*s,0,.922,.34,2.56,.244,1)
    box(2.36*s,0,1.069,.393,2.615,.05,2)
create("01  |  旗台 · 五级踏步",v,f,[granite,stone,edge],ids,.009)

v,f,ids=[],[],[]
def turned(x,y,profile,k,n=32):
    base=len(v)
    for r,h in profile:
        v.extend((x+r*cos(tau*i/n),y+r*sin(tau*i/n),h) for i in range(n))
    for i in range(len(profile)-1):
        p=base+i*n
        for j in range(n):
            a=p+j; b=p+(j+1)%n
            f.append((a,b,b+n,a+n)); ids.append(k)
    f.append(tuple(reversed(range(base,base+n))))
    f.append(tuple(range(len(v)-n,len(v))))
    ids.extend([k,k])

# 891 suggests a mast tip near 20 m. See check_891.py for the sight line.
tip=20.16
turned(0,0,[(.235,.797),(.235,.847),(.185,.86),(.125,1.155),(.111,1.157),
             (.111,1.275),(.093,1.309),(.047,tip-.085),(.066,tip-.079),(.066,tip-.06)],0)
turned(0,0,[(.085*cos(a),tip+.085*sin(a)) for a in (i*pi/24 for i in range(-11,12))],1)
for x in [-.123,.111]:
    turned(x,0,[(.005,1.16),(.005,tip-.095)],2,8)
for z in [tip-1.793,tip-.993,tip-.193]:
    turned(0,0,[(.068,z-.015),(.068,z+.015)],0)
    box(.085,0,z,.059,.023,.028,0)
for i in range(8):
    a=i*tau/8
    turned(.201*cos(a),.201*sin(a),[(.016,.846),(.016,.865)],0,6)
create("02  |  旗杆 · 顶球与系绳",v,f,[steel,cap,cord],ids)

# A single constrained triangulation joins the star boundaries to the cloth.
# The same faces carry both colours on both sides through every wind pose.
verts=[Vector((i/3,j/3)) for j in range(61) for i in range(91)]
edges=[]
stars=[]
for u,v,r in [(5.,5.,3.),(10.,2.,1.),(12.,4.,1.),(12.,7.,1.),(10.,9.,1.)]:
    angle=-pi/2 if r>1 else atan2(5-v,5-u)
    poly=[]
    for i in range(10):
        a=angle+i*pi/5
        rr=r if i%2==0 else r*sin(pi/10)/sin(3*pi/10)
        poly.append(Vector((u+rr*cos(a),v+rr*sin(a))))
    stars.append(poly)
    k=len(verts)
    for i in range(10):
        for j in range(int(3*r)):
            verts.append(poly[i].lerp(poly[(i+1)%10],j/(3*r)))
    edges.extend((i,i+1) for i in range(k,len(verts)-1))
    edges.append((len(verts)-1,k))

flat,_,faces,_,_,_=delaunay_2d_cdt(verts,edges,[],0,.00005,False)
def inside(x,y,poly):
    odd=False
    for i in range(10):
        a,b=poly[i-1]; c,d=poly[i]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:
            odd=not odd
    return odd

ids=[]
for face in faces:
    x,y=(flat[face[0]]+flat[face[1]]+flat[face[2]])/3
    ids.append(int(x<13.1 and y<10.1 and any(inside(x,y,p) for p in stars)))
assert 0 < sum(ids) < len(faces)

def waving(t):
    for x,y in flat:
        s=x/30; v=y/20
        wave=tau*(1.42*s-.13*v)-2*t
        edge=tau*(2.73*s+.26*v)-3*t
        gust=tau*(.81*s+.16*v)-t
        dx=2.4*s-.085*s*s+.025*s*s*cos(gust)
        offset=s*(.149*sin(wave)+.042*sin(edge)+.112*sin(gust))
        drop=.112*s*s+.035*s*sin(gust)+.041*s*s*cos(wave)+.013*s*sin(edge)
        yield (.111+dx,offset,tip-.193-1.6*v-drop)

flag=create("03  |  五星红旗 · 240 × 160 cm",list(waving(0)),
            [tuple(reversed(face)) for face in faces],[red,gold],ids)
for face in flag.data.polygons: face.use_smooth=True
flag.shape_key_add(name="平稳来风",from_mix=False)
# 48 frames per cycle, repeated fifteen times. Keys straddle the loop boundary.
for i in range(24):
    key=flag.shape_key_add(name="风相 %02d"%(i+1),from_mix=False)
    key.data.foreach_set('co',[n for p in waving(tau*i/24) for n in p])
    for frame in range(1+2*i-48,1180,48):
        if frame < -1: continue
        for delta,value in [(-2,0.),(0,1.),(2,0.)]:
            key.value=value
            key.keyframe_insert(data_path='value',frame=frame+delta)
flag.data.shape_keys.animation_data.action.name="迎风 · 24 fps × 37 s"
flag["旗面规格"]="240 × 160 cm"
flag["风向"]="由西向东 · 48 帧循环"
