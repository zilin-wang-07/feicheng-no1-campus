"""Local classroom fittings. Distances are metres, +X towards the rear."""
from math import cos, sin, pi, tau, hypot
from random import Random

from kit import Mesh, mat, rgb, text


def finish(name, base, worn, scale, rough=.73):
    """Aligned fibres for veneer or fine, interrupted board-rubber strokes."""
    m = mat('教学 · '+name,base,rough)
    tree = m.node_tree
    def node(kind,x,y):
        a=tree.nodes.new('ShaderNode'+kind)
        a.location=(x,y)
        return a
    link=tree.links.new
    co=node('TexCoord',-1300,120)
    stretch=node('VectorMath',-1090,120)
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=scale
    link(co.outputs['Object'],stretch.inputs[0])
    noise=node('TexNoise',-845,120)
    noise.inputs['Scale'].default_value=1
    noise.inputs['Detail'].default_value=6
    noise.inputs['Roughness'].default_value=.68
    noise.inputs['Distortion'].default_value=.37
    link(stretch.outputs[0],noise.inputs['Vector'])
    ramp=node('ValToRGB',-590,120)
    ramp.color_ramp.elements[0].position=.33
    ramp.color_ramp.elements[0].color=rgb(base)
    ramp.color_ramp.elements[1].position=.73
    ramp.color_ramp.elements[1].color=rgb(worn)
    link(noise.outputs['Fac'],ramp.inputs[0])
    bump=node('Bump',-374,-205)
    bump.inputs['Distance'].default_value=.0008
    bump.inputs['Strength'].default_value=.26
    link(noise.outputs['Fac'],bump.inputs['Height'])
    bs=tree.nodes['Principled BSDF']
    link(ramp.outputs[0],bs.inputs['Base Color'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return m


def apply(col):
    rng=Random(930927)
    def pigment(name,code,rough=.63,metal=0,emit=0):
        m=mat('教学 · '+name,code,rough,metal)
        if emit:
            p=m.node_tree.nodes['Principled BSDF']
            p.inputs['Emission Color'].default_value=rgb(code)
            p.inputs['Emission Strength'].default_value=emit
        return m
    slate=finish('板面擦痕','233735','50605a',(2,4.3,12.5))
    back=finish('板报绿漆','192f31','39504c',(2,7,11))
    dust=finish('粉笔余灰','394e49','657069',(5,30,48))
    faint=finish('浅擦痕','263e39','54635c',(5,32,58))
    wood=finish('讲台榉木','a66732','dd9d56',(16,1.5,62),.41)
    walnut=finish('红褐木框','572c21','8b4e3e',(35,2,43),.36)
    graphite=pigment('屏幕外壳','25292e',.31,.28)
    black=pigment('镜头','10161e',.14,.57)
    satin=pigment('阳极铝','9a9e99',.32,.65)
    gold=pigment('细金边','bca15e',.35,.47)
    cable=pigment('线槽','dcdbcf')
    cloth=finish('织物网罩','2f2323','463836',(64,166,204))
    paper=pigment('卷纸','f3f0e6')
    white=finish('白粉笔','c8d3c4','fffced',(10,91,98))
    yellow=finish('黄粉笔','d9a553','fff2a3',(10,83,91))
    blue=finish('蓝粉笔','6ab3c6','c4eff9',(10,93,101))
    rose=finish('红粉笔','d67a75','f6b9a8',(10,91,102))
    leaf=finish('绿粉笔','68a27f','b2d9a2',(10,88,91))
    ink=pigment('投影字','172536',.86)
    accent=pigment('投影墨蓝','25537b',.75,emit=.27)
    vermilion=pigment('投影朱红','ad4130',.72,emit=.33)
    display=pigment('液晶背光','c6d9ed',.54,emit=.695)
    # All strokes have a small physical width. Separate planes for the screen
    # and rear board keep each design editable without sharing a texture atlas.
    def path(mesh,m,x,points,width=.004,jitter=0):
        pts=[]
        for a,b in zip(points,points[1:]):
            n=max(1,int(hypot(b[0]-a[0],b[1]-a[1])/.019)) if jitter else 1
            for j in range(n):
                pts.append(tuple(u+(v-u)*j/n+rng.uniform(-jitter,jitter) for u,v in zip(a,b)))
        pts.append(points[-1])
        verts=[]
        for i,(y,z) in enumerate(pts):
            p,q=pts[max(i-1,0)],pts[min(i+1,len(pts)-1)]
            dy,dz=q[0]-p[0],q[1]-p[1]
            h=.5*width/max(1e-8,hypot(dy,dz))
            if jitter:
                h*=rng.uniform(.71,1.22)
            for side in (-1,1):
                verts.append((x,y-side*dz*h,z+side*dy*h))
        fs=[(i,i+2,i+3,i+1) for i in range(0,len(verts)-2,2)]
        mesh.add(m,verts,fs if x<5 else [p[::-1] for p in fs])

    def ellipse(y,z,w,h,n=56):
        return [(y+w*cos(tau*i/n),z+h*sin(tau*i/n)) for i in range(n+1)]

    front=Mesh()
    b=front.box
    cy=3.8
    b(graphite,.029,cy,1.645,.058,5.24,1.37)
    for sign in (-1,1):
        side=cy+sign*1.873
        b(slate,.067,side,1.645,.026,1.448,1.306)
        for yy in (cy+sign*1.131,cy+sign*2.609):
            b(satin,.074,yy,1.645,.053,.021,1.37)
        for z in (.98,2.31):
            b(satin,.078,side,z,.055,1.486,.023)
        b(satin,.118,side,.968,.163,1.485,.012)
        b(satin,.196,side,.976,.01,1.487,.024)
        b(black,.138,side,.975,.028,1.45,.003)
    b(graphite,.094,cy,1.645,.082,2.291,1.367)
    b(black,.137,cy,1.658,.007,2.183,1.242)
    b(display,.141,cy,1.658,.003,2.108,1.186)
    for i in range(7):
        b(satin,.136,cy+.763+i*.043,1.018,.005,.025,.008)
    for y in (2.76,4.84):
        for j in range(19):
            b(black,.136,y,1.17+j*.053,.003,.041,.003)
    b(graphite,.079,cy,2.351,.065,.224,.058)
    for j in (-1,1):
        front.bar(graphite,(.046,cy+j*.111,2.351),(.111,cy+j*.111,2.351),.029,20)
    front.bar(satin,(.111,cy,2.351),(.117,cy,2.351),.021,24)
    front.bar(black,(.117,cy,2.351),(.12,cy,2.351),.017,24)
    front.bar(accent,(.119,cy-.005,2.357),(.121,cy-.005,2.357),.005,10)
    for sign in (-1,1):
        for i,m in enumerate((white,yellow,rose,white)):
            y=cy+sign*(1.37+i*.15)
            front.bar(m,(.149,y,.981),(.15+rng.uniform(-.025,.021),y+.066,.981),.006,10)
    b(graphite,.143,5.94,.986,.066,.142,.021)
    b(wood,.143,5.94,1.008,.07,.145,.024)
    front.finish('前墙 · 推拉绿板、托槽、粉笔与交互屏',col,.001)

    # The chalk and digital diagrams both use the same circle and tangent.
    # A=(3,4), radius=5, the tangent 3x + 4y = 25 is orthogonal to OA.
    drawing=Mesh()
    def label(s,y,z,w,h,m=white,x=.0818,style='kai'):
        text(col,s,(x,y,z),'+X',w,h,m,style=style)
    for y in (1.93,5.68):
        for j in range(63):
            u=y+rng.uniform(-.47,.47)
            v=rng.uniform(1.155,2.125)
            radius=rng.uniform(.063,.145)
            a=rng.uniform(0,tau)
            ps=[(u+radius*cos(a+i*.117),v+.89*radius*sin(a+i*.117)) for i in range(16)]
            path(drawing,rng.choice((dust,faint,faint)),.0801+j*.000009,ps,rng.uniform(.002,.017),.0008)

    def diagram(x,y,z,r,digital):
        line=ink if digital else white
        bright=vermilion if digital else yellow
        weight=.0067 if digital else .0064
        def plot(m,points,w=1,dx=0):
            path(drawing,m,x+dx,[(y+a*r,z+b*r) for a,b in points],
                 weight*w,0 if digital else .00154)
        plot(line,ellipse(0,0,1,1,90))
        plot(line,[(-1.23,0),(1.37,0),(1.26,.047),(1.37,0),(1.26,-.047)],.74)
        plot(line,[(0,-1.12),(0,1.28),(-.044,1.17),(0,1.28),(.044,1.17)],.74)
        plot(line,[(0,0),(.6,.8)])
        plot(bright,[(-.012,1.259),(1.31,.2675)],1.15,.00024)
        plot(bright,[(.54,.72),(.62,.66),(.68,.74)],.82,.00024)
        for j in range(8):
            plot(line,[(.6,.1*j),(.6,.1*j+.046)],.59)
        for v,a,b in (('x',1.4,-.12),('y',-.14,1.22),('O',-.14,-.13),('A',.71,.93)):
            label(v,y+a*r,z+b*r,r*.106,r*.14,line,x+.0008,'song')
    diagram(.0811,1.89,1.617,.383,False)
    label('圆的切线',1.89,2.191,.52,.093)
    label('OA  ⊥  l',1.89,1.095,.338,.079,yellow,style='song')
    label('解',5.182,2.124,.081,.082,yellow)
    label('设切线为 l',5.685,2.121,.697,.076)
    label('k = - 3 / 4',5.645,1.917,.582,.076,style='song')
    label('y - 4 = - 3 (x - 3) / 4',5.661,1.684,1.107,.078,style='song')
    label('3x + 4y = 25',5.67,1.398,.838,.094,yellow,style='song')
    path(drawing,yellow,.0811,[(5.19,1.307),(5.63,1.300),(6.152,1.315)],.004,.001)
    label('直线与圆的位置关系',3.332,2.109,.919,.070,accent,.1438,'hei')
    label('课堂练习',4.586,2.108,.321,.053,accent,.1438,'hei')
    path(drawing,accent,.1429,[(2.87,2.026),(4.74,2.026)],.004)
    # The Windows FangSong font does not include U+00B2. Place ordinary 2s
    # explicitly at the superscript height so no missing-glyph box appears.
    for y in (2.906,3.040):
        label('x' if y<3 else 'y',y,1.775,.031,.034 if y<3 else .043,ink,.1438,'song')
        label('2',y+.026,1.801,.017,.024,ink,.1438,'song')
    label('+',2.98,1.779,.032,.032,ink,.1438,'song')
    label('= 25，点 A (3, 4) 在圆上。',3.527,1.775,.836,.05,ink,.1438,'hei')
    for s,w,z in [('已知圆 O 的方程为',.606,1.904),
                  ('（1）求直线 OA 的斜率。',.818,1.55),
                  ('（2）求圆在点 A 处的切线方程。',1.051,1.415)]:
        label(s,2.889+w*.5,z,w,.053,ink,.1438,'hei')
    label('思考   如何用点到直线的距离检验结果？',3.445,1.2,1.119,.041,accent,.1438,'hei')
    diagram(.1431,4.378,1.546,.27,True)
    drawing.finish('圆与切线 · 投影图和粉笔手绘线',col)

    aux=Mesh()
    b=aux.box
    for yy in (6.684,6.969):
        b(walnut,.088,yy,2.775,.176,.271,.237)
        b(cloth,.178,yy,2.777,.012,.25,.216)
        b(gold,.185,yy+.085,2.696,.003,.03,.007)
    b(cable,.022,6.478,2.791,.044,.058,.918)
    b(cable,.024,4.361,3.197,.048,5.645,.062)
    b(cable,.039,7.22,2.472,.078,.084,.125)
    for start in (6.738,7.005):
        ps=[(.055,start+(7.22-start)*j/27,2.68-.222*j/27-.175*sin(pi*j/27)) for j in range(28)]
        for a,p in zip(ps,ps[1:]):
            aux.bar(graphite,a,p,.005,7)
    for center in (2.249,5.345):
        b(gold,.013,center,2.663,.024,2.074,.615)
        b(paper,.027,center,2.663,.005,2.051,.591)
        for j in range(5):
            b(leaf,.031,center-.948+j*.018,2.903-j*.02,.002,.024,.046,.01)
    aux.finish('前墙 · 两只挂箱及布线',col,.002)

    sheets=Mesh()
    for i,center in enumerate((2.249,5.345)):
        for j in range(3):
            vs=[]
            faces=[]
            for k in range(31):
                u=k/30
                for p in range(19):
                    v=p/18
                    curl=max(0,(1-u)-v/.32-.74) if j==0 else 0
                    x=.044+.004*j+.006*sin(15*u+v+j)+.018*v**5*(1+sin(9*u+i*3))+.33*curl
                    y=center-.983+j*.657+.67*u+.48*curl
                    z=2.966-.607*v+.008*sin(7*u+j+i)*v**3-.388*curl
                    vs.append((x,y,z))
                    n=len(vs)-1
                    if k and p:faces.append((n-20,n-19,n,n-1))
            sheets.add(paper,vs,faces,True)
            for u in (.128,.549):
                sheets.box(cable,.053+.004*j,center-.983+j*.657+u,2.955,.003,.044,.048)
    sheets.finish('前墙 · 挂图与六幅折角遮纸',col)

    lectern=Mesh()
    b=lectern.box
    b(graphite,.922,cy,.041,.473,1.333,.082)
    b(wood,.923,cy,.491,.493,1.382,.821)
    b(walnut,1.17,cy,.515,.021,1.306,.711)
    b(wood,1.185,cy,.515,.018,1.258,.664)
    for j in (-1,1):
        b(walnut,.921,cy+j*.682,.491,.51,.031,.807)
        b(wood,.91,cy+j*.731,.956,.563,.034,.096)
    b(walnut,.913,cy,.906,.581,1.487,.047)
    b(wood,.911,cy,.937,.591,1.506,.027)
    b(wood,1.18,cy,.973,.031,1.472,.072)
    for i in range(3):
        b(paper,.891,3.474,.961+.027*i,.281,.208,.023,.031*i)
        b((accent,rose,leaf)[i],.891,3.474,.975+.027*i,.286,.211,.005,.031*i)
    b(graphite,.872,4.133,.968,.223,.401,.035)
    for row in range(4):
        for key in range(12):
            b(satin,.824+row*.033,3.97+key*.029, .989,.024,.021,.009)
    lectern.finish('讲台 · 榉木柜与控制台',col,.003)

    # Rear wall is viewed from -X. Drawing coordinates u run towards -Y.
    rear=Mesh()
    b=rear.box
    center=4.12
    b(walnut,9.469,center,1.819,.062,4.4,1.238)
    b(back,9.433,center,1.819,.011,4.306,1.142)
    for sign in (-1,1):
        b(walnut,9.43,center+sign*2.18,1.819,.05,.04,1.237)
        b(walnut,9.43,center,1.819+sign*.596,.05,4.33,.045)
    b(walnut,9.408,center,1.21,.092,4.386,.024)
    b(walnut,9.482,1.32,1.784,.036,.601,.877)
    b(paper,9.458,1.32,1.784,.016,.562,.835)
    b(accent,9.447,1.32,2.089,.006,.522,.166)
    rear.finish('后墙 · 红木框黑板报和装裱画',col,.003)
    def title(body,y,z,w,h,m,x=9.425,style='kai'):
        text(col,body,(x,y,z),'-X',w,h,m,style=style)
    motto=pigment('标语朱漆','a53729',.39)
    for j,ch in enumerate('团结紧张严肃活泼'):
        y=center-(j-3.5)*.485-(.095 if j>=4 else -.095)
        text(col,ch,(9.491,y,2.757),'-X',.277,.271,motto,style='hei',depth=.018)
    title('学而时习之',1.32,2.086,.414,.071,paper,9.441)
    title('读书明理',1.32,1.484,.308,.069,accent,9.441)
    art=Mesh()
    def stroke(m,pts,w=.005,layer=0):
        path(art,m,9.426-layer*.00018,[(center-u,z) for u,z in pts],w,.00087)
    def star(u,z,r,m):
        stroke(m,[(u+r*(1 if i%2==0 else .32)*cos(i*pi/4),
                   z+r*(1 if i%2==0 else .32)*sin(i*pi/4)) for i in range(9)],.004,1)
    title('以 书 为 舟',4.12,2.125,1.561,.206,yellow)
    title('读万卷书，行万里路',4.12,1.884,1.211,.072,white)
    for j in range(75):
        u=rng.uniform(-2.055,2.055)
        z=rng.uniform(1.72,2.337)
        if abs(u)<.896 and z<2.267:
            continue
        star(u,z,rng.uniform(.01,.047),rng.choice((yellow,rose,blue,white)))
    # Pencil-like layers of a book, two sprays of leaves, and a pair of flower heads.
    for sign in (-1,1):
        for k in range(5):
            stroke(white if k<4 else blue,
                   [(sign*(.54+.024*k)*i/40,1.34+k*.021+.07*i/40+.063*sin(pi*i/40))
                    for i in range(41)],.006)
        stroke(white,[(0,1.42),(0,1.64),(sign*.147,1.693),(sign*.289,1.725),
                      (sign*.547,1.722),(sign*.635,1.499)],.008)
        for k in range(4):
            stroke(blue,[(sign*.073,1.499+k*.038),(sign*.233,1.547+k*.038),
                         (sign*.485,1.56+k*.038)],.004)
        for k in range(2):
            u=sign*(1.295+k*.431)
            z=(1.816 if sign<0 else 1.662)+k*.252
            r=.143-.032*k
            stroke(leaf,[(u-sign*.187,1.276),(u-sign*.047,1.466),(u,z-r*.48)],.009)
            for j in (-1,1):
                stroke(leaf,[(u-.061,1.429),(u+j*.17,1.521),(u+j*.276,1.524),
                             (u+j*.179,1.431),(u-.061,1.429)],.007)
            for j in range(14):
                a=j*tau/14
                pts=[]
                for t in range(19):
                    d=t*tau/18
                    l=r*(.96+.48*cos(d))
                    w=r*.192*sin(d)
                    pts.append((u+l*cos(a)-w*sin(a),z+l*sin(a)+w*cos(a)))
                stroke(yellow if k==0 else rose,pts,.009,2)
            stroke(white,ellipse(u,z,.546*r,.546*r),.006,3)
        # Chalk hills meeting the open book.
        stroke(blue,[(sign*(.65+.048*j),1.377+.045*sin(j*.346)+.019*cos(j*.63))
                     for j in range(31)],.006)
    for j in range(4):
        path(art,leaf if j<2 else accent,9.442-j*.0003,
             [(1.09+.011*k,1.619+.077*j+.047*sin(k*.133+j)) for k in range(43)],.007)
    art.finish('板报 · 星光、书页与花朵手绘线',col)
