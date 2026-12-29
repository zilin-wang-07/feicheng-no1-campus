"""教室顶棚设备。尺寸以米计，采用与房间同一局部坐标。"""
from math import sin, cos, pi, tau
from mathutils import Vector
from kit import Mesh, mat, rgb

PANELS = (1.95, 3.78, 5.72, 7.86)
ROWS = (1.22, 3.80, 6.38)


def _palette():
    def finish(name, color, rough=.48, metal=0, glow=0):
        m = mat('室内顶棚 · '+name, color, rough, metal)
        if glow:
            p = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            p.inputs['Emission Color'].default_value = rgb(color)
            p.inputs['Emission Strength'].default_value = glow
            m.cycles.emission_sampling = 'NONE'
        return m
    return dict(
        paint=finish('横梁白灰','EAEAE5',.86),
        body=finish('象牙白外壳','E4E3D8',.36),
        fan=finish('老化浅灰塑壳','CECABB',.46),
        blade=finish('扇叶','D3CEC0',.39),
        steel=finish('镀锌网丝','A8A79F',.34,.66),
        rail=finish('灯具型材','C9CCC9',.36,.31),
        clip=finish('薄钢压片','898B86',.48,.56),
        dark=finish('电源线与端盖','252932',.52),
        black=finish('散热口','12161B',.74),
        grid=finish('格栅乳白挡片','DDDCCF',.42),
        lamp=finish('暖白护眼灯','FFF8DC',.45,0,3.95),
        blue=finish('面板指示','E7F3FF',.35,0,3.7),
        tag=finish('蓝色铭牌','206089',.38),
        tube=finish('磨砂玻璃灯管','E0DDD0',.39),
        uv=finish('灭蚊管磨砂玻璃','B4ACBD',.5),
        wrap=finish('管路扎带','A6A39F',.69),
    )


def _path(b, m, pts, r, sides=7):
    for p,q in zip(pts,pts[1:]):
        b.bar(m,p,q,r,sides)


def _beam(col,p):
    b = Mesh()
    b.box(p['paint'],4.75,3.925,3.155,.322,7.35,.210)
    b.finish('顶棚 · 抹灰横梁',col,.004)
    # 两侧各一条明装线槽。顶板已由主场景生成。
    b = Mesh()
    for x0,x1,fx in ((.018,4.589,2.85),(4.911,9.49,6.84)):
        b.box(p['body'],fx,3.80,3.245,.031,7.59,.028)
        for j in range(10):
            yy = .3+j*.78
            b.box(p['rail'],fx,yy,3.236,.045,.017,.021)
        for y in ROWS:
            b.box(p['body'],(x0+x1)/2,y,3.249,x1-x0,.019,.021)
            b.box(p['rail'],fx,y,3.239,.091,.075,.038)
            for x in [x0+(x1-x0)*(i+.55)/6 for i in range(6)]:
                b.box(p['rail'],x,y,3.244,.015,.033,.021)
    for y in (2.30,5.30):
        b.box(p['body'],.88,y,3.249,.022,1.43,.022)
    b.box(p['rail'],.88,3.80,3.248,.026,5.20,.022)
    b.box(p['body'],.032,3.80,3.225,.064,7.55,.067)
    for y in (.68,1.93,3.17,4.42,5.67,6.92):
        b.box(p['fan'],.032,y,3.223,.067,.009,.07)
    b.finish('顶棚 · 明装线槽、三通和管夹',col,.001)


