"""Wenhua Road crossing. The red deck and two green intermediate landings
on each flight follow the overhead shot around 15.47 seconds."""
def footbridge():
    import math
    from random import Random
    rng=Random(1547)
    group("南区 · 文化路过街天桥")
    red=mat("天桥 · 红橡胶","A14837",.64,0,.002,88,.24)
    green=mat("天桥 · 绿橡胶","478372",.66,0,.002,79,.24)
    white=mat("天桥 · 防滑条","E7DFCA",.56,.07,.0011,43,.12)
    pipe=mat("天桥 · 灰白钢管","CBD3D2",.315,.568)
    steel=mat("天桥 · 灰蓝钢梁","737F84",.52,.388,.0014,4,.09)
    base=mat("天桥 · 混凝土","B6B0A4",.72,0,.006,3,.16)
    dark=mat("天桥 · 伸缩缝","434B4F",.7,.129)
    ledge=mat("天桥 · 外包板","C0C4BD",.38,.29,.002,6,.071)
    zinc=mat("天桥 · 磨亮的镀锌件","A7A9A5",.363,.69,.00039,31,.103)
    seam=mat("天桥 · 橡胶拼接处","713D33",.75,0,.001,29,.11)
    seal=mat("天桥 · 侧沟压边","4B655E",.63,.22,.0016,18,.14)
    worn=mat("天桥 · 露底胶粒","B7785B",.82,0,.002,81,.29)
    x=30.

    def weather(m,edge,bleach):
        # Retain the fine rubber grain. Add longer, low-contrast wear along the
        # direction of foot traffic, and a broken fade at both outer edges.
        nt=m.node_tree; N=nt.nodes.new; L=nt.links.new
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        tex=next(n for n in nt.nodes if n.type=='TEX_COORD')
        pigment=next(n for n in nt.nodes if n.type=='VALTORGB')
        def node(kind,loc):
            t=N('ShaderNode'+kind); t.location=loc
            return t
        def op(fn,a,b,loc):
            t=node('Math',loc);t.operation=fn
            L(a,t.inputs[0])
            if isinstance(b,(float,int)): t.inputs[1].default_value=b
            elif b is not None: L(b,t.inputs[1])
            return t.outputs[0]
        def span(a,ends,loc):
            t=node('MapRange',loc); t.clamp=True
            L(a,t.inputs[0])
            for i,k in enumerate(ends,1): t.inputs[i].default_value=k
            return t.outputs[0]
        scaled=node('VectorMath',(-1310,960));scaled.operation='MULTIPLY'
        L(tex.outputs['Object'],scaled.inputs[0])
        scaled.inputs[1].default_value=(1.52,.57,1.)
        streak=node('TexNoise',(-1080,960))
        streak.inputs['Scale'].default_value=1.65
        streak.inputs['Detail'].default_value=5.5
        streak.inputs['Roughness'].default_value=.68
        L(scaled.outputs[0],streak.inputs['Vector'])
        n=streak.outputs['Fac']
        sep=node('SeparateXYZ',(-1360,1380)); L(tex.outputs['Object'],sep.inputs[0])
        h=op('SUBTRACT',sep.outputs[0],x,(-1150,1380))
        h=op('ABSOLUTE',h,None,(-962,1380))
        jitter=op('MULTIPLY',n,.31,(-901,1150))
        border=op('ADD',h,jitter,(-716,1380))
        fade=span(border,(edge-.024,edge+.212,.0,.286),(-512,1380))
        speckle=span(n,(.35,.659,.0,.138),(-696,949))
        amount=op('ADD',speckle,fade,(-268,1140))
        tint=node('MixRGB',(-102,844))
        L(amount,tint.inputs[0]); L(pigment.outputs[0],tint.inputs[1])
        tint.inputs[2].default_value=rgb(bleach)
        L(tint.outputs[0],bs.inputs['Base Color'])
        rough=span(n,(.285,.706,.465,.784),(-532,625))
        L(rough,bs.inputs['Roughness'])
    weather(red,1.854,'CA9174')
    weather(green,2.394,'8F9E83')

    # West forecourt of the sports-field annex.
    b=Batch()
    b.box(base,26.17,-32.04,-.077,14.34,14.15,.126)
    for i in range(8):
        b.box(steel,20.+1.83*i,-32.04,-.012,.016,14.1,.006)
        b.box(steel,26.17,-38.10+1.756*i,-.011,14.29,.013,.005)
    for y in (-5.42,-22.08):
        for sign in [-1,1]:
            xx=x+sign*1.61
            b.box(base,xx,y,.187,.947,.944,.519)
            b.box(steel,xx,y,.468,.709,.736,.081)
            b.rod(pipe,(xx,y,.484),(xx,y,4.15),.256,.258,n=24)
            b.rod(steel,(xx,y,.508),(xx,y,.657),.325,n=24)
            for k in range(8):
                a=k*math.pi/4
                sx=xx+.286*math.cos(a)
                sy=y+.286*math.sin(a)
                b.rod(dark,(sx,sy,.631),(sx,sy,.704),.026,n=6)
        h=4.912 if y>-10 else 4.283
        b.box(steel,x,y,h-.205,4.678,.559,.41)
        for s in (-1,1):
            b.rod(steel,(x+s*1.61,y,3.364),(x+s*.674,y,h-.207),.107,n=10)
            b.rod(steel,(x+s*1.61,y,4.1),(x+s*1.61,y,h-.29),.26,n=20)
    b.box(base,x,-13.,5.431,4.968,16.,.261)
    b.box(green,x,-13.,5.579,4.911,16.,.041)
    b.box(red,x,-13.,5.601,3.708,14.849,.011)
    for i in range(15):
        b.box(steel,x,-20.87+1.113*i,5.16,4.817,.136,.324)
    for dx in (-2.44,-1.53,0.,1.53,2.44):
        b.box(steel,x+dx,-13.,5.106,.089,16.,.398)
        b.box(steel,x+dx,-13.,4.928,.251,16.,.068)
    for dx in (-2.477,2.477):
        b.box(ledge,x+dx,-13.,5.269,.144,16.,.743)
    for y in (-20.916,-5.084):
        b.box(dark,x,y,5.607,4.846,.046,.012)
    b.done("01  |  过街天桥 · 钢梁与红绿桥面",.006)

    # Rubber strips butt against the end joints, with stainless cover angles
    # on the two faces and recessed rows of hex-head fasteners.
    b=Batch()
    for y in (-20.916,-5.084):
        for s in (-1,1):
            yp=y+s*.047
            b.box(zinc,x,yp,5.605,4.774,.044,.013)
            for i in range(13):
                xx=x+(i-6)*.371
                b.rod(dark,(xx,yp,5.611),(xx,yp,5.615),.0117,n=10)
                b.rod(zinc,(xx,yp,5.614),(xx,yp,5.618),.0088,n=6)
    for s in (-1,1):
        xx=x+s*2.293
        b.box(seal,xx,-13.,5.599,.103,15.633,.006)
        b.box(zinc,xx+s*.049,-13.,5.604,.012,15.631,.008)
        for i in range(5):
            yy=-20.18+3.59*i
            b.box(steel,xx,yy,5.605,.09,.364,.008)
            for k in range(8):
                b.box(dark,xx,yy+(k-3.5)*.042,5.61,.061,.019,.004)
        for j in range(8):
            yy=-20+2*j
            bx=x+s*2.552
            b.box(steel,bx,yy,5.269,.009,.021,.722)
            for off in (-.046,.046):
                for z in (5.013,5.525):
                    b.rod(zinc,(bx,yy+off,z),(bx+s*.013,yy+off,z),.014,n=6)
        for z in (4.933,5.615):
            b.box(zinc,x+s*2.552,-13,z,.026,15.962,.038)
    for yy in (-16.72,-13.,-9.28):
        b.box(seam,x,yy,5.6068,3.679,.009,.0015)
    for s in (-1,1):
        for _ in range(80):
            yy=rng.uniform(-20.29,-5.71)
            xx=x+s*rng.uniform(1.728,1.845)
            length=rng.uniform(.013,.101)
            width=rng.uniform(.003,.012)
            b.face(worn if rng.random()>.31 else seam,
                   (xx-width,yy,5.6076),(xx,yy-length*.48,5.6076),
                   (xx+width,yy+length*.09,5.6076),(xx+.003,yy+length*.52,5.6076))
    b.done("04  |  金属压条、伸缩缝与桥面排水")

    def slope(batch,m,x0,y0,z0,y1,z1,w,h):
        v=[(x0+i*w*.5,y,z+j*h*.5) for j in (-1,1) for i,y,z in
            ((-1,y0,z0),(1,y0,z0),(1,y1,z1),(-1,y1,z1))]
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        if y1<y0: faces=[tuple(reversed(f)) for f in faces]
        batch.add(m,v,faces)

    paths=[(-21.,5.6,-5.,5.6)]
    for sign,origin,title in [(1,-5.,"北"),(-1,-21.,"南")]:
        b=Batch()
        y=origin
        h=5.6
        rise=5.6/32
        tread=.249
        for steps,depth in ((8,1.016),(13,1.016),(11,0.)):
            y0=y; h0=h
            for k in range(steps):
                ym=y+sign*tread*.5
                b.box(base,x,ym,h-.267,4.90,tread+.001,.418)
                b.box(red,x,ym,h-.032,4.76,tread,.061)
                b.box(white,x,ym+sign*.089,h-.001,4.651,.041,.012)
                b.box(ledge,x,ym+sign*.123,h-.098,4.69,.012,.144)
                b.box(zinc,x,ym+sign*.116,h-.005,4.664,.015,.013)
                b.box(seam,x,ym-sign*.113,h-.001,4.62,.015,.003)
                for s in (-1,1):
                    b.box(dark,x+s*2.244,ym+sign*.089,h+.005,.017,.016,.004)
                y+=sign*tread
                h-=rise
            paths.append((y0,h0,y,h))
            for offset in (-2.45,-1.53,0.,1.53,2.45):
                edge=abs(offset)>2.4
                slope(b,ledge if edge else steel,x+offset,y0,h0-.336 if edge else h0-.466,
                      y,h-.336 if edge else h-.466,.168 if edge else .187,.76 if edge else .33)
            if depth:
                mid=y+sign*depth*.5
                b.box(base,x,mid,h-.199,4.92,depth,.346)
                b.box(green,x,mid,h-.017,4.78,depth,.036)
                b.box(white,x,mid,h+.004,.043,depth,.008)
                b.box(steel,x,mid,h-.487,4.821,depth,.274)
                for s in (-1,1):
                    b.box(ledge,x+2.45*s,mid,h-.336,.168,depth,.76)
                    xx=x+1.61*s
                    b.rod(pipe,(xx,mid,-.075),(xx,mid,h-.55),.159,n=18)
                    b.box(steel,xx,mid,.091,.538,.537,.227)
                paths.append((y,h,y+sign*depth,h))
                y+=sign*depth
        b.done("02  |  "+title+"梯 · 分段踏步与平台",.003)

    b=Batch(); collars=Batch()
    seen=set()
    for y0,z0,y1,z1 in paths:
        length=abs(y1-y0)
        segments=math.ceil(length/1.31)
        for s in (-1,1):
            xx=x+s*2.411
            for h,r in ((.164,.024),(.81,.022),(1.12,.024),(1.37,.039)):
                b.rod(pipe,(xx,y0,z0+h),(xx,y1,z1+h),r,n=10)
            for j in range(segments+1):
                fac=j/segments
                y=y0+fac*(y1-y0); z=z0+fac*(z1-z0)
                key=(s,round(y,4),round(z,4))
                if key in seen:continue
                seen.add(key)
                b.rod(pipe,(xx,y,z-.039),(xx,y,z+1.371),.034,n=8)
                b.rod(steel,(xx,y,z+.014),(xx,y,z+.116),.054,n=8)
                collars.box(steel,xx,y,z+.061,.136,.158,.023)
                for side in (-1,1):
                    for step in (-1,1):
                        xp=xx+side*.048;yp=y+step*.055
                        collars.rod(zinc,(xp,yp,z+.072),(xp,yp,z+.087),.011,n=6)
                collars.rod(zinc,(xx,y,z+.118),(xx,y,z+.139),.045,n=12)
                for ht in (.81,1.12,1.37):
                    collars.rod(zinc,(xx,y,z+ht-.047),(xx,y,z+ht-.031),.0376,n=10)
                if j==0 or j==segments:
                    b.ball(pipe,xx,y,z+1.37,.041,n=12)
            for j in range(1,segments*9):
                if j%9==0: continue
                fac=j/(segments*9)
                y=y0+fac*(y1-y0); z=z0+fac*(z1-z0)
                b.rod(pipe,(xx,y,z+.164),(xx,y,z+1.12),.012,n=6)
    b.done("03  |  过街天桥 · 灰白钢管栏杆")
    collars.done("05  |  栏杆底板、焊环与锚固件")

footbridge()
