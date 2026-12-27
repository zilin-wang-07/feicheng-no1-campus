# -*- coding: utf-8 -*-
"""Feicheng • school stadium south of Wenhua Road and neighbouring sports grounds."""
import bpy, math, random
from mathutils import Vector
from math import sin, cos, pi, acos, sqrt

group = bpy.data.collections.new("环境 · 东侧体育场与公园球场")
bpy.context.scene.collection.children.link(group)
rng = random.Random(91771)

def material(name, hexcode, rough=.6, metal=0., grain=0., spread=0.2):
    material = bpy.data.materials.new("体 · "+name)
    material.use_nodes = True
    rgb = tuple((int(hexcode[k:k+2],16)/255)**2.2 for k in (0,2,4))
    material.diffuse_color = (*rgb,1)
    tree = material.node_tree
    p = next(node for node in tree.nodes if node.type=='BSDF_PRINCIPLED')
    p.inputs["Base Color"].default_value = (*rgb,1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if grain:
        uv = tree.nodes.new('ShaderNodeTexCoord')
        uv.location = (-850,190)
        noise = tree.nodes.new('ShaderNodeTexNoise')
        noise.location=(-620,190)
        noise.inputs['Scale'].default_value = grain
        noise.inputs['Detail'].default_value = 4.5
        noise.inputs['Roughness'].default_value = .7
        ramp = tree.nodes.new('ShaderNodeValToRGB')
        ramp.location=(-390,240)
        for elem, mult, pos in zip(ramp.color_ramp.elements,(1-spread,1+spread),(.27,.73)):
            elem.position = pos
            elem.color = (*[min(1,c*mult) for c in rgb],1)
        tree.links.new(uv.outputs['Object'],noise.inputs['Vector'])
        tree.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        tree.links.new(ramp.outputs[0],p.inputs['Base Color'])
        if name in ('橘红聚氨酯','起跑区','蓝丙烯酸','翠绿地坪','赭红界外区') or name.startswith('草坪'):
            # Rubber grains and turf catch the low sun at different angles.
            grass=name.startswith('草坪')
            fine=tree.nodes.new('ShaderNodeTexNoise')
            fine.location=(-640,-165)
            fine.inputs['Scale'].default_value=78. if grass else 138.
            fine.inputs['Detail'].default_value=1.6
            bump=tree.nodes.new('ShaderNodeBump')
            bump.location=(-365,-160)
            bump.inputs['Distance'].default_value=.017 if grass else .0024
            bump.inputs['Strength'].default_value=.5 if grass else .33
            tree.links.new(uv.outputs['Object'],fine.inputs['Vector'])
            tree.links.new(fine.outputs['Fac'],bump.inputs['Height'])
            tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
            if grass:
                # Bleached footpaths and patchy pile visible on the older pitch.
                patch=tree.nodes.new('ShaderNodeTexNoise')
                patch.location=(-850,620)
                patch.inputs['Scale'].default_value=.17
                patch.inputs['Detail'].default_value=6.
                patch.inputs['Roughness'].default_value=.72
                mix=tree.nodes.new('ShaderNodeMixRGB')
                mix.location=(-150,410)
                mix.inputs[2].default_value=(.23,.21,.065,1.)
                ramp2=tree.nodes.new('ShaderNodeValToRGB')
                ramp2.location=(-560,590)
                ramp2.color_ramp.elements[0].position=.39
                ramp2.color_ramp.elements[1].position=.65
                ramp2.color_ramp.elements[1].color=(.30,.30,.30,1.)
                tree.links.new(uv.outputs['Object'],patch.inputs['Vector'])
                tree.links.new(patch.outputs['Fac'],ramp2.inputs['Fac'])
                tree.links.new(ramp2.outputs[0],mix.inputs[0])
                tree.links.new(ramp.outputs[0],mix.inputs[1])
                tree.links.new(mix.outputs[0],p.inputs['Base Color'])
            else:
                wet=tree.nodes.new('ShaderNodeMapRange')
                wet.location=(-650,510)
                for i,v in enumerate((.225,.655,.22,.72),1):
                    wet.inputs[i].default_value=v
                tree.links.new(noise.outputs['Fac'],wet.inputs[0])
                tree.links.new(wet.outputs[0],p.inputs['Roughness'])
    return material

track = material("橘红聚氨酯","B55443",.77,0,1.3,.25)
apron = material("起跑区","B75744",.74,0,.85,.21)
turf = [material("草坪 "+str(i+1),c,.87,0,1.24,.49) for i,c in enumerate(("4E702E","8DA747","42692C","658840"))]
lime = material("石灰线","E9E4CE",.73)
blue = material("蓝丙烯酸","345591",.57,0,1.7,.14)
green = material("翠绿地坪","387875",.61,0,1.2,.15)
oxide = material("赭红界外区","BD6B57",.71,0,1.2,.22)
paint = material("白色烤漆","E5E5DA",.38,.34)
net = material("聚酯球网","ABAFA8",.55)
rim = material("篮圈","D44E24",.34,.4)
metal = material("铝合金","9CA6A4",.35,.71)
teal = material("球架与围栏","225854",.45,.37)
dark = material("暗色钢材","394447",.44,.58)
concrete = material("混凝土","A7A29A",.86,0,1.2,.24)
roof = material("遮阳棚","E4DBBE",.51,.26,.93,.135)
claret = material("主席台棚面","955D50",.52,.32,.78,.2)
trim = material("看台外墙","CAB9A3",.86,0,1.1,.16)
grey = material("散水","898884",.84,0,1.46,.19)
pink = material("走道地砖","AA8F80",.78,0,.93,.22)
seats = [material("看台座椅 "+str(i+1),c,.52) for i,c in enumerate(("417385","386481","467792","C6C9BC","AA5141"))]

verts, faces, fids, palette = [], [], [], []
def mesh(v,f,m):
    base = len(verts)
    if m not in palette: palette.append(m)
    verts.extend(v)
    faces.extend(tuple(base+k for k in face) for face in f)
    fids.extend([palette.index(m)]*len(f))

def flush(name):
    if not faces: return
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    for m in palette: data.materials.append(m)
    data.polygons.foreach_set('material_index',fids)
    data.update()
    obj = bpy.data.objects.new(name,data)
    group.objects.link(obj)
    verts.clear(); faces.clear(); fids.clear(); palette.clear()
    return obj

def slab(x,y,z,w,d,m):
    mesh([(x+i*w/2,y+j*d/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],m)

def block(x,y,z,w,d,h,m):
    v=[(x+i*w/2,y+j*d/2,z+k*h/2) for k in [-1,1] for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    mesh(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)

def rod(a,b,r,m,n=8,rend=None):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    side=axis.orthogonal().normalized()
    perp=axis.cross(side)
    d=[side*cos(i*2*pi/n)+perp*sin(i*2*pi/n) for i in range(n)]
    v=[p+rad*t for p,rad in ((a,r),(b,r if rend is None else rend)) for t in d]
    f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    f.extend([tuple(reversed(range(n))), tuple(range(n,2*n))])
    mesh(v,f,m)

def ring(x,y,z,r,w,m,start=0,end=2*pi,n=72):
    v=[(x+rr*cos(a),y+rr*sin(a),z) for i in range(n+1) for a in [start+(end-start)*i/n] for rr in (r-w/2,r+w/2)]
    mesh(v,[(i,i+1,i+3,i+2) for i in range(0,2*n,2)],m)

def rect(x,y,z,w,d,t,m):
    for s in (-1,1):
        slab(x+s*w/2,y,z,t,d+t,m)
        slab(x,y+s*d/2,z,w-t,t,m)

cx,cy=223.20,105.
half=42.195
def course(r,z,m,inner=0):
    # Each end joins a straight segment tangentially.
    def capsule(radius):
        return [(cx+radius*cos(a),cy+s*half+radius*sin(a),z) for s,k in ((1,0),(-1,1)) for j in range(121) for a in [k*pi+pi*j/120]]
    v=capsule(r); N=len(v)
    if inner:
        mesh(v+capsule(inner),[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)],m)
    else:
        mesh(v,[tuple(range(N))],m)

# Pavement around the oval and the 100m starting chute.
course(47.45,-.039,grey)
slab(cx-45,cy,-.037,8.7,136,grey)
slab(cx-41.15,cy,.001,11.8,127,apron)
course(46.82,.002,track,36.43)
course(47.14,.004,concrete,46.85)
course(36.49,.006,turf[2])
for j in range(10):
    y=cy-half+j*9.38
    for s in (-1,1):
        slab(cx+s*46.987,y,.006,.29,.032,dark)
flush("01  |  田径场 · 面层与排水沟")

# The slight offset between markings avoids coplanar geometry.
for j in range(9):
    rad=36.5+j*1.22
    course(rad+.028,.011,lime,rad-.028)
    slab(cx-rad,cy+half+9.05,.012,.056,18.1,lime)
    slab(cx-rad,cy-half-6.75,.012,.056,13.5,lime)
for y in (cy-half,cy-half+100,cy+half):
    slab(cx-41.38,y,.014,9.79,.075,lime)
# Staggered start marks on both bends.
for lane in range(8):
    rad=36.5+lane*1.22
    theta=2*pi*(lane*1.22-.1)/(rad+.2) if lane else 0
    for s,base in [(-1,pi),(1,0)]:
        a=base+theta
        ring(cx,cy+s*half,.014,rad+.61,1.165,lime,a-.001,a+.001,1)
    for s in (-1,1):
        for i in range(8):
            slab(cx+s*(rad+.18),cy-half+5+10*i,.016,.30,.048,lime)
# Condensed stencil numbers at the finish line, legible looking south.
digits=["bc","abged","abgcd","fgbc","afgcd","afgecd","abc","abcdefg"]
for lane,chars in enumerate(digits):
    x=cx-36.5-(lane+.5)*1.22
    for name,dx,dy,w,d in (('a',0,-.58,.48,.088),('d',0,.58,.48,.088),('g',0,0,.48,.088),
            ('b',-.205,-.29,.08,.49),('c',-.205,.29,.08,.49),('e',.205,.29,.08,.49),('f',.205,-.29,.08,.49)):
        if name in chars: slab(x+dx,cy-half+1.32+dy,.019,w,d,lime)
lane_set=flush("02  |  八道 400 m · 分道与起终点")

# Cut stripes run across the pitch. The narrower ends follow the oval.
for i in range(28):
    y=cy-77+i*5.5
    v=[]
    for j in range(9):
        yy=y+5.5*j/8
        dx=sqrt(36.45**2-max(0,abs(yy-cy)-half)**2)
        v.extend([(cx-dx,yy,.023),(cx+dx,yy,.023)])
    mesh(v,[(j,j+1,j+3,j+2) for j in range(0,16,2)],turf[[1,3,1,0][i%4]])
flush("03  |  足球场 · 修剪草纹")

rect(cx,cy,.033,68,105,.112,lime)
slab(cx,cy,.034,67.89,.112,lime)
ring(cx,cy,.035,9.15,.11,lime)
ring(cx,cy,.036,.108,.20,lime,n=18)
for s in (-1,1):
    y=cy+s*52.5
    for wid,dep in ((40.32,16.5),(18.32,5.5)):
        slab(cx,y-s*dep,.035,wid,.11,lime)
        for side in (-1,1):
            slab(cx+side*wid/2,y-s*dep/2,.034,.11,dep,lime)
    ring(cx,y-s*11,.036,.096,.18,lime,n=18)
    alpha=acos(5.5/9.15)
    ring(cx,y-s*11,.036,9.15,.11,lime,-s*pi/2-alpha,-s*pi/2+alpha,42)
    for side in (-1,1):
        a=math.atan2(-s,-side)
        ring(cx+side*34,y,.035,1,.106,lime,a-pi/4,a+pi/4,20)
pitch_set=flush("04  |  足球场 · 界线与禁区")

for s in (-1,1):
    y=cy+s*52.5
    for side in (-1,1):
        x=cx+side*3.66
        rod((x,y,.024),(x,y,2.52),.06,paint,12)
        rod((x,y,.08),(x,y+s*1.92,.08),.043,paint)
        rod((x,y+s*1.92,.08),(x,y+s*.83,2.49),.034,paint)
        rod((x,y+s*.83,2.49),(x,y,2.49),.033,paint)
        for i in range(1,13):
            t=i/13
            rod((x,y+s*1.92*t,.08),(x,y+s*.83*t,2.49),.005,net,4)
        for i in range(1,18):
            t=i/18
            rod((x,y,.08+2.41*t),(x,y+s*(1.92-1.09*t),.08+2.41*t),.005,net,4)
    for dy,z,r in ((0,2.49,.06),(.83,2.49,.023),(1.92,.08,.038)):
        rod((cx-3.66,y+s*dy,z),(cx+3.66,y+s*dy,z),r,paint,12)
    for i in range(1,53):
        x=cx-3.66+7.32*i/53
        rod((x,y+s*1.92,.08),(x,y+s*.83,2.49),.005,net,4)
        rod((x,y+s*.83,2.49),(x,y,2.49),.005,net,4)
    for i in range(1,18):
        t=i/18
        rod((cx-3.66,y+s*(1.92-1.09*t),.08+2.41*t),(cx+3.66,y+s*(1.92-1.09*t),.08+2.41*t),.005,net,4)
goals_set=flush("05  |  龙门 · 门架与球网")

# West grandstand. Concrete bays, raised centre platform, independent bleachers.
slab(165.6,105,-.052,17.1,132.7,pink)
block(160.51,105,2.665,3.1,126,5.45,trim)
block(165.54,105,.395,13.21,126,.94,concrete)
for i in range(11):
    x=170.89-i*.84
    h=1.15+i*.38
    block(x,105,(h+.85)/2,.84,126,h-.85,concrete)
    block(x+.39,105,h+.008,.065,126,.017,trim)
for side in [-1,1]:
    # Separate accesses on both short ends.
    for k in range(6):
        block(171.34,105+side*(63.13+k*.30),.387-k*.078,1.5,.30,.955-.156*k,concrete)
    y=105+side*63
    for j in range(12):
        x=171.21-j*.837
        z=1.16+j*.38
        rod((x,y,z-.06),(x,y,z+.89),.03,metal)
    for h in [.47,.91]:
        rod((171.21,y,1.16+h),(162.003,y,1.16+11*.38+h),.033,metal)
for i in range(18):
    y=45.5+7*i
    block(158.91,y,2.99,.12,5.8,1.64,dark)
    block(158.81,y,2.10,.23,6.,.11,paint)
    for j in range(6):
        block(158.82,y-2.82+1.128*j,2.99,.06,.065,1.64,metal)
    if i%4==0: block(158.93,y,1,.09,1.85,2.05,dark)
    block(158.95,y-3.43,2.68,.23,.39,5.38,trim)
for i in range(61):
    y=42+i*2.1
    rod((172.10,y,.86),(172.10,y,1.89),.032,metal)
for h in [1.25,1.54,1.89]:
    rod((172.10,42,h),(172.10,168,h),.036,metal)
flush("06  |  西看台 · 台阶与护栏")

for bay in range(12):
    yc=47.25+bay*10.5
    for i in range(11):
        x=170.89-i*.84
        z=1.15+i*.38
        block(x-.21,yc-4.565,z+.087,.39,1.175,.174,trim)
        if i==0:
            for j in [0,1,2]:
                block(x+.53+j*.29,yc-4.565,z+.018-j*.126,.29,1.193,.065,trim)
        block(x+.125,yc-4.57,z+.014,.08,1.166,.025,lime)
        block(x-.095,yc+.49,z+.145,.22,9.15,.29,dark)
        for j in range(18):
            y=yc-3.77+.50*j
            seat=seats[4] if bay in (5,6) else seats[3] if i in (2,8) else seats[rng.choice([0,0,0,1,1,2])]
            block(x-.04,y,z+.305,.39,.448,.088,seat)
            block(x-.236,y,z+.450,.053,.441,.29,seat)
flush("07  |  西看台 · 分区座椅")

# The sawtooth ends of the cantilevers are outlined with steelwork.
def roof_z(x,center):
    return 8.57 + .086*(x-158.22) + (.73 if center else 0.)
for mid,length,centre in [(67.03,50.36,False),(142.97,50.36,False),(105.,26.44,True)]:
    back=158.22
    tip=172.60 if not centre else 173.44
    m=claret if centre else roof
    lo=mid-length/2
    hi=mid+length/2
    a=roof_z(back,centre); b=roof_z(tip,centre)
    points=[(x,y,z+delta) for delta in (-.156,0.) for x,y,z in [(back,lo,a),(tip,lo,b),(tip,hi,b),(back,hi,a)]]
    mesh(points,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    block(tip,mid,b-.205,.115,length,.418,m)
    block(back,mid,a-.38,.175,length,.38,metal)
    block(tip+.012,mid,b-.412,.11,length,.057,metal)
    folds=int(length/.64)+1
    for i in range(folds):
        y=lo+(length-.09)*i/(folds-1)+.045
        rod((back,y,a),(tip,y,b),.031,m,6)
    for x in range(159,173,2):
        block(x,mid,roof_z(x,centre)-.225,.076,length,.151,paint)
    bays=4 if centre else 8
    for i in range(bays+1):
        y=lo+.33+i*(length-.66)/bays
        block(160.96,y,(a+5.22)/2,.38,.42,a-5.22,paint)
        rod((160.96,y,a-2.27),(164.2,y,a-1.026),.094,paint)
        rod((160.96,y,a-2.55),(158.44,y,a-.24),.08,paint)
        p=(back+.07,y,a-1.38)
        q=(tip-.16,y,b-.45)
        rod(p,q,.078,paint)
        rod((back,y,a-.24),(tip,y,b-.24),.084,paint)
        for k in range(12):
            coords=[]
            for f in [k,k+.5,k+1.]:
                x=p[0]+f*(q[0]-p[0])/12
                zz=roof_z(x,centre)-.245 if f%1 else p[2]+f*(q[2]-p[2])/12
                coords.append((x,y,zz))
            for j in range(2):
                rod(coords[j],coords[j+1],.032,paint,6)
    if centre:
        block(tip-.16,mid,b-1.02,.12,length-.64,1.08,claret)
        for z in [b-.515,b-1.53]:
            block(tip-.093,mid,z,.024,length-.65,.035,roof)
flush("08  |  西看台 · 悬挑桁架与主席台")

def fence(start,end,h=3.7,span=3.15):
    p=Vector((*start,0)); q=Vector((*end,0))
    count=math.ceil((p-q).length/span)
    for j in range(count+1):
        pt=p.lerp(q,j/count)
        rod(pt-Vector((0,0,.06)),pt+Vector((0,0,h+.082)),.046,teal,6)
    for z in (.11,h*.52,h):
        dz=Vector((0,0,z))
        rod(p+dz,q+dz,.026,teal,6)
    # Faint wires keep fence panels translucent in long views.
    for j in range(1,int(h/.24)):
        dz=Vector((0,0,j*.24))
        rod(p+dz,q+dz,.007,teal,4)
    for j in range(1,count*9):
        if j%9==0: continue
        pt=p.lerp(q,j/(count*9))
        rod(pt+Vector((0,0,.11)),pt+Vector((0,0,h)),.006,teal,4)

def court(x,y,code,w=28,depth=15):
    # local +X is the long axis. Rotate the northern pair north-south.
    ns=code>=2
    def xy(a,b): return (x-b,y+a) if ns else (x+a,y+b)
    def box(a,b,z,l,d,h,m): block(*xy(a,b),z,d if ns else l,l if ns else d,h,m)
    def line(a,b,z,l,d,m): slab(*xy(a,b),z,d if ns else l,l if ns else d,m)
    def loc(a,b,z): return (*xy(a,b),z)
    def stroke(a,b,z,r,m): ring(*xy(a,b),z,r,.062,m)
    apron_depth = 15.44 if code==1 else 16.39
    line(0,0,.000,31.58,apron_depth,green if code in (0,2) else oxide)
    line(0,0,.003,w,depth,blue if code in (0,2) else green)
    rect(x,y,.009,depth if ns else w,w if ns else depth,.063,lime)
    line(0,0,.009,.062,depth,lime)
    stroke(0,0,.011,1.8,lime)
    for side in (-1,1):
        basket=side*(w/2-1.575)
        a=side*(w/2-5.8)
        if code!=3:
            line(side*(w/2-2.9),0,.005,5.8,4.9,green if code in (0,2) else oxide)
            line(a,0,.012,.065,4.90,lime)
            for e in (-1,1):
                line(side*(w/2-2.9),e*2.45,.010,5.8,.065,lime)
                line(side*(w/2-1.495),e*6.6,.010,2.99,.065,lime)
            stroke(a,0,.015,1.8,lime)
            start= (pi if side==1 else 0)+(pi/2 if ns else 0)
            extent=math.asin(6.6/6.75)
            ring(*xy(basket,0),.013,6.75,.065,lime,start-extent,start+extent,56)
        else:
            for k in (-1,1): line(a,k*3.8,.011,.057,7.5,lime)
            line(side*7,0,.011,14,.063,lime)
            continue
        post=side*(w/2+.67)
        box(post,0,.173,1.47,1.27,.316,teal)
        box(post,0,1.758,.245,.275,3.16,teal)
        for e in (-1,1):
            rod(loc(post,0,2.25),loc(side*(w/2-1.12),e*.52,3.44),.064,teal)
        rod(loc(post,0,3.187),loc(side*(w/2-1.15),0,3.35),.11,teal)
        board=side*(w/2-1.2)
        box(board,0,3.465,.076,1.80,1.046,paint)
        for e in (-1,1):
            box(board-side*.040,e*.29,3.295,.013,.036,.446,rim)
            box(board-side*.040,0,3.295+e*.205,.013,.57,.035,rim)
        for j in range(20):
            ang=j*pi/10
            nxt=ang+pi/10
            p=loc(basket+.223*cos(ang),.223*sin(ang),3.05)
            q=loc(basket+.223*cos(nxt),.223*sin(nxt),3.05)
            rod(p,q,.018,rim,6)
            rod(p,loc(basket+.135*cos(nxt),.135*sin(nxt),2.692),.005,net,4)
        box(board-side*.088,0,3.05,.178,.132,.04,rim)
    fy=apron_depth*.5-.04
    for sign in [-1,1]:
        fence(xy(sign*15.74,-fy),xy(sign*15.74,fy))
        fence(xy(-15.74,sign*fy),xy(13.95,sign*fy))

court(188.88,10.2,0)
court(222.,8.07,1)
flush("09  |  南场 · 双篮球场与围网")
court(221.68,241.68,2)
court(239.48,241.68,3)
flush("10  |  北场 · 蓝场与训练场")

for x in (177.4,268.8):
    for y in (44.0,166.0):
        s=1 if x<cx else -1
        block(x,y,.397,.96,.96,.91,concrete)
        rod((x,y,.77),(x,y,18.7),.24,metal,12,.114)
        for z in (17.78,18.45,19.12):
            block(x,y,z,.119,4.2,.088,metal)
            for k in range(6):
                yy=y+(k-2.5)*.693
                block(x+s*.134,yy,z,.205,.59,.46,dark)
                block(x+s*.25,yy,z,.033,.52,.407,paint)
        for dy in (-1.37,0,1.37): block(x,y+dy,18.48,.102,.08,1.71,metal)
        rod((x,y,16.75),(x,y+1.37,17.78),.05,metal)
        rod((x,y,16.75),(x,y-1.37,17.78),.05,metal)
flush("11  |  田径场 · 投光灯")

# Whitewashed east perimeter with a rusty red plinth and coping.
wall=material('运动场 · 旧白墙','E3DCCB',.88,0,.81,.16)
coping=material('运动场 · 墙帽','844C40',.71,0,1.4,.19)
block(272.69,104.5,1.61,.31,146.,3.38,wall)
block(272.69,104.5,.153,.352,146.,.418,coping)
block(272.69,104.5,3.353,.421,146.08,.121,coping)
block(271.35,104.5,-.056,2.86,146.,.088,apron)
for i in range(19):
    y=35+7.72*i
    block(272.51,y,1.805,.061,.138,2.912,wall)
    if i%3==0:
        block(272.463,y,3.036,.23,.423,.163,dark)
        block(272.427,y,2.969,.226,.37,.04,paint)
    if 7<=i<=10: continue
    block(271.59,y,.509,.42,2.08,.067,claret)
    for dy in (-.76,.76):
        for sign in (-1,1):
            rod((271.59+sign*.205,y+dy,.007),(271.59-sign*.179,y+dy,.477),.024,dark,6)
    rod((271.59,y-.84,.26),(271.59,y+.84,.26),.019,dark,6)
fence((174.12,50.31),(174.12,91.71),1.54,2.84)
fence((174.12,118.29),(174.12,159.69),1.54,2.84)
flush("12  |  田径场 · 白墙与墨绿护网")

# The school's own track is across Wenhua Road. Keep its collection separate
# from the neighbouring oval. Its rectangular pitch leaves red D-shaped ends.
group=bpy.data.collections.new("南区 · 运动场")
bpy.context.scene.collection.children.link(group)
east_center=(cx,cy)
cx,cy=77.,-130.
for src,name in ((lane_set,"02  |  南区 · 400 m 跑道与分道线"),
                 (pitch_set,"04  |  南区 · 中圈与边线"),
                 (goals_set,"05  |  南区 · 球门与白网")):
    ob=bpy.data.objects.new(name,src.data.copy())
    group.objects.link(ob)
    # Shift to a local origin on the school pitch, independent of the eastern field.
    offset=Vector((east_center[0],east_center[1],0))
    for vertex in ob.data.vertices:
        vertex.co-=offset
    ob.location=(cx,cy,-.008 if src==pitch_set else (-.002 if src==lane_set else 0.))
    ob.data.update()

slab(68.38,cy,-.047,114.54,181.66,pink)
slab(75.67,cy,-.017,98.44,180.7,oxide)
course(47.42,-.009,apron)
slab(cx-41.15,cy,.001,11.7,128.5,apron)
course(46.82,.002,track,36.43)
course(47.14,.004,concrete,46.85)
course(36.49,.006,apron)
for s in (-1,1):
    for i in range(13):
        slab(cx+s*46.986,cy-42+i*7,.006,.28,.024,dark)
    slab(cx+s*34.24,cy,.021,.19,109.12,concrete)
    slab(cx,cy+s*54.52,.021,68.3,.15,concrete)
flush("01  |  南区 · 砖红跑道与两端半圆区")

for i in range(22):
    slab(cx,cy+(i-10.5)*4.95,.023,68.31,4.95,turf[(0,1,2,1)[i%4]])
flush("03  |  南区 · 磨损人工草坪")

# The school grandstand is open except for the centre dais.
from pathlib import Path
def part(name):
    path=Path(__file__).with_name(name+'.py')
    exec(compile(path.read_text('utf8'),str(path),'exec'),globals())
oldgroup=group
part('grandstand')
group=oldgroup
part('athletics')
group=oldgroup
part('perimeter')
group=oldgroup
# White perimeter and benches as seen from the worn playing surface.
block(125.,cy,1.566,.32,178.,3.274,wall)
block(125.,cy,.154,.361,178.,.411,coping)
block(125.,cy,3.25,.415,178.05,.105,coping)
for i in range(25):
    y=cy-87+7.25*i
    block(124.818,y,1.779,.058,.121,2.837,wall)
    if i%4==1:
        block(124.738,y,2.971,.205,.372,.143,dark)
        block(124.721,y,2.906,.207,.338,.041,paint)
    block(124.17,y,.491,.395,2.11,.058,claret)
    for dy in (-.74,.74):
        for s in (-1,1):
            rod((124.17+s*.213,y+dy,-.02),(124.17-s*.175,y+dy,.464),.026,dark,6)
    rod((124.17,y-.835,.247),(124.17,y+.835,.247),.019,dark,6)
flush("08  |  南区 · 白墙与场边座椅")
