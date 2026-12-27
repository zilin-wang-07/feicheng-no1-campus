"""West stand from 879 and the sports-day footage. Units are metres."""
from mathutils import Matrix
def spectators():
    global group
    ctr=-130.
    def layer(n):
        global group
        group=bpy.data.collections.new(n)
        oldgroup.children.link(group)
    def casting(name,b=.013,seg=2):
        ob=flush(name)
        if ob and b:
            e=ob.modifiers.new('细部倒角','BEVEL')
            e.width=b;e.segments=seg;e.limit_method='ANGLE';e.harden_normals=True
            e.use_clamp_overlap=False
            e.angle_limit=.74
        return ob
    def colour(n,c,rough=.66,grain=2.5,spread=.17,bump=.003):
        m=material(n,c,rough,0,grain,spread)
        nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
        p=nt.nodes.get('Principled BSDF')
        co=next(o for o in nt.nodes if o.type=='TEX_COORD')
        n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=99;n.inputs['Detail'].default_value=2.5;n.location=(-625,-200)
        b=N('ShaderNodeBump');b.location=(-362,-183);b.inputs['Strength'].default_value=.44;b.inputs['Distance'].default_value=bump
        L(co.outputs['Object'],n.inputs[0]);L(n.outputs['Fac'],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
        return m
    butter=colour('蛋黄色砂浆墙','EEDA82',.74,1.07,.19)
    butteredge=colour('浅黄压顶','FCEDAC',.65,1.7,.16)
    white=colour('檐口 · 象牙白烤漆','E9E8DF',.47,1.26,.11,.001)
    rib=material('桁架 · 热镀锌角钢','B8BAB6',.4,.53,1.25,.24)
    post=material('承重柱 · 银灰漆','C8C7BF',.39,.38,2.2,.16)
    steel=material('不锈钢管','C6CACB',.246,.86,1.52,.14)
    grille=material('网眼暗部','252927',.72)
    seam=material('踏面 · 分缝','70716B',.83)
    skirting=colour('青灰釉面勒脚','656964',.52,2.7,.19)
    riser=colour('主席台 · 枣红色仿石砖','8E4847',.65,3.1,.21,.005)
    tile=[colour('劈开砖 '+str(i),cc,.57,4.2,.19,.005) for i,cc in enumerate(['924A46','994F4D','904648','97494C','8A4143'])]
    joints=material('水泥 · 砖缝','AC7D74',.7)
    steps=colour('磨砂花岗岩踏步','B5AA97',.75,4.2,.26,.009)
    edge=colour('台阶 · 露底白边','D9D6C7',.82,3.4,.31,.009)
    aisle=colour('缓步 · 本色磨石','CAC2B3',.82,6,.29,.008)
    tiers=[colour('台面漆 · '+n,c,.62,1.1,.22,.005) for c,n in [('50AFDD','天蓝'),('E29289','粉红'),('56BDAD','湖绿')]]
    door=material('储藏室大门','67282A',.64,.1,2.8,.26)
    layer('01  两翼露天梯座 · 彩色混凝土')
    prng=random.Random(4321)
    slab(19.1,ctr,-.024,14.96,115.3,concrete)
    # Eleven broad painted benches, interrupted by narrower walking steps.
    xfront=24.22;dx=.948;dz=.432;rows=11
    back=xfront-rows*dx
    for s,side in [(-1,'南'),(1,'北')]:
        y0,y1=10.65,53.85
        mid=ctr+s*(y0+y1)/2
        block((back+12.49)/2,mid,2.347,back-12.49,43.2,4.81,concrete)
        slab((back+12.49)*.5,mid,4.757,back-12.49,43.2,tiers[2])
        block(12.43,mid,2.846,.295,43.31,5.85,butter)
        block(12.43,mid,5.79,.36,43.35,.079,butteredge)
        for j in range(7):
            y=ctr+s*(10.7+j*7.18)
            block(12.588,y,5.26,.013,.022,.954,steps)
            block(12.23,y,2.82,.21,.32,5.72,butter)
        for offset in [y0-.135,y1+.135]:
            y=ctr+s*offset
            profile=[(12.28,-.04),(24.49,-.04),(24.49,.665),(13.55,5.77),(12.28,5.77)]
            pts=[(x,y+ys,z) for ys in [-.134,.134] for x,z in profile]
            mesh(pts,[(0,1,2,3,4),(9,8,7,6,5)]+[(k,k+5,(k+1)%5+5,(k+1)%5) for k in range(5)],butter)
            rod((24.5,y,.69),(13.55,y,5.80),.157,butteredge,16)
            block(12.91,y,5.793,1.33,.33,.104,butteredge)
        for j in range(rows):
            x=xfront-(j+.5)*dx;z=(j+1)*dz
            for k in range(3):
                c=tiers[k];a=y0+k*14.4
                lo=a+.66;hi=a+13.74
                ym=ctr+s*(lo+hi)*.5
                block(x,ym,(z-.06)*.5,dx,hi-lo,.06+z,c)
                for off in (3.27,6.54,9.81):
                    y=ctr+s*(lo+off)
                    block(x,y,z+.0008,.916,.018,.002,seam)
                    block(x+dx*.5+.0005,y,z-.215,.002,.017,.403,seam)
                # Small recessed drain grilles in isolated risers
                if j in (1,5,9):
                    yf=ym+(-1 if k%2 else 1)*s*2.27
                    xf=x+dx*.5
                    block(xf+.005,yf,z-.215,.015,.45,.188,grille)
                    for l in range(-5,6):
                        block(xf+.018,yf+l*.037,z-.215,.014,.013,.173,seam)
                for _ in range(9):
                    yh=prng.uniform(-6.38,6.38)+ym
                    span=prng.uniform(.035,.165)
                    # Irregular chips along the front edge
                    mesh([(x+dx*.5+.0015,yh+yy,z-v) for yy,v in ((-span*.45,.008),(0,prng.uniform(.009,.024)),(span*.55,.002))],[(0,1,2)],edge)
            for k in range(4):
                a=y0+k*14.4
                w=.66 if k in (0,3) else 1.32
                ya=ctr+s*(a+(.33 if k==0 else -.33 if k==3 else 0))
                for l in range(3):
                    h=z-dz+(l+1)*dz/3;xf=x+dx*(1-l)/3
                    block(xf,ya,(h-.06)*.5,dx/3,w,.06+h,aisle)
                    slab(xf+.112,ya,h+.002,.037,w-.052,seam)
        casting(side+'翼 · 三级通道与十一排阶面',.0065,2)
        for j in range(4):
            y=ctr+s*(y0+3+11.9*j)
            block(13.17,y,5.89,.25,.68,.71,white)
            block(13.31,y,5.906,.035,.606,.631,grille)
            for yy in (-.226,.226):
                block(13.14,y+yy,5.48,.1,.093,.39,rib)
            for iz in range(14):
                block(13.334,y,5.628+iz*.042,.013,.591,.006,dark)
        casting(side+'翼 · 后沿扬声器',.002)
    layer('02  主席台 · 台基与楼梯')
    # Podium with side doors, relief masonry and a dark tiled plinth
    block(18.33,ctr,1.226,12.06,16.94,2.55,riser)
    block(18.33,ctr,2.523,12.19,17.08,.086,steps)
    block(18.34,ctr,.236,12.15,17.025,.542,skirting)
    block(24.375,ctr,1.49,.04,16.974,1.975,joints)
    for n in range(9):
        z=.507+(n+.5)*.2191
        a=-8.488
        for k in range(35):
            b=min(8.488,a+(.32 if k==0 and n%2 else .642))
            if b-a>.014:
                block(24.4,ctr+(a+b)*.5,z,.039,b-a-.009,.211,tile[prng.randrange(len(tile))])
            if b>=8.48:break
            a=b
        for s in [-1,1]:
            block(18.31,ctr+s*8.48,z,12.12,.037,.211,tile[(n+1)%4])
    for j in range(27):block(24.418,ctr+(j-13)*.64,.26,.006,.01,.47,seam)
    block(24.418,ctr,.25,.007,17.02,.013,seam)
    block(15.25,ctr,4.325,.28,17.09,3.6,butter)
    block(15.25,ctr,6.16,.364,17.14,.082,butteredge)
    block(13.675,ctr,2.87,2.99,16.8,5.81,butter)
    # Tread/riser wall extending from central back screen to the outer terraces
    for s in [-1,1]:
        block(14.87,ctr+s*9.48,2.85,.284,2.07,5.84,butter)
        block(14.87,ctr+s*9.48,5.79,.342,2.21,.079,butteredge)
        block(13.61,ctr+s*9.53,2.855,2.65,1.965,5.832,butter)
        y=ctr+s*8.528
        block(22.25,y,1.035,1.12,.06,2.15,door)
        for x in (21.674,22.826):block(x,y,1.061,.055,.093,2.173,riser)
        block(22.25,y,2.13,1.21,.092,.06,riser)
        for x in (21.924,22.083):block(x,y+s*.064,1.043,.023,.062,.03,steel)
        rod((21.924,y+s*.096,1.043),(22.083,y+s*.096,1.043),.024,steel)
        block(23.79,y,1.746,.72,.07,.545,grille)
        for l in range(-2,3):block(23.79+l*.136,y+s*.041,1.746,.022,.046,.532,rib)
        for z in (1.45,2.04):block(23.79,y,z,.803,.144,.057,steps)
    casting('主席台 · 红砖立面、灰色墙脚与器材室',.005)
    def handrail(a,b,num,height=.975,interior=True):
        a,b=Vector(a),Vector(b)
        for k in range(num+1):
            p=a.lerp(b,k/num)
            rod(p-Vector((0,0,.07)),p+Vector((0,0,height)),.024,steel,10)
            rod(p-Vector((0,0,.004)),p+Vector((0,0,.029)),.052,steel,12)
            if k==num:continue
            if interior:
                rnum=round((a-b).length/num/.145)
                for j in range(1,rnum):
                    u=a.lerp(b,(k+j/rnum)/num)
                    rod(u+Vector((0,0,.145)),u+Vector((0,0,height)),.011,steel,8)
        for z in (.145,height):
            off=Vector((0,0,z))
            rod(a+off,b+off,.019 if z<.6 else .036,steel,14)
    handrail((24.18,ctr-8.268,2.567),(24.18,ctr+8.268,2.567),11,.918)
    for s in (-1,1):
        y=ctr+s*9.51
        def stairpiece(xa,xb,z,matl):
            block((xa+xb)/2,y,(z-.04)/2,xa-xb,1.944,z+.04,matl)
        xf=21.52
        for i in range(15):
            if i==6:
                stairpiece(xf,xf-.842,1.0264,steps)
                xf-=.842
            z=(2.566/15)*(i+1)
            stairpiece(xf,xf-.294,z,steps if i>=6 else skirting)
            block(xf-.123,y,z+.002,.29,1.963,.023,steps if i>=6 else seam)
            for off in [-.023,.003]:slab(xf+off,y,z+.014,.01,1.866,grille)
            xf-=.294
        stairpiece(xf,15.02,2.566,steps)
        handrail((24.18,ctr+s*8.268,2.567),(16.35,ctr+s*8.268,2.567),6,.918)
        for yo in [8.656,10.31]:
            yy=ctr+yo*s
            for x,z,xb,zb,n in [(21.475,.128,19.756,1.026,2),(19.756,1.026,18.914,1.026,1),(18.914,1.026,16.27,2.565,3)]:
                handrail((x,yy,z),(xb,yy,zb),n,.935,False)
        handrail((16.27,ctr+s*10.31,2.566),(15.115,ctr+s*10.31,2.566),1)
        handrail((16.27,ctr+s*10.31,2.566),(16.27,ctr+s*8.66,2.566),1)
    flush('双侧十五级分段踏步、转角与不锈钢护栏')
    # The rear screen is recessed between the side entrances.
    for s in (-1,1):
        block(15.143,ctr+s*8.595,4.112,.185,.65,3.11,butter)
        for x in (15.82,23.09):
            block(x,ctr+s*7.684,5.349,.345,.331,5.62,post)
            block(x,ctr+s*7.684,2.64,.525,.494,.139,rib)
            block(x,ctr+s*7.684,7.488,.426,.382,.774,white)
            for dx1 in (-.222,.222):
                for dy1 in (-.201,.201):
                    rod((x+dx1,ctr+s*7.684+dy1,2.706),(x+dx1,ctr+s*7.684+dy1,2.744),.023,dark,6)
        block(15.82,ctr+s*3.16,5.342,.322,.328,5.65,post)
        block(15.82,ctr+s*3.16,2.638,.446,.45,.145,rib)
        # Rear downpipe with two bends
        xx=15.572;yy=ctr+s*7.17
        rod((xx,yy,2.56),(xx,yy,7.84),.057,post,16)
        for z in (2.8,4.55,5.97):block(15.49,yy,z,.293,.161,.049,rib)
        rod((xx,yy,7.84),(14.36,yy,8.4),.057,post,16)
        # Horn cabinets with metal corner protectors
        xx=23.276;yy=ctr+s*7.69
        block(xx,yy,6.96,.254,.382,.732,seam)
        block(xx+.14,yy,6.96,.045,.343,.673,grille)
        for i in range(18): block(xx+.167,yy,6.665+i*.034,.009,.335,.005,dark)
    casting('六根承重柱 · 柱脚螺栓和扩声箱',.003)
    layer('03  主席台 · 白色独立雨棚')
    # Shallow single-slope sheet roof, raised front cornice
    def pitch(x):return 8.326+(x-14.125)*.063
    lo=14.125;hi=25.085
    def panel(x0,x1,y0,y1,dh,thick,m):
        coords=[(x,y,pitch(x)+dh+off) for off in (-thick,0.) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        mesh(coords,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    panel(lo,hi,ctr-9.09,ctr+9.09,0,.064,white)
    for i in range(92):
        y=ctr-9.02+i*.198
        panel(lo,hi,y-.014,y+.014,.049,.055,post)
        panel(lo+.1,hi-.1,y-.016,y+.014,-.061,.017,post)
    for i in range(12):
        x=lo+.463+.908*i
        block(x,ctr,pitch(x)-.144,.076,18.04,.138,post)
    for x in (15.82,23.09):
        block(x,ctr,pitch(x)-.367,.306,17.97,.379,rib)
        for h in (-.581,-.174):block(x,ctr,pitch(x)+h,.358,18.0,.054,post)
        for i in range(11):
            block(x,ctr-8.05+i*1.61,pitch(x)-.351,.316,.032,.366,post)
    for y0 in (-7.68,-3.16,3.16,7.68):
        y=ctr+y0
        panel(lo,hi,y-.063,y+.063,-.225,.085,rib)
        panel(lo,hi,y-.063,y+.063,-.659,.098,post)
        for k in range(14):
            x0=lo+(hi-lo)*k/14;x1=lo+(hi-lo)*(k+1)/14
            za,zb=(-.285,-.683) if k%2==0 else (-.683,-.285)
            rod((x0,y,pitch(x0)+za),(x1,y,pitch(x1)+zb),.0335,rib,6)
            block(x0,y,pitch(x0)-.473,.042,.075,.42,rib)
        for x in (15.82,23.09):
            if x>20 and abs(y0)<6:continue
            block(x,y,7.91,.24,.298,.814,rib)
            for d in [-1,1]:
                x1=x+d*1.029
                rod((x,y,7.345),(x1,y,pitch(x1)-.717),.047,post,8)
    for s in [-1,1]:
        for sign in [-1,1]:
            rod((15.87,ctr+s*7.63,7.674),(23,ctr+s*3.16,8.117),.016,rib) if sign==1 else rod((15.87,ctr+s*3.16,7.674),(23,ctr+s*7.63,8.117),.016,rib)
    casting('桁架 · 檩条、斜腹杆、交叉支撑及压型板',.002)
    # Shallow recessed plain white signboard without event dressing
    for x1 in (lo,hi):
        h=pitch(x1)
        block(x1,ctr,h-.474,.163,18.25,1.276,white)
        block(x1,ctr,h+.104,.295,18.413,.107,white)
        block(x1,ctr,h+.012,.207,18.31,.033,rib)
        block(x1,ctr,h-1.088,.241,18.36,.076,white)
        for j in range(-5,6):
            yp=ctr+j*1.525
            if abs(j)==5 or j%2==0:
                block(x1+.085,yp,h-.51,.01,.012,1.071,post)
            for z in (h-.966,h-.069):
                rod((x1+.081,yp,z),(x1+.093,yp,z),.012,steel,8)
    for s in [-1,1]:
        for z0,t,r,m in [(.153,.11,.148,white),(.051,.049,.107,rib),(.003,1.113,.077,white),(-1.043,.096,.098,white)]:
            panel(lo,hi,ctr+s*9.049-r,ctr+s*9.049+r,z0,t,m)
    casting('白色檐板 · 素面、折边与阴影缝',.005)
spectators()
