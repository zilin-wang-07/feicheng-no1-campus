"""Camera-facing snow crystals distributed in world space, streaked over the exposure."""
import bpy,math,random
import numpy as np
from mathutils import Vector
from math import sin,cos,pi
def luminous(name,falloff):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    def node(kind,x,y):
        n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    link=nt.links.new
    tr=node('BsdfTransparent',60,150)
    coord=node('Attribute',-950,150);coord.attribute_name='radius'
    vec=node('VectorMath',-746,130);vec.operation='LENGTH';link(coord.outputs['Vector'],vec.inputs[0])
    val=node('Math',-546,130);val.operation='SUBTRACT';val.inputs[0].default_value=1
    link(vec.outputs['Value'],val.inputs[1]);val.use_clamp=True
    gain=node('Math',-346,130);gain.operation='POWER';gain.inputs[1].default_value=falloff
    link(val.outputs[0],gain.inputs[0])
    tex=node('Attribute',-457,-170);tex.attribute_name='scatter'
    em=node('Emission',60,-100);link(tex.outputs['Color'],em.inputs[0]);link(gain.outputs[0],em.inputs[1])
    plus=node('AddShader',301,70)
    link(tr.outputs[0],plus.inputs[0]);link(em.outputs[0],plus.inputs[1])
    output=node('OutputMaterial',500,60);link(plus.outputs[0],output.inputs[0])
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
def panel(col,name,vs,colors,m):
    count=len(colors)
    d=bpy.data.meshes.new(name)
    d.vertices.add(4*count)
    d.vertices.foreach_set('co',np.asarray(vs,dtype='f').ravel())
    d.loops.add(4*count);d.loops.foreach_set('vertex_index',np.arange(4*count,dtype='i'))
    d.polygons.add(count);d.polygons.foreach_set('loop_start',np.arange(0,4*count,4,dtype='i'))
    d.update()
    co=d.attributes.new(name='radius',type='FLOAT_VECTOR',domain='POINT')
    co.data.foreach_set('vector',np.tile(np.array([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],dtype='f'),(count,1)).ravel())
    scatter=d.attributes.new(name='scatter',type='FLOAT_COLOR',domain='POINT')
    scatter.data.foreach_set('color',np.repeat(np.array(colors,dtype='f'),4,axis=0).ravel())
    d.materials.append(m);ob=bpy.data.objects.new(name,d);col.objects.link(ob)
    for key in ('visible_diffuse','visible_shadow','visible_glossy','visible_transmission','visible_volume_scatter'):setattr(ob,key,False)
    ob.display_type='WIRE'
    return ob
def build(col,cuts,visible):
    rng=random.Random(899)
    mat=luminous('飘雪 · 散射与柔边',1.19)
    fog=luminous('灯光 · 空气中的辉光',3.9)
    lamps=[((-20.2,-5.34,6.94),(1.,.586,.219),5.6),((-43,-5.34,6.94),(1.,.45,.18),5.),
           ((-28.9,-.95,7.77),(.131,.546,1.),6.1),((12.55,-1.14,5.32),(.385,.71,1.),4.5)]
    for cut,(_,a,p0,p1,q0,q1,mm,mm1,focus,fs) in enumerate(cuts):
        eye=(Vector(p0)+Vector(p1))*.5
        v=((Vector(q0)+Vector(q1))*.5-eye).normalized()
        x=v.cross(Vector((0,0,1))).normalized();y=x.cross(v).normalized()
        # Lamp glows face the camera but remain fixed at the emitter and occluded by branches.
        vs=[];cs=[]
        extra=[((x,-.1,3.86),(1.,.047,.021),1.9) for x in (-3.61,-1.135,1.135,3.61)] if cut==2 else []
        for i,(point,color,size) in enumerate(lamps+extra):
            if i==3 and cut!=2:continue
            direction=(Vector(point)-eye).normalized()
            if direction.dot(v)<.38:continue
            at=Vector(point)-direction*.29
            for w,h,power in ([(2.1,2.1,.26)] if i>3 else [(size*1.69,size*1.69,.311),(size*.47,size*.47,.825),(.78,.78,2.9),(size*1.5,.081,.13)]):
                vs.extend([at+x*(w*l)+y*(h*r) for l,r in ((-1,-1),(1,-1),(1,1),(-1,1))])
                cs.append((*[k*power for k in color],1.))
        if vs:visible(panel(col,'光晕 · 镜头 '+str(cut+16),vs,cs,fog),a,a+95)
        # Near flakes have larger circles of confusion. Far layers are small and numerous.
        for layer,(start,stop,N,groups) in enumerate([(1.75,5.8,1360,8),(5.8,15.5,11300,9),(15.5,46,28700,9)]):
            for k in range(groups):
                speed=rng.uniform(1.04,1.87)
                across=rng.uniform(.21,.91)*[.86,1.38,.69][cut]
                velocity=Vector((-across,-.53*across,-speed))
                motion=velocity-v*velocity.dot(v)
                side=motion.cross(v).normalized()
                dt=rng.uniform(.021,.049)
                vs=[];cs=[]
                for _ in range(int(N*[1,1.76,.87][cut]/groups)):
                    z=rng.uniform(start,stop)
                    w=z*18/mm
                    u=rng.uniform(-w-2.8,w+2.8)
                    high=rng.uniform(-w*.45-speed*2.11-.45,w*.45+speed*2.11+.45)
                    at=eye+v*z+x*u+y*high
                    jitter=rng.gauss(0,.127)
                    R=rng.uniform(.0019,.0077)*rng.uniform(.79,1.16)
                    blur=(.0059 if layer==0 else .0008) * rng.uniform(.42,1.53)
                    A=side*(R+blur)
                    B=(motion+side*jitter)*(.5*dt*rng.uniform(.67,1.44))+motion.normalized()*(R*.63+blur)
                    vs.extend([at-A-B,at+A-B,at+A+B,at-A+B])
                    intensity=(rng.random()**2*1.30+.21)*[.74,1.34,1.28][layer]*[1.19,1.64,.84][cut]
                    if layer==0:intensity*=min(1.,z*.19)
                    clr=Vector((.675,.805,1.))*.44
                    if cut==1:clr*=1.26
                    for p,c,size in lamps:
                        delta=(at-Vector(p)).length
                        if delta<15.:clr+=Vector(c)*(.962*max(0,1-delta/15.)**1.6)
                    if cut==0 and at.x<-10:clr+=Vector((.47,.29,.15))
                    if cut==2 and abs(at.x)<5:clr+=Vector((.38,.25,.12))
                    cs.append((*(clr*intensity),1.))
                ob=panel(col,'飞雪 · %02d / %d / %02d'%(cut+16,layer+1,k+1),vs,cs,mat)
                visible(ob,a,a+95)
                phi=rng.uniform(0,2*pi)
                for j in range(9):
                    fr=a+95*j/8;t=(fr-a-47.5)/24
                    ob.location=velocity*t+x*(.118*sin(2.33*t+phi)) + Vector((.032*cos(3.12*t+phi),.022*sin(3*t+phi),.038*sin(3.41*t+phi)))
                    ob.keyframe_insert('location',frame=fr)
                for fc in ob.animation_data.action.fcurves:
                    if fc.data_path=='location':
                        for p in fc.keyframe_points:p.interpolation='LINEAR'
