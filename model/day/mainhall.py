# Front faces south. Window bays and rooftop profile checked against 865, 877, 891.
def time_switch(owner,attr,a,b):
    for fr,val in [(1,a),(1008,a),(1009,b),(1104,b)]:
        setattr(owner,attr,val);owner.keyframe_insert(attr,frame=fr)
def windows_light(m,key,color,power):
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=rgb(color)
    time_switch(p.inputs['Emission Strength'],'default_value',key,power)
def letters(t,txt,x,y,z,delta,w,h,m,depth=.09):
    f=bpy.data.fonts.load(custom_font,check_existing=True)
    for i,ch in enumerate(txt):
        if ch.isspace():continue
        cv=bpy.data.curves.new(ch,'FONT');cv.font=f;cv.body=ch;cv.extrude=.035;cv.bevel_depth=.004;cv.resolution_u=6
        o=bpy.data.objects.new(ch,cv);col.objects.link(o)
        mesh=bpy.data.meshes.new_from_object(o)
        verts=[v.co for v in mesh.vertices];bounds=[(min(k),max(k)) for k in zip(*verts)]
        def scale(v,j):
            low,high=bounds[j];return (v-(high+low)*.5)/(high-low)
        t.add(m,[(x+delta*(i-(len(txt)-1)*.5)+w*scale(a,0),y-depth*scale(c,2),z+h*scale(b,1)) for a,b,c in verts],[list(poly.vertices) for poly in mesh.polygons])
        bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(cv);bpy.data.meshes.remove(mesh)

