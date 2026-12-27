def planting():
    group('05  园林 / 前庭松柏与悬铃木')
    random.seed(328)
    bark=mat('悬铃木 · 树皮','67584a',.74,0,.029,9,.54)
    bark2=mat('树干刷白','c8c5b9',.86,0,.016,16,.4)
    for timber in (bark,bark2):
        nt=timber.node_tree
        tex=next(n for n in nt.nodes if n.type=='TEX_NOISE')
        scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(2.7,2.7,.49)
        scale.location=(-895,-222)
        nt.links.new(tex.inputs[0].links[0].from_socket,scale.inputs[0])
        nt.links.new(scale.outputs[0],tex.inputs[0])
    palettes=[['23371d','40582d','617633','879445','a3a854','b1bb6e'],['243925','3d552a','516d31','68873a','7e9744','a0af62'],['182c21','293f2a','325333','47653d','568347','789748'],['43301c','673d1a','95581f','bb7d2a','d09c3e','dcb868']]
    def fresh(name,c,weight=.21):
        m=mat(name,c,.515)
        tree=m.node_tree;N=tree.nodes.new;L=tree.links.new
        p=tree.nodes['Principled BSDF'];out=tree.nodes['Material Output']
        p.inputs['IOR'].default_value=1.39
        p.inputs['Coat Weight'].default_value=.059
        p.inputs['Coat Roughness'].default_value=.325
        # Back lighting through the leaf, with small instance-to-instance differences in tone.
        obj=N('ShaderNodeObjectInfo');obj.location=(-695,300)
        shades=N('ShaderNodeMixRGB');shades.location=(-417,300)
        for j,q in enumerate([(.83,.89,.96),(1.21,1.12,1.03)]):
            shades.inputs[j+1].default_value=tuple(v*t for v,t in zip(q,rgb(c)))+(1.,)
        L(obj.outputs['Random'],shades.inputs[0]);L(shades.outputs[0],p.inputs['Base Color'])
        translucent=N('ShaderNodeBsdfTranslucent');translucent.location=(62,-485)
        translucent.inputs[0].default_value=tuple(min(1.,v*t) for v,t in zip((2.3,2.1,1.35),rgb(c)))+(1.,)
        mix=N('ShaderNodeMixShader');mix.location=(391,206);mix.inputs[0].default_value=weight
        out.location=(607,200)
        L(p.outputs[0],mix.inputs[1]);L(translucent.outputs[0],mix.inputs[2]);L(mix.outputs[0],out.inputs[0])
        return m
    leaves=[]
    for i,pal in enumerate(palettes):
        leaves.append([fresh('树叶 %d-%d'%(i,k),c,.145 if i==2 else .205) for k,c in enumerate(pal)])
    extra=random.Random(875)
    u=extra.uniform
    def vec(az,r,z):return Vector((cos(az)*r,sin(az)*r,z))
    # Bent, folded leaves on branched crowns. Hero trees have real leaf silhouettes.
    def spray(t,P,size,pal,count=220,small=False,far=False):
        w,h,d=size
        for j in range(count):
            q=U(-1,1);theta=U(0,tau);a=rand()**.4
            m=pick(pal[1:5] if q>.34 else pal[:4])
            v=vec(theta,sqrt(1-q*q),q)*a
            center=P+Vector((v.x*w,v.y*h,v.z*d))
            dl=U(.024,.071) if small else (U(.33,.79) if far else U(.071,.173))
            ori=theta+U(-1.62,1.62)
            e=vec(ori,dl,U(-.91,.55)*dl)
            b=vec(ori+pi*.5,dl*U(.27,.78),U(-.5,.5)*dl)
            bend=Vector((0,0,U(.04,.52)*dl))
            if far:
                t.face(m,center-e*.93,center-b+bend,center+e,center+b+bend)
            else:
                # The two convex lobes share a vein. Avoid a square silhouette even edge on.
                bend*=.55
                tip=center+e-Vector((0,0,dl*.15))
                base=center-e*.93
                t.add(m,[base,center-e*.31-b*.91+bend,center+e*.25-b*.71+bend,tip,
                         center+e*.25+b*.82+bend,center-e*.34+b*.97+bend],
                      [(0,1,2,3),(0,3,4,5)])
    def treemesh(k,far=False):
        t=Batch();pal=leaves[k]
        p=Vector((0,0,-.22));n=5
        trunk=[p]
        for j in range(n):
            pt=p+Vector((U(-.21,.21),U(-.22,.22),1.33))
            t.rod(bark2 if j==0 else bark,p,pt,.189-.023*j,.166-.023*j,12)
            p=pt;trunk.append(p)
        if not far:
            for j in range(14):
                a=j*2.39996
                t.rod(bark2,vec(a,.1,.31),vec(a,u(.27,.45),-.032),.076,.024,7)
        for i in range(12 if not far else 8):
            a=i*2.4+U(-.28,.28)
            start=trunk[min(5,2+i//3)]
            end=start+vec(a,U(2.1,3.72) if i<8 else U(1.2,2.8),U(2.18,3.36))
            bend=start.lerp(end,.47)+vec(a+1.23,U(-.4,.5),U(.13,.89))
            t.rod(bark,start,bend,.118,.081,7);t.rod(bark,bend,end,.087,.043,6)
            for j in range(3 if not far else 2):
                p=bend.lerp(end,.7+j*.136);angle=a+(j-1)*1.25
                q=p+vec(angle,U(.49,1.35),U(.53,1.3))
                t.rod(bark,p,q,.048,.014,5)
                if not far:
                    for b in range(4):
                        twig=q+vec(U(0,tau),U(.35,.81),U(-.19,.59))
                        t.rod(bark,q,twig,.027,.006,4)
                        spray(t,twig,(.83,.88,.61),pal[1:] if twig.z>8 else pal,85)
                    spray(t,q,(1.28,1.14,1.12),pal,142)
                    for n in range(7):
                        tip=q+vec(u(0,tau),u(.54,1.24),u(-.4,.8))
                        t.rod(bark,q,tip,.011,.002,4)
                        for h in range(11):
                            o=q.lerp(tip,.37+.062*h)
                            v=vec(a+2.39996*h,u(.091,.195),u(-.083,.088))
                            w=Vector((-v.y,v.x,.045))*.41
                            t.add(extra.choice(pal[2:]),[o,o+v*.46-w,o+v,o+v*.43+w],[(0,1,2),(0,2,3)])
                else:
                    t.ball(pick(pal[1:4]),*q,1.52,1.45,1.38,6)
                    spray(t,q,(2.04,1.98,1.78),pal,64,far=True)
        return t.done('远景 · 成荫' if far else '悬铃木 · 冠与枝',link=False)
    hero=[treemesh(k) for k in [0,1,2,0,3]]
    distant=[treemesh(k,True) for k in [0,1,1,2,3]]
    def fan(t,center,axis,pal,count,w):
        top=Vector((0,0,1))
        for j in range(count):
            p=center+axis*(j/count)
            a=j*2.4+u(-.3,.3)
            v=vec(a,u(.045,.094)*w,u(-.026,.095)*w)
            e=v.cross(top)*u(.18,.39)
            t.add(extra.choice(pal),[p,p+v*.36+e,p+v+top*.01,p+v*.48-e+top*.009],[(0,1,2),(0,2,3)])
    def cedar_mesh():
        t=Batch()
        t.rod(bark,(0,0,-.13),(0,0,10.95),.204,.016,11)
        for j in range(96):
            a=j*2.39996+u(-.15,.15)
            z=1.72+.095*j
            r=(11.32-z)**.76*u(.41,.67)
            root=Vector((0,0,z))
            mid=root+vec(a,.62*r,-r*.18)
            end=root+vec(a,r,u(-.19,.16)*r)
            t.rod(bark,root,mid,.03,.018,5);t.rod(bark,mid,end,.018,.005,5)
            for i in range(14):
                s=1 if i%2 else -1
                p=root.lerp(mid,.19+.103*i) if i<8 else mid.lerp(end,.125*(i-7))
                v=vec(a+s*u(.69,1.18),min(.76,r*u(.28,.56)),u(.06,.235))
                t.rod(leaves[2][0],p,p+v,.012,.003,3)
                fan(t,p,v,leaves[2][:4] if i<9 else leaves[2][1:5],10,1.91)
        return t.done('校门西 · 雪松',link=False)
    cedar=cedar_mesh()
    def bushmesh(i):
        t=Batch()
        # Rounded clipped surface over a dark, irregular heart. Pine pads flatter than privet.
        pal=leaves[i];z0=.262 if i!=2 else .19
        if i!=2:t.rod(bark,(0,0,0),(0,0,.39),.076,.038,6)
        t.ball(pal[0],0,0,z0*1.61,.762,.763,z0*1.24,14)
        for j in range(355):
            a=j*2.39996;v=u(-.57,1.)
            r=(1-v*v)**(.44 if i==2 else .337)*u(.79,.941)
            p=vec(a,r,z0*(1.42+1.54*v)+u(-.042,.04))
            if j%6==0:t.rod(bark,(0,0,z0),p,.016,.004,4)
            fan(t,p,vec(a,.067,.081),pal[1:5] if v>.53 else pal[:4],9,.95)
        return t.done('造型松 · 灌木',link=False)
    shrub=[bushmesh(i) for i in (0,1,2)]
    # 877 and 891 show low rectangular stone beds on either side of the steps.
    bed_rng=random.Random(891)
    for s in (-1,1):
        t=Batch();x=s*12.97
        t.box(cement,x,82.22,.345,6.64,2.18,.71)
        t.box(basalt,x,82.22,.096,6.78,2.31,.192)
        t.box(edge,x,82.22,.741,6.79,2.3,.099)
        t.box(bark,x,82.22,.806,6.41,1.89,.079)
        for j in range(7):t.box(basalt,x+(j-3)*.899,81.125,.428,.011,.023,.51)
        t.done('门廊 · 石质花池',.019)
        for j in range(-4,5):
            for y in (81.77,82.55):
                h=bed_rng.uniform(.68,1.03)
                instance(shrub[1 if abs(j)%3 else 0],x+j*.68,y,.787,(.63,.64,h),bed_rng.random()*tau)
    def bush(x,y,sx,sy,sz,i):return instance(shrub[i],x,y,.13,(sx*u(.94,1.06),sy*u(.94,1.06),sz*u(.95,1.05)),u(0,tau))
    # Compact sectors on the circular hedges give a continuous pruned edge in the aerial view.
    def hedge_sector():
        t=Batch()
        for j in range(321):
            a=u(0,tau/24)
            if j<152:
                r=u(2.35,3.5);z=u(.90,1.015)
            else:
                r=u(3.47,3.56);z=u(.2,.92)
            p=vec(a,r,z+.03*sin(13*a))
            fan(t,p,vec(a,.066,.075),leaves[1][1:5] if z>.91 else leaves[1][:4],7,1.1)
        return t.done('圆坛 · 修剪绿篱',link=False)
    sectors=[hedge_sector() for _ in range(3)]
    hedge_core=mat('绿篱 · 密叶暗部','26391c',.79,0,.028,13,.58)
    # Photo 891: drooping, umbrella-shaped crowns with a clear band of daylight
    # beneath them. A whitewashed slender stem supports the arching laterals.
    def umbrella(side):
        r=random.Random(891+side)
        v=r.uniform
        t=Batch()
        origin=Vector((side*9.39,25,.012))
        stem=origin+Vector((.043*side,-.02,.56))
        branch=stem+Vector((.05,.023,.422))
        crown=branch+Vector((.17 if side<0 else -.049,.048,.793))
        t.rod(bark2,origin,stem,.074,.054,10)
        t.rod(bark,stem,branch,.054,.044,10)
        t.rod(bark,branch,crown,.047,.023,9)
        for j in range(6):
            a=j*tau/6
            t.rod(bark2,origin+vec(a,.049,.14),origin+vec(a,.142,-.014),.029,.012,6)
        rx,ry=1.41,1.29
        # Shape the interior with a shaded inner shell, then break its contour
        # with leaf-bearing twigs. The skirt ends at about 0.7 m above paving.
        def arch(a,h):
            f=sin(h)*(1+.038*sin(5*a+.24)+.017*sin(9*a+1.17))
            return crown+Vector((rx*f*cos(a),ry*f*sin(a),
                1.06*(cos(h)-1)+.042*sin(7*a)*f+.026*sin(11*a)*f))
        shell=[arch(i*tau/48,.014+j*.165)+vec(i*tau/48,-.066*j/8,-.047)
               for j in range(9) for i in range(48)]
        t.add(leaves[2][0],shell,[(j*48+i,(j+1)*48+i,(j+1)*48+(i+1)%48,j*48+(i+1)%48)
                              for j in range(8) for i in range(48)],True)
        for j in range(12):
            a=j*tau/12+v(-.05,.05)
            mid=branch+vec(a,.428,v(.34,.499))
            end=arch(a,.94)+vec(a,-.15,-.15)
            t.rod(bark,branch,mid,.032,.023,7)
            t.rod(bark,mid,end,.024,.014,6)
            for sign in (-1,1):
                t.rod(bark,end,arch(a+sign*.111,1.46)+vec(a,-.13,-.019),.014,.006,5)
        for i in range(247):
            a=i*2.39996+v(-.024,.024)
            drape=v(1.395,1.611)
            p=arch(a,1.07)+vec(a,-.028,-.074)
            for j in range(1,5):
                q=arch(a+.022*sin(i+j*.9),1.07+(drape-1.07)*j/4)
                t.rod(bark,p,q,.0038,.0023,3)
                p=q
            # Shrub foliage lies in small paired leaflets along the drooping ribs.
            for k in range(19):
                h=drape*math.acos(1-r.random())/(pi/2)
                az=a+v(-.045,.045)
                c=arch(az,h)+vec(az,v(-.043,.056),v(-.025,.069))
                for sign in (-1,1):
                    d=vec(az+sign*v(.62,1.26),v(.057,.105),v(-.13,-.042)*sin(h)+v(-.016,.046))
                    w=vec(az+sign*.87+pi*.5,v(.018,.031),v(-.009,.008))
                    tip=c+d-Vector((0,0,.018))
                    m=r.choice(leaves[1][1:5] if h<.75 else leaves[1][:4])
                    t.add(m,[c,c+d*.43-w,c+d*.74-w*.78,tip,c+d*.73+w*.68,c+d*.43+w],
                          [(0,1,2,3),(0,3,4,5)])
        t.done('广场前缘 · '+('西' if side<0 else '东')+'侧垂枝小乔木')
    for s in [-1,1]:
        for j in range(24):
            a=j*tau/24
            instance(extra.choice(sectors),s*17.7,64.3,0,(1,1,u(.963,1.032)),a)
        t=Batch();t.rod(hedge_core,(s*17.7,64.3,.15),(s*17.7,64.3,.932),3.49,3.44,n=82,smooth=False)
        for j in range(5):
            x,y=s*17.7+1.78*cos(j*tau/5),64.3+1.78*sin(j*tau/5)
            bush(x,y,1.21,1.21,.82,2).location.z=.92
        t.done('圆坛 · 修剪绿篱')
        bush(s*17.7,64.3,1.72,1.72,1.1,1).location.z=.87
        umbrella(s)
        for y,x in [(53.25,s*10.48)]+([(45,6.32)] if s>0 else []):
            t=Batch()
            lower=Vector((x,y,.13));knee=lower+vec(x,.095,.33)
            neck=knee+vec(x+2.3,.169,.556)
            t.rod(bark,lower,knee,.167,.138,10);t.rod(bark,knee,neck,.145,.078,8)
            for j in range(15):
                p=knee.lerp(neck,j/15)
                d=2.4*j+x
                h=u(.32,.47) if j<9 else u(.58,.79)
                end=p+vec(d,u(1.35,2.12) if j<9 else u(.32,1.12),h)
                turn=p.lerp(end,.45)+vec(d+.9,u(-.18,.18),u(.04,.21))
                t.rod(bark,p,turn,.069,.049,7);t.rod(bark,turn,end,.051,.023,6)
                bush(end.x,end.y,1.02,.78,.82,2).location.z=end.z-.05
            t.done('松干')
        for x,y in [(34,5.2),(42,5.8),(52,5.2),(18,2.54),(47,48),(61,49),(73,48),(88,48)]:
            if s==-1 and x in (34,42):
                instance(cedar,x*s,3.5,-.015,U(.88,1.08),U(0,tau))
            else:instance(pick(hero[:4]),37.6 if s*x==34 else x*s,y,-.1,U(.87,1.14),U(0,tau))
        for x in [17,33,46,55,68,79,88]:
            instance(pick(hero[:4]),36.9 if s*x==33 else s*x,-4.87,-.11,(.99,.89,1.27),U(0,tau))
    for y in [28,33,38,43,48]:
        instance(pick(hero[:4]),44+U(-1,1),y,-.035,U(.88,1.28),U(0,tau))
    for j,y in enumerate([29,41]):
        instance(hero[j],-25.81,y,-.08,(.61,.6,.81),1.353+j*.76)
    # Photo 875. Whitewashed trunks rise in two sawtooth-edged tree pits beside the pergola.
    group('05  园林 / 树池、草叶与花下落英')
    soil=mat('树池 · 棕灰腐殖土','564335',.8,0,.017,12,.52)
    chips=[mat('树池 · 碎砾 %d'%i,c,.7) for i,c in enumerate(('8e7960','6d5641','645340','43382b'))]
    stones=[mat('树池 · 石制花边 %d'%i,c,.74,0,.005,13,.21) for i,c in enumerate(('b6a994','b3a08c','bcaf9c'))]
    box=Batch()
    for s in (-1,1):
        x=s*9.39
        box.box(soil,x,25,.009,1.178,1.178,.018)
        for side in (-1,1):
            box.box(basalt,x+.61*side,25,.01,.044,1.264,.026)
            box.box(basalt,x,25+.61*side,.01,1.176,.044,.026)
    for y in [29.,41.]:
        x=-25.81
        box.box(soil,x,y,.006,1.29,1.29,.027)
        for k in range(4):
            a=k*pi*.5
            outward=vec(a,1,0)
            along=vec(a+pi*.5,1,0)
            q=Vector((x,y,0))+outward*.652
            for n in range(10):
                p=q+along*(n-4.5)*.13
                h=u(.095,.109)
                verts=[p+outward*r+along*m+Vector((0,0,z)) for r in (-.044,.044)
                       for m,z in [(-.063,-.01),(.063,-.01),(.063,.033),(0,h),(-.063,.033)]]
                box.add(extra.choice(stones),verts,[(0,4,3,2,1),(5,6,7,8,9)]+[(i,(i+1)%5,5+(i+1)%5,i+5) for i in range(5)])
        for k in range(211):
            x1=x+u(-.595,.595);y1=y+u(-.59,.59)
            r=u(.005,.031)
            box.ball(extra.choice(chips),x1,y1,.018,r,.7*r,.38*r,n=4)
    box.done('廊前 · 锯齿石沿及碎砾')
    turf=[fresh('麦冬 · 青叶 %d'%i,c,.16) for i,c in enumerate(('284027','3a542f','486732','6c843c','829549','af9b51'))]
    # Strips sharing one curved spine with a thin pointed tip, in linked tufts.
    def tuft(k):
        t=Batch()
        for j in range(41):
            center=vec(2.39996*j,.182*extra.random()**.48,-.002)
            for n in range(extra.randint(4,11)):
                a=n*2.39996+j+u(-.36,.36)
                axis=vec(a,1,0)
                h=u(.049,.143)*(.81+.19*k)
                side=vec(a+pi*.5,u(.0021,.0061),0)
                p=center+axis*u(0,.022)
                v=p+axis*h*u(.09,.21)+Vector((0,0,h*.55))
                end=p+axis*h*u(.38,.91)+Vector((.014,-.005,h*u(.59,1.07)))
                shade=extra.choice(turf if n==0 else turf[:5])
                t.add(shade,(p-side,p+side,v+side*.72,v-side*.71,end),[(0,1,2,3),(3,2,4)],True)
        return t.done('草叶 · 麦冬丛',link=False)
    tufts=[tuft(i%3) for i in range(6)]
    def sprig(x,y,z,r):
        instance(extra.choice(tufts),x,y,z,(r,r,r*u(.59,1.39)),u(0,tau))
    # Plant only inside the concentric stone curbs in garden.py.
    for s in (-1,1):
        for j in range(11):
            sprig(s*9.39+u(-.45,.45),25+u(-.45,.45),.018,u(.26,.48))
    for x,y,R in [(s*x,y,R) for s in (-1,1) for x,y,R in [(17.7,64.3,3.86),(10.48,53.25,1.93)]]+[(6.32,45,1.81)]:
        count=round(tau*(R-.31)/.19)
        for j in range(count):
            a=j*tau/count
            if sin(a*5+x)+u(-1,1)<-.98:continue
            scale=u(.46,.87) if R<3 else u(.34,.61)
            r=R-.19-scale*.24-u(.02,.11)
            sprig(x+cos(a)*r,y+sin(a)*r,.116,scale)
        if R<3:
            for j in range(21):
                a=u(0,tau);r=u(.14,R-.58)
                sprig(x+cos(a)*r,y+sin(a)*r,.116,u(.53,1.09))
    for y in (29.,41.):
        for j in range(8):
            sprig(-25.81+u(-.472,.472),y+u(-.45,.45),.020,u(.257,.507))
    # Patches, bare ground and tapering blades under the iron fence.
    for sign in (-1,1):
        for k in range(381):
            x=u(34.82 if sign==1 else 29.45,77.6)
            y=u(.91,4.27)
            if sin(.86*x+1.2*y)+cos(2.74*y)+u(-.56,1.21)<-.34:continue
            sprig(x*sign,y,.125,u(.68,1.39))
    # Edge of the arbor. Loose terminal shoots and small clusters of unfurling bells.
    flower=[fresh('凌霄 · 新蕾 %d'%i,c,.165) for i,c in enumerate(('b94931','c86239','de6d47','ee8850','e4a65a'))]
    vines=Batch()
    for k in range(39):
        y=u(22.08,47.88);z=u(2.93,3.85);x=u(-28.47,-28.11)
        side=extra.choice((-1,1));length=u(.44,1.18)
        fall=u(.1,.89);wave=u(.064,.396)
        p=Vector((x,y,z))
        for j in range(1,11):
            s=j/10
            v=Vector((x+.498*s,y+side*length*s,z+wave*sin(3.37*s)-fall*s*s))
            vines.rod(leaves[1][2],p,v,.0065-.0038*s,.0052-.0033*s,4)
            if j<9:
                for sign in [-1,1]:
                    d=vec(side*u(-.37,.37)+(pi if sign<0 else 0),u(.101,.193),u(-.066,.053))
                    fan(vines,p,d,leaves[1][1:5],5,.78)
            p=v
        if extra.random()<.58:
            for b in range(extra.randint(2,5)):
                axis=vec(u(-1.14,1.14),u(.34,.91),u(-.97,-.21)).normalized()
                side=axis.orthogonal().normalized();up=axis.cross(side)
                stem=p+axis*u(.019,.049)
                vines.rod(leaves[1][3],p,stem,.002,n=4)
                vs=[]
                for depth,width in [(0,.005),(.038,.012),(.052,.022)]:
                    for i in range(15):
                        a=tau*i/15
                        vs.append(stem+axis*(depth+width*.16*cos(a*5))+(side*cos(a)+up*sin(a))*width*(1+.14*cos(a*5)))
                vines.add(extra.choice(flower[1:4]),vs,[(j+i,j+(i+1)%15,j+15+(i+1)%15,j+15+i) for j in (0,15) for i in range(15)],True)
                vines.rod(flower[4],stem,stem+axis*.05,.002,n=4)
    vines.done('凌霄 · 新梢与半开的花蕾')
    # A few sweeps of leaf litter catch along the west threshold and round planters.
    fallen=[mat('雨后 · 落叶 %d'%i,c,.43) for i,c in enumerate(('735031','826338','a77b3e','595130','684431','9a6831','b09150'))]
    litter=Batch()
    def fallen_leaf(x,y,z,L,flowerhead=False):
        a=u(0,tau)
        p=Vector((x,y,z+.0017))
        e=vec(a,L,0);w=vec(a+pi*.5,L*u(.28,.53),0);v=Vector((0,0,L*u(.09,.29)))
        m=extra.choice(flower[:3] if flowerhead else fallen)
        litter.add(m,[p,p+e*.27-w+v*.58,p+e*.68-w*.72,p+e+v,p+e*.7+w*.9+v*.31,p+e*.3+w*.83+v*.21,p+e*.485+v],
                  [(k,(k+1)%6,6) for k in range(6)],True)
        if L>.059:litter.rod(fallen[3],p-e*.21,p+e*.485+v,.00087,.00041,3)
    for j in range(432):
        x=-28.30+min(1.5,extra.expovariate(3.67))
        y=u(22,48)
        if sin(y*2.4)+u(-1,1)<-.88:continue
        fallen_leaf(x,y,.001,u(.021,.093),extra.random()<.18)
    for j in range(83):
        y=extra.choice([29,41])+u(-.558,.558)
        fallen_leaf(-25.81+u(-.552,.552),y,.02,u(.028,.079))
    for x,y,r in [(s*x,y,r) for s in (-1,1) for x,y,r in [(17.7,64.3,3.86),(10.48,53.25,1.93),(9.39,25,.83)]]+[(6.32,45,1.81)]:
        for j in range(32):
            a=u(0,tau);R=r+.08+min(2.1,extra.expovariate(2.7))
            fallen_leaf(x+R*cos(a),y+R*sin(a),0,u(.029,.082))
    litter.done('风扫落叶 · 廊下及花坛边缘')
    group('06  林带 / 城市绿化')
    def tree(x,y,sc=1,can=False):
        scale=sc*U(.75,1.24);src=hero if can else distant
        instance(pick(src if rand()<.15 else src[:4]),x+U(-1.25,1.25),y+U(-1.25,1.25),-.17,(scale,scale,scale*U(.96,1.27)),U(0,tau))
    for x in range(-335,454,8):
        if abs(x)>17:
            if abs(x)>95:tree(x,-4.5,1.13)
            if abs(x)>37:tree(x,-21.98 if 35<x<113 else -23.31,.84 if 35<x<113 else 1.21,abs(x)<100)
            if abs(x)>88:tree(x,3)
        if abs(x-221)>24:tree(x,222,1.12)
    for y in range(-233,224,8):
        for x in [-222,-200,332,354,-103]:
            tree(x,y,U(.96,1.38))
        if y>0:tree(281,y,1.04,y<50)
        if y<-23:
            for x in (-108,-3,127):tree(-17 if x==-3 and -193<y<-128 else x,y,1, x<10 and x>-60 or (x==127 and y%24==7))
    for y in (35,71,106,142,178):
        for x in range(103,151,8):tree(x,y,.81)
    for x in range(165,281,7):tree(x,207,1.1,True)
    for y in (6,15,23,29,35,187,196):tree(158,y,.91)
    for i in range(78):tree(U(245,322),U(205,260),U(.81,1.27))
    for i in range(80):
        x=U(-197,190)
        tree(x,U(225,256) if x>40 else U(259,277))
    for x in range(-350,451,6):
        if abs(x+210)<14 or abs(x-344)<14:continue
        a=[(-385,318,402),(-326,313,370),(-210,317,370),(-100,333,371),(-30,326,371),(25,292,371),(80,270,329),(130,266,324),(180,272,335),(225,306,376),(300,374,416),(348,407,451),(415,445,485),(530,520,595)]
        lo=np.interp(x,[p[0] for p in a],[p[1] for p in a]);hi=np.interp(x,[p[0] for p in a],[p[2] for p in a])
        for j in (8,18,26):
            tree(x,lo-j)
            if not -90<x<50:tree(x,hi+j)
    for y in (119,130,174,205):
        for x in range(-87,43,8):
            if rand()<.76:tree(x,y,.84)
    for y in range(10,120,8):
        if 42<y<55 or 81<y<110:tree(92,y,.88)
        if 18<y<90:tree(-98,y,.95)
    for x in [-178,-141,378,423]:
        for y in range(-205,215,10):tree(x,y,1.2)
    for i in range(430):
        x=U(-620,665);y=U(465,775)
        tree(x,y,1.31)
planting()
