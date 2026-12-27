"""Western and southern boundaries of the athletics ground.

Run immediately after stadium.py, using its materials and mesh batches.
The two banks of pictograms are original geometric drawings. Placement of
the playing equipment follows the panorama and the track-level footage.
"""

def athletics_edges():
    from math import pi, tau, sin, cos, sqrt, hypot
    from random import Random
    from mathutils import Vector
    import bpy

    rng=Random(87940)
    U=rng.uniform
    clay=material('剪影 · 赭红','8C4237',.79,0,3.5,.18)
    old=material('剪影 · 风化陶红','A46151',.81,0,4.,.23)
    limewash=material('院墙 · 暖白涂料','ECE3CE',.84,0,.84,.119)
    lip=material('墙脚 · 红灰水泥','834A3F',.85,0,2.2,.29)
    wire=material('网墙 · 黑绿漆','263B36',.58,.47)
    jade=material('球架 · 苹果绿烤漆','62AA86',.39,.28,1.8,.13)
    jade2=material('球架 · 阴面','39845E',.48,.23)
    hoop=material('球架 · 篮圈','A64C32',.43,.33)
    enamel=material('球架 · 白釉','DDDCD1',.49,.27)
    ground=material('西南侧 · 旧球场水泥','A09D8A',.84,0,3.7,.27)
    asphalt=material('西南侧 · 旧球场面层','7E9180',.78,0,3.4,.22)
    board=material('球架 · 夹胶玻璃','9EB8B1',.17,.05)
    p=next(n for n in board.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Alpha'].default_value=.235

    # mode 0 is the west wall, mode 1 the far south wall and mode 2 the
    # short east-west sections between the north gate and the footbridge.
    def masonry(mode,const,start,end):
        width=end-start
        mid=(start+end)*.5
        for z,th,h,m in [(1.37,.346,2.895,limewash),(.132,.405,.351,lip),
                         (2.868,.452,.145,coping),(.337,.361,.058,concrete)]:
            if mode==0: block(const,mid,z,th,width,h,m)
            else: block(mid,const,z,width,th,h,m)
        count=max(1,round(width/5.2))
        for i in range(count+1):
            q=start+width*i/count
            if mode==0: block(const,q,1.56,.412,.137,2.43,limewash)
            else: block(q,const,1.56,.137,.412,2.43,limewash)
        return [start+width*(i+.5)/count for i in range(count)]

    # Eight individual poses, built from tapered, joined ink strokes.
    def mural(mode,const,mid,style,index):
        color=old if index%5==3 else clay
        k=1.84 if style in (4,5) else 2.06
        depth=.187
        def plate(polygon):
            nonlocal depth
            depth+=.00013
            if mode==0: vv=[(const+depth,mid+k*x,.427+k*z) for x,z in polygon]
            elif mode==1: vv=[(mid-k*x,const+depth,.427+k*z) for x,z in polygon]
            else: vv=[(mid+k*x,const-depth,.427+k*z) for x,z in polygon]
            mesh(vv,[tuple(range(len(vv)))],color)
        def dot(x,y,r,s=1.):
            plate([(x+r*cos(i*tau/18),y+s*r*sin(i*tau/18)) for i in range(18)])
        def path(*args):
            for (a,b,r),(c,d,t) in zip(args,args[1:]):
                length=hypot(c-a,d-b)
                ex=(d-b)/length; ey=(a-c)/length
                plate([(a+r*ex,b+r*ey),(c+t*ex,d+t*ey),
                       (c-t*ex,d-t*ey),(a-r*ex,b-r*ey)])
            for x,y,r in args: dot(x,y,r)
        def wheel(x,y,r):
            for j in range(32):
                plate([(x+rr*cos(t),y+rr*sin(t)) for t,rr in (
                    (j*tau/32,r-.022),(j*tau/32,r+.022),
                    ((j+1)*tau/32,r+.022),((j+1)*tau/32,r-.022))])
        if style==0: # Sprint
            dot(.19,.903,.081)
            path((-.112,.43,.067),(-.012,.62,.106),(.096,.767,.074))
            path((-.02,.697,.055),(-.206,.725,.044),(-.39,.597,.016))
            path((.05,.711,.049),(.185,.552,.042),(.374,.705,.016))
            path((-.11,.446,.081),(.16,.389,.062),(.306,.073,.026),(.398,.05,.015))
            path((-.132,.449,.06),(-.316,.232,.05),(-.574,.29,.023),(-.608,.335,.01))
        elif style==1: # Lay-up
            dot(.076,.79,.078); dot(.473,1.017,.105)
            path((-.072,.36,.066),(-.02,.532,.093),(.01,.64,.073))
            path((-.02,.594,.051),(.215,.738,.038),(.376,.948,.019))
            path((-.02,.62,.048),(-.238,.536,.038),(-.36,.34,.016))
            path((-.05,.363,.07),(.183,.437,.058),(.255,.193,.02),(.327,.186,.017))
            path((-.09,.35,.056),(-.168,.167,.044),(-.367,.061,.021))
        elif style==2: # Football strike
            dot(-.144,.911,.081); dot(.567,.36,.105)
            path((.008,.417,.088),(-.116,.723,.087))
            path((-.115,.733,.052),(-.314,.651,.043),(-.429,.511,.016))
            path((-.088,.695,.045),(.11,.652,.038),(.254,.552,.017))
            path((.008,.424,.067),(.218,.30,.05),(.382,.328,.026),(.422,.381,.018))
            path((-.016,.407,.069),(-.164,.223,.046),(-.216,.047,.023),(-.149,.027,.015))
        elif style==3: # Cycling
            wheel(-.352,.243,.206); wheel(.351,.243,.206)
            dot(.203,.839,.087)
            path((-.263,.566,.07),(-.11,.667,.09),(.04,.749,.075))
            path((.034,.738,.048),(.117,.559,.036),(.31,.557,.017))
            path((-.227,.532,.065),(.044,.46,.052),(-.013,.2,.025))
            path((-.352,.243,.014),(-.035,.218,.014),(.242,.479,.015),
                 (-.224,.47,.014),(-.352,.243,.014))
            path((.351,.243,.016),(.247,.568,.016),(.366,.588,.014))
        elif style==4: # Weightlifting
            dot(0,.783,.084)
            path((0,.317,.072),(0,.611,.099))
            path((-.42,1.04,.017),(.42,1.04,.017))
            for side in (-1,1):
                for x,r in ((.396,.031),(.461,.021)):
                    path((side*x,.961,r),(side*x,1.122,r))
                path((0,.611,.055),(side*.209,.732,.041),(side*.292,1.028,.023))
                path((side*.033,.318,.069),(side*.207,.205,.044),
                     (side*.264,.047,.022),(side*.337,.037,.014))
        elif style==5: # Tennis
            dot(.052,.792,.079); dot(.523,1.043,.038)
            path((-.091,.418,.084),(-.032,.633,.079))
            path((-.057,.631,.055),(-.264,.694,.044),(-.305,.916,.026))
            path((-.303,.903,.017),(-.221,1.048,.018))
            wheel(-.166,1.128,.085)
            path((-.026,.625,.049),(.169,.706,.043),(.337,.943,.016))
            path((-.092,.413,.065),(.106,.272,.047),(.18,.059,.023),(.27,.048,.019))
            path((-.117,.402,.059),(-.278,.21,.046),(-.517,.17,.021))
        elif style==6: # Speed skating
            dot(.278,.766,.078)
            path((-.204,.496,.068),(-.077,.583,.101),(.133,.692,.084))
            path((.112,.654,.041),(.186,.468,.035),(.352,.477,.021))
            path((-.043,.599,.042),(-.296,.697,.037),(-.455,.701,.014))
            path((-.174,.49,.07),(.056,.331,.057),(-.196,.081,.025))
            path((-.187,.49,.063),(-.275,.272,.048),(-.504,.077,.021))
            for x in (-.518,-.192): path((x-.074,.039,.011),(x+.101,.042,.011))
        else: # Baseball
            dot(-.038,.85,.087); dot(.451,.63,.049)
            path((.04,.36,.075),(-.082,.674,.084))
            path((-.076,.655,.045),(-.267,.593,.047),(.055,.62,.029))
            path((-.05,.631,.042),(.108,.478,.039),(.105,.641,.025))
            path((.112,.585,.018),(-.358,.968,.033))
            path((.054,.363,.061),(.22,.25,.046),(.372,.032,.026))
            path((.031,.363,.073),(-.112,.217,.05),(-.344,.056,.029))

    # Leave a broad opening directly in front of the bridge stairs and access
    # to the western edge of the three-storey classroom wing.
    north=masonry(0,11.53,-75.,-36.8)
    wing=masonry(2,-36.8,11.53,26.61)
    west=masonry(0,11.53,-221.7,-185.0)
    masonry(1,-221.7,11.53,25.32)
    south=masonry(1,-256.72,25.11,114.88)
    for xx in [26.61,33.07]:
        block(xx,-36.81,1.456,.55,.56,3.018,lip)
        block(xx,-36.81,3.,.635,.612,.146,concrete)
    # The sliding gates are open for the pedestrian passage.
    for xp,width in [(26.61,-1.3),(33.07,.11)]:
        for j in range(10):
            x=xp+width*j/9
            block(x,-37.,1.035,.051,.061,2.07,metal)
        for z in (.19,1.76,2.04):
            block(xp+width/2,-37.,z,abs(width),.054,.061,metal)
    flush("09  |  西侧与南端 · 旧白墙及天桥入口")
    for mode,const,positions,offset in [(0,11.53,north,5),(0,11.53,west,1),
          (1,-256.72,south,0),(2,-36.8,wing,2)]:
        for i,pos in enumerate(positions): mural(mode,const,pos,(i+offset)%8,i+offset)
    flush("10  |  墙绘 · 田径、球类、举重与自行车")

    # Raised practice strip immediately southwest of the last seating bay.
    block(19.96,-204.04,.154,16.26,34.93,.394,lip)
    slab(19.96,-204.04,.353,16.26,34.93,ground)
    for j in range(4):
        h=.279-.082*j
        block(20.18,-187.381+j*.378,h*.5-.021,4.46,.378,h+.042,concrete)
    for j in range(3):
        y=-214.94+j*10.88
        slab(20.2,y,.36,12.39,10.49,asphalt)
        rect(20.2,y,.366,12.36,10.45,.058,lime)
        slab(23.52,y,.365,5.72,4.21,ground)
        rect(23.52,y,.369,5.72,4.21,.062,lime)
        ring(20.66,y,.374,1.66,.059,lime)
        ring(25.22,y,.377,6.20,.053,lime,pi-.972,pi+.972)
    flush("11  |  西南角 · 抬高的练习场")

    def hoop_post(x,y,s,west=False):
        # The close practice boards are clear. The distant painted backboards
        # and the white cores of their uprights are modelled in context.py.
        z=.354 if west else -.045
        def point(a,b,h):
            return (x-a,y+b,z+h) if west else (x+b,y-a*s,z+h)
        def box(a,b,h,L,W,H,m):
            if west: block(*point(a,b,h),L,W,H,m)
            else: block(*point(a,b,h),W,L,H,m)
        A=1.68 if west else .9
        box(0,0,1.948,.231,.232,3.899,jade)
        box(0,0,.104,.398,.39,.208,jade2)
        box(0,0,3.90,.293,.278,.055,jade2)
        box(A*.5,0,3.387,A,.14,.17,jade)
        for t in (-1,1):
            rod(point(.04,0,3.811),point(A-.04,t*.756,3.80),.045,jade,8)
            rod(point(.063,0,3.012),point(A-.045,t*.54,3.38),.035,jade2,7)
            rod(point(A-.05,t*.727,3.85),point(A-.05,0,3.35),.021,jade,7)
        if west:
            box(A,0,3.571,.039,1.801,1.049,board)
        for t in (-1,1):
            box(A,0,3.618+t*.557,.13,1.898,.053,jade)
            box(A,t*.924,3.618,.13,.052,1.122,jade)
            box(A+.069,t*.288,3.311,.016,.042,.452,enamel)
            box(A+.069,0,3.311+t*.204,.016,.608,.046,enamel)
        box(A+.135,0,3.081,.21,.18,.064,hoop)
        for i in range(24):
            a=i*tau/24; b=(i+1)*tau/24
            q=point(A+.412+.224*cos(a),.224*sin(a),3.082)
            r=point(A+.412+.224*cos(b),.224*sin(b),3.082)
            rod(q,r,.013,hoop,6)
            if i%2==0:
                for off in (-.261,.261):
                    rod(q,point(A+.412+.126*cos(a+off),.126*sin(a+off),2.708),.004,net,4)
    for j in range(3):
        hoop_post(26.94,-214.94+j*10.88,1,True)
    flush("12  |  练习场 · 绿漆篮球架与透明篮板")
    for j in range(5):
        for s in (-1,1):
            hoop_post(70+(j-2)*17.3,-239+s*14,s)
    flush("13  |  南端 · 篮板包边与篮筐")

    def diamond_fence(a,b,base):
        p=Vector((*a,base)); q=Vector((*b,base))
        span=(q-p).length
        t=(q-p).normalized()
        def xyz(x,z): return p+t*x+Vector((0.,0.,z))
        n=math.ceil(span/3.25)
        for i in range(n+1):
            x=span*i/n
            rod(xyz(x,-.045),xyz(x,4.32),.043,wire,8)
            rod(xyz(x,.016),xyz(x,.191),.066,wire,8)
        for h in (.092,1.212,4.27): rod(xyz(0,h),xyz(span,h),.031,wire,6)
        # Clip pairs of fine oblique wires to the perimeter of the panel.
        for j in range(-34,int(span/.138)+1):
            a=j*.138
            lo=max(-a,0.); hi=min(span-a,4.126)
            if hi-lo<.015: continue
            for s in (-1,1):
                z=.106 if s>0 else 4.232
                rod(xyz(a+lo,z+s*lo),xyz(a+hi,z+s*hi),.00275,wire,3)
    diamond_fence((28.021,-221.48),(28.021,-187.79),.36)
    diamond_fence((28.021,-221.48),(111.9,-221.48),-.027)
    for a,b in [(34.67,111.3)]:
        block((a+b)/2,-221.51,.06,b-a,.21,.215,lip)
    flush("14  |  篮球场 · 绿黑色菱形围网")

    # Upright deciduous crowns, distinct from the broader street trees.
    bark=material("杨树 · 树皮","51483E",.87,0,14,.41)
    base=material("杨树 · 树干刷白","C8C5BB",.84,0,8,.17)
    leaf=[material("杨树 · 树冠 "+str(i),c,.8) for i,c in enumerate(
            ("243321","2E4327","40542B","536537","646F3C","82884A"))]
    sources=[]
    for j in range(3):
        def step(a,r,z): return Vector((cos(a)*r,sin(a)*r,z))
        a=Vector((0.,0.,-.09))
        stem=[a]
        for k in range(8):
            b=a+Vector((U(-.1,.1),U(-.12,.12),1.19))
            rod(a,b,.182-.018*k,base if k==0 else bark,8,.164-.018*k)
            stem.append(b)
            a=b
        for k in range(20):
            angle=2.39996*k+U(-.23,.23)
            a=stem[2+k//3]
            b=a+step(angle,U(1.1,1.91)*(1.-.025*k),U(1.83,2.89))
            bent=a.lerp(b,.53)+step(angle+.75,.38,-.33)
            rod(a,bent,.083,bark,7,.046)
            rod(bent,b,.048,bark,6,.021)
            for l in range(3):
                q=angle+(l-1)*1.34
                c=b+step(q,U(.27,.79),U(-.62,.74))
                rod(b.lerp(bent,.396),c,.031,bark,5,.012)
                for h in range(95):
                    th=U(0,tau); f=U(-1,1)
                    o=c+step(th,.891*sqrt(1.-f*f),1.206*f)*(rng.random()**.37)
                    le=U(.121,.258)
                    u=step(th,le,le*U(-1.07,.95)); v=step(th+pi/2,le*.71,le*U(-.5,.5))
                    bend=Vector((0,0,le*.37))
                    mesh((o+u,o+v+bend,o-u,o-v+bend),[(0,1,2,3)],
                         rng.choice(leaf[1:5] if f<.61 else leaf[2:]))
        sources.append(flush("15  |  场边杨树 · 树形 "+str(j+1)))
    positions=[(12.87,-72.5+4.89*i,.87) for i in range(8)]
    positions.extend([(8.64,-218.47+i*5.99,1.07) for i in range(6)])
    positions.extend([(30+i*7.3,-258.43,1.03) for i in range(12)])
    for i,(x,y,k) in enumerate(positions):
        if i<3: ob=sources[i]
        else:
            ob=bpy.data.objects.new("15  |  场边杨树",rng.choice(sources).data)
            group.objects.link(ob)
        ob.location=(x+U(-.21,.21),y+U(-.32,.32),-.043)
        ob.rotation_euler.z=U(0,tau)
        scale=k*U(.93,1.152)
        ob.scale=(scale,scale,scale*U(.9,1.212))

athletics_edges()
