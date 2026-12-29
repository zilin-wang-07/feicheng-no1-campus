"""双人课桌、方凳与课间物品。单位为米，黑板位于 X=0 一侧。"""
import math
import random

from kit import Mesh, mat, rgb

PI = math.pi
TOP = .765


def _wood(name, dark, light):
    """Oiled strip wood with long fibres, a few short joints and patchy gloss."""
    m = mat('桌凳 · '+name, light, .34)
    nt = m.node_tree
    link = nt.links.new
    def node(kind, x, y):
        n = nt.nodes.new('ShaderNode'+kind)
        n.location = x, y
        return n
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.location = (340,240)
    next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').location = (690,240)
    co = node('TexCoord', -1560,200).outputs['Object']
    def noise(scale, y, detail):
        v = node('VectorMath',-1290,y)
        v.operation = 'MULTIPLY'
        link(co,v.inputs[0])
        v.inputs[1].default_value = scale
        n = node('TexNoise',-1060,y)
        link(v.outputs[0],n.inputs[0])
        n.inputs['Scale'].default_value = 1.
        n.inputs['Detail'].default_value = detail
        n.inputs['Distortion'].default_value = .25
        return n.outputs['Fac']
    grain = noise((140,6,88),120,3.7)
    variation = noise((14,5,9),-370,4.5)
    sep = node('SeparateXYZ',-1290,480)
    comb = node('CombineXYZ',-1080,480)
    link(co,sep.inputs[0])
    link(sep.outputs[1],comb.inputs[0])
    link(sep.outputs[0],comb.inputs[1])
    b = node('TexBrick',-830,520)
    link(comb.outputs[0], b.inputs[0])
    for k,v in {'Scale':1.,'Mortar Size':.00023,'Mortar Smooth':.8,
                'Brick Width':.37,'Row Height':.043,'Color1':(.68,.62,.55,1),
                'Color2':(1.,1.,1.,1.),'Mortar':(.46,.36,.26,1.)}.items():
        b.inputs[k].default_value = v
    ramp=node('ValToRGB',-777,64)
    link(grain,ramp.inputs[0])
    for stop,code,t in zip(ramp.color_ramp.elements,(dark,light),(.235,.74)):
        stop.position=t
        stop.color=rgb(code)
    wood=node('MixRGB',-426,260)
    wood.blend_type='MULTIPLY'
    wood.inputs[0].default_value=.7
    link(ramp.outputs[0],wood.inputs[1])
    link(b.outputs[0],wood.inputs[2])
    link(wood.outputs[0],p.inputs['Base Color'])
    gloss=node('MapRange',-397,-160)
    for slot,num in zip(list(gloss.inputs)[1:5],(.28,.66,.194,.415)):
        slot.default_value=num
    link(variation,gloss.inputs[0])
    link(gloss.outputs[0],p.inputs['Roughness'])
    bump=node('Bump',-128,-380)
    bump.inputs['Strength'].default_value=.29
    bump.inputs['Distance'].default_value=.00057
    link(grain,bump.inputs['Height'])
    link(bump.outputs['Normal'],p.inputs['Normal'])
    p.inputs['Coat Weight'].default_value=.21
    p.inputs['Coat Roughness'].default_value=.27
    return m


def _profile(b,m,x,y,z,w,d,h,r,roll=0.,steps=4,edge=None):
    """Rounded plan, plus an optional eased top and bottom edge."""
    pts, faces = [], []
    n = 4*(steps+1)
    layers = [(0,0),(h,0)] if not roll else [
        (0,roll),(roll*.35,roll*.24),(roll,0),(h-roll,0),
        (h-roll*.35,roll*.24),(h,roll)]
    for a,(dz,inset) in enumerate(layers):
        for k,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(steps+1):
                ang = (k+j/steps)*PI/2
                pts.append((x+u*(w/2-r)+(r-inset)*math.cos(ang),
                            y+v*(d/2-r)+(r-inset)*math.sin(ang), z+dz))
        if a:
            off=(a-1)*n
            for j in range(n):
                lo,hi=off+j,off+(j+1)%n
                faces.append((lo,hi,hi+n,lo+n))
    faces.append(tuple(reversed(range(n))))
    if edge is None:
        faces.append(tuple(range(len(pts)-n,len(pts))))
        b.add(m,pts,faces)
    else:
        b.add(edge,pts,faces)
        b.face(m,pts[-n:])


def _turn(b, start, x, y, a):
    c,s=math.cos(a),math.sin(a)
    for i in range(start,len(b.v)):
        u,v,z=b.v[i]
        b.v[i]=(x+u*c-v*s,y+u*s+v*c,z)


