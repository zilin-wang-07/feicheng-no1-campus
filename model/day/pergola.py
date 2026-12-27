"""西楼前凌霄长廊，朝东。复用 base.py 的批量网格和实例。"""
def campsis_gallery():
    group('西院 · 凌霄长廊')
    rng=random.Random(78696)
    u=rng.uniform
    choose=rng.choice
    V=Vector
    X=-29.85
    Y=35.
    f=X+1.327
    wood=mat('长廊 | 朱漆','893733',.49,0,.002,6,.18)
    trim=mat('长廊 | 暗红木','622421',.46,0,.002,7,.18)
    board=mat('长廊 | 牌面','a6322c',.37,.04,.002,10,.07)
    bark=mat('长廊 | 老藤','463323',.77,0,.004,11,.32)
    gilt=mat('长廊 | 暖金字','f3d79d',.35,.18)
    leaves=[mat('凌霄 | 叶色 %02d'%j,c,.59) for j,c in enumerate(
            ['142d18','254324','325326','41652d','507a34','678839','8a9d42','a5b64f'])]
    orange=[mat('凌霄 | 花冠 %02d'%j,c,.49) for j,c in enumerate(
            ['cd3f19','e85922','f67123','ff8539','ff9844','ffbf53'])]
    for m in orange:
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value=m.diffuse_color
        p.inputs['Emission Strength'].default_value=.115
    t=Batch()
    t.box(trim,X,Y,.04,3.074,26.287,.151)
    for j in range(16):
        t.box(wood,X+(j-7.5)*.179,Y,.133,.173,26.123,.051)
    for y in range(22,49):
        t.box(trim,X,y,3.053,3.462,.128,.254)
        for j in (0,1):
            t.box(wood,X,y+.398*j,3.283,3.514,.087,.204)
    for s in (-1,1):
        x=X+s*1.327
        t.box(trim,x,Y,2.879,.254,26.515,.297)
        t.box(wood,x,Y,2.728,.292,26.54,.083)
        for j in range(11):
            y=22+2.6*j
            t.box(wood,x,y,1.46,.226,.259,2.958)
            for k in range(4):
                t.box(trim,x+.117*s,y+(k-1.5)*.063,1.476,.013,.011,2.623)
            t.box(trim,x,y,.21,.299,.315,.163)
            t.box(wood,x,y,2.687,.324,.411,.223)
            for a in (-1,1):
                t.rod(trim,(x,y,2.278),(x,y+a*.476,2.772),.077,n=5)
        for j in range(10):
            if j==3:continue
            y=23.3+2.6*j
            for k in (-1,0,1):
                t.box(wood,x+k*.129,y,.597,.118,2.601,.059)
            for k in (-.91,.91):
                t.box(trim,x,y+k,.376,.079,.079,.45)
                t.box(trim,x,y+k,.546,.403,.067,.053)
            if s<0:
                t.box(trim,x,y,1.48,.068,2.477,.914)
                t.box(wood,x+.045,y,1.48,.026,2.418,.853)
    t.done('廊架 · 朱漆立柱、横椽与长凳',.006)

    # Coupled timber lozenges with a shallow inner gold rule.
    t=Batch()
    captions=['劳模精神','载人航天精神','抗美援朝精神','劳模精神','载人航天精神']
    labels=[]
    for j in range(10):
        if j==3:continue
        y=23.3+2.6*j
        for sign in (-1,1):
            yy=y+.451*sign
            for scale,x,m in [(1.09,f+.012,trim),(.969,f+.018,gilt),(.946,f+.024,board)]:
                a=.586*scale
                b=.374*scale
                t.face(m,(x,yy-a,1.664),(x,yy,1.664-b),(x,yy+a,1.664),(x,yy,1.664+b))
            for i in (-1,1):
                for k in (-1,1):
                    t.rod(trim,(f+.054,yy+i*.594,1.664),(f+.054,yy,1.664+.386*k),.026,n=5)
            t.rod(trim,(f,yy,2.034),(f,yy,2.784),.021,n=6)
            if sign<0:
                labels.append((yy,captions[j%len(captions)]))
                t.face(gilt,(f+.035,yy-.109,1.501),(f+.035,yy-.059,1.573),
                       (f+.035,yy+.114,1.501))
            else:
                for k,n in enumerate([16,21,18,11]):
                    for r in range(n):
                        t.box(gilt,f+.031,yy+.032*(r-(n-1)/2),1.73-k*.051,.012,.022,u(.009,.025))
    t.done('廊架 · 菱形主题牌')
    if custom_font:
        font=bpy.data.fonts.load(custom_font,check_existing=True)
        for yy,line in labels:
            text=bpy.data.curves.new('铭牌 · '+line,'FONT')
            text.font=font
            text.body=line
            text.size=.118
            text.align_x='CENTER'; text.align_y='CENTER'
            text.extrude=.002
            text.resolution_u=4
            o=bpy.data.objects.new(line,text)
            col.objects.link(o)
            graph=bpy.context.evaluated_depsgraph_get()
            mesh=bpy.data.meshes.new_from_object(o.evaluated_get(graph),depsgraph=graph)
            mesh.materials.append(gilt)
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.curves.remove(text)
            name=bpy.data.objects.new(line,mesh)
            col.objects.link(name)
            name.location=(f+.043,yy,1.685)
            name.rotation_euler=(pi/2,0,pi/2)

    else:
        for yy,line in labels:
            o=use_label('铭牌 · '+line,col,[gilt],line)
            o.location=(f+.043,yy,1.685)
            o.rotation_euler=(pi/2,0,pi/2)

    # Reusable shoots with paired leaflets and a terminal leaf. Each blade
    # folds on a ridge and curves downwards to a sharp tip.
    def foliage(lit):
        t=Batch()
        for j in range(25):
            theta=j*2.39996+u(-.25,.25)
            radial=V((cos(theta),sin(theta),0))
            side=V((-sin(theta),cos(theta),0))
            rise=V((0,0,1))
            radius=u(.228,.589)
            height=u(-.287,.492)
            curl=u(.038,.254)
            def stem(a):
                return radial*a*radius+rise*(height*a+curl*sin(a*pi))
            mid=stem(.531)
            for a,b in ((V(),mid),(mid,stem(1.))):
                t.rod(leaves[1],a,b,.0046,.0027,n=3)
            shade=rng.randint(2,4) if lit else rng.randint(0,2)
            for k in range(5):
                a=.177+.19*k
                start=stem(a)
                for s in ((-1,1) if k!=4 else (0,)):
                    L=u(.094,.167)
                    d=(radial*(.47 if s else .94)+side*s*.865+rise*u(-.62,.62)).normalized()
                    cross=d.cross(rise).normalized()
                    leaf=start+d*L*.48+rise*.009
                    l=leaf+cross*L*.224
                    r=leaf-cross*L*.224
                    tip=start+d*L-rise*u(.006,.036)
                    ridge=leaf+rise*.013
                    t.add(leaves[shade+rng.randint(0,2)],(start,l,ridge,r,tip),
                          [(0,1,2),(0,2,3),(2,1,4),(2,4,3)])
        return t.done('凌霄 · 复叶枝',link=False)
    templates=[[foliage(lit) for _ in range(5)] for lit in (False,True)]
    def shoot(x,y,z,s,lit=False):
        instance(choose(templates[int(lit)]),x,y,z,s,u(0,tau),'凌霄 · 叶簇')

    def bouquet():
        t=Batch()
        for i in range(rng.randint(5,8)):
            a=i*2.4
            base=V((u(.026,.083),.107*cos(a),.088*sin(a)))
            dir=V((1.,u(-1.21,1.21),u(-1.38,.431))).normalized()
            across=dir.cross(V((0,0,1))).normalized()
            up=dir.cross(across)
            t.rod(leaves[4],(0,0,0),base,.004,n=4)
            t.rod(orange[4],base,base+dir*.055,.009,.018,n=6)
            pts=[]
            shades=choose(orange[:4])
            for h,r in [(.042,.013),(.079,.026),(.087,.049)]:
                for j in range(15):
                    a=tau*j/15
                    flare=(1+.148*sin(5*a)) if r>.03 else 1.
                    pts.append(base+dir*(h+.003*sin(5*a))+(across*cos(a)+up*sin(a))*r*flare)
            for k in range(2):
                faces=[(j,(j+1)%15,(j+1)%15+15,j+15) for j in range(15)]
                t.add(shades if k==1 else orange[3],pts[15*k:15*k+30],faces,True)
            t.rod(orange[5],base+dir*.043,base+dir*.081,.005,n=5)
        return t.done('凌霄 · 橙红花序',link=False)
    flowers=[bouquet() for j in range(8)]
    def blossom(x,y,z):
        instance(choose(flowers),x,y,z,u(.691,1.146),u(-.714,.714),'凌霄 · 花穗')

    t=Batch()
    for j in range(11):
        y=22+j*2.6
        for s in (-1,1):
            x=X+1.327*s
            for k in range(2):
                past=None
                for q in range(17):
                    a=.518*q+.91*k
                    p=V((x+.19*sin(a),y+.214*cos(a),.134+q*.208))
                    if past is not None:t.rod(bark,past,p,.039-.0014*q,n=6)
                    past=p
                    if s==1 and k==0 and (q<6 or q>10):
                        shoot(p.x,p.y,p.z,u(.39,.699))
    for j in range(55):
        y=22+.481*j
        z=3.29+.19*sin(y*1.953)+.095*sin(5.17*y)
        for i in range(7):
            x=X-1.313+.468*i
            shoot(x,y+u(-.147,.147),z+u(-.189,.262),u(.81,1.184),i>2 or rng.random()<.42)
        # Rising tips punctuate the irregular silhouette.
        if j%3==0:
            shoot(X+u(-.7,1.136),y,z+.486,.873,True)
        for k in range(2):
            droop=u(.316,1.293)
            length=rng.randint(4,7)
            s=choose([-1,1])
            x=f+.047
            p=V((x,y,z))
            for q in range(1,length+1):
                a=q/length
                v=V((x+.413*sin(2.59*a)+.178*k,y+s*a*.636+.156*sin(a*4.),z-a*droop))
                t.rod(bark,p,v,.014-.009*a,n=4)
                if q%2 or q==length:
                    shoot(v.x,v.y,v.z,u(.371,.771))
                if q==length and rng.random()<.85:
                    blossom(v.x+.154,v.y,v.z)
                p=v
        if rng.random()<.62:
            blossom(f+.646,y,z+u(-.112,.39))
    t.done('凌霄 · 缠绕木质藤蔓')

campsis_gallery()
