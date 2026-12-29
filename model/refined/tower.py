"""Restore depth of the tower ribbons. Keep original clock faces and hands."""
from math import pi,tau,sin,cos,hypot
from random import Random
from mathutils import Vector
import bpy
import bmesh
from detail_utils import Graph,Mesh,group,mat,rgb


def glass(i):
    m=mat('钟楼环窗 · 浮法蓝灰玻璃 %d'%i,['3c6276','3b5860','394951'][i],.058)
    g=Graph(m)
    w=g.noise(1.27,1.7,-1290,472)
    bump=g.bump(w,.018,.315,-980,444)
    fr=g.node('Fresnel',-734,614,'双层玻璃')
    g.put(fr.inputs['Normal'],bump)
    fr.inputs[0].default_value=1.75+.105*i
    shine=g.node('BsdfAnisotropic',-443,-70)
    shine.inputs['Color'].default_value=(.731,.92,.99,1)
    shine.inputs['Roughness'].default_value=.053+.013*i
    g.put(shine.inputs['Normal'],bump)
    trans=g.node('BsdfTransparent',-443,265)
    trans.inputs[0].default_value=[(.57,.76,.818,1),(.53,.70,.797,1),(.49,.67,.76,1)][i]
    mix=g.node('MixShader',-180,341)
    for j,v in enumerate((fr,trans,shine)):g.put(mix.inputs[j],v.outputs[0])
    g.put(g.out.inputs[0],mix.outputs[0])
    g.tree.nodes.remove(g.bs)
    return m


def ribbon_windows(layer):
    # The original opaque cylinder goes through all three window bands.
    # Remove only that core and the thick, opaque panes. The trim, structural
    # slabs, upper gallery, hour indices, and all 40 uprights are retained.
    ob=bpy.data.objects['西南 · 钟塔双层回廊及环窗']
    me=ob.data
    bm=bmesh.new();bm.from_mesh(me)
    lose=set()
    for v in bm.verts:
        x,y,z=v.co
        rad=hypot(x,y)
        if abs(rad-5.89)<.001 and min(abs(z-3.51),abs(z-17.244))<.001:
            lose.add(v)
        elif 5.8<rad<6.1 and 5.49<z<15.19 and v.link_faces and all(me.materials[f.material_index].name.startswith('蓝灰窗 |') for f in v.link_faces):
            lose.add(v)
    assert len(lose)==1344,len(lose)
    bmesh.ops.delete(bm,geom=list(lose),context='VERTS')
    bm.to_mesh(me);bm.free();me.update()

    t=Mesh();q=Mesh()
    wall=bpy.data.materials['西南钟塔 | 米杏面砖']
    seal=mat('钟楼 · 胶条与收头','333a3c',.535,.19)
    alu=mat('钟楼 · 阳极氧化铝','a1a6a4',.265,.69)
    sill=mat('钟楼 · 石英窗台','bcb3a7',.53)
    floor=mat('钟楼 · 走道顶板','aea89a',.86)
    inner=mat('钟楼 · 回廊内壁','6d7a7a',.73)
    cloth=[mat('钟楼 · 布帘 '+str(i),col,.78) for i,col in enumerate(['b3b2a9','879592','bdc0b4','93a3a1'])]
    for m in cloth:
        p=m.node_tree.nodes['Principled BSDF']
        p.inputs['Sheen Weight'].default_value=.267
        p.inputs['Emission Color'].default_value=m.diffuse_color
        p.inputs['Emission Strength'].default_value=.046
    panes=[glass(i) for i in range(3)]
    rng=Random(2306)
    def pt(a,r,z,u=0):
        return (-40+cos(a)*r-sin(a)*u,17+sin(a)*r+cos(a)*u,z)
    def band(m,r,z0,z1,n=96):
        t.add(m,[pt(i*tau/n,r,z) for z in (z0,z1) for i in range(n)],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],True)
        t.face(floor,[pt(-i*tau/n,r,z0) for i in range(n)])
        t.face(sill,[pt(i*tau/n,r,z1) for i in range(n)])
    band(inner,3.925,3.6,17.04)
    for z0,z1 in ((3.51,5.52),(7.839,9.18),(11.499,12.84),(15.159,17.244)):
        band(wall,5.89,z0,z1)
    for j in range(3):
        z=5.52+3.66*j
        band(sill,6.044,z-.064,z+.014)
        for i in range(40):
            a=tau*(i+.5)/40
            width=2*5.982*sin(pi/40)-.047
            r=5.982*cos(pi/40)
            def profile(m,u,depth,h,w,d,dz):
                t.box(m,*pt(a,depth,z+h,u),w,d,dz,a+pi/2)
            # slab edge, gasket rebates and narrow ventilator transom.
            for off in (-1,1):
                profile(seal,off*(width/2-.01),r+.013,1.164,.022,.052,2.305)
            for h in (.038,1.568,2.29):
                profile(alu,0,r+.025,h,width,.088,.039)
                profile(seal,0,r,h-.004,width,.032,.069)
            mat_glass=rng.choice(panes)
            for lo,hi in [(.052,1.553),(1.604,2.285)]:
                q.face(mat_glass,[pt(a,r,z+h,u) for u,h in ((-width/2,lo),(width/2,lo),(width/2,hi),(-width/2,hi))])
            if i%3==0:
                profile(inner,0,4.92,1.16,.126,1.93,2.32)
            # Occasional curtains set on the inside, not on the reflection plane.
            if rng.random()<.69:
                start=rng.choice([-1,1])
                coverage=rng.uniform(.22,.94)
                w=coverage*width
                steps=int(46*coverage)+6
                material=rng.choice(cloth)
                vs=[]
                for k in range(steps+1):
                    u=start*(width/2-w*k/steps)
                    h=.115+sin(k*2.3)*.011
                    for y in (h,1.1,2.278):
                        d=r-.218+.045*sin(k*1.31+.11*y)+.021*sin(k*.56)
                        vs.append(pt(a,d,z+y,u))
                q.add(material,vs,[(3*i+k,3*i+3+k,3*i+4+k,3*i+1+k) for i in range(steps) for k in (0,1)],True)
            if rng.random()<.24:
                profile(alu,.366,r+.055,1.31,.026,.051,.135)
    t.finish('钟楼 · 抽芯楼板、窗台与气密胶条',layer)
    q.finish('钟楼 · 三层通透环窗与波褶布帘',layer)


