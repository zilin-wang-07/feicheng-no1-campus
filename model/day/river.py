"""Riverside park north of the Wenhua Road campus, built after base.py.

The two banks are smoothed curves through approximate satellite landmarks.
The garden planting, small bridges and civic sculpture are illustrative.
"""

def build_river_park():
    from random import Random
    rng=Random(260606)
    group('北岸 · 河道与滨河公园')
    station=[(-520,385,457),(-435,385,457),(-385,318,402),(-326,313,370),
             (-210,317,370),(-100,333,371),(-30,326,371),(25,292,371),
             (80,270,329),(130,266,324),(180,272,335),(225,306,376),
             (300,374,416),(348,407,451),(415,445,485),(530,520,595)]
    def shore(x,k):
        def slope(i):
            p,q=station[max(0,i-1)],station[min(len(station)-1,i+1)]
            return (q[k]-p[k])/(q[0]-p[0])
        i=next((j for j in range(len(station)-1) if x<=station[j+1][0]),len(station)-2)
        p,q=station[i:i+2]
        span=q[0]-p[0]
        t=(x-p[0])/span
        y=p[k]+(q[k]-p[k])*t*t*(3-2*t)
        y+=span*t*(t-1)*((t-1)*slope(i)+t*slope(i+1))
        return y+.88*sin(x*.131+k)+.46*sin(x*.268)

    turf=mat('滨河公园 | 草坪','6a814b',.87,0,.06,.72,.43)
    shoregrass=mat('河岸 | 草甸','5e783e',.8,0,.025,1.76,.38)
    stone=mat('河岸 | 灰褐砌石','948371',.71,0,.047,.91,.31)
    path=mat('滨水步道 | 浅砂石','c8baa0',.76,0,.011,.77,.19)
    road=mat('公园 | 柏油','595753',.73,0,.006,.63,.24)
    granite=mat('公园 | 花岗岩','c1b8aa',.62,0,.005,2.1,.19)
    red=mat('广场 | 朱红烤漆','ae3829',.32,.41)
    hedge=mat('河岸 | 深绿','3d6638',.74,0,.018,2,.37)
    fresh=mat('河岸 | 黄绿','82903d',.84)
    russet=mat('河岸 | 花穗','c6a065',.68)
    bloom=mat('河岸 | 粉花','db8578',.67)
    pool=mat('滨河广场 | 深色水池','274344',.17,.09)
    water=mat('河水 | 风纹','234a47',.151,.13)
    tree=water.node_tree
    N,L=tree.nodes.new,tree.links.new
    shader=tree.nodes.get('Principled BSDF')
    shader.inputs['IOR'].default_value=1.337
    tex=N('ShaderNodeTexCoord')
    tex.location=(-1100,-60)
    stretch=N('ShaderNodeVectorMath')
    stretch.operation='MULTIPLY'
    stretch.location=(-899,-191)
    stretch.inputs[1].default_value=(.67,2.94,1.)
    L(tex.outputs['Object'],stretch.inputs[0])
    breeze=N('ShaderNodeTexNoise')
    breeze.noise_dimensions='4D'
    breeze.location=(-671,-153)
    breeze.inputs['Scale'].default_value=.96
    breeze.inputs['Detail'].default_value=3.2
    breeze.inputs['Roughness'].default_value=.56
    for frame,phase in ((1,.17),(1104,4.1)):
        breeze.inputs['W'].default_value=phase
        breeze.inputs['W'].keyframe_insert(data_path='default_value',frame=frame)
    L(stretch.outputs['Vector'],breeze.inputs['Vector'])
    bump=N('ShaderNodeBump')
    bump.location=(-351,-146)
    bump.inputs['Strength'].default_value=.53
    bump.inputs['Distance'].default_value=.084
    L(breeze.outputs['Fac'],bump.inputs['Height'])
    L(bump.outputs['Normal'],shader.inputs['Normal'])
    tint=N('ShaderNodeTexNoise')
    tint.location=(-710,188)
    tint.inputs['Scale'].default_value=.043
    tint.inputs['Detail'].default_value=3.
    ramp=N('ShaderNodeValToRGB')
    ramp.location=(-400,208)
    ramp.color_ramp.elements[0].color=rgb('153933')
    ramp.color_ramp.elements[1].color=rgb('3e6360')
    L(tex.outputs['Object'],tint.inputs['Vector'])
    L(tint.outputs['Fac'],ramp.inputs[0])
    L(ramp.outputs[0],shader.inputs['Base Color'])

    def clip_strip(batch,m,x,y0,y1,x2,v0,v1,z):
        # Clip the top of each trapezoid to the park boundary.
        vertices=[(x,y0),(x2,v0),(x2,v1),(x,y1)]
        out=[]
        for j,p in enumerate(vertices):
            q=vertices[j-1]
            if (p[1]<460)!=(q[1]<460):
                out.append((q[0]+(p[0]-q[0])*(460-q[1])/(p[1]-q[1]),460,z))
            if p[1]<460:
                out.append((*p,z))
        if len(out)>2:
            batch.face(m,*out)
    surface=Batch()
    ground=Batch()
    wetstone=mat('河岸 | 潮湿水线','504d42',.26,.055,.008,9,.37)
    shallows=mat('河水 | 岸边浅滩','37544b',.14,.16,.011,4.7,.27)
    for x in range(-520,530,2):
        a,b=shore(x,1),shore(x,2)
        c,d=shore(x+2,1),shore(x+2,2)
        clip_strip(surface,water,x,a,b,x+2,c,d,-.069)
        for sign,lo,hi in [(1,a,c),(-1,b,d)]:
            length=.27+.12*sin(x*.83)+.056*sin(3.25*x)
            nextlength=.27+.12*sin((x+2)*.83)+.056*sin(3.25*(x+2))
            vv=[(x,lo-sign*.051,-.034),(x,lo+sign*.05,-.075),(x+2,hi+sign*.05,-.075),(x+2,hi-sign*.051,-.034)]
            ground.face(wetstone,*(vv if sign>0 else vv[::-1]))
            vv=[(x,lo,-.064),(x,lo+sign*length,-.068),(x+2,hi+sign*nextlength,-.068),(x+2,hi,-.064)]
            ground.face(shallows,*(vv[::-1] if sign>0 else vv))
        for l,h,l2,h2,m,z in [
                (220,a-3,220,c-3,turf,-.037),
                (a-3,a-.28,c-3,c-.28,shoregrass,-.037),
                (a-.28,a,c-.28,c,stone,-.037),
                (b,b+.28,d,d+.28,stone,-.037),
                (b+.28,b+3,d+.28,d+3,shoregrass,-.037),
                (b+3,464,d+3,464,turf,-.037)]:
            clip_strip(ground,m,x,l,h,x+2,l2,h2,z)
    surface.done('北河 · 动态水纹')
    ground.done('河道 · 曲线岸坡与两岸草地')

    t=Batch()
    def walk(points,w,z,m):
        pairs=[]
        for i,(x,y) in enumerate(points):
            p,q=points[max(0,i-1)],points[min(i+1,len(points)-1)]
            dx,dy=q[0]-p[0],q[1]-p[1]
            f=w*.5/sqrt(dx*dx+dy*dy)
            pairs.append(((x+dy*f,y-dx*f,z),(x-dy*f,y+dx*f,z)))
        for (a,b),(c,d) in zip(pairs,pairs[1:]):
            if all(220<=v[1]<=460 and -520<=v[0]<=530 for v in (a,b,c,d)):
                t.face(m,a,c,d,b)
    def trail(points,w,z=-.011):
        walk(points,w+.52,z-.005,stone)
        walk(points,w,z,path)
    trail([(x,shore(x,1)-8.7-2.05*sin(x*.062)) for x in range(-520,531,3)],3.64)
    trail([(x,shore(x,2)+9.8+2.97*sin(x*.072)) for x in range(-520,531,3)],4.88,-.004)
    trail([(x,283.5+10*sin(x*.033)+3*cos(x*.077)) for x in range(-520,-6,4)],3.42)
    trail([(x,267.8+.185*(x-244)+9.75*sin((x-244)*.032)) for x in range(256,531,4)],3.68)
    trail([(x,436+9*sin(x*.039)) for x in range(-199,316,3)],3.19)
    trail([(-218,265),(-236,284),(-249,296),(-272,301),(-301,303)],3.2)
    trail([(-316,377),(-287,396),(-258,401),(-237,415),(-213,426)],3.2)
    trail([(233,262),(231,269),(226,280),(223,293)],2.67)
    trail([(50,382),(79,393),(111,390),(133,381),(145,370),(140,356),(127,346),(97,341)],3.37)
    trail([(165,240),(172,249),(179,258),(192,270),(200,280)],2.79)
    trail([(65,229),(76,239),(97,245),(110,255)],2.82)
    # Broad paved civic forecourt on the north bank.
    t.box(granite,-14,419,-.024,111,82,.057)
    for i in range(10):
        t.box(stone,-61.25+10.5*i,419,.008,.22,81.4,.021)
    for i in range(7):
        t.box(stone,-14,383+12*i,.009,110.3,.21,.019)
    for y,d in [(440,34),(395,23)]:
        t.box(basalt,-14,y,.165,18.45,d,.32)
        t.box(pool if y>400 else hedge,-14,y,.343,17.49,d-.92,.054)
    t.box(basalt,-14,395,.625,18.05,18.05,.571)
    for i in range(3):
        angle=i*tau/3
        def orbit(u,r):
            x,y=8.12*r*cos(u),3.48*r*sin(u)
            return (-14+cos(angle)*x-sin(angle)*y,
                    395+cos(angle)*y+sin(angle)*x,.96+10.52*sin(u))
        for k in range(32):
            u,v=pi*k/32,pi*(k+1)/32
            t.rod(red,orbit(u,1),orbit(v,1),.72,.72,n=8)
    for x in (-61,33):
        for i in range(7):
            yy=388+i*10
            t.rod(alum,(x,yy,.015),(x,yy,5.5),.096,.071,n=7)
            t.rod(pale,(x,yy,5.42),(x,yy,6.448),.119,n=8)
    t.done('滨河步道 · 石铺小径与北岸广场')

    t=Batch()
    # Road decks and bridge parapets, with inset marks and stone posts.
    for x in (-210,344):
        low=max(220,shore(x,1)-12.6)
        high=min(460,shore(x,2)+11.3)
        y=(high+low)/2
        t.box(road,x,340,.005,15.8,240,.23)
        for sign in (-1,1):
            t.box(granite,x+sign*7.82,340,.11,2.61,240,.268)
            t.box(pale,x+sign*6.18,340,.134,.16,240,.012)
            t.box(copper,x+sign*.146,340,.134,.113,240,.012)
            for iy in range(222,458,7):
                t.box(pale,x+sign*3.19,iy,.136,.142,3.29,.012)
            xx=x+sign*8.768
            t.box(stone,xx,y,.388,.59,high-low,.359)
            t.box(granite,xx,y,1.375,.39,high-low,.204)
            t.box(alum,xx,y,.781,.174,high-low,.098)
            for j in range(round((high-low)/.44)):
                yy=low+j*.44
                if j%6==0:
                    t.box(granite,xx,yy,.982,.337,.358,.977)
                    t.box(pale,xx,yy,1.528,.456,.477,.152)
                else:
                    t.box(alum,xx,yy,.912,.073,.073,.816)
    t.done('两岸连接 · 双向桥及石栏')

    t=Batch()
    # Small shore plants and flower spikes, kept clear of both bridges.
    for i in range(347):
        x=rng.uniform(-518,440)
        if min(abs(x+210),abs(x-344))<12:
            continue
        s=rng.choice((-1,1))
        k=1 if s==-1 else 2
        y=shore(x,k)+s*rng.uniform(-.66,2.4)
        if y>456:
            continue
        size=rng.uniform(.54,1.54)
        if i%3==1:
            t.ball(stone,x,y,-.085,.74*size,.53*size,.46*size,n=6)
        for j in range(12):
            a=rng.random()*tau
            px=x+cos(a)*rng.random()*size
            py=y+sin(a)*rng.random()*size
            length=size*rng.uniform(.43,1.32)
            tip=(px+cos(a)*length*.52,py+sin(a)*length*.52,length)
            t.face(rng.choice((hedge,fresh,shoregrass)),(px-.098,py-.048,-.077),
                   (px+.098,py+.048,-.077),tip)
            if j==0:
                t.rod(russet if i%4 else bloom,tip,(tip[0]+.071,tip[1],tip[2]+.233),.069,.026,n=5)
        if i%3==0:
            for j in range(12):
                px=x+rng.uniform(-2.25,2.25)
                py=shore(px,k)-s*rng.uniform(.45,4.48)
                if py>459:continue
                r=rng.uniform(.15,.46)
                t.face(rng.choice((hedge,shoregrass,fresh)),
                       *((px+r*cos(u*tau/8),py+r*sin(u*tau/8),-.056+.003*cos(u*tau/8)) for u in range(8)))
    t.done('滨水花境 · 芦苇、荷叶与卵石')

build_river_park()
