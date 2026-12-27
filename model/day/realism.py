def field_identification():
    group("南区 · 艺体楼标识与外部细节")
    shade=mat('艺体楼 · 浅铜字','c28b34',.322,.633,.0007,12,.073)
    if custom_font:
        t=Batch()
        for i,ch in enumerate('艺体楼'):
            letters(t,ch,0,0,9.74-1.453*i,0,1.165,1.248,shade,.118)
        ob=t.done('艺体楼 · 西山墙题字')
    else:
        ob=use_label('艺体楼 · 西山墙题字',col,[shade])
    ob.rotation_euler.z=-pi/2;ob.location=(33.196,-35.55,0)
    t=Batch()
    for x in (34.415,107.697):
        for k in range(7):
            t.box(alum,x,-36.944,.364+1.51*k,.168,.219,.057)
        t.rod(edge,(x,-37.041,.36),(x,-37.041,10.43),.069,n=10)
    for i in range(8):
        t.box(cement,38.43+i*9.31,-31.46,11.047,1.96,1.318,.08)
        for dx in [-.75,.75]:
            t.rod(alum,(38.43+dx+i*9.31,-31.46,11.07),(38.43+dx+i*9.31,-31.46,11.486),.099,n=10)
    t.done('艺体楼 · 排水、通气')
field_identification()
def fieldgrass():
    # Disjoint patches of varied spindle-shaped blades, at the central mark,
    # beside touchlines, near the track and at the goalmouths.
    group('南区 · 运动场草丝')
    rng=random.Random(911)
    U=rng.uniform
    for band,palette in enumerate([('365223','506C31','6D843F','72814D'),('718D35','98AE51','929A52','7C933C')]):
        pigments=[mat('跑道内草叶 '+c,c,.74) for c in palette]
        clusters=[]
        for idx in range(4):
            t=Batch()
            for i in range(965):
                x=U(-1,1);y=U(-1,1)
                keep=.74+.19*sin(5*x+sin(9*y))+.12*sin(16*y)
                if rng.random()>keep:continue
                a=U(0,tau)
                d=Vector((cos(a),sin(a),0));p=Vector((x,y,-.00038))
                for j in range(2):
                    width=U(.0009,.0034)
                    h=U(.006,.023)
                    r=Vector((-d.y*width,d.x*width,0))
                    m=p+d*h*.19+Vector((0,0,h*.64))
                    e=p+d*U(.003,.023)+Vector((0,0,h))
                    t.add(rng.choice(pigments),[p-r,p+r,m+r*.8,m-r*.8,e],[(0,1,2,3),(3,2,4)],True)
                    d=Vector((-d.y,d.x,0))
            clusters.append(t.done('草丝 · '+str(idx),link=False))
        # Stay off the pitch lines. Complex close views use a dedicated dense patch in football.py.
        for j in range(22):
            if j%2!=band:continue
            for xi in list(range(44,59,2))+list(range(78,100,2))+[110]:
                for off in (-1.098,1.114):
                    y=-130+(j-10.5)*4.95+off
                    if 89<=xi<=97 and abs(y+130)<2.9:continue
                    if abs(y+130)>43 and xi>77 and xi<85 and rng.random()<.68:continue
                    if xi>91 and rng.random()<.57:continue
                    instance(rng.choice(clusters),xi+U(-.088,.088),y+U(-.063,.063),.023,(U(.946,1.05),U(.99,1.23),U(.62,1.18)),rng.choice([0,pi]))
fieldgrass()
