"""Insert the detailed room into the existing south wing and open the adjoining hall."""
import bpy, bmesh
from kit import Mesh, mat, rgb, Graph, finish_surface,pane
from random import Random
from math import pi,sin,cos
from mathutils import Vector

BASE=Vector((27.75,91.9,11.08))

def islands(bm):
    for v in bm.verts:
        if v.tag:continue
        vs=[v];v.tag=True
        for u in vs:
            for e in u.link_edges:
                w=e.other_vert(u)
                if not w.tag:w.tag=True;vs.append(w)
        a,b=[Vector(map(f,zip(*(w.co for w in vs)))) for f in (min,max)]
        yield vs,a,b

def integrate(col):
    s=bpy.context.scene
    # All replacement parts use the actual floor height and original two window bays.
    trim=Mesh()
    for name in ('教室 · 纵深与晚自习灯光','教室 · 窗后布帘','南立面 · 双轨窗与密封条','南立面 · 窗洞与侧墙',
                 '主楼 · 象牙色墙面与绛红水平线','东翼 · 六层窗格、窗帘与空调外机','外机 · 护圈与通风条'):
        ob=s.objects[name];me=ob.data
        bm=bmesh.new();bm.from_mesh(me)
        gone=[];moves=0
        if name.startswith('教室'):
            # Only this bay, with its own rear wall, furniture and lintels.
            gone=[v for v in bm.verts if 27.69<v.co.x<37.30 and 11.017<v.co.z<14.353 and 91.2<v.co.y<99.75]
        else:
            for vs,a,b in islands(bm):
                x,y,z=(a+b)*.5
                if name.startswith('主楼') and b.x-a.x>130 and b.z-a.z>22:
                    # Reserve the hall and a shallow space for borrowed light.
                    for v in vs:
                        if v.co.y<100:v.co.y=104.60
                    moves+=1
                elif name.endswith('窗洞与侧墙') and 92.5<y<92.8 and b.x-a.x>130 and b.z-a.z<.03:
                    # Keep this façade scoring only on the stepped-back bays.
                    gone.extend(vs)
                    m=me.materials[vs[0].link_faces[0].material_index]
                    for sign in (-1,1):
                        for xl,xr in ((18.9,27.6),(37.4,47.),(56.4,60.)):
                            trim.box(m,sign*(xl+xr)*.5-BASE.x,92.598-BASE.y,z-BASE.z,xr-xl,.026,b.z-a.z)
                elif name.endswith('密封条') and 28<x<37 and 11.04<z<14.34 and y>91.97:
                    gone.extend(vs)
                elif name.startswith(('东翼','外机')) and 27.05<x<28.23 and 91.975<y<92.63 and a.x>26.93 and b.x<28.3 and b.z>10.52 and a.z<14.9:
                    # Shift the adjacent exterior condenser back to its own recess.
                    for v in vs:v.co.x-=.63
                    moves+=1
        if name.startswith('主楼'):assert moves==1
        if name.startswith('教室'):assert len(gone)>50
        if gone:bmesh.ops.delete(bm,geom=gone,context='VERTS')
        bm.to_mesh(me);bm.free();me.update()
        print('Bay',name,len(gone),moves,flush=True)
    trim.finish('主楼 · 退台横缝收边',col)
    # Vary the response of the 16 south panes, keeping their original tracks.
    me=s.objects['南立面 · 双轨窗与密封条'].data
    slots=[m.name.startswith('南窗 · 透景') for m in me.materials]
    first=len(slots)
    for i in range(2):
        m=pane('教室南窗 · 薄玻璃 '+str(i),'f5fafa',.046+.01*i,.041+.013*i)
        me.materials.append(m)
    count=0
    for f in me.polygons:
        x,y,z=f.center
        if slots[f.material_index] and 28<x<37 and 11.04<z<14.34:
            f.material_index=first+count%2
            count+=1
    assert count==16,count
    # Replace only the cut part of the back block in world space.
    b=Mesh()
    m=bpy.data.materials['教学楼 · 暖白面砖']
    for x1,x2,z1,z2 in [(-67,67,-.18,11.015),(-67,67,14.35,22.78),
                         (-67,24.62,11.015,14.35),(41.32,67,11.015,14.35)]:
        b.box(m,(x1+x2)/2-BASE.x,102.175-BASE.y,(z1+z2)/2-BASE.z,x2-x1,4.85,z2-z1)
    b.finish('四层 · 原北侧墙芯收口',col)

