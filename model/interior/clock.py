"""Corridor calendar clock and its supply. Local u points right on the dial."""
from math import sin, cos, pi
from random import Random
from mathutils import Vector
from kit import Mesh, Graph, mat, rgb, text, glow, finish_surface


def apply(col):
    def p(u,v,d):
        return (4.75-u,7.8+d,2.295+v)

    body,plate,wires = Mesh(),Mesh(),Mesh()
    alum = mat('虹泰 · 横向拉丝铝','bcbdc0',.39,.69)
    g=Graph(alum)
    co=g.scale(g.pos,(24,460,1670),-1810,270)
    grain=g.noise(1,2,-1500,260,co)
    g.assign(Base_Color=g.mix(rgb('919399'),rgb('ececea'),grain,-890,520),
             Normal=g.bump(grain,.0001,.24,-845,-25),
             Roughness=g.span(grain,.2,.8,.29,.51,-710,260))
    rim=mat('虹泰 · 边盖','81868a',.39,.42)
    black=mat('虹泰 · 丝印','101419',.34)
    steel=mat('虹泰 · 面板','c5c8c8',.32,.26)
    grey=mat('虹泰 · 灰底','54595c',.31,.25)
    white=mat('虹泰 · 白字','eaece7')
    cream=mat('虹泰 · 空白签','e5decf')
    blue=mat('虹泰 · 标志','1a3983',.37)
    lens=mat('虹泰 · 暗红滤片','1b1017',.29)
    off=mat('虹泰 · 熄灭灯段','34181c',.38)
    red=glow('虹泰 · 数码管','ff0026',5.5)
    flame=glow('虹泰 · 大字管','ff1103',4.1)
    for m,u,v,d,w,h,t in [
        (rim,0,0,.024,1.036,.616,.048),
        (black,0,0,.048,1.03,.511,.01),
        (alum,0,.282,.031,1.04,.058,.063),
        (alum,0,-.280,.031,1.04,.062,.063),
        (alum,-.516,0,.029,.008,.506,.058),
        (alum,.516,0,.029,.008,.506,.058)]:
        body.box(m,*p(u,v,d),w,t,h)

    def patch(m,u,v,w,h,d,r=.003):
        pts=[]
        for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(4):
                t=(i+j/3)*pi/2
                pts.append(p(u+a*(w*.5-r)+r*cos(t),v+b*(h*.5-r)+r*sin(t),d))
        plate.face(m,pts)

    def label(s,u,v,w,h,m=black,style='song',d=.0555):
        text(col,s,p(u,v,d),'+Y',w,h,m,style=style)

    patch(steel,0,0,1.022,.498,.0532)
    for i in range(5):
        patch(grey,0,.185-i*.028,1.021,.0012+i*.0013,.05343,.0004)
    patch(grey,0,-.088,1.022,.25,.0535)
    patch(rim,0,-.016,.54,.078,.0537,.009)
    patch(black,0,-.016,.535,.073,.0539,.007)
    patch(black,0,-.137,.84,.102,.0539)
    patch(cream,-.224,-.137,.194,.082,.0543,.005)

    label('虹 泰',-.447,.218,.067,.021)
    label('LED',-.374,.218,.047,.022,black,'hei')
    label('数码信息历',-.294,.222,.099,.015,black,'hei')
    label('DIGITAL INFORMATION CALENDAR',-.294,.209,.1,.004,black,'hei')
    label('F728C 深圳市虹泰光电有限公司',.386,-.231,.225,.012,black,'hei')
    label('HoTai',0,-.28,.093,.024,blue,'hei',.06278)
    label('®',.052,-.269,.007,.007,blue,'hei',.06278)
    for s,u,v,w,h in [('公',-.353,.148,.034,.032),('历',-.353,.091,.034,.032),
                      ('年',-.168,.148,.032,.032),('月',-.168,.091,.028,.032),
                      ('日',.128,.117,.05,.069),('星期',.236,.148,.074,.03),
                      ('温度',.236,.091,.074,.03),('℃',.38,.091,.027,.03)]:
        label(s,u,v,w,h)
    label('时间',-.196,-.016,.097,.042,white)
    label('距',-.371,-.137,.059,.061,white)
    label('还剩',-.042,-.137,.143,.061,white)
    label('天',.36,-.137,.065,.061,white)

    def display(s,u,v,h,pitch,color=red):
        patch(lens,u,v,len(s)*pitch+.006,h*1.33,.0544,.005)
        # a,b,c,d,e,f,g from the top clockwise, followed by the central bar.
        masks=(63,6,91,79,102,109,125,7,127,111)
        for n,ch in enumerate(s):
            centre=u+(n-(len(s)-1)*.5)*pitch
            mask=0 if ch==' ' else masks[int(ch)]
            for j,(x,z,vert) in enumerate(((0,.45,0),(.223,.225,1),(.223,-.225,1),
                                            (0,-.45,0),(-.223,-.225,1),(-.223,.225,1),(0,0,0))):
                pts=[]
                for a,b in ((-.201,0),(-.15,-.05),(.15,-.05),(.201,0),(.15,.05),(-.15,.05)):
                    if vert:a,b=-b,a
                    pts.append(p(centre+(x+a+.15*(z+b))*h,v+(z+b)*h,.0548))
                plate.face(color if mask & (1<<j) else off,pts)

    display('2026',-.261,.148,.032,.031)
    display(' 5',-.292,.091,.032,.031)
    display('30',-.002,.117,.079,.066,flame)
    display('6',.307,.148,.032,.031)
    display('27',.323,.091,.032,.031)
    for u,s in [(-.098,'21'),(.018,'43'),(.134,'43')]:
        display(s,u,-.016,.041,.037)
    display('   7',.171,-.137,.062,.058,flame)
    for u in (-.04,.076,.2):
        for v in (-.031,-.001):
            plate.bar(off,p(u,v,.054),p(u,v,.0547),.0047,16)
    for bell in (True,False):
        v=-.001 if bell else -.031
        shape=([(-7,-4),(-5,0),(-4,4),(0,7),(4,4),(5,0),(7,-4),(-7,-4)] if bell else
               [(7*cos(i*pi/8),7*sin(i*pi/8)) for i in range(17)]+[(0,0),(0,6)])
        for (x,z),(a,b) in zip(shape,shape[1:]):
            plate.bar(white,p(.228+x*.001,v+z*.001,.0547),p(.228+a*.001,v+b*.001,.0547),.00065)
    body.finish('虹泰 F728C · 挤铝边框',col,.0013)
    plate.finish('万年历 · 五月三十日 · 倒计时七天',col)

    ivory=finish_surface('钟上 · 老化面板','c8c5af','efefe5',59,.47,.00015)
    rubber=mat('钟上 · 黑护套','19191a',.53)
    lead=mat('钟上 · 米白电线','d7cbb1')
    tape=mat('钟上 · 蓝胶带','27476a')
    box=Mesh()
    u=-.377
    for w,d,t in ((.087,.016,.033),(.086,.036,.01),(.074,.041,.003)):
        box.box(ivory,*p(u,.383,d),w,t,.088 if w>.08 else .073)
    for dx,dz,k in ((0,-.007,0),(-.013,-.024,-.55),(.013,-.024,.55)):
        a,b=.0016,.0049
        platepts=[p(u+dx+x*cos(k)-y*sin(k),.383+dz+y*cos(k)+x*sin(k),.0428)
                    for x,y in ((-a,-b),(a,-b),(a,b),(-a,b))]
        wires.face(rubber,platepts)
    for dx in (-.031,.031):
        wires.bar(rim,p(u+dx,.385,.042),p(u+dx,.385,.043),.0028,12)
    for start,end,r in ((.042,.051,.017),(.05,.071,.015),(.07,.075,.012)):
        wires.bar(rubber,p(u,.403,start),p(u,.403,end),r,24)
    wires.bar(tape,p(u,.414,.062),p(u,.435,.062),.008,14,.006)
    box.box(ivory,*p(-.305,.641,.011),.071,.023,.307)
    box.box(ivory,*p(-.305,.642,.025),.074,.008,.307)
    box.finish('钟上 · 明装五孔插座与线槽',col,.0013)

    def cord(m,r,*coords):
        vs=[Vector(p(*v)) for v in coords]
        for _ in range(3):
            vs=[vs[0]]+[a.lerp(b,t) for a,b in zip(vs,vs[1:]) for t in (.25,.75)]+[vs[-1]]
        for a,b in zip(vs,vs[1:]):
            wires.bar(m,a,b+(b-a).normalized()*.00038,r,9)

    cord(rubber,.0035,(u,.43,.062),(-.37,.467,.064),(-.316,.475,.056),
         (-.245,.445,.023),(-.222,.413,.018),(-.232,.3,.018))
    cord(lead,.0042,(-.314,.79,.011),(-.319,.48,.01),(-.349,.403,.016),(-.378,.419,.017))
    cord(rubber,.003,(-.282,.492,.017),(-.32,.568,.088),(-.29,.623,.107),
         (-.238,.585,.089),(-.244,.502,.05),(-.335,.469,.024),(-.392,.419,.02))
    cord(lead,.004,(-.251,.305,.033),(-.275,.42,.061),(-.201,.574,.067),
         (-.12,.548,.04),(-.103,.645,.018),(-.114,.79,.012))
    cord(lead,.002,(-.376,.421,.054),(-.34,.402,.069),(-.178,.496,.05),
         (-.11,.634,.01),(.109,.613,.009),(.331,.648,.013),(.417,.625,.026),(.473,.79,.019))
    wires.bar(tape,p(-.231,.343,.018),p(-.227,.372,.018),.006,12)
    wires.finish('钟上 · 插头、并线与护套',col)

    hair=Mesh()
    seam=mat('钟旁 · 细裂','716b61')
    rng=Random(929)
    for x,v,end in ((.427,-.303,-.509),(.429,.739,.299),(.428,-.324,-.369)):
        w=.00052
        while v>end:
            nx=x+rng.uniform(-.006,.006)
            nv=max(end,v-rng.uniform(.004,.019))
            nw=rng.uniform(.00013,.00087)
            hair.face(seam,[p(nx-nw,nv,.00035),p(nx+nw,nv,.00035),p(x+w,v,.00035),p(x-w,v,.00035)])
            x,v,w=nx,nv,nw
    hair.finish('钟旁 · 粉墙裂纹',col)
