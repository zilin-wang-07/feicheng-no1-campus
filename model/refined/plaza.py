"""Forecourt, parking and ground details. Units are metres."""
import bpy
from random import Random
from math import sin,cos,tau,hypot
from mathutils import Vector
from detail_utils import Mesh,Graph,mat,group,rgb

def pave(m):
    # One connected water table across all slabs. A second, pore-scale
    # roughness term vanishes where water actually covers the granite.
    g=Graph(m)
    g.place(2030,485)
    old=g.source('Base Color')
    wet=g.noise(.234,5,-1810,1330,label='连续水面')
    moisture=g.span(wet,.295,.56,.57,1.045,-1510,1350,'石材吸水')
    basin=g.node('VectorMath',-1800,670,'东侧花池前缓坡')
    basin.operation='DISTANCE'
    g.put(basin.inputs[0],g.pos);basin.inputs[1].default_value=(15.07,40.77,0)
    trough=g.span(basin.outputs['Value'],.8,3.7,.21,0,-1500,670)
    level=g.calc(wet,trough,'SUBTRACT',-1300,1250)
    film=g.span(level,.435,.512,1,0,-1050,1030,'薄水层边界')
    grit=g.noise(94,3,-1510,1770,label='石英与云母')
    tooth=g.span(grit,.27,.71,.66,1.23,-1200,1750)
    damp=g.mix(old,moisture,1,1130,850,'MULTIPLY')
    base=g.mix(damp,tooth,.79,1340,850,'MULTIPLY')
    # The stone inset at the flag is circular, independent of slab joints.
    r=g.node('VectorMath',-1810,2160,'旗台嵌石')
    r.operation='DISTANCE'
    g.put(r.inputs[0],g.pos);r.inputs[1].default_value=(0,65,0)
    disc=g.span(r.outputs['Value'],4.61,4.64,1.,0.,-1440,2240)
    rim=g.span(r.outputs['Value'],4.40,4.43,0.,1.,-1220,2240)
    pigment=g.mix((.459,.349,.32,1),(.299,.274,.26,1),rim,-980,2240)
    base=g.mix(base,pigment,disc,1590,862,'MULTIPLY','旗台石材换色')
    rough=g.span(grit,.26,.75,.28,.59,-938,1609)
    clear=g.mix(rough,.078,film,1300,575)
    rel=g.span(film,0,1,.51,.018,1110,-1670)
    large=g.bump(g.noise(.78,4,-1135,1260),.0042,.39,1260,-1360)
    grain=g.bump(grit,.00136,rel,1510,-1430,large)
    coat=g.span(film,0,1,.045,.97,1350,319)
    g.assign(Base_Color=base,Normal=grain,Coat_Normal=large,
             Roughness=clear,Coat_Weight=coat,Coat_Roughness=.068,Coat_IOR=1.333,IOR=1.49)