def _light(col,p):
    b = Mesh()
    def hanger(x,y,z):
        b.bar(p['body'], (x,y,3.213),(x,y,3.26),.025,20,.049)
        b.bar(p['rail'], (x,y,z),(x,y,3.22),.0056,10)
        b.bar(p['clip'], (x,y,z-.006),(x,y,z+.022),.011,8)
        b.box(p['clip'],x,y,z,.041,.028,.009)
    for x in PANELS:
        for y in ROWS:
            for s in (-1,1):
                hanger(x+s*.393,y,2.862)
                b.box(p['rail'],x,y+s*.126,2.841,1.198,.013,.042)
                b.box(p['body'],x+s*.59,y,2.841,.020,.266,.042)
            b.box(p['body'],x,y,2.856,1.18,.243,.012)
            b.box(p['rail'],x,y,2.863,.24,.085,.028)
            b.box(p['lamp'],x,y,2.842,1.161,.240,.010)
            # 独立的薄格栅挡片留出真实深度，避免发光贴片。
            for i in range(1,10):
                b.box(p['grid'],x,y+(i-5)*.024,2.830,1.16,.0018,.014)
            for i in range(1,49):
                b.box(p['grid'],x+(i-24.5)*1.16/49,y,2.830,.0018,.240,.014)
    for y in (2.3,5.3):
        for s in (-1,1):
            hanger(.88,y+s*.41,2.752)
            b.box(p['rail'],.88,y+s*.595,2.715,.125,.024,.076)
        b.box(p['body'],.88,y,2.74,.125,1.17,.027)
        b.box(p['body'],.934,y,2.710,.017,1.17,.061)
        b.box(p['lamp'],.867,y,2.715,.095,1.166,.018)
        b.bar(p['lamp'],(.822,y-.584,2.703),(.822,y+.584,2.703),.014,12)
    b.finish('照明 · 十二盏格栅灯及双黑板灯',col)
    b = Mesh()
    # 照片 927 中可见的双管吸顶灯，保留不亮的旧灯具。
    for x in (1.72,3.82,5.73,8.00):
        for y in (2.42,5.18):
            b.box(p['rail'],x,y,3.237,1.233,.109,.045)
            for side in (-1,1):
                yy=y+side*.029
                b.bar(p['tube'],(x-.583,yy,3.201),(x+.583,yy,3.201),.014,16)
                for s in (-1,1):
                    b.box(p['body'],x+s*.601,yy,3.209,.022,.034,.046)
                    b.bar(p['clip'],(x+s*.582,yy,3.201),(x+s*.596,yy,3.201),.0155,14)
    b.finish('照明 · 吸顶双管灯与灯脚',col,.001)


def _fan(col,p,x,y,index):
    b = Mesh()
    b.bar(p['clip'],(x,y,3.226),(x,y,3.260),.103,44)
    b.bar(p['body'],(x,y,3.189),(x,y,3.248),.099,44,.112)
    for s in (-1,1):
        b.box(p['fan'],x,y+s*.081,3.142,.043,.018,.146)
        b.bar(p['clip'],(x,y+s*.046,3.093),(x,y+s*.097,3.093),.013,12)
    yaw = (-.39,.67,2.76,3.54)[index]
    tilt = (.234,.28,.201,.324)[index]
    u = Vector((cos(yaw)*cos(tilt),sin(yaw)*cos(tilt),sin(tilt)))
    v = Vector((-sin(yaw),cos(yaw),0))
    n = u.cross(v)
    def pt(r,a,t):
        return Vector((x,y,3.093))+n*(t-.123)+r*(u*cos(a)+v*sin(a))
    def axle(material,t1,t2,r1,r2=None):
        b.bar(p[material],pt(0,0,t1),pt(0,0,t2),r1,36,r2)
    axle('fan',.061,.144,.065,.054)
    axle('clip',.055,.064,.067)
    axle('body',.011,.056,.046,.065)
    axle('clip',-.028,.015,.028)
    axle('fan',-.038,.019,.038)
    # 三片弧形风叶，根部和叶尖分别建模，相对轴线有攻角。
    for j in range(3):
        vs,fs = [],[]
        for k in range(12):
            t = k/11
            r = .03+.165*t
            mid = index*.73+j*tau/3+.44*t*t
            span = .19+.21*sin(pi*t)**.66-.076*t
            for m in range(5):
                q = m/2-1
                vs.append(pt(r,mid+q*span,-.012+q*(.014+.007*t)+.004*q*q))
                if k and m:
                    h = k*5+m
                    fs.append((h-6,h-1,h,h-5))
        b.add(p['blade'],vs,fs,True)
    # 机罩同轴，钢圈接缝和两层网丝都随俯角倾斜。
    for z,r,w in ((.061,.078,.002),(.042,.217,.0032),(.029,.219,.0026),
                  (-.029,.219,.0027),(-.061,.186,.0017),(-.079,.119,.0016),
                  (-.084,.065,.0024)):
        _path(b,p['steel'],[pt(r,tau*i/60,z) for i in range(61)],w,6)
    for k in range(60):
        a = tau*k/60
        line = [pt(.059,a-.08,-.084),pt(.119,a-.07,-.079),pt(.186,a-.04,-.061),
                pt(.219,a,-.029),pt(.219,a,.042)]
        if k%4 == 0:
            line += [pt(.143,a,.058),pt(.061,a,.061)]
        _path(b,p['steel'],line,.00115,5)
    axle('body',-.092,-.082,.062)
    axle('clip',-.093,-.091,.042)
    axle('body',-.095,-.092,.040)
    b.finish('吸顶扇 · 斜轴与防护网 %02d'%(index+1), col)