def clock(layer):
    steel=mat('校钟 · 表框压条','acb4b7',.238,.83)
    seal=mat('校钟 · 墨蓝密封环','1e3241',.43,.38)
    brass=mat('校钟 · 轴套','ba9560',.215,.72)
    pipe=mat('钟楼 · 落水管','b4a599',.41,.34)
    t=Mesh()
    # A soft highlight on the frame and its fasteners, no new lettering.
    for i in range(4):
        a=pi/4+i*pi/2
        def local(u,v,d):
            return (-40+d*cos(a)-u*sin(a),17+d*sin(a)+u*cos(a),21.36+v)
        for s in (-1,1):
            for r,d,b,m in [(1.629,5.03,.045,steel),(1.694,4.986,.039,seal),(1.883,4.98,.023,steel)]:
                t.box(m,*local(s*r,0,d),b,.066,2*r,a+pi/2)
                t.box(m,*local(0,s*r,d),2*r+b,.067,b,a+pi/2)
            for j in range(6):
                for u,v in ((s*1.758,(j-2.5)*.642),((j-2.5)*.642,s*1.758)):
                    t.bar(seal,local(u,v,4.967),local(u,v,4.984),.032,10)
                    t.bar(steel,local(u,v,4.98),local(u,v,5.002),.021,6)
        t.bar(brass,local(0,0,5.302),local(0,0,5.319),.115,24)
        t.bar(steel,local(0,0,5.329),local(0,0,5.361),.049,12)
    for s in (-1,1):
        y=31.71+s*6.837
        x=-33.937
        t.bar(pipe,(x,y,.078),(x,y,14.693),.075,16)
        for j in range(9):
            z=.427+j*1.719
            t.bar(steel,(x,y,z),(x,y,z+.056),.088,16)
            t.box(seal,x-.091,y,z+.026,.15,.049,.042)
        t.bar(pipe,(x,y,.232),(x+.21,y,.069),.074,14)
    # Flanges and maintenance joints at the base of the painted spire.
    for j in range(32):
        a=tau*j/32
        x,y=-40+1.172*cos(a),17+1.172*sin(a)
        t.bar(steel,(x,y,24.004),(x,y,24.078),.036,6)
    t.finish('钟楼 · 钟盘密封圈、外框、檐沟落水管',layer,.003)

    for name in ('西南钟塔 | 铅笔漆','西南钟塔 | 深红','西南钟塔 | 宝蓝钟面'):
        m=bpy.data.materials[name]
        g=Graph(m);g.place(851,207)
        n=g.noise(1.8,3,-713,630,label='漆膜风化')
        g.assign(Coat_Weight=.32,Coat_Roughness=.146,
                 Roughness=g.span(n,.21,.71,.216,.461,-45,577))
    # Replace the diagonal X+Y projection on cylindrical tile walls
    # with a constant arclength projection. No texture stretching on diagonals.
    ob=bpy.data.objects['西南 · 钟塔双层回廊及环窗']
    for ob in [ob,bpy.data.objects['钟楼 · 抽芯楼板、窗台与气密胶条']]:
        for slot in ob.material_slots:
            if slot.material.name!='西南钟塔 | 米杏面砖':continue
            if bpy.data.materials.get('钟楼 · 环形墙砖') is None:
                m=slot.material.copy();m.name='钟楼 · 环形墙砖'
                g=Graph(m)
                v=g.node('VectorMath',-3020,-2107);v.operation='SUBTRACT'
                g.put(v.inputs[0],g.pos);v.inputs[1].default_value=(-40.,17.,0.)
                sep=g.node('SeparateXYZ',-2804,-2107);g.put(sep.inputs[0],v.outputs[0])
                a=g.calc(sep.outputs[1],sep.outputs[0],'ARCTAN2',-2520,-2190)
                length=g.calc(a,5.904,'MULTIPLY',-2290,-2180)
                for z in g.tree.nodes:
                    if z.label=='立面坐标 · 米':g.put(z.inputs[0],length)
            slot.material=bpy.data.materials['钟楼 · 环形墙砖']


def apply():
    layer=group('钟楼')
    ribbon_windows(layer)
    clock(layer)
