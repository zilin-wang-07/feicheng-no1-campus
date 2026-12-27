def horizon():
    group('远景 · 山脊与城市轮廓')
    rng=random.Random(215)
    # Layered low hills beyond the town. Distance fog is composited from the depth pass.
    t=Batch()
    for j,(r0,c,h) in enumerate(((1120,'554f45',66),(1500,'616168',104),(1790,'68696d',130))):
        m=mat('远山 '+str(j+1),['505842','575f4d','5c6663'][j],.97,0,.47,.048,.81)
        vv=[];fs=[]
        for i in range(3300):
            a=i*tau/3300
            z=h-21*max(0,sin(a))+16*sin(a*13+2*j)+7*sin(a*25+j)+3*sin(a*59+j)+rng.uniform(-1.97,2.24)
            r=r0+37*sin(a*8+j)
            z=z*.87+3*sin(a*124+3*j)+1.83*sin(a*243)
            for q in range(7):
                dist=r-35*q+8*sin(23*a+q*.82)+5*sin(165*a+.7*q)+rng.uniform(-3,3)
                vv.append((dist*cos(a),dist*sin(a),z*(1-q/6)+rng.uniform(-1.1,1.12)-2))
                if q:
                    k=7*i+q-1;fs.append((k,k+1,(k+8)%23100,(k+7)%23100))
        t.add(m,vv,fs,True)
    t.done('远山 · 三层缓坡')
    t=Batch()
    for i in range(95):
        x=rng.uniform(-925,-450);y=rng.uniform(-264,616)
        w=rng.uniform(22,58);h=rng.uniform(13,54);d=rng.uniform(14,25)
        t.box(pale,x,y,h/2,w,d,h)
        for k in range(max(3,int(w/4.3))):
            xx=x-w*.45+k*w*.88/max(1,int(w/4.3)-1)
            t.box(pale,xx,y,h/2,1.027,d+.24,h)
        for k in range(4):
            t.box(pale,x,y+(k-1.5)*d*.274,h/2,w+.22,.82,h)
        for j in range(1,int(h/3.25)):
            t.box(pick(windows),x,y,j*3.25,w+.12,d+.12,1.68)
        t.box(cement,x,y,h+1,w*.7,d*.83,2.1)
    t.done('远处楼群')
    # Warm gradient and small sun disc over the HDR environment in the sunset cut.
    N=wrd.nodes.new;L=wrd.links.new
    d=N('ShaderNodeVectorMath');d.operation='DISTANCE';d.location=(-810,-220)
    d.inputs[1].default_value=Vector((-.89,.45,.094)).normalized()
    L(co.outputs['Generated'],d.inputs[0])
    ramp=N('ShaderNodeValToRGB');ramp.location=(-500,-210)
    r=ramp.color_ramp
    r.elements[0].position=.011;r.elements[0].color=(102,76,39,1)
    r.elements[1].color=(0,0,0,1)
    for position,clr in [(.014,(31,18,4)),(.019,(13,6.5,1.8)),(.064,(7,3.3,.87)),(.168,(4.1,2.1,.81)),(.405,(1.7,.84,.49)),(.69,(.71,.34,.15))]:
        e=r.elements.new(position);e.color=(*clr,1)
    L(d.outputs[1],ramp.inputs[0])
    mixsky=N('ShaderNodeMixRGB');mixsky.blend_type='ADD';mixsky.location=(-90,150)
    bg.location=(184,220);wrd.nodes['World Output'].location=(465,225)
    L(hd.outputs[0],mixsky.inputs[1]);L(ramp.outputs[0],mixsky.inputs[2]);L(mixsky.outputs[0],bg.inputs[0])
    for fr,v in [(1,0),(912,0),(913,1),(1008,1),(1009,0),(1104,0)]:
        mixsky.inputs[0].default_value=v;mixsky.inputs[0].keyframe_insert('default_value',frame=fr)
    for fr,v in [(912,(.54,.63,.72,1)),(913,(1.14,.73,.43,1)),(1008,(1.14,.73,.43,1)),(1009,(.072,.1,.16,1))]:
        mix.inputs[2].default_value=v;mix.inputs[2].keyframe_insert('default_value',frame=fr)
    sc.frame_set(126)
wrd=sc.world.node_tree
horizon()
