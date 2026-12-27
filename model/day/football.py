"""Close-up on the south pitch, looking east past the halfway line."""
def pitch_closeup():
    from math import pi, tau, sin, cos, sqrt, atan2, exp
    from itertools import combinations
    from mathutils import Vector, Matrix
    import random
    rng=random.Random(863)
    U=rng.uniform
    group("南区 · 中线边的旧足球")
    center=(92.,-130.26,.134)

    def leather(name,code,scuff):
        m=mat("旧球 · "+name,code,.61,0,.00036,1450.,.29)
        tree=m.node_tree
        p=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        uv=next(n for n in tree.nodes if n.type=='TEX_COORD')
        color=next(n for n in tree.nodes if n.type=='VALTORGB')
        new=tree.nodes.new; link=tree.links.new
        n=new("ShaderNodeTexNoise")
        n.location=(-800,670)
        n.inputs["Scale"].default_value=57.
        n.inputs["Detail"].default_value=5.6
        n.inputs["Roughness"].default_value=.766
        link(uv.outputs["Object"],n.inputs["Vector"])
        q=new("ShaderNodeValToRGB")
        q.location=(-565,680)
        q.color_ramp.elements[0].position=.537
        q.color_ramp.elements[1].position=.686
        link(n.outputs['Fac'],q.inputs[0])
        mix=new("ShaderNodeMixRGB")
        mix.location=(-261,540)
        mix.inputs[2].default_value=rgb(scuff)
        link(q.outputs[0],mix.inputs[0])
        link(color.outputs[0],mix.inputs[1])
        link(mix.outputs[0],p.inputs["Base Color"])
        return m
    colors=[leather("橘色皮革 "+str(i+1),c,"D7B78C") for i,c in
            enumerate(("D77036","D97741","CA612D","E18B4D"))]
    navy=leather("靛蓝滚边","20334E","998B75")
    indigo=leather("深色印花","385779","B29C81")
    pale=leather("奶白饰线","E7CDA3","AF926E")
    rubber=mat("旧球 · 球缝阴影","1B1716",.88)
    thread=mat("旧球 · 旧线迹","AA8258",.83)
    valve=mat("旧球 · 充气阀","302F2B",.71,0,.00012,1300,.28)
    scratch=mat("旧球 · 擦痕","D6B892",.82)

    # The 32 panels are derived by truncating an icosahedron. Their individual
    # seams turn back under the cover, showing the rubber liner in the gaps.
    phi=(1+sqrt(5))*.5
    axis=Matrix.Rotation(.261,3,"X") @ Matrix.Rotation(.207,3,"Z") @ Matrix.Rotation(-.236,3,"Y")
    points=[]
    for i in (-1,1):
        for j in (-1,1):
            for v in ((0,i,j*phi),(i,j*phi,0),(j*phi,0,i)):
                points.append(axis@Vector(v))
    near=[[j for j,t in enumerate(points) if 1.99<(t-p).length<2.01] for p in points]
    def cut(i,j): return points[i].lerp(points[j],1/3).normalized()
    panels=[[cut(i,j) for j in near[i]] for i in range(12)]
    for i,j,k in combinations(range(12),3):
        if j in near[i] and k in near[i] and k in near[j]:
            panels.append([cut(a,b) for a,b in ((i,j),(j,i),(j,k),(k,j),(k,i),(i,k))])
    assert len(panels)==32
    b=Batch()
    b.ball(rubber,0,0,0,.10897,n=80)
    directions=[]
    for idx,panel in enumerate(panels):
        face=sum(panel,Vector((0.,0.,0.))).normalized()
        directions.append(face)
        u=face.orthogonal().normalized()
        v=face.cross(u)
        panel.sort(key=lambda p:atan2(p.dot(v),p.dot(u)))
        count=len(panel)
        outline=[panel[j].lerp(panel[(j+1)%count],k/9) for j in range(count) for k in range(9)]
        N=len(outline)
        orange=rng.choice(colors)
        def shell(a,rad): return [face.lerp(w,a).normalized()*rad for w in outline]
        # Pigmented bands sit flush with each curved face, and bend into the seam.
        rings=[(.001,.11117,orange),(.20,.11115,orange),(.464,.11111,orange),
               (.55,.11110,orange),(.581,.11109,pale),(.665,.11107,orange),
               (.72,.11105,orange if count==6 else indigo),(.76,.11103,pale),
               (.864,.11100,navy),(.891,.11097,indigo),(.918,.11091,navy),
               (.943,.11077,orange),(.963,.11044,orange),(.977,.10978,navy),(.981,.1086,rubber)]
        prev=None
        for step,(a,r,m) in enumerate(rings):
            ring=shell(a,r)
            if prev is None: b.face(orange,*ring)
            else:
                for j in range(N):
                    k=(j+1)%N
                    mm=m
                    if step==4 and j%9 in (3,4,5): mm=orange
                    if step==8 and j%9 in (0,8): mm=indigo
                    b.add(mm,[prev[j],ring[j],ring[k],prev[k]],[(0,1,2,3)],True)
            prev=ring
        for j in range(count):
            left,right=panel[j],panel[(j+1)%count]
            for k in range(8):
                if rng.random()<.11: continue
                def seam(t): return face.lerp(left.lerp(right,t),.952).normalized()*.110714
                b.rod(thread,seam((k+.22)/8),seam((k+.74)/8),.000137,n=4)
    # A short circular valve with a recessed pinhole, on a camera-facing panel.
    d=max(directions,key=lambda p:p.dot(Vector((-.981,.247,.245))))
    e=d.orthogonal().normalized(); f=d.cross(e)
    b.rod(valve,d*.11094,d*.11169,.00367,.00337,n=32)
    b.rod(rubber,d*.11169,d*.11172,.00091,n=20)
    for j in range(32):
        def rim(i): return d*.11152+(e*cos(i*tau/32)+f*sin(i*tau/32))*.00282
        b.rod(rubber,rim(j),rim(j+1),.00024,n=5)
    # Fine, discontinuous abrasions across the printed hide.
    for j in range(137):
        n=Vector((U(-1,1),U(-1,1),U(-1,1))).normalized()
        a=n.orthogonal().normalized()
        v=n.cross(a)
        angle=U(0,tau)
        tang=a*cos(angle)+v*sin(angle)
        cross=n.cross(tang)
        w=U(.00008,.00038); length=U(.0004,.005)
        b.face(scratch,n*.11122-cross*w,n*.11122+tang*length,n*.11122+cross*w)
    ob=b.done("01  |  橘蓝足球 · 32 片皮革与气嘴")
    ob.location=center
    # Weld same-position panel vertices so curvature stays smooth through stripes.
    import bmesh
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    ob["直径"]="22.2 cm"

    blades=[mat("草丝 · "+str(i+1),code,.84) for i,code in
            enumerate(("678536","526B2D","7F9347","617932","818A41","729043","445F2A","9CA85B"))]
    grit=[mat("草坪填充 · "+str(i+1),code,.87) for i,code in enumerate(
          ("3D3B2C","816F51","AC986A","635B40"))]
    b=Batch()
    for j in range(66000):
        x=rng.gauss(-.12,1.32)
        y=rng.gauss(0,.761)
        if not (-3<x<4 and -1.74<y<2.26) or abs(y-.26)<.072 or x*x+y*y<.001: continue
        fade=min(1.,(3+x)*2,(4-x)*2,(y+1.74)*2,(2.26-y)*2)
        wear=.61+.18*sin(x*21+sin(y*35))+.13*sin(18*y-10*x)+.11*cos(55*x+13*y)
        if rng.random()>wear*fade:
            if rng.random()<.36*fade:
                w=U(.0007,.0028)
                b.add(rng.choice(grit),[(x-w,y,.0001),(x+.4*w,y-w,.0001),(x+w,y+.77*w,.0001),
                    (x,y,w*.74)],[(0,1,3),(1,2,3),(2,0,3)])
            continue
        for k in range(rng.randint(2,4)):
            a=U(0,tau)
            u,v=cos(a),sin(a)
            w=U(.00037,.00123)
            cx=x+U(-.004,.004); cy=y+U(-.004,.004)
            h=U(.005,.018)*(.35+.75*wear)*fade
            lean=h*U(.26,1.4)
            b.add(rng.choice(blades),
                  [(cx+w*v,cy-w*u,-.0003),(cx-w*v,cy+w*u,-.0003),
                   (cx+lean*.29*u+w*v*.77,cy+lean*.29*v-w*u*.77,.62*h),
                   (cx+lean*.29*u-w*v*.77,cy+lean*.29*v+w*u*.77,.62*h),
                   (cx+lean*u,cy+lean*v,h)],[(0,1,3,2),(2,3,4)],True)
    patch=b.done("02  |  中线 · 草丝与散落胶粒")
    patch.location=(center[0],center[1],.023)

pitch_closeup()
