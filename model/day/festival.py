"""Four night-only lanterns on the cable between the existing gate posts."""
def make_gate_lanterns():
    import random, math
    from math import sin, cos, tau, pi
    rng=random.Random(871)
    lanterns=group("夜景  |  校门 · 四盏灯笼")
    def night(ob):
        for frame,hidden in [(1,True),(1008,True),(1009,False),(1104,False),(1105,True)]:
            ob.hide_viewport=hidden
            ob.hide_render=hidden
            ob.keyframe_insert(data_path="hide_viewport",frame=frame)
            ob.keyframe_insert(data_path="hide_render",frame=frame)
        ob.hide_viewport=ob.hide_render=not (1009<=bpy.context.scene.frame_current<=1104)
        return ob
    def glowing(name,body,light,power,metal=0.):
        m=mat("灯笼 · "+name,body,.43,metal)
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs['Emission Color'].default_value=rgb(light)
        p.inputs['Emission Strength'].default_value=power
        return m

    cable=mat("灯笼 · 电缆","362B2A",.56)
    brass=glowing("鎏金铜饰","CD8C35","FFB047",.36,.67)
    bands=glowing("金丝","EEB464","FFBF56",.83,.28)
    rib=glowing("朱红骨线","9B1212","D90B09",1.03)
    print_ink=glowing("福纹","810F09","E42A08",.47,.08)
    yarn=[glowing("穗丝 %02d"%i,"D79225",c,w,.11) for i,(c,w) in enumerate(
            [("FF8B17",.51),("FFA832",.73),("FFBF45",.89),("E2700A",.39)])]
    silk=glowing("红绢 · 内透","B41D17","FF2811",1.)
    tree=silk.node_tree
    p=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    layer=tree.nodes.new("ShaderNodeLayerWeight"); layer.location=(-630,190)
    ramp=tree.nodes.new("ShaderNodeValToRGB"); ramp.location=(-410,182)
    ramp.color_ramp.interpolation='EASE'
    for j,(position,color) in enumerate([(0.,(5.1,.47,.17,1.)),(.055,(3.9,.15,.065,1.)),
            (.31,(2.28,.033,.018,1.)),(1.,(.96,.012,.008,1.))]):
        if j==0: point=ramp.color_ramp.elements[0]
        elif j==3: point=ramp.color_ramp.elements[-1]
        else: point=ramp.color_ramp.elements.new(position)
        point.position=position; point.color=color
    tree.links.new(layer.outputs['Facing'],ramp.inputs[0])
    tree.links.new(ramp.outputs['Color'],p.inputs['Emission Color'])
    def height(x): return 4.47-.206*(1-(x/6.85)**2)
    b=Batch()
    for i in range(64):
        a=-6.85+i*13.7/64; d=a+13.7/64
        b.rod(cable,(a,0,height(a)),(d,0,height(d)),.009,n=6)
    night(b.done("灯笼 · 横跨悬索"))
    for index,x in enumerate((-3.61,-1.135,1.135,3.61)):
        z=height(x)-.446
        b=Batch()
        b.rod(cable,(x,0,z+.325),(x,0,height(x)+.012),.012,n=8)
        b.ball(brass,x,0,z+.392,.031,n=12)
        def surface(angle,h,add=0):
            r=.464*max(.0001,1-(h/.321)**2)**.422
            r*=1-.008*cos(24*angle)
            return (x+(r+add)*sin(angle),-(r+add)*cos(angle),z+h)
        # A scalloped oval paper shell with narrow seams and gilded hoops.
        M=120
        strip=[-.309+.618*i/32 for i in range(33)]
        b.add(silk,[surface(j*tau/M,h) for h in strip for j in range(M)],
              [(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j)
               for i in range(32) for j in range(M)],True)
        for k in range(24):
            a=tau*k/24
            for h1,h2 in zip(strip,strip[1:]):
                b.rod(rib,surface(a,h1,.001),surface(a,h2,.001),.00265,n=4)
        for sign in (-1,1):
            for h,w in ((.278,.0048),(.295,.0085)):
                vs=[surface(j*tau/M,h*sign+offset,.004) for j in range(M) for offset in (-w,w)]
                b.add(bands,vs,[(2*j,2*((j+1)%M),2*((j+1)%M)+1,2*j+1) for j in range(M)],True)
            for h0,h1,r,m in [(.303,.356,.139,brass),(.305,.319,.159,bands),(.349,.365,.148,bands)]:
                b.rod(m,(x,0,z+sign*h0),(x,0,z+sign*h1),r,n=40)
        # Draw the blessing on the curved red silk, gently rotated per lantern.
        twist=(.05,-.18,.24,-.23)[index]
        strokes=[[(1,0),(2,1)],[(0,2.5),(2.8,2.5),(-.3,6.4)],[(1.55,4.55),(1.55,10)],
                 [(1.7,4.75),(3,6.1)],[(3.9,.9),(9.8,.9)],[(4.6,2.25),(9.05,2.25),(9.05,4.4),(4.6,4.4),(4.6,2.25)],
                 [(3.94,5.8),(9.85,5.8),(9.85,9.75),(3.94,9.75),(3.94,5.8)],[(4,7.7),(9.8,7.7)],[(6.86,5.8),(6.86,9.75)]]
        for side in [0,pi]:
            for path in strokes:
                for (a,h),(c,g) in zip(path,path[1:]):
                    count=max(2,int(math.hypot(c-a,g-h)*1.9))
                    def point(t):
                        return surface(twist+side+(a+(c-a)*t-5)*.075,(5-h-(g-h)*t)*.032,.009)
                    for t in range(count):
                        b.rod(print_ink,point(t/count),point((t+1)/count),.0125,n=5)
        # Individual tassel filaments flare slightly and lean with the same wind.
        for j in range(76):
            angle=j*2.39996
            r=.127*math.sqrt((j+.5)/76)
            dx=r*cos(angle); dy=r*sin(angle)
            length=.339+rng.uniform(-.014,.014)
            b.rod(rng.choice(yarn),(x+dx,dy,z-.357),
                  (x+dx*1.22+.026,dy*1.22-.012,z-.357-length),.014,.0095,n=5)
        night(b.done("灯笼 · 福字红绢与金穗 %02d"%(index+1)))
        if index in (1,2):
            data=bpy.data.lights.new("灯笼 · 柔和散射 %d"%index,"POINT")
            data.energy=16.
            data.color=(1.,.184,.058)
            data.shadow_soft_size=.46
            ob=bpy.data.objects.new(data.name,data)
            lanterns.objects.link(ob)
            ob.location=(x,-.27,z-.55)
            night(ob)

make_gate_lanterns()