def paint(label,clr,hi,loss):
    m=finish_surface(label,clr,hi,3.7,.56 if loss else .8,.0014)
    g=Graph(m)
    p=g.noise(19,4,-1770,-605)
    broad=g.noise(2.6,3,-1780,-974)
    field=g.calc(p,g.calc(broad,.6,'MULTIPLY',-1440,-991),'ADD',-1180,-710)
    k=g.span(field,1.105 if loss else 1.211,1.136 if loss else 1.27,0,1,-806,-701)
    base=g.source('Base Color')
    g.assign(Base_Color=g.mix(base,rgb('c8c0a6' if loss else 'b0aa9e'),k,-308,-409),
             Normal=g.bump(k,-.0017,.75,-249,-755,g.source('Normal')))
    return m

def apply(col):
    integrate(col)
    rng=Random(927)
    wall=paint('内墙 · 石灰与滚涂纹','d5d5d4','e1e2e1',False)
    green=paint('内墙 · 旧绿漆','175c49','347656',True)
    dark=mat('墙脚 · 灰褐','524f44')
    b=Mesh()
    # Original floor level and soffit outside the beam.
    b.box(wall,4.75,3.8,3.30,9.57,7.63,.08)
    for x in (-.016,9.516):
        b.box(wall,x,3.8,2.26,.032,7.64,2.0)
        b.box(green,x,3.8,.63,.033,7.64,1.26)
        b.box(dark,x+(.013 if x<0 else -.013),3.8,.043,.019,7.64,.086)
    b.box(green,4.75,-.016,.513,9.5,.034,1.026)
    b.box(dark,4.75,.001,.043,9.5,.015,.086)
    for left,right in ((0,1.45),(4.58,5.4),(8.53,9.5)):
        b.box(green,(left+right)/2,-.014,1.14,right-left,.032,.25)
        b.box(wall,(left+right)/2,-.014,2.26,right-left,.032,2.0)
    b.box(wall,4.75,-.01,3.224,9.5,.03,.074)
    # Original façade's two transoms and granite reveals.
    marble=finish_surface('窗台 · 褐色石英石','423c37','bfa997',112,.27,.00045)
    gr=mat('窗框 · 电泳铝','9d968e',.32,.57)
    strip=mat('窗框 · 橡胶条','302d2a',.69)
    for xc in (3.015,6.965):
        b.box(marble,xc,-.081,1.016,3.30,.388,.055)
        b.box(wall,xc,-.131,2.626,3.16,.307,.116)
        for j in (-1,1):
            b.box(wall,xc+1.570*j,-.116,2.08,.043,.253,2.11)
        for j in range(36):
            x=xc-1.509+.086*j
            b.bar(gr,(x,-.496,1.06),(x,-.496,2.59),.00165,5)
        for h in (1.061,2.586):
            b.box(gr,xc,-.498,h,3.165,.024,.02)
        for j in (-1,1):
            b.box(gr,xc+1.565*j,-.425,1.821,.018,.176,1.56)
    b.finish('1405 · 侧墙、抹灰层、绿漆与窗套',col,.0028)
    # Porcelain tiles. Shallow bevels and rough specular highlights.
    b=Mesh()
    grout=mat('教室 · 灰色嵌缝','7e796c',.81)
    tiles=[finish_surface('教室 · 老瓷砖 '+str(i),v,'c9c3b3',9,.289+.015*i,.00066) for i,v in enumerate(('a7a397','b9b6a7','b0aea1','b8b4a6'))]
    b.box(grout,4.75,3.8,-.028,9.52,7.62,.045)
    for i in range(16):
        for j in range(13):
            x,y=i*.6,j*.6;w=min(.6,9.5-x);d=min(.6,7.6-y)
            b.box(rng.choice(tiles),x+w*.5,y+d*.5,-.008,w-.0024,d-.0024,.016)
    b.finish('1405 · 方砖与磨损灰缝',col,.001)
    # Cast iron, unions and two supply lines.
    b=Mesh()
    enamel=finish_surface('暖气片 · 泛黄搪瓷','ada89a','eee6d3',29,.36,.001,.16)
    for h in (.18,.64):b.bar(gr,(-.02,.066,h),(9.52,.066,h),.018,12)
    for xc in (3.015,6.965):
        for k in range(23):
            x=xc+(k-11)*.073
            for y in (.099,.162):
                b.box(enamel,x,y,.415,.049,.039,.529)
            for h in (.174,.651):
                b.box(enamel,x,.133,h,.059,.118,.063)
                b.bar(gr,(x-.037,.133,h),(x+.037,.133,h),.018)
        for h in (.174,.651):
            b.bar(enamel,(xc-.997,.133,h),(xc+.988,.133,h),.018,10)
            for j in (-1,1):
                b.bar(gr,(xc+j*.969,.135,h),(xc+j*.969,.026,h),.021,10)
                b.bar(gr,(xc+j*.862,.133,h),(xc+j*.937,.133,h),.033,6)
    b.finish('1405 · 暖气片与活接管件',col,.005)
    curtain(col)

