"""附楼群。先在同一命名空间加载 base.py，坐标原点为南门。"""
def build_annexes():
    state=random.getstate()
    random.seed(9237)
    ivory=mat('前院 | 淡黄色外墙砖','dfc9a2',.65,0,.004,5,.09)
    ochre=mat('前院 | 暖黄山墙','cda877',.57,0,.004,6,.12)
    cocoa=mat('前院 | 熟褐釉砖','885846',.43,.04,.003,12,.19)
    bronze=mat('前院 | 古铜窗型材','64534a',.3,.45)
    cap=mat('前院 | 石板瓦','403e43',.44,.16,.006,9,.18)
    blue=mat('连廊 | 彩钢蓝瓦','497aa8',.41,.26,.003,11,.15)
    zinc=mat('北区 | 浅蓝彩钢','9eb8c2',.42,.22,.003,6,.15)
    shale=mat('场馆 | 深褐金属','654b45',.4,.29,.004,8,.11)
    skylight=[mat('前院 | 采光玻璃 %02d'%i,c,.16,.63)
              for i,c in enumerate(('78979c','6d8d92','8ba4a4','65858c'))]
    floor=3.66

    def place(t,name,x,y):
        o=t.done(name)
        o.data.transform(Matrix.Translation((-x,-y,0)))
        o.location=(x,y,0)

    def facade(t,x,y,length,height,ang,levels,entry=False,rich=False,
               trim=pale,mode='school',accent=ochre):
        # Local coordinates are wall tangent, outward normal and elevation.
        c,s=cos(ang),sin(ang)
        def pt(a,b,z):
            return (x+c*a+s*b,y+s*a-c*b,z)
        def bar(m,a,b,z,w,d,h):
            t.box(m,*pt(a,b,z),w,d,h,ang)
        side=length*.5
        bar(basalt,0,.045,.286,length+.12,.113,.685)
        bar(trim,0,.102,.651,length+.30,.219,.092)
        bar(trim,0,.105,height-.224,length+.265,.213,.172)
        bar(trim,0,0,height+.25,length+.04,.23,.56)
        bar(cement,0,0,height+.565,length+.12,.34,.092)
        k=max(3,round((length-1.36)/(3.9 if rich else 4.16)))
        if entry and k%2==0:
            k+=1
        spacing=(length-1.36)/k
        fw=min(2.76,spacing*.71)
        for side_sign in (-1,1):
            offset=side_sign*(side-.316)
            bar(trim,offset,.042,height*.50,.69,.197,height-.07)
            bar(accent,offset,.135,.73,.79,.166,.16)
            bar(accent,offset,.135,height-.42,.79,.166,.214)
            if length>18:
                ax=side_sign*(side-.803)
                t.rod(alum,pt(ax,.205,.24),pt(ax,.205,height+.12),.074,n=7)
                for lvl in range(levels):
                    bar(dark,ax,.194,lvl*floor+.91,.194,.187,.052)
        for lvl in range(levels):
            zz=lvl*floor
            if lvl:
                bar(trim,0,.057,zz+.194,length,.138,.104)
                if rich:
                    bar(accent,0,.056,zz+.049,length,.12,.131)
            for j in range(k):
                a=(j-(k-1)*.5)*spacing
                if entry and abs(a)<1.95:
                    continue
                if mode=='hall':
                    bar(bronze,a,.069,zz+2.165,fw+.185,.178,2.87)
                    bar(pick(curtain),a,.166,zz+2.165,fw,.042,2.71)
                    for dz in (1.761,2.97):
                        bar(alum,a,.204,zz+dz,fw+.025,.041,.057)
                    for dx in (-.25,.25):
                        bar(bronze,a+dx*fw,.208,zz+2.165,.055,.053,2.79)
                    if lvl==levels-1:
                        bar(trim,a,.273,zz+3.515,fw+.394,.59,.105)
                else:
                    unitwin(t,*pt(a,0,zz+2.15),fw,2.027,detail=rich,ang=ang)
                    if rich and (j+1)%2==0 and j+1<k and abs(a+spacing/2)>2.65:
                        bar(trim,a+spacing/2,.088,zz+1.967,.294,.19,3.46)
                    # Window shades and occasional split-unit condensers.
                    if rich and mode=='school':
                        bar(trim,a,.187,zz+3.276,fw+.35,.492,.103)
                    if rand()<.128 and lvl>0 and fw>2.35:
                        bar(edge,a+.66,.258,zz+.68,.84,.42,.506)
                        bar(alum,a+.66,.472,zz+.68,.793,.023,.402)
                        for off in (-.135,-.068,0,.068,.135):
                            bar(basalt,a+.69,.49,zz+.68+off,.585,.021,.022)
        if entry:
            # Central stair glazing, a free-standing portico and staggered steps.
            w=min(4.57,spacing+.433)
            bar(accent,0,.163,height/2,w+1.12,.376,height+.642)
            bar(bronze,0,.359,height/2+.36,w,.112,height-.204)
            for j in range(levels):
                z=j*floor
                for ix in (-1.5,-.5,.5,1.5):
                    bar(pick(curtain),ix*w/4,.438,z+1.984,w/4-.052,.06,3.246)
                bar(alum,0,.499,z+2.851,w,.083,.08)
                bar(trim,0,.49,z+3.68,w+.221,.202,.247)
                if j==0:
                    for ix in (-1,0,1):
                        bar(edge,ix*w/4,.488,z+1.69,.074,.112,2.574)
                    for ix in (-1,1):
                        bar(silver,ix*.156,.58,1.544,.043,.041,.652)
            for side_sign in (-1,1):
                a=(w/2+.322)*side_sign
                bar(trim,a,.301,height/2+.294,.479,.674,height+.557)
                bar(basalt,a,2.161,.539,.582,.561,.554)
                bar(trim,a,2.161,1.992,.407,.396,2.904)
            bar(trim,0,.204,height+.697,w+1.634,.987,.264)
            bar(cement,0,1.286,3.482,w+1.895,2.763,.146)
            bar(trim,0,1.39,3.629,w+2.12,2.94,.235)
            bar(accent,0,1.382,3.784,w+2.15,2.921,.124)
            for j in range(3):
                d=3.358-j*.388
                bar(cement if j==0 else basalt,0,d/2,j*.138+.058,w+2.47-j*.47,d,.164)
                bar(trim,0,d-.012,j*.138+.137,w+2.47-j*.47,.066,.042)

    def block(t,x,y,w,d,n,wall=ivory,accent=ochre,entry=0,rich=False,
              faces=(0,1,2,3),mode='school',top=felt):
        h=floor*n+.265
        t.box(wall,x,y,(h-.21)/2,w,d,h+.21)
        t.box(pale,x,y,h-.07,w+.684,d+.684,.179)
        t.box(top,x,y,h+.073,w-.157,d-.157,.139)
        for which,xx,yy,ll in ((0,x,y-d/2,w),(1,x+w/2,y,d),
                               (2,x,y+d/2,w),(3,x-w/2,y,d)):
            if which in faces:
                facade(t,xx,yy,ll,h,which*pi/2,n,entry==which,rich,pale,mode,accent)
        return h

    def equipment(t,x,y,w,d,z,stairs=True):
        if stairs:
            # Access headhouse with ventilating louvres and an overhanging cap.
            for xi in (-1,1):
                xx=x+xi*(w*.5-4.84)
                yy=y+d*.258
                t.box(sand,xx,yy,z+1.27,5.036,4.28,2.526)
                t.box(pale,xx,yy,z+2.554,5.475,4.672,.177)
                t.box(felt,xx,yy,z+2.667,5.284,4.57,.09)
                t.box(basalt,xx-.736,yy-2.16,z+1.18,1.206,.145,2.229)
                t.box(dark,xx+.927,yy-2.15,z+1.586,1.205,.126,.76)
                for k in range(5):
                    t.box(alum,xx+.927,yy-2.229,z+1.289+k*.141,1.255,.056,.036)
        for j in range(max(2,int(w/8))):
            xx=x-w*.36+j*(w*.72)/(max(2,int(w/8))-1)
            yy=y-d*.294
            t.box(basalt,xx,yy,z+.193,1.97,1.251,.234)
            t.box(alum,xx,yy,z+.55,1.709,1.025,.56)
            for offset in (-.415,.415):
                t.rod(dark,(xx+offset,yy,z+.82),(xx+offset,yy,z+.856),.338,n=11,smooth=False)
                t.rod(edge,(xx+offset,yy,z+.85),(xx+offset,yy,z+.884),.101,n=8,smooth=False)
            if j>0:
                t.rod(alum,(last,yy,z+.358),(xx,yy,z+.358),.052,n=7)
            last=xx

    def vault(t,x,y,w,d,z,rise,skin,along_y=False,glass=False,stands=False):
        # Arched roofing and its actual transverse trusses. The long axis is u.
        def coord(a,b,h):
            return (x-b,y+a,z+h) if along_y else (x+a,y+b,z+h)
        def p(a,b):
            return coord(a,b,rise*(1-(2*b/d)**2))
        nx=round(w/(2.48 if glass else 3.04))
        ny=12
        for j in range(ny):
            lo=d*(j/ny-.5)
            hi=lo+d/ny
            for i in range(nx):
                u=w*(i/nx-.5)
                v=u+w/nx
                m=pick(skylight) if glass else skin
                t.face(m,p(u,lo),p(v,lo),p(v,hi),p(u,hi))
                if glass or j%3==0:
                    t.rod(alum if glass else edge,p(u,lo),p(v,lo),.041,n=6)
                t.rod(alum if glass else skin,p(u,lo),p(u,hi),.049 if glass else .072,n=6)
                if i==nx-1:
                    t.rod(edge,p(v,lo),p(v,hi),.087,n=6)
            for sgn in (-1,1):
                end=sgn*w/2
                t.face(roof if not glass else skylight[0],coord(end,lo,-.204),
                       coord(end,hi,-.204),p(end,hi),p(end,lo))
        for sign in (-1,1):
            b=d*.5*sign
            t.rod(edge,p(-w/2,b),p(w/2,b),.12,n=8)
            if stands:
                k=round(w/5.2)
                for i in range(k+1):
                    a=(w-.94)*(i/k-.5)
                    t.rod(alum,coord(a,b*.92,-z-.17),coord(a,b*.92,-.04),.125,n=8)
                    for shift in (-.66,.66):
                        t.rod(alum,coord(a,b*.92,-.911),coord(a+shift,b*.92,-.057),.064,n=6)
                        t.rod(dark,coord(a,b*.92,-z-.1),coord(a,b*.92,-z+.39),.192,n=7)
                    if sign==1:
                        t.rod(edge,coord(a,-b,-.144),coord(a,b,-.144),.092,n=7)

    group('前院 · 东西两翼')
    # The west building wraps around the octagonal hall. Open courtyard to west.
    peach=mat('西南钟塔 | 米杏面砖','e1c4b4',.56,0,.003,11,.093)
    mocha=mat('西南钟塔 | 砖缝','936f62',.62)
    garnet=mat('西南钟塔 | 绛红檐','84252a',.46,.12,.002,7,.09)
    carmine=mat('西南钟塔 | 铅笔漆','93262b',.33,.21,.002,8,.05)
    ruby=mat('西南钟塔 | 深红','66151a',.39,.12)
    enamel=mat('西南钟塔 | 奶白釉面','f3dfc4',.36,.11)
    ink=mat('西南钟塔 | 宝蓝钟面','122653',.38,.21)
    bezel=mat('西南钟塔 | 银灰包框','ada9a5',.33,.48)
    led=mat('西南楼 | LED屏','17191c',.42,.27,.001,33,.08)
    marker=mat('钟塔夜光','f1d5cb',.34,.12)
    diode=marker.node_tree.nodes.get('Principled BSDF')
    diode.inputs['Emission Color'].default_value=(1.,.015,.075,1.)
    diode.inputs['Emission Strength'].default_value=0.
    local_state=random.getstate()
    t=Batch()
    h=block(t,-67.4,17,48.6,11.35,4,wall=peach,accent=garnet,entry=None,rich=True,faces=(0,2,3),top=cap)
    t.box(garnet,-67.4,11.15,14.854,48.68,.58,.658)
    t.box(garnet,-67.4,11.188,.548,48.68,.437,1.14)
    for lvl in (1,2,3):
        t.box(pale,-67.4,11.126,lvl*floor+.16,48.64,.513,.254)
    block(t,-39.97,31.06,10.62,27.934,4,wall=peach,entry=None,rich=True,faces=(3,),top=cap)
    block(t,-88.52,31.44,6.385,17.4,2,entry=None,faces=(1,2,3))
    t.box(sand,-59.87,25.542,5.47,9.85,6.88,11.184)
    t.box(pale,-59.87,25.542,11.088,10.18,7.11,.28)
    t.box(felt,-59.87,25.542,11.253,9.85,6.89,.12)
    equipment(t,-68.24,17,43.15,10.65,h,False)
    place(t,'西南 · 围合式教学楼',-64,26)

    # Plaza side. The short north and south ends turn into the east wall.
    # The screen sits on the third storey, between two rounded stair towers.
    t=Batch()
    def porthole(x,y,z,theta,r=.791):
        def point(u,v,w):
            return (x+cos(theta)*v-sin(theta)*u,y+sin(theta)*v+cos(theta)*u,z+w)
        t.rod(basalt,point(0,-.064,0),point(0,.042,0),r+.079,n=44,smooth=False)
        t.rod(edge,point(0,.042,0),point(0,.109,0),r+.03,n=44,smooth=False)
        t.rod(pick(windows),point(0,.109,0),point(0,.123,0),r-.019,n=44,smooth=False)
        for u in (-.267,.267):
            half=sqrt((r-.01)**2-u*u)
            t.box(edge,*point(u,.148,0),.059,.054,2*half,theta+pi/2)
        for w in (-.315,.35):
            half=sqrt((r-.01)**2-w*w)
            t.box(edge,*point(0,.149,w),2*half,.055,.051,theta+pi/2)

    # South-facing circular windows and white reveals on the second stair drum.
    for m,z1,z2,r in [(peach,-.19,15.48,1.989),(garnet,-.1,.566,2.042),
                        (pale,15.48,15.582,2.039),(cap,15.582,15.608,1.938)]:
        t.rod(m,(-44.094,12.161,z1),(-44.094,12.161,z2),r,n=56,smooth=False)
    for j in range(4):
        porthole(-44.094,10.189,j*floor+2.15,-pi/2,.681)
    for i,yy in enumerate((20.634,42.655)):
        xx=-34.712
        def drum(m,z1,z2,r):
            t.rod(m,(xx,yy,z1),(xx,yy,z2),r,n=60,smooth=False)
        drum(peach,-.15,16.207,2.516)
        drum(basalt,-.04,.55,2.549)
        drum(pale,16.207,16.29,2.58)
        drum(felt,16.29,16.315,2.434)
        if i:
            t.box(peach,-39.975,42.591,8.05,10.531,5.157,16.307)
            t.box(pale,-39.975,42.591,16.235,10.531,5.221,.086)
            t.box(felt,-39.975,42.591,16.292,10.491,5.104,.051)
        for z in (.57,2.25,3.936,5.91,7.604,9.562,11.269,13.24,14.945):
            drum(mocha,z,z+.033,2.535)
            if i:
                t.box(mocha,-39.975,45.183,z+.0165,10.531,.033,.033)
        for j in range(4):
            theta=.16 if not i else .25
            porthole(xx+2.49*cos(theta),yy+2.49*sin(theta),j*floor+2.163,theta,.742)
            if i:
                unitwin(t,-42.08,45.182,j*floor+2.173,2.448,2.057,ang=pi)
        if i:
            t.box(cement,-41.74,45.952,3.425,4.27,1.895,.204)
            t.box(garnet,-41.74,45.952,3.537,4.34,1.922,.117)

    for j in range(5):
        z=.256+floor*j
        t.box(mocha,-34.495,31.71,z, .371,18.26,.112)
        t.box(peach,-34.488,31.71,z+.096,.414,18.26,.109)
    t.box(garnet,-34.27,31.71,14.877,1.293,18.538,.397)
    t.box(cap,-34.221,31.71,15.132,1.524,18.592,.171)
    t.box(edge,-33.479,31.71,15.23,.08,18.641,.1)
    for i in range(8):
        yy=31.71+(i-3.5)*2.279
        for j in range(4):
            if j==2 and 1<i<6:
                continue
            if j==0 and i in (3,4):
                t.box(bronze,-34.561,yy,1.63,.23,2.184,3.142)
                for s in (-1,1):
                    t.box(windows[0],-34.429,yy+s*.513,1.64,.063,.961,2.86)
                    t.box(edge,-34.364,yy+s*.513,2.73,.077,.95,.081)
                    t.rod(silver,(-34.308,yy+s*.095,1.01),(-34.308,yy+s*.095,1.74),.025,n=7)
            else:
                unitwin(t,-34.647,yy,j*floor+2.111,1.553,2.126,ang=pi/2)
            if j in (1,3) and i in (0,2,5):
                z=j*floor+.81
                t.box(pale,-34.349,yy,z,.473,.86,.539)
                t.box(alum,-34.104,yy,z,.055,.781,.46)
                t.rod(basalt,(-34.075,yy-.134,z),(-34.047,yy-.134,z),.205,n=18,smooth=False)
                for k in range(6):
                    t.box(edge,-34.031,yy,z+(k-2.5)*.071,.026,.78,.014)
        t.box(peach,-34.369,yy-1.1395,7.57,.639,.268,14.57)
        for k in range(4):
            t.box(mocha,-34.042,yy-1.1395,.25+k*floor,.025,.269,.059)
    for j in range(3):
        t.box(cement,-33.94,31.71,.07+.128*j,2.94-.59*j,6.34-.34*j,.151)
    t.box(dark,-33.874,31.71,9.456,.49,10.975,3.594)
    t.box(bezel,-33.58,31.71,9.456,.17,11.01,3.627)
    t.box(shad,-33.47,31.71,9.456,.107,10.689,3.361)
    for j in range(15):
        for k in range(5):
            t.box(led,-33.401,31.71+(j-7)*.706,9.456+(k-2)*.654,.038,.697,.647)
    place(t,'西南 · 圆窗山墙与校园电子屏',-40,31.71)

    # Four outward-facing square clocks are mounted diagonally on a round core.
    # The two gallery rails are individual steel bars, including their top hoops.
    t=Batch()
    tx,ty=-40.,17.
    def polar(a,r,z):
        return tx+cos(a)*r,ty+sin(a)*r,z
    def stack(m,lo,hi,r,rt=None,n=96):
        # Flat cap normals stop the rim from bleeding into the cylinder.
        rt=r if rt is None else rt
        t.add(m,[polar(i*tau/n,rad,z) for z,rad in ((lo,r),(hi,rt)) for i in range(n)],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],n>=24)
        t.face(m,*(polar(-i*tau/n,r,lo) for i in range(n)))
        t.face(m,*(polar(i*tau/n,rt,hi) for i in range(n)))
    def rail(r,z,count):
        for k in range(count):
            a=k*tau/count
            b=(k+1)*tau/count
            t.rod(alum,polar(a,r,z-.027),polar(a,r,z+1.025),.031 if k%6==0 else .019,n=6)
            for zh,rh in ((.115,.018),(1.02,.037)):
                t.rod(alum,polar(a,r,z+zh),polar(b,r,z+zh),rh,n=6)
    def ribbon(r,z1,z2,n,cross):
        for k in range(n):
            a=tau*(k+.5)/n
            w=2*r*sin(pi/n)
            rr=r*cos(pi/n)
            t.box(pick(windows),*polar(a,rr,(z1+z2)/2),w+.009,.074,z2-z1,a+pi/2)
            t.box(edge,*polar(a-pi/n,r+.011,(z1+z2)/2),.062,.119,z2-z1,a+pi/2)
            if cross:
                t.box(alum,*polar(a,rr+.045,z1+(z2-z1)*.679),w+.016,.091,.06,a+pi/2)
    stack(peach,-.179,3.564,4.632)
    stack(garnet,-.12,.53,4.672)
    ribbon(4.693,.535,3.468,32,True)
    for i in range(12):
        a=i*tau/12
        t.rod(peach,polar(a,5.42,.22),polar(a,5.42,3.61),.193,n=12)
        t.rod(garnet,polar(a,5.42,-.08),polar(a,5.42,.498),.245,n=12)
    stack(peach,3.51,17.244,5.89)
    stack(pale,3.42,3.618,6.325)
    stack(peach,3.607,3.97,6.221)
    stack(cap,3.971,4.025,6.203)
    for j in range(3):
        z=5.52+floor*j
        stack(mocha,z-.091,z+.011,5.939)
        ribbon(5.982,z,z+2.319,40,True)
        stack(pale,z+2.318,z+2.437,5.999)
    stack(peach,15.161,17.283,6.006)
    stack(peach,17.281,17.372,6.061)
    stack(felt,17.37,17.392,5.877)
    rail(5.922,17.371,168)
    stack(peach,17.38,19.148,2.732)
    ribbon(2.793,17.411,19.12,20,False)
    for k in range(8):
        a=k*tau/8
        t.box(peach,*polar(a,2.815,18.25),.335,.204,1.762,a+pi/2)
    stack(bezel,19.018,19.216,4.631,4.72)
    stack(peach,19.214,23.599,4.639)
    ribbon(4.696,21.229,23.012,32,False)
    stack(peach,22.997,23.746,4.72)
    stack(pale,23.74,23.81,4.765)
    stack(felt,23.805,23.828,4.581)
    rail(4.634,23.811,132)
    place(t,'西南 · 钟塔双层回廊及环窗',tx,ty)

    t=Batch()
    for quadrant in range(4):
        a=pi/4+quadrant*pi/2
        def dial(u,d,v):
            return (tx+d*cos(a)-u*sin(a),ty+d*sin(a)+u*cos(a),21.36+v)
        def frame(m,d,w,b):
            t.box(m,*dial(0,d,0),w,b,w,a+pi/2)
        frame(peach,4.343,3.987,1.18)
        frame(bezel,4.899,3.824,.142)
        frame(dark,4.98,3.295,.065)
        frame(ink,5.017,3.193,.039)
        # The references have baton indices, doubled at the quarters.
        for i in range(60):
            b=i*tau/60
            if i%5:
                t.rod(bezel,dial(1.358*sin(b),5.05,1.358*cos(b)),
                      dial(1.431*sin(b),5.05,1.431*cos(b)),.012,n=6)
                continue
            for off in ((-.071,.071) if i%15==0 else (0.,)):
                def index(r):
                    return dial(r*sin(b)+off*cos(b),5.082,r*cos(b)-off*sin(b))
                t.rod(marker,index(.986),index(1.411),.046 if i%15==0 else .061,n=8)
        t.rod(bezel,dial(0,5.045,0),dial(0,5.112,0),.286,n=40,smooth=False)
        # All four faces carry the same time, 04:37.
        for b,length,width,d in ((tau*(4+37/60)/12,.893,.096,5.151),
                                 (tau*37/60,1.213,.069,5.235)):
            t.rod(marker,dial(-.18*sin(b),d,-.18*cos(b)),
                  dial(length*sin(b),d,length*cos(b)),width,width*.49,n=10)
        t.rod(garnet,dial(0,5.097,0),dial(0,5.301,0),.122,n=24,smooth=False)
        t.rod(marker,dial(0,5.288,0),dial(0,5.33,0),.062,n=20,smooth=False)
    place(t,'西南 · 四面宝蓝钟盘与夜光时标',tx,ty)

    t=Batch()
    stack(ruby,23.817,24.024,1.213)
    stack(carmine,24.017,26.302,1.118)
    t.box(ruby,tx+1.095,ty,24.911,.054,.56,1.972)
    t.box(dark,tx+1.139,ty,24.89,.052,.456,1.841)
    stack(ruby,26.226,26.387,1.293,n=12)
    for lo,hi,ra,rb in [(26.367,30.603,1.271,1.271),
                       (30.603,30.893,1.271,1.159),
                       (30.893,32.926,1.159,1.159)]:
        for k in range(12):
            a=(k-.5)*pi/6
            b=(k+.5)*pi/6
            t.face(carmine if k%2 else enamel,polar(a,ra,lo),polar(b,ra,lo),
                   polar(b,rb,hi),polar(a,rb,hi))
    stack(carmine,32.923,33.142,1.164,1.138,n=12)
    stack(carmine,33.141,34.727,1.139,.296,n=32)
    stack(ruby,34.726,34.846,.302,.162,n=24)
    t.rod(silver,(tx,ty,34.83),(tx,ty,36.6),.041,.018,n=10)
    place(t,'西南 · 红白铅笔尖与避雷针',tx,ty)
    random.setstate(local_state)

    t=Batch()
    for x,y,r,n,levels,start,roof_h in [(-60,36,9.659,8,3,pi/8,3.418)]:
        h=floor*levels+.29
        def ringpoint(i,radius,z):
            a=start+tau*i/n
            return x+radius*cos(a),y+radius*sin(a),z
        def belt(m,r1,r2,z1,z2):
            t.add(m,[ringpoint(i,rr,z) for rr,z in ((r1,z1),(r2,z2)) for i in range(n)],
                  [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+
                  [tuple(reversed(range(n))),tuple(range(n,2*n))])
        belt(ochre,r,r,-.17,h)
        belt(basalt,r+.15,r+.15,-.14,.651)
        for j in range(levels):
            zz=floor*j
            belt(pale,r+.248,r+.248,zz+.596,zz+.772)
            belt(pale,r+.192,r+.192,zz+3.143,zz+3.334)
            belt(cocoa,r+.109,r+.109,zz+3.334,zz+3.493)
            for i in range(n):
                a=start+tau*(i+.5)/n
                chord=2*r*sin(pi/n)
                apothem=r*cos(pi/n)
                ax,ay=x+apothem*cos(a),y+apothem*sin(a)
                if n==8:
                    for shift in (-1.78,1.78):
                        unitwin(t,ax-shift*sin(a),ay+shift*cos(a),zz+2.017,2.877,2.064,ang=a+pi/2)
                else:
                    t.box(pick(curtain),ax+.044*cos(a),ay+.044*sin(a),zz+1.966,
                          chord-.034,.092,2.372,a+pi/2)
                    t.box(alum,ax+.103*cos(a),ay+.103*sin(a),zz+2.447,
                          chord+.023,.07,.078,a+pi/2)
                    xx,yy,alt=ringpoint(i,r+.105,zz+1.94)
                    t.box(edge,xx,yy,alt,.083,.145,2.391,a+pi/2)
        belt(pale,r+.07,r+.538,h-.34,h+.02)
        belt(cement,r+.567,r+.59,h+.016,h+.209)
        belt(cap,r+.655,r*.264,h+.20,h+roof_h)
        for i in range(n):
            t.rod(roof,ringpoint(i,r+.655,h+.216),ringpoint(i,r*.264,h+roof_h+.036),
                  .073 if n==8 else .038,n=7)
        belt(bronze,r*.272,r*.272,h+roof_h,h+roof_h+.348)
        belt(cap,r*.299,r*.059,h+roof_h+.321,h+roof_h+.942)
        t.rod(silver,(x,y,h+roof_h+.904),(x,y,h+roof_h+1.85),.057,.02,n=9)
    place(t,'西南 · 八角厅',-60,36)

    def low_wing(t,cx,cy,w,d,arcade=False):
        # Three-storey wings from the front aerial and trellis photographs.
        h=3*floor+.34
        inset=3.181 if arcade else 0.
        t.box(peach,cx+inset/2,cy,1.673,w-inset,d,3.633)
        t.box(peach,cx,cy,(h+3.436)/2,w,d,h-3.436)
        t.box(cap,cx,cy,h+.117,w+.482,d+.482,.244)
        for i in range(4):
            ang=i*pi/2
            cs,sn=cos(ang),sin(ang)
            side=(w if i%2==0 else d)
            dist=(d if i%2==0 else w)/2
            def bar(m,u,f,z,width,depth,ht):
                t.box(m,cx+u*cs+(dist+f)*sn,cy+u*sn-(dist+f)*cs,z,width,depth,ht,ang)
            bar(garnet,0,.081,h-.077,side+.532,.422,.287)
            bar(pale,0,.11,h+.127,side+.574,.523,.142)
            bar(cap,0,.06,h+.376,side+.432,.256,.4)
            for sg in (-1,1):
                bar(pale,sg*(side/2-.319),.035,h/2,.78,.373,h)
                bar(garnet,sg*(side/2-.319),.081,.506,.887,.487,1.121)
            count=round((side-1.5)/3.45)
            step=(side-1.5)/count
            for j in range(3):
                base=j*floor
                offset=-inset if j==0 and i==3 else 0.
                across=side-inset if j==0 and i%2==0 else side
                xmid=inset*cs/2 if j==0 and i%2==0 else 0.
                if j==0:
                    bar(garnet,xmid,offset+.058,.464,across,.18,1.031)
                else:
                    bar(pale,0,.095,base+.081,side,.318,.217)
                for z in (base+1.028,base+3.344):
                    bar(garnet,xmid,offset+.091,z,across,.213,.112)
                for k in range(count):
                    u=(k-(count-1)/2)*step
                    if j==0 and i%2==0 and u*cs<-side/2+inset+1.07:
                        continue
                    width=step*(.519 if i%2 else .641)
                    # Red window surrounds with fine vertical grilles.
                    bar(garnet,u,offset+.066,base+2.182,width+.244,.134,2.341)
                    bar(pick(windows),u,offset+.154,base+2.182,width,.061,2.205)
                    bar(edge,u,offset+.204,base+2.707,width,.062,.069)
                    bar(edge,u,offset+.211,base+2.186,.071,.063,2.209)
                    if i in (0,3):
                        for idx in (-2,-1,1,2):
                            bar(alum,u+idx*width/5,offset+.222,base+2.186,.024,.044,2.206)
                    if k%2==0 and k+1<count and j>0 and i in (0,3):
                        for z in (base+1.615,base+2.631):
                            bar(pale,u+step*.5,.282,z,.857,.483,.651)
                            bar(alum,u+step*.5,.531,z,.787,.036,.552)
                            a=u+step*.5-.083
                            x=cx+a*cs+(dist+.55)*sn
                            y=cy+a*sn-(dist+.55)*cs
                            t.rod(basalt,(x,y,z),(x+sn*.03,y-cs*.03,z),.234,n=12,smooth=False)
                            for off in range(-3,4):
                                bar(edge,a,.59,z+off*.057,.46,.028,.022)
            if i in (0,3):
                for k in range(0,count+1,2):
                    u=(k-count/2)*step
                    bar(pale,u,.222,h*.5,.46,.581,h)
                    bar(garnet,u,.22,.464,.536,.612,1.02)
                    if arcade and i==3:
                        bar(pale,u,-.175,1.768,.5,.907,3.531)
                        bar(garnet,u,-.169,.473,.578,.968,.986)
                if arcade and i==3:
                    bar(pale,0,-1.266,3.503,side,4.095,.316)
                    bar(granite_walk,0,-1.399,.061,side,4.523,.188)
                    bar(garnet,0,.711,3.541,side+.1,.315,.27)
        return h
    granite_walk=mat('前院 | 架空层地砖','a6a19c',.56,0,.008,3,.16)
    t=Batch()
    h=low_wing(t,68,21,37,29,True)
    for side in (-1,1):
        t.box(cement,68+12.67*side,21,h+.527,.47,14.02,.874)
        t.box(cement,68,21+6.756*side,h+.527,25.1,.406,.874)
    skylight=[mat('东南楼 | 浅蓝采光板 %02d'%i,c,.225,.34) for i,c in
              enumerate(('98baca','90b9cc','9ec2cd','93b5bc'))]
    vault(t,68,21,25.22,13.732,h+.957,1.353,skylight[0],glass=True)
    equipment(t,68,13.151,31.23,11.677,h,False)
    place(t,'东南 · 中庭采光顶',68,21)
    for x,label in [(-66,'西'),(67,'东')]:
        t=Batch()
        h=low_wing(t,x,62,58,14)
        equipment(t,x,62,58,14,h)
        place(t,label+'翼 · 三层教学楼',x,62)
        t=Batch()
        if x<0:
            vault(t,-66,76.086,58.373,12.98,4.637,1.197,blue,stands=True)
        else:
            vault(t,81.721,90.33,39.24,24.74,4.637,1.934,blue,along_y=True,stands=True)
        place(t,label+'翼 · 蓝色拱棚',x,76)

    group('北院 · 附属楼群')
    for x,y,w,d,n,name,wall,top in [
            (-66,150,56,20,5,'西排 · 南座',pale,cement),
            (-66,191,56,20,5,'西排 · 北座',sand,cement),
            (2,158,52,47,3,'东排 · 综合楼',ivory,felt),
            (2,201,52,17,4,'东排 · 北座',sand,zinc)]:
        t=Batch()
        h=block(t,x,y,w,d,n,wall,accent=sand if wall==pale else rose,
                mode='hall' if d>27 else 'school',top=top)
        equipment(t,x,y,w,d,h)
        if d>27:
            t.box(cement,x,y+4,h+.572,w*.72,11.666,.923)
            vault(t,x,y+4,w*.732,11.784,h+1.045,.939,skylight[0],glass=True)
        if top==zinc:
            vault(t,x,y,w+.575,d+.584,h+2.787,1.287,zinc)
            t.box(zinc,x,y,h+1.387,w,d,2.846)
        place(t,name,x,y)
    t=Batch()
    vault(t,-65,167.762,60,11.541,3.887,1.165,blue,stands=True)
    place(t,'西排 · 风雨连廊',-65,167)

    group('校外 · 东侧场馆')
    t=Batch()
    h=block(t,305,167,30,45,3,sand,accent=basalt,entry=3,mode='hall')
    vault(t,305,167,46.371,31.348,h+.641,2.615,zinc,along_y=True)
    place(t,'北馆 · 浅蓝拱顶',305,167)
    t=Batch()
    h=block(t,302,53,36,58,3,wall=cocoa,accent=basalt,entry=3,mode='hall',top=shale)
    for side in (-1,1):
        for i in range(5):
            xx=302+(i-2)*6.094
            t.box(roof,xx,53+side*21.565,h+.535,1.385,13.229,.855)
            t.box(alum,xx,53+side*21.565,h+.981,1.431,13.302,.123)
    vault(t,302,53,20.379,11.676,h+.717,.684,skylight[0],glass=True)
    place(t,'南馆 · 深褐平顶',302,53)
    random.setstate(state)

build_annexes()