def _trap(col,p):
    b = Mesh()
    x,y,z = 4.75,3.8,2.765
    for side in (-1,1):
        b.box(p['dark'],x,y+side*.305,z,.085,.043,.266)
        b.box(p['rail'],x,y,z+side*.119,.077,.572,.022)
        b.bar(p['uv'],(x,y-.289,z+side*.048),(x,y+.289,z+side*.048),.012,16)
        for k in range(17):
            yy=y+(k-8)*.033
            b.bar(p['dark'],(x+side*.032,yy,z-.111),(x+side*.032,yy,z+.111),.0019,5)
        for k in range(12):
            h=z+(k-5.5)*.017
            b.bar(p['dark'],(x+side*.031,y-.287,h),(x+side*.031,y+.287,h),.0016,6)
        # 交错链环与悬挂点。
        a=Vector((x,y+side*.30,z+.123))
        top=Vector((x,y+side*.115,3.05))
        step=(top-a)/15
        b.bar(p['clip'],top,top+Vector((0,0,-.012)),.014,10)
        for k in range(15):
            cross = Vector((1,0,0)) if k%2 else Vector((1,0,0)).cross(step).normalized()
            ring=[a+step*(k+.5+.68*cos(i*tau/8))+cross*(.004*sin(i*tau/8)) for i in range(9)]
            _path(b,p['dark'],ring,.00115,5)
    _path(b,p['dark'],[(x+.035*sin(pi*i/16),y+.115+.193*i/16+.028*sin(i*pi/8),
                         3.05-.190*i/16-.081*sin(pi*i/16)) for i in range(17)],.003,8)
    b.finish('横梁下 · 双管灭蚊灯、黑色网罩与吊链',col)