def curtain(col):
    cloth=finish_surface('窗帘 · 烟蓝棉布','707689','9699a8',27,.86,.0027)
    cloth.node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value=.34
    hem=mat('窗帘 · 折边','616575',.83)
    cord=mat('系绳 · 细棉','9f988a')
    metal=mat('窗帘 · 氧化铝双轨','aaa9a3',.38,.34)
    b=Mesh();fold=Mesh()
    b.bar(metal,(.25,.203,3.107),(9.24,.203,3.107),.014,12)
    for x in (.35,2.2,4.43,5.41,7.42,9.15):
        b.bar(metal,(x,.203,3.107),(x,.203,3.26),.009)
        b.box(metal,x,.203,3.24,.06,.058,.023)
    for idx,(x,side,w) in enumerate(((1.06,1,.56),(4.99,-1,.73),(5.00,1,.73),(8.99,-1,.68))):
        verts=[];fs=[];N=78;M=42
        def pt(u,v):
            tie=1-(1-abs(v-.77))**6
            width=.187+tie*(w-.187)*(.63+.37*(1-v))
            x1=x+side*(u*width+.06*v+.042*sin(pi*v*2))
            wave=sin(12*pi*u+.37*sin(6*v+u*13))+.23*sin(24*pi*u+.22*v)
            y=.195+(.019+.032*tie)*wave+.019*sin(v*9+idx)
            z=3.085-v*(2.03+.018*sin(u*19+idx))
            return (x1,y,z)
        for i in range(N+1):
            for j in range(M+1):
                verts.append(pt(i/N,j/M))
                if i and j:
                    k=i*(M+1)+j
                    fs.append((k-M-2,k-1,k,k-M-1))
        fold.add(cloth,verts,fs,True)
        for u in (0,1):
            for j in range(M):b.bar(hem,pt(u,j/M),pt(u,(j+1)/M),.003,5)
        for i in range(7):
            p=pt(i/6,0);b.bar(metal,p,(p[0],.203,3.114),.006)
        a=pt(.5,.77)
        for j in range(32):
            def p(t):return (a[0]+.113*cos(t),a[1]+.054*sin(t),a[2]+.009*cos(t))
            b.bar(cord,p(j*pi/16),p((j+1)*pi/16),.006)
        for j in (-1,1):
            b.bar(cord,(a[0],a[1]+.051,a[2]),(a[0]+j*.028,a[1]+.094,a[2]-.19+.035*j),.004)
    fold.finish('1405 · 窗帘细褶',col)
    b.finish('1405 · 窗帘挂轨、包边与系带',col)
