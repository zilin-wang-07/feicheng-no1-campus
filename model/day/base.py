import bpy,os,sys,random,math
from math import sin,cos,pi,radians,tau,sqrt
from mathutils import Vector,Matrix
from pathlib import Path
from random import uniform as U, choice as pick, random as rand
import numpy as np
random.seed(716)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.name='肥城一中 · 雨过天晴'
sc.render.fps=24
sc.render.resolution_x=2560
sc.render.resolution_y=1088
sc.render.resolution_percentage=100
sc.cycles.samples=64
sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=3
sc.cycles.use_denoising=True
sc.cycles.sample_clamp_indirect=4.0
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=0.028
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.15
sc.render.image_settings.file_format='PNG'
sc.render.filepath='//renders/FC_'
def group(n):
    global col
    col=bpy.data.collections.new(n)
    sc.collection.children.link(col)
    return col
def rgb(s):
    if type(s)!=str:return tuple(s)+(1.,)
    return tuple(((int(s[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def mat(name,c,r=.58,metal=0,bump=0,scale=4,noise=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgb(c)
    t=m.node_tree;N=t.nodes.new;L=t.links.new;p=t.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgb(c)
    p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
    if noise or bump:
        co=N('ShaderNodeTexCoord');co.location=(-970,60)
        tex=N('ShaderNodeTexNoise');tex.location=(-720,60)
        L(co.outputs['Object'],tex.inputs[0]);tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=5.;tex.inputs['Roughness'].default_value=.68
        if noise:
            ramp=N('ShaderNodeValToRGB');ramp.location=(-460,200)
            for i,e in enumerate(ramp.color_ramp.elements):
                e.position=(.28,.72)[i];e.color=tuple(a*(1+noise*(2*i-1)) for a in rgb(c)[:3])+(1.,)
            L(tex.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],p.inputs['Base Color'])
        if bump:
            b=N('ShaderNodeBump');b.location=(-310,-155);b.inputs['Strength'].default_value=.36;b.inputs['Distance'].default_value=bump
            L(tex.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
    return m
class Batch:
    def __init__(self):
        self.v=[];self.f=[];self.i=[];self.m={};self.soft=[]
    def add(self,m,vs,fs,sm=False):
        n=len(self.v);self.v.extend(vs)
        k=self.m.setdefault(m,len(self.m))
        if sm:self.soft.extend(range(len(self.f),len(self.f)+len(fs)))
        self.f.extend(tuple(n+j for j in face) for face in fs)
        self.i.extend([k]*len(fs))
    def face(self,m,*vs):self.add(m,vs,[range(len(vs))])
    def box(self,m,x,y,z,a,b,h,ang=0):
        a*=.5;b*=.5;h*=.5;c=cos(ang);s=sin(ang)
        self.add(m,[(x+u*c-v*s,y+u*s+v*c,z+w) for w in [-h,h] for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def rod(self,m,a,b,r,d=None,n=10,smooth=True):
        if d==None:d=r
        a=Vector(a);b=Vector(b);z=(b-a).normalized()
        u=z.orthogonal().normalized();v=z.cross(u)
        self.add(m,[p+(u*cos(t*tau/n)+v*sin(t*tau/n))*w for p,w in ((a,r),(b,d)) for t in range(n)],[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],smooth and n>6)
    def ball(self,m,x,y,z,rx,ry=None,rz=None,n=12):
        ry=ry or rx;rz=rz or rx;h=n//2
        self.add(m,[(x+rx*sin(j*pi/h)*cos(i*tau/n),y+ry*sin(j*pi/h)*sin(i*tau/n),z-rz*cos(j*pi/h)) for j in range(h+1) for i in range(n)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n) for j in range(h)],True)
    def done(self,name,bev=0,link=True):
        if not self.v:return
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f)
        for m in self.m:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',np.array(self.i,dtype='i'))
        if self.soft:
            flag=np.zeros(len(self.i),dtype=bool);flag[self.soft]=True;mesh.polygons.foreach_set('use_smooth',flag)
        mesh.update()
        if not link:return mesh
        ob=bpy.data.objects.new(name,mesh);col.objects.link(ob)
        if bev:
            mod=ob.modifiers.new('边缘倒角','BEVEL');mod.width=bev;mod.segments=2;mod.harden_normals=True
        return ob
def instance(data,x,y,z,s=1,rot=0,name=None):
    ob=bpy.data.objects.new(name or data.name,data);col.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler.z=rot;ob.scale=(s,s,s) if type(s) in (float,int) else s;return ob
rose=mat('钟楼 | 粉陶面砖','bb7c66',.61,0,.005,4,.13)
sand=mat('细砂岩 | 杏','d0ae94',.66,0,.006,4,.14)
pale=mat('瓷砖 | 象牙白','ede7d9',.44,0,.003,8,.07)
cement=mat('水刷石','a1998a',.66,0,.009,4,.22)
basalt=mat('踢脚 | 青石','625a57',.48,0,.004,6,.24)
edge=mat('窗套','dddcd3',.42,.23)
alum=mat('氧化铝','939fa1',.33,.55)
dark=mat('煤灰 | 窗框','273038',.36,.36)
copper=mat('暖铜','c58541',.24,.73)
silver=mat('抛光钢','b4b7b9',.19,.86)
roof=mat('锌灰色瓦','4e626e',.34,.34,.003,5,.16)
tile=mat('蓝灰屋面','557791',.38,.32,.002,10,.1)
felt=mat('砂砾屋面','797571',.76,0,.01,1,.27)
shad=mat('窗洞','121a22')
windows=[mat('蓝灰窗 | %02d'%i,c,.13+rand()*.1,.35+rand()*.34) for i,c in enumerate(['2a393f','485656','263847','304452','687375','324252','465360','324554','273942','657479','576268','2d3f44'])]
curtain=[mat('钟楼玻璃 · %02d'%i,c,.08+rand()*.06,.6) for i,c in enumerate(['365666','354d59','385b67','43616b','344d5c'])]
def unitwin(t,x,y,z,w,h,d=-1,detail=True,ang=0):
    c=cos(ang);s=sin(ang)
    def bar(m,X,Y,Z,W,D,H):
        t.box(m,x+X*c-(d*Y)*s,y+X*s+d*Y*c,z+Z,W,D,H,ang)
    bar(shad,0,.027,0,w+.07,.1,h+.08)
    bar(pick(windows),0,.083,0,w,.035,h)
    bar(edge,0,.11,h/2,w+.16,.18,.085)
    bar(pale,0,.105,-h/2,w+.26,.33,.105)
    for side in [-1,1]:bar(edge,side*w/2,.107,0,.08,.16,h)
    if detail:
        for j in [-.20,.20]:bar(edge,w*j,.119,0,.046,.055,h)
        bar(edge,0,.118,h*.235,w,.065,.057)
        if rand()<.18:bar(basalt,0,.185,h/2+.12,w+.26,.48,.058)
    else:bar(alum,0,.119,0,.055,.075,h)
