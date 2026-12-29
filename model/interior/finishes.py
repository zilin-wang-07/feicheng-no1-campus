"""Small wear, switches, pencil marks and poster fittings. All in room space."""
from random import Random
from math import cos,sin,tau
from kit import Mesh,mat,rgb,finish_surface,Graph,text

def apply(col):
    rng=Random(1405928)
    b=Mesh()
    chalk=mat('墙裙 · 腻子白','d2cbb9',.91)
    under=mat('墙裙 · 旧底漆','8a9383',.84)
    stain=mat('墙裙 · 擦印','4f7262',.75)
    chip=mat('墙裙 · 搭色','719283',.73)
    paper=mat('抹灰 · 修补白','d5d2c9',.84)
    u=rng.uniform
    # Break up chips with the exposed layer, a darker perimeter and tiny satellite flecks.
    # Place them chiefly at the sill corners and on the wall behind the last row.
    def scar(plane,centre,w,h,small=False):
        x,y,z=centre
        rad=.74
        n=15 if small else 31
        pts=[]
        for j in range(n):
            angle=j*tau/n
            rad=max(.47,min(1.15,rad+u(-.34,.34)))
            pts.append((rad*w*cos(angle),rad*h*sin(angle)))
        def point(a,c,t):
            return (x-t,y+a,z+c) if plane=='x' else (x+a,y+t,z+c)
        for k,color in enumerate((stain,rng.choice([under,chalk,chip,chalk]))):
            fac=1.22 if k==0 else 1.
            v=[point(0,0,.00021*k)]+[point(a*fac,c*fac,.00021*k) for a,c in pts]
            b.add(color,v,[(0,1+(j+1)%n,1+j) for j in range(n)])
    for x,y,z,w,h in [(9.4988,2.12,.83,.057,.062),(9.4988,2.46,1.045,.032,.018),
                     (9.4988,3.55,1.095,.024,.022),(9.4988,5.86,.93,.042,.019),
                     (9.4988,6.39,1.225,.019,.033),(9.4988,1.18,.675,.029,.074),
                     (4.637,.003,.841,.047,.077),(5.32,.003,1.204,.044,.03),
                     (5.329,.003,.67,.046,.016),(8.62,.003,.933,.034,.021),
                     (.97,.003,.783,.047,.023),(.87,.003,1.205,.023,.021)]:
        plane='x' if x>9 else 'y'
        scar(plane,(x,y,z),w,h)
        for _ in range(11):
            d=u(-w*2.25,w*2.25);dz=u(-h*1.93,h*1.93)
            scar(plane,(x if plane=='x' else x+d,y+d if plane=='x' else y,z+dz),u(.001,.014),u(.002,.008),True)
    for i in range(112):
        y=u(.06,7.56);z=u(.33,1.2)
        scar('x',(9.4986,y,z),u(.0014,.015),u(.001,.006),True)
    for x in (4.65,5.328,1.269):
        for j in range(19):
            scar('y',(x+u(-.057,.057),.003,1.245+u(-.016,.009)),u(.001,.012),u(.003,.013),True)
    b.finish('窗台和后墙 · 斑驳露底与擦痕',col)
    b=Mesh()
    plastic=finish_surface('电器面板 · 旧象牙白','ccc6b4','f3f1e7',103,.36,.00052)
    trim=mat('开关 · 暗缝','544d40',.46)
    warm=mat('金属件 · 拉丝','aaa7a1',.28,.67)
    for n in range(3):
        p=1.713
        z=1.297+.099*n
        b.box(plastic,p,7.576,z,.091,.032,.089)
        b.box(trim,p,7.559,z,.071,.005,.072)
        for s in (-1,1):
            b.box(plastic,p+s*.01735,7.556,z,.031,.012,.067)
            b.box(trim,p+s*.01735,7.548,z+.022,.014,.002,.003)
    b.box(plastic,1.713,7.585,2.371,.028,.029,1.666)
    for y in (1.649,1.739):
        b.box(plastic,9.483,y,1.166,.035,.089,.089)
        for du,dz in ((-.016,.016),(.016,.016),(-.013,-.019),(.013,-.019),(0,-.003)):
            b.box(trim,9.464,y+du,1.166+dz,.003,.004,.01)
    for x in (1.01,8.58):
        b.box(warm,x,7.70,-.025,1.20,.29,.045)
    # Worn edges on window handles and a speckled mineral residue,
    # concentrated at the upper pane edges and along the bottom track.
    grime=mat('玻璃 · 小雨点干痕','b6b5a5',.56)
    for mid in (3.015,6.965):
        for j in range(175):
            x=mid+u(-1.49,1.49);z=u(2.713,3.111)
            r=u(.0007,.0038)
            b.face(grime,[(x+r*cos(k*tau/6),-.3538,z+r*1.26*sin(k*tau/6)) for k in range(6)])
    b.finish('1405 · 三联开关、插座和金属压边',col,.0013)