def ground(layer):
    rng=Random(862)
    obj=bpy.data.objects['花岗岩广场 · 分缝及雨水']
    mesh=obj.data
    assert obj.location.length<.001
    granite=[bpy.data.materials['雨庭 · 石板 %02d'%i] for i in range(10)]
    for m in granite:pave(m)
    # Keep the existing granite bonds and replace the top 3 mm by a bevel
    # and a broken-edged joint. Four vertices of each top remain coplanar.
    tiles=Mesh()
    grout=mat('庭院 · 潮湿填缝砂','534d48',.85)
    tiles.box(grout,0,42.4,-.005,61.18,84.8,.003)
    tiles.box(grout,0,-3.2,-.005,39.55,6.393,.003)
    stone_slots=[i for i,m in enumerate(mesh.materials) if m in granite]
    count=0
    for f in mesh.polygons:
        if f.material_index not in stone_slots or f.normal.z<.99:continue
        x,y,z=f.center
        if abs(z)>.001:continue
        material=mesh.materials[f.material_index]
        # Gray side lanes and the pale apron in front of the classroom steps.
        if (22.5<=abs(x)<30.6 and 20<y<71) or (y>74 and abs(x)<21):
            material=granite[rng.choice([0,1,1,2,3,4] if y>74 else [1,1,2,2,0])]
        if 24<abs(x)<30.6 and 20<y<71 and abs(x)>28:
            material=granite[7]
        if y<0:material=granite[rng.choice([1,1,2,3,0])]
        for vi in f.vertices:
            mesh.vertices[vi].co.z=-.00382
        h=rng.uniform(-.00052,.00044)
        edge=rng.uniform(.0021,.0039)
        vs=[]
        for w,d,z1 in ((.447,.397,-.00384),(.447-edge,.397-edge,h)):
            vs.extend((x+a*w,y+b*d,z1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)))
        tiles.add(material,vs,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        count+=1
    assert count>6800,count
    mesh.update()
    tiles.finish('前庭 · 斜磨石板面与深灰砂缝',layer)
    # Keep parking lines clear of the three vehicles. The original marks
    # were spaced at 1.03 m, through both tracks of each car.
    park=bpy.data.objects['车位与减速带'].data
    for f in park.polygons:
        if park.materials[f.material_index].name=='漆白标线':
            for idx in f.vertices:park.vertices[idx].co.z=-.06
    park.update()
    stripe=mat('东院 · 停车线','d6d3c2',.67)
    rose=mat('长廊 · 旧红线','ba6d78',.69)
    slabline=mat('侧院 · 嵌条','655f59',.82)
    iron=mat('庭院 · 球墨铸铁','40413e',.59,.41)
    edge=mat('庭院 · 磨耗亮边','8b8983',.38,.57)
    crevice=mat('庭院 · 沟底','1b1a19',.92)
    curb=mat('庭院 · 路缘石','999186',.71)
    for material in [stripe,rose,bpy.data.materials['引导线']]:
        g=Graph(material)
        g.place(980,160)
        co=g.noise(33,5,-1100,715)
        g.assign(Base_Color=g.mix(g.source('Base Color'),rgb('7e7870'),
                 g.span(co,.48,.59,.02,.92,-600,720),390,650),Roughness=.625)
    # Dark tree pits in both side lanes; paired measures for the east court.
    paving=Mesh()
    for x in [33.52,36.55,40.53,43.56,46.59]:
        paving.box(stripe,x,22,-.004,.09,5.27,.0019)
    paving.box(stripe,40.05,24.60,-.004,13.17,.091,.0019)
    for j in range(20):
        paving.box(slabline,30.82+.97*j,27,-.0057,.008,55.9,.0005)
    for j in range(62):
        paving.box(slabline,40,.9*j, -.0057,18.65,.009,.0005)
    for y in (23.7,29.9,36.1,42.3,48.5):
        paving.box(rose,-26.41,y,.00117,3.11,.071,.001)
    paving.box(rose,-27.93,36.1,.0012,.063,24.75,.001)
    # Broken kerbstone joints and drainage grilles below the bridge.
    for side in (1,-1):
        y=-6.557 if side>0 else -21.542
        for i in range(-55,61):
            x=1.04*i
            if side>0 and abs(x)<20:continue
            paving.box(curb,x,y,-.049,1.029,.212,.093)
        for x in (-49.7,-24.3,-13.5,12.8,23.4,34.4,52.4):
            yy=y-.35*side
            paving.box(iron,x,yy,-.074,.822,.454,.008)
            paving.box(crevice,x,yy,-.069,.763,.398,.006)
            for j in range(15):
                paving.box(iron,x+(j-7)*.052,yy,-.064,.022,.42,.014)
            for dy in (-.21,0,.21):
                paving.box(edge,x,yy+dy,-.065,.81,.019,.017)
    for s in (-1,1):
        for y in (20.6,41.8,64.5):
            x=s*21.14
            paving.bar(iron,(x,y,-.005),(x,y,.0022),.393,48)
            paving.bar(edge,(x,y,.002),(x,y,.004),.354,48)
            paving.bar(iron,(x,y,.004),(x,y,.006),.345,48)
            for j in range(-5,6):
                for k in range(-5,6):
                    if j*j+k*k>27:continue
                    paving.box(edge,x+j*.057,y+k*.057,.007,.037,.009,.004,(-1)**(j+k)*.78)
    paving.finish('雨后 · 车位、收水口、路缘及检查井',layer,.0012)


def roadside(layer):
    m=bpy.data.materials['雨浥 · 柏油']
    g=Graph(m);g.place(2120,300)
    lanes=g.scale(g.pos,(.052,1.93,.05),-1790,1040)
    streak=g.noise(1.5,4,-1450,1150,lanes,'行车磨耗')
    patch=g.noise(.32,5,-1190,1000,label='低处积水')
    sand=g.noise(168,2,-790,790,label='碎石颗粒')
    wet=g.span(patch,.37,.6,.81,0,-440,850)
    lane_color=g.span(streak,.26,.75,.606,1.23,980,720)
    tint=g.mix(g.source('Base Color'),lane_color,.88,1190,716,'MULTIPLY')
    tint=g.mix(tint,g.span(sand,.22,.72,.39,1.73,930,485),.8,1430,642,'MULTIPLY')
    tint=g.mix(tint,.485,wet,1630,754,'MULTIPLY')
    rough=g.mix(g.span(streak,.33,.64,.39,.68,890,880),.109,wet,1730,359)
    g.assign(Base_Color=tint,Roughness=rough,Coat_Weight=wet,Coat_Roughness=.131,Coat_IOR=1.333)
    # Segmented road repair joints, fine cracks, some aggregate at the gutter.
    tar=mat('文化路 · 补缝沥青','29282a',.48)
    soil=mat('文化路 · 湿泥灰','605951',.8)
    t=Mesh()
    rand=Random(716)
    for xx,yy in ((6,-10.2),(-6,-13.3),(18,-19.4),(21,-7.3),(37,-15.3),(-21,-20)):
        for j in range(4):
            x,y=xx,yy
            a=rand.uniform(0,tau)
            for k in range(rand.randrange(7,24)):
                a+=rand.uniform(-.55,.55)
                d=rand.uniform(.06,.24)
                dx,dy=cos(a)*d,sin(a)*d
                if not -21.31<y+dy<-6.73:break
                t.box(tar,x+dx/2,y+dy/2,-.074,d+.011,rand.uniform(.006,.022),.002,a)
                x+=dx;y+=dy
    for y0,s in ((-6.74,-1),(-21.37,1)):
        for j in range(1050):
            x=rand.uniform(-49,52);y=y0+s*rand.expovariate(6)
            r=rand.uniform(.004,.024)
            t.bar(rand.choice((soil,tar)),(x,y,-.075),(x,y,-.074+.39*r),r,5,.46*r)
    t.finish('文化路 · 补缝与边沟砂砾',layer)


def apply():
    layer=group('前庭与文化路')
    ground(layer)
    roadside(layer)