def _cooler(col,p):
    # 机壳断面沿 y 延伸，出风口向下内收。左右端盖单独封口。
    b = Mesh()
    def prism(m, section, lo, hi):
        n = len(section)
        vs = [(x,y,z) for y in (lo,hi) for x,z in section]
        fs = [tuple(range(n)),tuple(reversed(range(n,n*2)))]
        fs.extend((i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n))
        b.add(m,vs,fs)
    profile = [(9.332,2.615),(9.496,2.615),(9.496,2.946),
               (9.289,2.946),(9.262,2.940),(9.246,2.922),(9.239,2.881),
               (9.239,2.736),(9.244,2.693),(9.260,2.672)]
    prism(p['body'], profile, .439,1.561)
    for offset in (.447,1.548):
        prism(p['rail'],[(x-.0011,z) for x,z in profile],offset,offset+.005)
    b.box(p['clip'],9.497,1,2.77,.006,.95,.253)
    b.box(p['black'],9.371,1,2.947,.105,1.006,.003)
    for k in range(43):
        b.box(p['body'],9.371,.510+.02333*k,2.949,.11,.004,.005)
    # 深色出风内腔、各挡风叶与一道带角度的扫风板。
    prism(p['black'],[(9.302,2.624),(9.351,2.609),(9.331,2.633),
                      (9.245,2.677),(9.251,2.657)],.499,1.501)
    for i in range(25):
        prism(p['clip'],[(9.315,2.602),(9.346,2.610),
                         (9.257,2.665),(9.264,2.645)],.514+.04*i,.518+.04*i)
    prism(p['body'],[(9.232,2.578),(9.331,2.603),(9.33,2.609),
                     (9.230,2.585)],.497,1.503)
    for yy in (.52,.76,1.24,1.48):
        b.bar(p['rail'],(9.328,yy,2.603),(9.339,yy,2.624),.007,8)
    for yy in (.754,1.246):
        b.box(p['clip'],9.487,yy,2.583,.018,.014,.079)
        b.bar(p['steel'],(9.478,yy,2.558),(9.473,yy,2.558),.005,8)
    b.finish('空调 · 弧面机壳、格栅与摆风板',col,.0024)
    b=Mesh()
    # 从前排望向后墙时，局部 +Y 在左。示温窗按 926 显示 20。
    b.box(p['tube'],9.238,1.466,2.851,.002,.067,.119)
    for zz in (2.800,2.896):
        b.box(p['tag'],9.236,1.466,zz,.002,.066,.012)
    for i in range(5):
        b.box(p['clip'],9.236,1.470-i*.002,2.827+i*.009,.002,.044+i*.003,.003)
    b.box(p['dark'],9.237,.972,2.773,.004,.072,.056)
    for yc, digit in ((.985,'abdeg'),(.958,'abcdef')):
        for seg,h in [('a',.016),('g',0),('d',-.016)]:
            if seg in digit:
                b.box(p['blue'],9.234,yc,2.774+h,.002,.015,.0026)
        for seg,s,t in [('b',-1,1),('c',-1,-1),('e',1,-1),('f',1,1)]:
            if seg in digit:
                b.box(p['blue'],9.234,yc+s*.008,2.774+t*.008,.002,.0026,.013)
    b.bar(p['blue'],(9.232,.941,2.790),(9.236,.941,2.790),.0028,10)
    b.box(p['clip'],9.238,.972,2.732,.002,.051,.005)
    # 包扎管束穿过靠窗侧墙。压圈沿管束轴线，而非沿墙面排布。
    a = Vector((9.448,.40,2.606))
    d = Vector((9.448,.088,2.412))-a
    _path(b,p['wrap'],[(9.449,.52,2.689),a,a+d,(9.448,.026,2.387),
                        (9.448,-.001,2.387)],.026,16)
    for j in range(8):
        t=(j+.5)/8
        b.bar(p['clip'],a+d*t,a+d*(t+.016),.0268,14)
    b.bar(p['rail'],(9.448,.001,2.387),(9.448,.013,2.387),.045,24)
    # 背墙留一只小插座和自然垂坠的电源线。
    b.box(p['body'],9.489,1.670,2.671,.023,.075,.082)
    b.box(p['dark'],9.459,1.670,2.671,.040,.031,.026)
    _path(b,p['dark'],[(9.444-.012*sin(pi*i/14),1.540+.128*i/14,
                         2.683-.012*i/14-.071*sin(pi*i/14)) for i in range(15)],.005,8)
    b.finish('空调 · 示温窗、铭牌、排水管与线束',col)


def apply(col):
    p = _palette()
    _beam(col,p)
    _light(col,p)
    for i,(x,y) in enumerate(((2.85,2.42),(2.85,5.18),(6.84,2.42),(6.84,5.18))):
        _fan(col,p,x,y,i)
    _trap(col,p)
    _cooler(col,p)
    return col
