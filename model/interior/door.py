"""Closed classroom doors with two-sided paint, open transoms and vision lites.

The room and subject signs follow reference 931. The small book graphics
and prompts are original interpretations.
"""
from math import cos, sin, tau
from kit import Mesh, mat, text, finish_surface, pane


def apply(col):
    enamel = finish_surface('门扇 · 米灰烤漆','d0cdbb','e8e5da',7,.38,.00038,.08)
    red = finish_surface('门扇 · 红棕烤漆','672f2a','85473a',6,.38,.00042,.08)
    trim = mat('门扇 · 象牙色压条','dedbcf',.31,.12)
    umber = mat('门扇 · 枣红压条','5f2a24',.37,.11)
    seal = mat('门扇 · 灰黑胶条','292a26',.77)
    silver = mat('门扇 · 拉丝锁具','bcbdb6',.27,.81)
    dark = mat('门扇 · 氧化钢','656561',.41,.56)
    brass = mat('门扇 · 黄铜锁芯','b8a177',.36,.67)
    glass = pane('门扇 · 白玻窄窗','f1f7fa',.053,.041)
    high = pane('门扇 · 上亮玻璃','ecf4f7',.062,.058)
    y = 7.700
    for label, cx in (('前门',1.01),('后门',8.58)):
        frame, leaf, hardware, panes = Mesh(), Mesh(), Mesh(), Mesh()
        # 1.20 x 2.95 m rough opening. The top light is independent of the leaf.
        for side,paint,bead in ((1,enamel,trim),(-1,red,umber)):
            for dx in (-.571,.571):
                frame.box(paint,cx+dx,y+side*.050,1.475,.058,.100,2.95)
                frame.box(bead,cx+dx,y+side*.104,1.475,.056,.008,2.95)
            frame.box(paint,cx,y+side*.050,2.920,1.084,.100,.060)
            frame.box(paint,cx,y+side*.050,2.288,1.084,.100,.084)
            frame.box(bead,cx,y+side*.104,2.920,1.085,.008,.058)
            frame.box(bead,cx,y+side*.104,2.288,1.085,.008,.081)
            # Compression gaskets and glazing beads, inset from the painted frame.
            for dx in (-.535,.535):
                frame.box(bead,cx+dx,y+side*.021,2.610,.015,.037,.56)
                frame.box(seal,cx+dx,y+side*.004,2.610,.022,.008,.56)
            for dz in (-.273,.273):
                frame.box(bead,cx,y+side*.021,2.610+dz,1.055,.037,.014)
                frame.box(seal,cx,y+side*.004,2.610+dz,1.055,.008,.021)
        frame.box(dark,cx,y,.006,1.084,.196,.012)
        for q in (-.058,-.043,.043,.058):
            frame.box(silver,cx,y+q,.013,1.075,.003,.002)
        for sign in (-1,1):
            frame.box(trim,cx+sign*.535,y+.047,1.13,.014,.030,2.232)
            frame.box(seal,cx+sign*.535,y+.030,1.13,.014,.004,2.232)
        frame.box(trim,cx,y+.047,2.236,1.056,.030,.02)
        frame.box(seal,cx,y+.030,2.236,1.056,.004,.02)
        # Each pair of rings describes a real opening, with no opaque layer
        # bridging the window. The glass is a single thin, two-sided sheet.
        def rectangle(x1,x2,z1,z2,plane):
            return [(cx+x1,plane,z1),(cx+x2,plane,z1),
                    (cx+x2,plane,z2),(cx+x1,plane,z2)]
        outer = (-.538,.538,.021,2.242)
        opening = (.014,.289,.802,1.946)
        cut_x = cx+(opening[0]+opening[1])*.5
        cut_z = (opening[2]+opening[3])*.5
        panes.face(high, rectangle(-.534,.534,2.338,2.882,y))
        panes.face(glass,rectangle(.019,.284,.808,1.94,y))
        for side,paint,bead in ((1,enamel,trim),(-1,red,umber)):
            skin = y+side*.028
            a = rectangle(*outer,skin)
            b = rectangle(*opening,skin)
            a0 = rectangle(*outer,y)
            b0 = rectangle(*opening,y)
            for i in range(4):
                j=(i+1)%4
                for vs in ([a[i],a[j],b[j],b[i]], [a0[i],a0[j],a[j],a[i]],
                           [b0[j],b0[i],b[i],b[j]]):
                    leaf.face(paint,vs if side<0 else vs[::-1])
            for sign in (-1,1):
                leaf.box(bead,cut_x+.138*sign,y+side*.022,cut_z,.023,.034,1.167)
                leaf.box(seal,cut_x+.128*sign,y+side*.005,cut_z,.012,.010,1.135)
                leaf.box(bead,cut_x,y+side*.022,cut_z+.572*sign,.253,.034,.024)
                leaf.box(seal,cut_x,y+side*.005,cut_z+.562*sign,.253,.010,.016)
            # Rose and lock escutcheon are physically backed by the door leaf.
            axis = cx+.455
            def cylinder(m,x,z,dep1,dep2,r,n=20):
                hardware.bar(m,(x,y+side*dep1,z),(x,y+side*dep2,z),r,n)
            cylinder(dark,axis,1.047,.028,.031,.034)
            cylinder(silver,axis,1.047,.031,.038,.032)
            cylinder(silver,axis,1.047,.038,.095,.014)
            cylinder(silver,axis,.954,.028,.035,.024)
            cylinder(brass,axis,.954,.035,.037,.0155)
            hardware.box(seal,axis,y+side*.0375,.953,.003,.0018,.019)
            hardware.bar(silver,(axis+.004,y+side*.088,1.047),
                         (axis-.128,y+side*.088,1.047),.012,16)
            cylinder(silver,axis-.124,1.047,.067,.090,.0115)
            for dx in (-.024,.024):
                cylinder(dark,axis+dx,1.047,.038,.039,.0034,12)
                hardware.box(silver,axis+dx,y+side*.039,1.047,.005,.001,.0009)
        for z in (.239,1.156,2.013):
            pivot = cx-.54
            for i in (-1,0,1):
                hardware.bar(silver,(pivot,y-.036,z+.034*i-.0165),
                             (pivot,y-.036,z+.034*i+.0165),.008,14)
            hardware.box(dark,pivot+.017,y-.0295,z,.035,.003,.098)
            hardware.box(dark,pivot-.017,y-.030,z,.032,.006,.098)
            for dx in (-.022,.022):
                for s in (-1,1):
                    hardware.bar(silver,(pivot+dx,y-.035,z+s*.031),
                                 (pivot+dx,y-.031,z+s*.031),.0037,12)
        frame.finish('1405 · '+label+'门框及门槛',col,.0011)
        leaf.finish('1405 · '+label+'双面门扇及窗套',col,.0008)
        hardware.finish('1405 · '+label+'压把锁与三组合页',col,.00048)
        panes.finish('1405 · '+label+'上亮与观察窗玻璃',col)
    _notices(col,silver)