def mainhall():
    group('01  教学楼  /  六层主楼与前廊')
    plaster=mat('教学楼 · 暖白面砖','f1e2dc',.63,0,.003,3,.085)
    plum=mat('教学楼 · 绛红釉砖','73343b',.37,.12,.002,8,.14)
    stroke=mat('教学楼 · 漆红字','8c2121',.36,.17)
    marble=mat('门廊 · 茶褐色大理石','936756',.25,.07,.003,3,.36)
    textgold=mat('教学楼 · 描金','eec17b',.28,.62)
    frames=mat('窗框 · 铝灰','afb1a6',.36,.49)
    drape=[mat('窗帘 · 窗后纱帘 %02d'%j,c,.37,.26,.003,6,.13)
           for j,c in enumerate(('6f7e81','808987','565f66','65747d','86908b','95938b'))]
    # Independent seed to avoid moving objects in later modules.
    rng=random.Random(865862)
    wire=mat('教学楼 · 绝缘管','4b4a45',.64)
    collar=mat('教学楼 · 排水管卡箍','aaa496',.47,.34)
    condensate=mat('教学楼 · 冷凝水管','b9b7ac',.6)
    gasket=mat('教学楼 · 压条胶边','24292d',.49)
    def pipe(t,m,p,r,n=6):
        for a,d in zip(p,p[1:]):t.rod(m,a,d,r,n=n)
    navy=mat('楼号 | 蓝','337595',.4,.12)
    W=[mat('课室入夜 · '+str(i),c,.15,.42) for i,c in enumerate(('273237','34444c','1b272f','42505a','37414c','3a515a','28333b'))]
    for i in [0,2,4,5]:windows_light(W[i],0,['b8defe','ffe8bb','cceafa','edf6ff','b5d8e1','9ab7ce'][i],(1.4,.96,.58,.88,.94,.42)[i])
    def coated(i,c):
        # A thin, reflective low-e coating over a dark reveal. Green belongs to
        # the reflected light. The reflection responds to the sky and the camera.
        m=mat('教学楼 · 镀膜窗片 %02d'%i,c,.069+.009*(i%4),.81,.00032,1.31)
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['IOR'].default_value=1.52
        p.inputs['Coat Weight'].default_value=.76
        p.inputs['Coat IOR'].default_value=1.5
        p.inputs['Coat Roughness'].default_value=.043
        p.inputs['Coat Tint'].default_value=rgb('b3e5d6')
        p.inputs['Transmission Weight'].default_value=.64
        return m
    glass=[coated(i,c) for i,c in enumerate(('69a98b','63a483','6eaa8d','639e85','66a780'))]
    ends=[coated(5+i,c) for i,c in enumerate(('548071','528978','54816f','598777'))]
    t=Batch();b=t.box;r=t.rod
    b(plaster,0,100,11.3,134,14.8,22.96)
    for x,y,w in [(0,91.1,37.8)]+[(s*x,91.64,w) for s in (-1,1)
              for x,w in ((32.5,9.8),(51.7,9.4),(62.02,4.04))]:
        b(plaster,x,(y+96)/2,11.26,w,96-y,23.02)
        b(plum,x,y,.51,w+.01,.18,1.11)
        for i in range(6):
            b(plum,x,(y+95.8)/2-.09,3.66+i*3.61,w+.12,95.8-y+.23,.273)
            b(cement,x,y-.001,1.21+i*3.61,w,.025,.023)
    for i in range(6):
        b(plum,0,100,3.66+i*3.61,134.21,15.16,.269)
        b(cement,0,100,1.21+i*3.61,134.05,14.845,.023)
    b(plum,0,100,.45,134.4,14.92,1.2)
    b(felt,0,100,22.87,134.05,14.58,.21)
    b(plaster,0,107.35,23.22,134.14,.23,.68)
    t.done('主楼 · 象牙色墙面与绛红水平线',.018)
    # 865, 891. Flat at the inboard edge, a single quadrant at the outboard
    # edge. The slot facing into the courtyard and lateral opening are real voids.
    for s in (-1,1):
        t=Batch();b=t.box
        for y in (96.52,106.92):
            b(plaster,s*56.82,y,24.08,1.12,.43,2.47)
            b(plaster,s*59.39,y,24.08,.46,.43,2.47)
            b(plaster,s*58.04,y,26.03,3.56,.43,1.74)
        b(plaster,s*58.04,101.72,26.03,3.56,10.1,1.74)
        b(felt,s*58.04,101.72,26.927,3.59,10.92,.069)
        b(plaster,s*62.65,101.72,23.02,5.71,10.78,.46)
        b(plaster,s*60.02,101.72,24.04,.47,10.8,2.45)
        for j in range(32):
            def profile(n,y):
                a=n*pi/64
                return (s*(59.80+5.71*sin(a)),y,23.24+3.66*cos(a))
            def lower(p):return (p[0],p[1],23.235)
            a,b0,c,d=(profile(j,96.31),profile(j+1,96.31),profile(j+1,107.13),profile(j,107.13))
            def surf(m,*v):t.face(m,*(v if s==1 else v[::-1]))
            surf(felt,a,b0,c,d)
            surf(plaster,lower(a),lower(b0),b0,a)
            surf(plaster,lower(c),lower(d),d,c)
        t.done('楼顶 · 单侧圆弧与通廊'+('东' if s>0 else '西'))
    # Both returns sit INSIDE the masonry face (y=91.64). Each storey has a
    # tall narrow light, a split upper sash and an outboard tiled sill wall.
    for s in (-1,1):
        t=Batch();b=t.box
        b(plaster,s*66.935,92.158,11.27,.13,1.036,23.0)
        b(plaster,s*65.462,92.158,22.216,2.856,1.036,1.108)
        b(plum,s*65.462,92.105,21.638,2.856,1.08,.268)
        b(plum,s*65.462,92.105,.245,2.856,1.08,.51)
        for k in range(6):
            z=.05+3.61*k
            b(shad,s*65.455,92.39,z+1.75,2.82,.034,3.495)
            for dx in (64.086,65.102,66.019,66.825):
                h=2.068 if dx==66.019 else 3.61
                b(dark,s*dx,91.756,z+3.61-h/2,.052,.124,h)
                b(alum,s*dx,91.689,z+3.61-h/2,.021,.013,h)
            # The pale infill joins the outside wall and never floats on the glass.
            b(plaster,s*66.055,92.147,z+.753,1.891,1.014,1.506)
            b(edge,s*66.015,91.737,z+1.525,1.824,.193,.049)
            for dz in (.033,1.562,3.585):
                b(gasket,s*65.461,91.765,z+dz,2.807,.118,.053)
                b(dark,s*65.461,91.695,z+dz,2.807,.029,.035)
            for j,(a,u,d,h) in enumerate(((64.111,65.08,.061,1.476),(64.111,65.08,1.584,1.98),
                                            (65.124,65.999,1.584,1.98),(66.039,66.8,1.584,1.98))):
                b(ends[(k*3+j+int(s==1))%4],s*(a+u)/2,91.797,z+d+h*.5,u-a,.012,h)
            # A single narrow class window in the small recess, visible in 877.
            zz=2.31+3.61*k
            b(shad,s*58.13,92.563,zz,2.03,.12,2.20)
            for j in (-1,1):b(pick(W),s*58.13+j*.472,92.471,zz,.912,.04,2.065)
            for j in (-1,0,1):b(frames,s*58.13+j*.95,92.408,zz,.055,.084,2.135)
            for dh in (-1.038,.592,1.042):b(frames,s*58.13,92.407,zz+dh,1.944,.082,.047)
            b(edge,s*58.13,92.452,zz-1.11,2.18,.334,.103)
        t.done('教学楼 · 内嵌端窗'+('东' if s>0 else '西'),.005)
    t=Batch();b=t.box;r=t.rod
    # shallow curved front parapet with ten rectangular openings
    def rise(x):return 25.68-2.66*(abs(x)/23.3)**1.46
    for i in range(80):
        x=-23.3+46.6*i/80;x2=x+46.6/80
        for z,h,m,front in [(0,.61,plaster,90.73),(-.61,.42,plum,90.78)]:
            t.add(m,[(xx,y,rise(xx)+z-d) for d in [h,0] for xx,y in [(x,front),(x2,front),(x2,92.2),(x,92.2)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        r(alum,(x,91,rise(x)+.21),(x2,91,rise(x2)+.21),.026,n=5)
        if i%3==0:r(alum,(x,91,rise(x)),(x,91,rise(x)+.22),.027,n=5)
    # 862 / 865 / 871: actual sky through the ten apertures, with real reveals.
    holes=sorted([s*(1.86+2.12*i) for s in (-1,1) for i in range(5)])
    intervals=[-19.74]+[p for x in holes for p in (x-.488,x+.488)]+[19.74]
    def infill(x1,x2,z0,h1,h2):
        if min(h1,h2)<=z0:return
        t.add(plaster,[(x,y,z) for y in (91.137,91.409)
            for x,z in ((x1,z0),(x2,z0),(x2,h2),(x1,h1))],
            [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    for j,(x1,x2) in enumerate(zip(intervals,intervals[1:])):
        lower=23.871 if j%2 else 22.706
        n=max(1,math.ceil((x2-x1)/.382))
        for k in range(n):
            u=x1+(x2-x1)*k/n;v=x1+(x2-x1)*(k+1)/n
            infill(u,v,lower,rise(u)-.971,rise(v)-.971)
        if j%2:
            infill(x1,x2,22.706,22.974,22.974)
            b(edge,(x1+x2)*.5,91.27,22.976,1.05,.343,.044)
    # The light handrail continues to the stepped corners.
    for side in (-1,1):
        for x1,x2,y in ((23.29,27.61,92.735),(27.61,37.4,91.805),(37.4,47.,92.735),(47.,56.4,91.805),(56.4,60.,92.735),(60.,66.91,91.805)):
            r(alum,(side*x1,y,22.965),(side*x2,y,22.965),.016,n=6)
            n=math.ceil((x2-x1)/1.64)
            for k in range(n+1):
                xp=side*(x1+k*(x2-x1)/n)
                r(alum,(xp,y,22.753),(xp,y,22.971),.017,n=6)
        for xx in (27.61,37.4,47.,56.4,60.):
            r(alum,(side*xx,91.806,22.965),(side*xx,92.735,22.965),.016,n=6)
    for s in [-1,1]:
        for i in range(7):
            x=s*(0.8+i*2.65);b(plaster,x,99.9,23.88,.23,13.89,1.75)
            b(pale,x,99.9,24.79,.34,14.21,.15)
    t.done('弧顶 · 天窗与构架')
    def outside_unit(t,xx,y,z,side):
        b=t.box;r=t.rod
        b(edge,xx,y-.278,z,.86,.56,.61)
        b(dark,xx,y-.561,z,.684,.018,.50)
        x0=xx-.078
        for rr,dy,m in [(.237,.587,alum),(.207,.598,shad),(.046,.613,frames)]:
            r(m,(x0,y-.565,z),(x0,y-dy,z),rr,n=24 if rr>.15 else 10)
        # Front grille, inspection lid and wall brackets
        for n in range(-4,5):
            xx1=x0+n*.043;dz=math.sqrt(.208**2-(n*.043)**2)
            b(collar,xx1,y-.609,z,.013,.012,2*dz)
        b(frames,xx+.28,y-.57,z,.16,.06,.516)
        b(edge,xx+.273,y-.603,z+.159,.122,.011,.059)
        b(navy,xx+.27,y-.61,z+.166,.081,.005,.025)
        for sx in [-.3,.3]:
            b(basalt,xx+sx,y-.298,z-.349,.046,.627,.067)
            r(basalt,(xx+sx,y-.044,z-.724),(xx+sx,y-.5,z-.347),.027,n=5)
        offset=rng.uniform(-.075,.067)
        pipe(t,condensate,[(xx+side*v,y-dy,z-h) for v,dy,h in [
             (.41,.26,.074),(.52,.25,.12),(.562,.194,.38),(.54,.16,.71+offset),
             (.48,.123,.78+offset),(.23,.085,.79+offset),(.18,.033,.721+offset)]],.024)
        pipe(t,wire,[(xx-side*v,y-dy,z-h) for v,dy,h in [
             (.35,.36,.1),(.46,.312,.24),(.466,.231,.48),(.392,.116,.54),(.275,.021,.426)]],.012)
    def pleats(t,xx,y,z,xmin,xmax,m):
        # A folded surface against the darker pane, narrow irregular ridges.
        count=max(4,int((xmax-xmin)/.029))
        v=[]
        phase=rng.random()*6.28
        drift=(xmax-xmin)*rng.uniform(-.075,.075)
        for j in range(count+1):
            f=j/count
            shift=math.sin(phase+f*count*1.38)
            for sign in [-1,1]:
                u=xmin+(xmax-xmin)*f+sign*drift*f*(1-f)
                v.append((xx+u,y-.153-.0095*shift,z-.237+sign*.783+shift*.009))
        t.add(m,v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(count)],True)
    def facade(side):
        t=Batch();b=t.box;r=t.rod
        for k in range(6):
            z=2.31+k*3.61
            for i in range(5):
                x=side*(14.24+9.25*i);y=[91.1,92.6,91.64,92.6,91.64][i]
                if i==0 and k<2:y=91.1
                for sign in [-1,1]:
                    cx=x+sign*1.975
                    b(shad,cx,y-.039,z,3.23,.119,2.31)
                    m=pick(W)
                    cloth=rng.choice(drape)
                    open_panel=rng.choice([1,2]) if rng.random()<.33 and k else -1
                    for q in (-1,1):
                        b(frames,cx+q*1.562,y-.154,z-.197,.067,.083,1.677)
                    b(gasket,cx,y-.144,z-1.018,3.16,.061,.052)
                    b(frames,cx,y-.187,z-1.015,3.149,.053,.038)
                    b(frames,cx,y-.15,z+.548,3.143,.056,.046)
                    for j in range(4):
                        xx=cx+(j-1.5)*.782
                        opened=rng.uniform(.152,.475) if j==open_panel else 0.
                        x0=xx+opened*(.5 if j==1 else -.5)
                        b(m,x0,y-.117,z-.235,.756-opened,.043,1.61)
                        if opened:
                            b(frames,x0+(.378-opened*.5)*(-1 if j==1 else 1),y-.16,z-.235,.048,.084,1.643)
                        # Preserve the downstream random sequence of the earlier build.
                        if rand()<.39:
                            width=U(.1,.73)
                            if j<=1:pleats(t,xx,y,z,-.367,-.367+width,cloth)
                            else:pleats(t,xx,y,z,.367-width,.367,cloth)
                        b(frames,xx+.39,y-.17,z-.23,.042,.06,1.68)
                        if k==0:
                            for h in [-.25,0,.25]:b(alum,xx+h,y-.29,z-.235,.025,.034,1.57)
                    b(plaster,cx,y-.17,z+.637,3.64,.53,.125)
                    for j in range(4):
                        b(m if rng.random()<.85 else shad,cx+(j-1.5)*.78,y-.121,z+.895,.767,.028,.412)
                    for j in range(5):b(frames,cx+(j-2)*.78,y-.145,z+.9,.047,.057,.43)
                    b(frames,cx,y-.163,z+1.116,3.185,.062,.051)
                    b(edge,cx,y-.12,z-1.09,3.43,.31,.096)
                    b(basalt,cx,y-.271,z-1.139,3.394,.018,.017)
                    if k==0:
                        for dz in (-.828,.378):b(alum,cx,y-.297,z+dz,3.163,.035,.032)
                b(plaster,x,y-.19,z+.871,.62,.48,.65)
                xp=x+side*4.12
                for sign in ([1,-1] if i==0 else [1]):
                    xx=x+side*sign*4.08
                    outside_unit(t,xx,y,z+1.934,side*sign)
                r(plaster,(xp,y-.09,z-1.87),(xp,y-.09,z+1.76),.059,n=9)
                for height in (-1.525,.27):
                    r(collar,(xp,y-.09,z+height),(xp,y-.09,z+height+.067),.072,n=9)
                    b(collar,xp,y-.046,z+height+.034,.166,.107,.046)
                if k==0:
                    pipe(t,condensate,[(xp,y-.09,.44),(xp,y-.168,.304),(xp,y-.339,.183)],.064,9)
                if i==0 and k in (2,4):
                    outside_unit(t,side*6.78,91.1,z-.635,side)
            for i in range(16):unitwin(t,side*(i+.54)*4.11,107.4,z,2.81,2.12,1,False)
            for yy in [96,100,104]:unitwin(t,side*67,yy,z,2.5,2.1,-1,False,pi/2*side)
        t.done(('西' if side<0 else '东')+'翼 · 六层窗格、窗帘与空调外机')
    facade(-1);facade(1)
    t=Batch();b=t.box;r=t.rod
    for j in range(6):
        z=7.65+j*1.85
        b(dark,-6.011,90.58,z+.831,.051,.176,1.75)
        for i in range(12):
            x=(i-5.5)*1.005
            b(pick(glass),x,90.77,z+.831,.991,.29,1.742)
            b(dark,x+.495,90.58,z+.831,.041,.176,1.75)
            if (i,j) in [(2,5),(7,5),(7,3),(10,3),(4,1),(2,3),(5,3)]:
                reach=rng.uniform(.157,.326)
                b(shad,x,90.582,z+1.25,.948,.095,.72)
                a=90.504;c=a-reach
                t.face(glass[(i+j)%5],(x-.458,c,z+.954),(x+.458,c,z+.954),
                        (x+.458,a,z+1.593),(x-.458,a,z+1.593))
                for sign in (-1,1):
                    r(dark,(x+sign*.463,a,z+1.606),(x+sign*.463,c,z+.944),.026,n=6)
                    r(frames,(x+sign*.415,90.525,z+1.076),(x+sign*.415,c,z+.984),.013,n=6)
                b(dark,x,c,z+.948,.971,.049,.053)
        b(plum,0,90.67,z,12.46,1.04,.297)
        b(basalt,0,90.68,z+.18,12.51,1.12,.079)
    b(plum,0,90.67,18.72,12.23,.74,.16)
    for i in range(9):
        b(cement,0,87.2,.074+i*.149,18.37-.06*i,9.68-i*.81,.15)
        b(pale,0,82.4+i*.405,.146+i*.149,18.38-.06*i,.095,.027)
        for pos in (.089,.129):b(basalt,0,82.4+i*.405+pos,.151+i*.149,18.19-.06*i,.015,.006)
        for j in range(-6,7):
            b(basalt,1.26*j+(.63 if i%2 else 0),82.56+i*.405,.15+i*.149,.008,.385,.003)
    footlamp=mat('课室入夜 · 门前筒灯','e1d7c2',.31,.22)
    windows_light(footlamp,0.,'ffe4bd',5.8)
    for xx in range(-5,6,2):
        for yy in (85.08,88.43):
            r(dark,(xx,yy,7.413),(xx,yy,7.455),.131,n=16)
            r(footlamp,(xx,yy,7.402),(xx,yy,7.416),.103,n=16)
    for i in range(-4,5):
        b(dark,i,90.81,2.93,.99,.55,3.45)
        b(W[4],i,90.42,2.94,.905,.3,3.24)
        b(alum,i,90.18,4.04,1,.22,.1)
        b(frames,i+.48,90.18,2.87,.064,.14,3.06)
        b(frames,i,90.174,1.434,.953,.136,.143)
        b(frames,i,90.163,3.673,.955,.085,.076)
        if i:
            a=i+(.388 if i%2 else -.388)
            r(silver,(a,90.021,2.061),(a,90.021,3.097),.022)
            for z in [2.15,3.0]:
                r(silver,(a,90.02,z),(a,90.295,z),.019)
            for z in [1.75,3.475]:b(alum,2*i-a,90.121,z,.08,.094,.127)
    b(plum,0,90.3,5.73,10.5,1.8,1.76)
    b(shad,0,89.32,6.18,10.33,.17,.65)
    for z in (5.818,6.537):b(dark,0,89.211,z,10.415,.095,.081)
    for x in (-5.187,5.187):b(dark,x,89.211,6.18,.067,.095,.695)
    def bow(x):return 83.48+.0094*x*x
    for i in range(54):
        x=-19.43+(i+.5)*38.86/54
        a=math.atan(.0188*x)
        for z,h,m,dy,w in [(8.36,1.92,plum,.0,.52),(9.38,.167,marble,-.045,.62),(7.38,.132,edge,.0,.49)]:
            b(m,x,bow(x),z,.741/cos(a),w,h,a)
        if i%2==1:
            y=bow(x)
            b(plaster,x,(y+91.82)/2,9.11,.218,91.82-y,.54)
    b(plum,0,90.84,8.39,38.85,.88,2)
    b(edge,0,87.38,7.55,13.34,7.46,.21)
    bluecap=mat('天蓝色门廊顶','6fb5c9',.45,.33)
    b(bluecap,0,87.48,9.41,13.46,6.49,.13)
    for i in range(-32,33):b(bluecap,i*.205,87.48,9.493,.057,6.51,.05)
    for sign in [-1,1]:
        for x in [5.28,6.22,10.51,14.55]:
            r(marble,(sign*x,bow(x)+.19,.07),(sign*x,bow(x)+.19,7.54),.377,n=20)
            r(basalt,(sign*x,bow(x)+.19,.05),(sign*x,bow(x)+.19,1.19),.438,n=20)
            for z in (1.19,2.69,4.19,5.69,7.2):
                r(basalt,(sign*x,bow(x)+.19,z),(sign*x,bow(x)+.19,z+.023),.381,n=20)
            for z in (1.17,7.255):
                r(marble,(sign*x,bow(x)+.19,z),(sign*x,bow(x)+.19,z+.098),.425,n=20)
        for x in [8.08,8.71]:
            for i in (0,1):r(silver,(sign*x,82.32+i*3.41,-.04+i*1.29),(sign*x,82.32+i*3.41,1.05+i*1.29),.052)
            r(silver,(sign*x,82.32,1.06),(sign*x,85.73,2.36),.055)
            for k in range(1,7):
                z=k*1.3/7;y=82.32+k*3.41/7
                r(silver,(sign*x,y,.235+z),(sign*x,y,1.05+z),.019)
            for z in (.292,.765):r(silver,(sign*x,82.32,z),(sign*x,85.73,z+1.3),.023)
    t.done('教学楼 · 绿玻璃、门厅与八根石柱')
    # Low glazed notice cases visible below the classroom windows in 891.
    notice=mat('公告栏 · 灰蓝底衬','96a8aa',.27,.25)
    paper=mat('公告栏 · 纸面','d9d9ce',.29,.06)
    ink=mat('公告栏 · 印刷','727879',.45)
    for side in (-1,1):
        t=Batch();b=t.box
        for j in range(9):
            x=side*(20.67+3.07*j)
            b(plum,x,89.51,1.41,3.063,.223,1.784)
            b(notice,x,89.376,1.335,2.92,.071,1.457)
            b(plum,x,89.48,2.285,3.069,.48,.113)
            b(alum,x,89.236,2.257,3.069,.027,.022)
            b(plum,x-side*1.5,89.47,1.14,.092,.144,2.28)
            b(basalt,x-side*1.5,89.47,.082,.221,.29,.157)
            for k in range(4):
                u=x+(k-1.5)*.702
                b(paper,u,89.327,1.316,.634,.019,1.08)
                b(stroke if j%4==0 else ink,u,89.313,1.761,.45,.011,.038)
                for l in range(9):
                    length=rng.uniform(.32,.52)
                    b(ink,u-.257+length*.5,89.313,1.635-.09*l,length,.011,.014)
            if j==8:b(plum,x+side*1.5,89.47,1.14,.092,.144,2.28)
        t.done('教学楼 · 一楼展板'+('东' if side>0 else '西'),.004)
    faceplate=mat('楼号 | 平面搪瓷','f6f5ed',.46,.035)
    for sign in (-1,1):
        t=Batch()
        # Flat caps with independent normals and a 28 mm edge.
        xx=sign*21.8
        t.rod(faceplate,(xx,92.286,7.91),(xx,92.258,7.91),.666,n=128,smooth=False)
        for xmount in (xx-.32,xx+.32):
            t.rod(frames,(xmount,92.608,7.91),(xmount,92.285,7.91),.027,n=16,smooth=False)
        t.done('教学楼 · 楼号薄圆牌'+('东' if sign>0 else '西'))
        if not custom_font:
            use_label('楼号 · 蓝色数字'+('东' if sign>0 else '西'),col,[navy])
            continue
        t=Batch()
        letters(t,'1',xx,92.255,7.937,1,.37,.75,navy,.004)
        t.done('楼号 · 蓝色数字'+('东' if sign>0 else '西'))
    if not custom_font:
        use_label('教学楼 · 门额与立面文字',col,[textgold,stroke])
        return
    t=Batch()
    for i,ch in enumerate('教学楼'):
        x=-.55+(i-1)*5.65
        letters(t,ch,x,bow(x)-.415,8.39,1,1.59,1.55,textgold,.16)
    for sign,words in [(-1,['富强民主','自由平等','爱国敬业']),(1,['文明和谐','公正法治','诚信友善'])]:
        for j,word in enumerate(words):letters(t,word,sign*14.24,91.004,22.26-j*3.61,1.94,.93,.93,stroke,.118)
    t.done('教学楼 · 门额与立面文字')
mainhall()