def apply(col):
    rng=random.Random(92730)
    U=rng.uniform
    pick=rng.choice
    def M(n,c,r=.5,metal=0.):
        return mat('课间 · '+n,c,r,metal)
    grain=[_wood('榉木清漆','956838','D5B788'),_wood('浅色拼木','AB804D','DBBE8A'),
           _wood('旧桌面','936A43','C9A06F')]
    edge=M('封边木条','966537',.39)
    frame=M('灰绿烤漆','949A94',.43,.22)
    body=M('钢板桌膛','ADB1A9',.48,.13)
    inset=M('压边阴线','626863',.6,.18)
    rubber=M('橡胶脚套','343636',.8)
    chrome=M('镀锌件','ABAFAB',.32,.77)
    scratches=[M('铅笔擦痕','89613F'),M('木面磕碰','E5C596')]
    paper=M('纸张','F2EFE0',.77)
    paperedge=M('书口','D1C9B4',.79)
    lines=M('浅青横格','A1B5BC',.75)
    ink=M('墨蓝','233449')
    red=M('朱砂','AE4543')
    covers=[M('书封 '+str(i+1),color,.46) for i,color in enumerate(
        ('3F6B86','8F4540','F0E9D5','37675C','424C6C','E8C481','9EBCBF','98A593'))]
    fabric=[M('书包藏青','263446',.84),M('书包浅灰绿','73928D',.84)]
    zipper=M('拉链布','20272C',.74)
    thermos=[M('雾蓝保温杯','6996AA',.31,.26),M('白瓷杯','ECE7D9',.29),M('深蓝杯','33485A',.34,.22)]
    tote=M('储书筐','D8D8CD',.57)

    def book(b,x,y,z,rot,show=False):
        start=len(b.v)
        length,width=pick([(.26,.185),(.234,.167),(.282,.207)])
        h=U(.008,.022)
        cover=pick(covers)
        b.box(paperedge,0,0,z+h*.5,length-.004,width-.004,h-.0016)
        for t in (.0004,h-.0004):
            b.box(cover,0,0,z+t,length,width,.0008)
        b.box(cover,0,-width/2+.001,z+h*.5,length,.002,h)
        for k in range(1,4):
            b.box(paper,length/2-.00188,0,z+k*h/4,.0003,width-.006,.00055)
        # Blank embossed cover panel and spine stripes, with no made-up titles.
        if show:
            b.box(paper,-length*.235,0,z+h+.00014,.039,width*.68,.00028)
            b.box(pick((ink,red)),.045,0,z+h+.00014,.005,width,.00029)
            b.box(paper,.090,.021,z+h+.00014,.006,width*.37,.00029)
        for t in (-.087,.087):
            b.box(paper,t,-width/2-.00015,z+h/2,.003,.0004,h*.83)
        _turn(b,start,x,y,rot)
        return z+h

    def stack(b,x,y,z,count,rot):
        for i in range(count):
            z=book(b,x+U(-.007,.007),y+U(-.008,.008),z,rot+U(-.08,.08),i==count-1)

    def notebook(b,x,y,rot):
        start=len(b.v)
        handwriting=random.Random(round(120*x+19*y))
        b.box(pick(covers),0,0,TOP+.001,.246,.343,.002)
        for s in (-1,1):
            # The paper curves up at the saddle and settles at the outer edge.
            def section(j):
                t=j/12
                return s*(.0015+.166*t),TOP+.006+.019*math.sin(t**.62*PI)*(1-t)**.64
            for j in range(12):
                y0,z0=section(j)
                y1,z1=section(j+1)
                def face(x0,x1,m,h):
                    v=[(x0,y0,z0+h),(x1,y0,z0+h),(x1,y1,z1+h),(x0,y1,z1+h)]
                    b.face(m,v if s==1 else v[::-1])
                face(-.12,.12,paper,0)
                if 1<=j<11:
                    for k in range(20):
                        u=-.087+k*.0098
                        face(u,u+.00038,lines,.00013)
                        if k<14 and (k%4!=3) and handwriting.random()<.71:
                            m=red if k==0 else ink
                            face(u-.0028,u-.0019,m,.00019)
                            v=u-handwriting.uniform(.003,.0059)
                            face(v,v+.00065,m,.00018)
                for px in (-.12,.12):
                    b.face(paperedge,[(px,y0,TOP+.002),(px,y1,TOP+.002),(px,y1,z1),(px,y0,z0)])
            b.box(paperedge,0,s*.1675,TOP+.004,.24,.001,.004)
        _turn(b,start,x,y,rot)

    def pen(b,x,y,rot):
        i=len(b.v)
        color=pick((ink,ink,red,rubber))
        z=TOP+.0043
        b.bar(color,(-.064,0,z),(.058,0,z),.0043,10)
        b.bar(chrome,(.058,0,z),(.069,0,z),.0042,10,.00058)
        b.bar(chrome,(-.069,0,z),(-.064,0,z),.003,8)
        b.box(color,-.049,0,z+.0055,.031,.003,.0025)
        b.box(chrome,-.061,0,z+.004,.004,.003,.003)
        _turn(b,i,x,y,rot)

    def cup(b,x,y):
        m=pick(thermos)
        h=U(.175,.219)
        def part(m,z1,z2,r,rt=None):
            b.bar(m,(x,y,TOP+z1),(x,y,TOP+z2),r,24,rt)
        part(rubber,0,.004,.032)
        part(m,.004,h-.045,.033,.035)
        part(m,h-.045,h-.035,.035,.031)
        part(chrome,h-.035,h-.029,.031)
        part(ink,h-.029,h-.026,.032)
        part(m,h-.026,h-.003,.033)
        part(m,h-.003,h,.033,.029)
        b.box(ink,x+.033,y,TOP+h-.03,.007,.013,.023)
        b.box(chrome,x+.037,y,TOP+h-.03,.003,.008,.009)

    def case(b,x,y):
        _profile(b,pick(fabric),x,y,TOP,.078,.192,.048,.017,.009)
        _profile(b,zipper,x,y,TOP+.029,.079,.193,.003,.017)
        b.box(chrome,x+.038,y-.035,TOP+.023,.005,.015,.013)

    def bin_books(b,x,y):
        b.box(tote,x,y,.008,.333,.278,.015)
        for side in (-1,1):
            b.box(tote,x,y+side*.136,.109,.333,.006,.212)
            b.box(tote,x,y+side*.136,.211,.344,.012,.012)
            end=x+side*.163
            b.box(tote,end,y,.082,.007,.268,.157)
            for s in (-1,1):
                b.box(tote,end,y+s*.094,.176,.007,.082,.032)
            b.box(tote,end,y,.204,.007,.268,.024)
            b.box(tote,end,y,.211,.013,.284,.012)
        t=-.122
        for _ in range(rng.randint(8,11)):
            h=U(.228,.307)
            d=U(.157,.207)
            w=U(.013,.021)
            c=pick(covers)
            u=x+U(-.02,.045)
            b.box(paperedge,u,y+t+w/2,.016+h/2,d,w-.002,h)
            b.box(c,u+d/2,y+t+w/2,.016+h/2,.002,w,h)
            b.box(paper,u+d/2+.0013,y+t+w/2,h-.03,.0008,w*.79,.032)
            for s in (0,w):
                b.box(c,u,y+t+s,.016+h/2,d,.0016,h+.002)
            t+=w+.002

    def bag(b,x,y,idx):
        c=fabric[idx]
        _profile(b,c,x,y,0,.157,.295,.371,.068,.053,7)
        _profile(b,zipper,x+.057,y,.039,.054,.258,.293,.026,.018)
        _profile(b,c,x+.086,y,.027,.065,.235,.178,.032,.022)
        _profile(b,ink,x+.089,y,.153,.065,.235,.009,.031)
        b.box(chrome,x+.124,y+.064,.146,.004,.011,.023)
        for s in (-1,1):
            b.bar(zipper,(x,y+s*.044,.362),(x,y+s*.036,.41),.008)
            b.bar(zipper,(x-.056,y+s*.087,.313),(x-.108,y+s*.108,.136),.015)
            b.bar(zipper,(x-.108,y+s*.108,.136),(x-.065,y+s*.107,.069),.015)
        b.bar(zipper,(x,y-.036,.41),(x,y+.036,.41),.008)

    for row in range(6):
        metal,board,details,items=Mesh(),Mesh(),Mesh(),Mesh()
        for column,center in enumerate((.90,2.47,3.65,5.25,6.43)):
            x=1.95+row*1.16+U(-.022,.022)
            y=center+U(-.007,.007)
            num=row*5+column
            top=pick(grain)
            _profile(board,top,x,y,TOP-.024,.44,1.14,.024,.021,.003,5,edge)
            if num%5!=4:
                details.box(paperedge,x-.178,y+.504,TOP+.0002,.04,.08,.0004)
                details.box(lines,x-.189,y+.504,TOP+.00048,.012,.078,.00016)
                for q in range(7):
                    details.box(ink,x-.17,y+.476+.009*q,TOP+.00045,.011,.0021,.00012)
            # Open towards the students. Narrow returns on the trays prevent
            # the thin sheet-metal edges from reading as dark, floating bars.
            metal.box(body,x-.015,y,.591,.378,1.076,.009)
            metal.box(body,x-.201,y,.664,.006,1.073,.153)
            metal.box(frame,x+.172,y,.593,.012,1.077,.016)
            metal.box(body,x-.012,y,.665,.36,.006,.142)
            for s in (-1,1):
                yy=y+s*.535
                metal.box(body,x-.012,yy,.664,.375,.006,.149)
                metal.box(frame,x-.013,yy,.587,.385,.023,.026)
                metal.box(frame,x-.011,yy,.18,.368,.025,.025)
                metal.box(frame,x-.009,yy,.732,.378,.019,.018)
                details.box(inset,x-.015,yy+s*.0033,.607,.323,.001,.0014)
                for k in (-1,1):
                    xx=x-.011+k*.176
                    metal.box(frame,xx,yy,.375,.026,.028,.73)
                    metal.box(rubber,xx,yy,.009,.028,.03,.018)
                    for z in (.183,.61,.714):
                        details.bar(chrome,(xx,yy+s*.014,z),(xx,yy+s*.0165,z),.0048,8,.0034)
                # Small folded hook visible below the side panel in 926.
                pts=[(x,yy,.585),(x,yy,.547),(x,yy+s*.022,.54),(x,yy+s*.03,.556)]
                for a,c in zip(pts,pts[1:]):
                    details.bar(frame,a,c,.003,7)
                if rng.random()<.35:
                    stack(items,x-.015,y+s*.265,.5955,rng.randint(1,3),U(-.07,.07))
                # Leave the front pair of stool legs clear of book bins.
                sx=x+U(.348 if s>0 and num in (3,8,10,19,22,26) else .28,.463)
                sy=y+s*.28+U(-.057,.057)
                theta=U(-.16,.16)
                if (num,s) in ((6,-1),(13,1),(21,-1)):
                    theta=.48
                    sx=x+.445
                mi,bi,di=len(metal.v),len(board.v),len(details.v)
                _profile(board,pick(grain),0,0,.428,.282,.313,.016,.009,.002,3,edge)
                for k in (-1,1):
                    metal.box(frame,k*.139,0,.421,.014,.319,.028)
                    metal.box(frame,0,k*.152,.421,.265,.014,.028)
                    metal.box(frame,k*.122,0,.169,.017,.277,.017)
                    metal.box(frame,0,k*.137,.133,.25,.017,.017)
                    for j in (-1,1):
                        u,v=k*.122,j*.137
                        metal.box(frame,u,v,.214,.021,.021,.419)
                        metal.box(rubber,u,v,.007,.024,.024,.014)
                        details.bar(chrome,(u,v,.4438),(u,v,.4445),.0033)
                for b,begin in ((metal,mi),(board,bi),(details,di)):
                    _turn(b,begin,sx,sy,theta)
            for _ in range(rng.randint(7,19)):
                u,v=x+U(-.201,.201),y+U(-.515,.515)
                details.box(pick(scratches),u,v,TOP+.000055,U(.00027,.0009),U(.004,.038),.00011,U(-.65,.65))
            # Keep the front half of the room relatively clear, as in 926.
            if num in (0,3,6,10,12,16,17,20,22,27,28):
                stack(items,x-.025,y+.33,TOP,rng.randint(2,6),U(-.1,.1))
            if num in (5,13,23,24,26,29):
                book(items,x+.014,y+.274,TOP,U(-.17,.17),True)
            if num in (4,8,15,17,22,25):
                notebook(items,x+.018,y-.2,U(-.11,.11))
            if num in (1,6,11,16,21,27):
                case(items,x+.056,y-.344)
            if num in (2,9,12,18,25,28):
                cup(items,x-.14,y-.471)
            if num in (2,3,4,8,11,12,15,17,19,21,24,26):
                pen(items,x+.093,y+.054,U(-.95,.95))
            if num in (3,8,10,19,22,26):
                bin_books(items,x,y+.31)
            if num in (12,21):
                bag(items,x-.033,y-.32,int(num==21))
        name=f'第 {row+1} 排 · '
        metal.finish(name+'双人桌膛与方凳钢架',col,.0013)
        board.finish(name+'拼木桌面与凳面',col)
        details.finish(name+'紧固件、挂钩与木面细痕',col)
        items.finish(name+'书本、文具和课桌下的收纳',col)
