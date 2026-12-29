"""窗下自习桌与走廊运动器具。局部坐标，单位为米。"""
from math import sin, cos, tau, pi, sqrt
import random

from kit import Mesh, mat, pane, finish_surface
from desks import _profile, _turn, _wood


def apply(col):
    rng = random.Random(928)
    U = rng.uniform
    top = .765
    def m(name, *args):
        return mat('走廊 · '+name, *args)
    steel=m('课桌架','939A95',.46,.32)
    sheet=m('铁皮','AEB3AB',.49,.18)
    black=m('防滑套','282C30',.71)
    chrome=m('不锈钢','BBC0C1',.24,.84)
    wood=_wood('窗下旧桌','A16A31','E2B680')
    edge=m('榉木端面','B4763D')
    white=m('白色印花','E5E6DE',.4)
    orange=m('橘色提环','E69732')
    red=m('红色瓶标','BF3738')
    ink=m('黑蓝包边','161B26',.65)
    violet=finish_surface('运动包 · 紫色尼龙','322741','614F83',56,.57,.0008)
    gray=finish_surface('运动包 · 银灰拼面','6F7581','BFBDC0',45,.44,.0009)
    navy=finish_surface('走廊 · 深蓝帆布','1C2532','38404B',73,.78,.001)
    mint=finish_surface('走廊 · 薄荷灰布','7D959C','CAD8D6',36,.63,.001)
    b=Mesh()
    details=Mesh()
    for x in (6.15,7.34):
        y=8.095
        _profile(details,wood,x,y,.741,1.18,.49,.024,.018,.003,5,edge)
        b.box(sheet,x,y,.593,1.10,.409,.01)
        b.box(sheet,x,y-.201,.665,1.10,.007,.15)
        b.box(steel,x,y+.199,.604,1.101,.014,.027)
        for s in (-1,1):
            xx=x+s*.542
            b.box(sheet,xx,y,.664,.007,.405,.149)
            b.box(steel,xx,y,.173,.024,.38,.024)
            b.box(steel,xx,y,.585,.028,.405,.024)
            for t in (-1,1):
                yy=y+t*.19
                b.box(steel,xx,yy,.374,.027,.029,.731)
                b.box(black,xx,yy,.01,.03,.032,.02)
                for z in (.18,.61,.72):
                    details.bar(chrome,(xx+s*.013,yy,z),(xx+s*.017,yy,z),.005,8)
    for x,y,rot in [(5.83,8.402,-.136),(6.56,8.32,.091)]:
        i=len(b.v)
        j=len(details.v)
        _profile(details,wood,0,0,.42,.303,.278,.018,.011,.002,3,edge)
        for s in (-1,1):
            b.box(steel,s*.137,0,.412,.022,.279,.022)
            b.box(steel,0,s*.126,.412,.272,.022,.022)
            b.box(steel,s*.13,0,.153,.017,.25,.017)
            b.box(steel,0,s*.123,.131,.267,.017,.017)
            for t in (-1,1):
                b.box(steel,s*.13,t*.123,.213,.021,.021,.415)
                b.box(black,s*.13,t*.123,.009,.023,.023,.018)
        _turn(b,i,x,y,rot)
        _turn(details,j,x,y,rot)
    b.finish('走廊 · 窗边两张课桌与方凳',col,.0013)
    details.finish('走廊 · 拼板和侧铆钉',col)

    b=Mesh()
    def strap(points,material=ink,r=.006):
        for a,c in zip(points,points[1:]):
            b.bar(material,a,c,r,8)

    def backpack(x,y,z,color,rot):
        i=len(b.v)
        _profile(b,color,0,0,z,.28,.162,.349,.061,.053,7)
        _profile(b,ink,0,.047,z+.06,.265,.091,.241,.042,.031)
        _profile(b,color,0,.093,z+.025,.22,.083,.181,.04,.029)
        _profile(b,ink,0,.094,z+.163,.221,.084,.008,.041)
        for s in (-1,1):
            strap([(s*.081,-.063,z+.287),(s*.107,-.108,z+.124),
                    (s*.092,-.068,z+.045)],ink,.014)
        strap([(-.051,0,z+.34),(-.032,0,z+.391),(.033,0,z+.391),(.052,0,z+.34)],ink,.009)
        b.box(chrome,.072,.139,z+.156,.01,.005,.023)
        _turn(b,i,x,y,rot)

    backpack(-.93,10.395,0,navy,pi-.1)
    backpack(-.51,10.404,0,ink,pi+.14)
    # Two padded layers below the rackets, with stitched binding and straps.
    _profile(b,violet,7.52,8.095,top,.774,.428,.046,.106,.02,9)
    _profile(b,ink,7.52,8.095,top+.038,.765,.426,.007,.105,.002,9)
    _profile(b,gray,7.52,8.095,top+.044,.754,.417,.028,.10,.012,9)
    for s in (-1,1):
        y=8.095+s*.204
        strap([(7.368,y,top+.048),(7.374,y+s*.02,top+.093),
                (7.447,y+s*.028,top+.128),(7.592,y+s*.028,top+.128),
                (7.665,y+s*.02,top+.093),(7.68,y,top+.048)],ink,.009)
        b.box(chrome,7.714,y,top+.041,.022,.012,.014)
    # A soft cylindrical sports holdall at the far end.
    _profile(b,navy,5.768,8.076,top,.375,.308,.204,.109,.079,8)
    _profile(b,ink,5.768,8.076,top+.103,.377,.309,.007,.11,.003,8)
    _profile(b,mint,5.739,8.069,top+.19,.31,.268,.079,.091,.035,7)
    for x in (5.69,5.835):
        strap([(x,7.928,top+.076),(x,7.923,top+.187),(x,7.974,top+.276),
               (x,8.145,top+.278),(x,8.223,top+.185),(x,8.222,top+.087)],ink,.009)
    b.finish('走廊 · 双层球包、拉链提带和墙边书包',col)

    b=Mesh()
    lime=m('荧光黄线','D9EC6D',.37)
    pale=m('羽线本色','F1E8D9',.47)
    teal=m('孔雀蓝烤漆','248B91',.28,.34)
    claret=m('枣红烤漆','982D40',.28,.35)
    carbon=m('碳纤维','23242C',.31,.3)
    grip=m('缠带','DBB681',.84)
    def racket(x,y,z,rot,rim,accent,string,tape,tilt):
        start=len(b.v)
        a,d=.127,.101
        def rim_point(theta):
            return (a*cos(theta),d*sin(theta),0)
        for k in range(96):
            p,q=rim_point(k*tau/96),rim_point((k+1)*tau/96)
            c=accent if (k%48 in (9,10,11,12,32,33,34,35,36)) else rim
            b.bar(c,p,q,.0053,9)
            if k%2==0:
                b.bar(black,(p[0],p[1],.0049),(p[0],p[1],.006),.00186,6)
        for k in range(-10,11):
            v=.0092*k
            u=a*sqrt(1-(v/d)**2)
            b.bar(string,(-u,v,.00040),(u,v,.00040),.00051,5)
        for k in range(-13,14):
            u=.0091*k
            v=d*sqrt(1-(u/a)**2)
            b.bar(string,(u,-v,-.0004),(u,v,-.0004),.00051,5)
        def axial(c,x1,x2,r,rt=None):
            b.bar(c,(x1,0,0),(x2,0,0),r,12,rt)
        axial(rim,.124,.144,.0072,.0047)
        axial(accent,.144,.354,.0041)
        axial(carbon,.288,.333,.0044)
        axial(rim,.35,.372,.005,.012)
        axial(tape,.372,.533,.012,.014)
        axial(carbon,.53,.542,.0142,.0146)
        axial(accent,.542,.545,.0146)
        # Raised spiral on the grip.
        def wrap(t):
            radius=.012+.002*t
            return (.374+t*.154,radius*cos(22*pi*t),radius*sin(22*pi*t))
        for i in range(121):
            b.bar(tape,wrap(i/121),wrap((i+1)/121),.00065,5)
        for i in range(start,len(b.v)):
            u,v,w=b.v[i]
            b.v[i]=(u,v,w+z+tilt*u)
        _turn(b,start,x,y,rot)

    racket(7.746,8.088,.845,pi+.023,teal,white,lime,black,.013)
    racket(7.322,8.151,.863,-.243,white,teal,lime,grip,.003)
    racket(7.296,8.031,.878,.264,carbon,claret,pale,black,-.022)
    b.finish('走廊 · 三支羽毛球拍、交织网线和手胶',col)

    b=Mesh()
    clear=pane('走廊 · 水壶透明壳','DFE9E6',.065,.06)
    olive=m('绿色烤漆','496340',.32,.21)
    def bottle(x,y,kind):
        def part(c,lo,hi,r,rt=None):
            b.bar(c,(x,y,top+lo),(x,y,top+hi),r,32,rt)
        if kind==0:
            part(black,0,.005,.043)
            part(olive,.005,.213,.043,.042)
            part(olive,.213,.221,.042,.036)
            part(chrome,.221,.224,.036)
            part(olive,.224,.259,.036)
            part(orange,.247,.252,.038)
            strap([(x,y+.033,top+.249),(x,y+.064,top+.249),(x,y+.064,top+.185),
                    (x,y+.048,top+.177)],orange,.005)
        elif kind==1:
            part(clear,0,.151,.036)
            part(white,.047,.137,.0362)
            part(red,.079,.137,.0365)
            part(orange,.049,.062,.0365)
            part(clear,.151,.188,.036,.014)
            part(red,.188,.208,.016)
            for k in range(5):
                h=.012+k*.006
                part(clear,h,h+.002,.037)
        elif kind==2:
            part(chrome,0,.01,.041)
            part(clear,.01,.189,.04)
            part(chrome,.189,.221,.042,.035)
            part(black,.192,.199,.0425)
            part(chrome,.221,.238,.022,.018)
            strap([(x,y+.037,top+.208),(x,y+.063,top+.21),(x,y+.063,top+.153),
                    (x,y+.039,top+.142)],black,.005)
        else:
            part(navy,0,.133,.036)
            part(chrome,.133,.159,.036,.023)
            part(ink,.159,.183,.026)
    bottle(6.816,8.143,0)
    bottle(7.027,7.982,1)
    bottle(7.011,8.158,2)
    bottle(6.775,7.944,3)
    # Folded umbrella with a twisted fabric shell and elastic retaining strap.
    x,y,z=6.518,7.947,top+.044
    pts,fs=[],[]
    for i in range(13):
        u=i/12
        for j in range(32):
            t=j*tau/32+.85*u
            r=(.018+.021*min(1,u*3))*(1+.06*cos(9*t)+.095*cos(j*pi))
            pts.append((x-.119+u*.217,y+r*cos(t),z+r*sin(t)))
            if i:
                a=(i-1)*32+j
                c=(i-1)*32+(j+1)%32
                fs.append((a,c,c+32,a+32))
    fs.extend((tuple(reversed(range(32))),tuple(range(384,416))))
    b.add(navy,pts,fs)
    b.bar(ink,(x-.013,y,z),(x+.015,y,z),.042,24)
    b.bar(black,(x+.098,y,z),(x+.153,y,z),.027,24)
    strap([(x+.148,y,z),(x+.15,y+.047,z-.036),(x+.094,y+.067,z-.036),
           (x+.084,y+.04,z-.036),(x+.144,y,z)],black,.003)
    b.finish('走廊 · 保温杯、饮料瓶与收拢的折伞',col)

    b=Mesh()
    paper=m('试卷纸','EAE7DB',.78)
    covers=[m('书面 '+str(i),c) for i,c in enumerate(('3D5275','AB6660','8DACA6','CCBC91','5D6F79'))]
    def stack(x,y,z,count):
        for k in range(count):
            start=len(b.v)
            h=U(.009,.023)
            c=rng.choice(covers)
            b.box(paper,0,0,z+h/2,.26,.18,h-.0016)
            for dh in (.0004,h-.0004):
                b.box(c,0,0,z+dh,.265,.184,.0008)
            b.box(c,0,.091,z+h/2,.264,.002,h)
            b.box(paper,-.081,.0922,z+h/2,.047,.0006,h*.62)
            _turn(b,start,x+U(-.011,.011),y+U(-.006,.006),U(-.067,.067))
            z+=h
        for j in range(4):
            b.box(paper,x+U(-.012,.012),y,z+.00025+.0005*j,.29,.206,.0005,U(-.079,.079))
    stack(6.164,8.104,top,3)
    stack(6.497,8.178,top,1)
    b.finish('走廊 · 练习册与试卷',col)
    b=Mesh()
    for x,count in ((1.99,3),(2.38,1),(3.70,5),(4.092,2),(5.95,2),(6.27,6),(7.39,3),(7.786,5)):
        stack(x,U(-.093,-.045),1.0435,count)
    b.finish('教室 · 两处窗台书叠',col)