def _notices(col,silver):
    # From the corridor the reading direction is -X. All printed elements
    # sit on the +Y side of the front door or on its upper crossbar.
    paper=mat('门牌 · 象牙白覆膜','f1f1e6',.42)
    black=mat('门牌 · 黑墨','17202a',.65)
    navy=mat('门贴 · 靛蓝','18376a',.56)
    red=mat('门贴 · 朱砂','bd3730',.51)
    cream=mat('门贴 · 米黄','f6ecd5',.57)
    gold=mat('门贴 · 金线','edbd64',.42,.17)
    sky=mat('门贴 · 晴蓝','6391b6',.52)
    b=Mesh()
    def print_line(body,x,z,w,h,m,plane=7.731,style='hei'):
        text(col,body,(x,plane,z),'+Y',w,h,m,style=style,depth=.00024)
    # A room-number strip spanning the lower edge of the glazed transom.
    b.box(silver,1.01,7.813,2.341,.684,.010,.108)
    b.box(paper,1.01,7.819,2.341,.673,.003,.098)
    for x in (.693,1.327):
        b.bar(silver,(x,7.820,2.333),(x,7.8215,2.333),.0036,14)
    print_line('1405',1.175,2.341,.203,.063,black,7.8208)
    b.box(sky,1.023,7.82074,2.341,.002,.00035,.061)
    print_line('高三 · 21班',.864,2.341,.257,.054,black,7.8208)
    # A pair of laminated notices with dark blue headers.
    for x,m,title in ((1.222,red,'数学特色学科教室'),(.801,black,'高三物理特色学科教室')):
        b.box(paper,x,7.7289,2.064,.411,.0018,.128)
        b.box(navy,x,7.730,2.103,.4,.0004,.041)
        b.box(gold,x,7.730,2.078,.398,.0004,.003)
        print_line('肥城市第一高级中学',x,2.103,.222,.020,paper,7.73045)
        print_line(title,x,2.041,.354,.044,m,7.73045)
    # Four quadrants as in the photograph, with illustrated books and
    # short learning prompts instead of photographs or identifying labels.
    b.box(cream,.789,7.72865,1.702,.359,.0013,.567)
    for x,z,m,title,lines in (
        (.702,1.841,red,'勤  学',('今日事，今日毕','读书贵有恒','常温故，知新意','积小步，至千里')),
        (.876,1.563,navy,'善  思',('带着问题阅读','试着独立求解','与同学交流','用自己的话归纳'))):
        b.box(m,x,7.7301,z,.174,.0004,.277)
        print_line(title,x,z+.092,.106,.031,cream,7.7305,'kai')
        b.box(gold,x,7.7304,z+.061,.13,.0002,.0014)
        for i,line in enumerate(lines):
            print_line(line,x,z+.029-.035*i,.131,.015,cream,7.7305,'song')
        b.box(gold,x,7.7304,z-.108,.047,.0002,.0014)
    for x,z,m,caption in ((.876,1.841,navy,'开卷有益'),(.702,1.563,red,'学以致用')):
        for side in (-1,1):
            # Curved, fanned leaves with a cover and a few ink strokes.
            for k,color in enumerate((m,gold,paper)):
                w=.068-.006*k
                vs=[]
                fs=[]
                for i in range(13):
                    t=i/12
                    h=z-.032+.005*k+.019*t+.009*sin(t*3.14159)
                    for dz in (0,.075):
                        vs.append((x+side*w*t,7.7302+k*.00036,h+dz))
                    if i:
                        q=2*i
                        face=(q-2,q-1,q+1,q)
                        fs.append(face if side>0 else face[::-1])
                b.add(color,vs,fs)
            for i in range(4):
                x0=x+side*.009
                b.bar(sky,(x0,7.73113,z-.004+i*.012),
                      (x0+side*.038,7.73113,z+.007+i*.012),.00069,5)
        for j in range(6):
            a=tau*(j+.5)/12
            b.bar(gold,(x+.044*cos(a),7.7304,z+.074+.036*sin(a)),
                  (x+.054*cos(a),7.7304,z+.074+.046*sin(a)),.0012,6)
        print_line(caption,x,z-.079,.126,.026,m,7.7305,'kai')
    b.finish('1405 · 门牌、特色教室条牌与读书门贴',col)
