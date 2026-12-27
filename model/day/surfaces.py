"""Meter-mapped overlays keep old albedo, wetness and light animation intact."""
def finish_surfaces():
    loaded={}
    def asset(n):
        if n not in loaded:
            im=bpy.data.images[n]
            im.colorspace_settings.name='sRGB' if 'Diffuse' in n or n=='rainlime.png' else 'Non-Color'
            loaded[n]=im
        return loaded[n]
    def treatment(m,mode):
        name=m.name
        t=m.node_tree
        L=t.links.new
        p=next((o for o in t.nodes if o.type=='BSDF_PRINCIPLED'),None)
        if not p:return
        def node(typ,x,y,label=''):
            q=t.nodes.new('ShaderNode'+typ);q.location=(x,y);q.label=label
            return q
        def put(dest,src):
            if isinstance(src,bpy.types.NodeSocket):L(src,dest)
            elif dest.type=='RGBA' and isinstance(src,(float,int)):dest.default_value=(src,src,src,1)
            else:dest.default_value=src
        def source(socket):
            if socket.is_linked:return socket.links[0].from_socket
            v=socket.default_value
            return tuple(v) if not isinstance(v,float) else v
        color=source(p.inputs['Base Color']);rough=source(p.inputs['Roughness'])
        norm=source(p.inputs['Normal']) if p.inputs['Normal'].is_linked else None
        def mathop(mode,x,y,a,b):
            o=node('Math',x,y);o.operation=mode;put(o.inputs[0],a);put(o.inputs[1],b);return o.outputs[0]
        def vector(a,b,x,y,op='MULTIPLY'):
            o=node('VectorMath',x,y);o.operation=op;put(o.inputs[0],a);put(o.inputs[1],b);return o.outputs[0]
        def ramp(v,x,y,ini,end,lo,hi):
            q=node('MapRange',x,y);q.clamp=True
            for i,z in enumerate((v,ini,end,lo,hi)):put(q.inputs[i],z)
            return q.outputs[0]
        def tint(a,b,w,x,y,op='MULTIPLY'):
            q=node('MixRGB',x,y);q.blend_type=op
            for i,z in enumerate((w,a,b)):put(q.inputs[i],z)
            return q.outputs[0]
        def relief(ht,amp,d,x,y):
            nonlocal norm
            q=node('Bump',x,y)
            for k,v in (('Height',ht),('Strength',amp),('Distance',d)):put(q.inputs[k],v)
            if norm:put(q.inputs['Normal'],norm)
            norm=q.outputs[0]
        def tex(n,uv,x,y,mirror=False):
            q=node('TexImage',x,y,n.split('_')[0]);q.image=asset(n)
            q.extension='MIRROR' if mirror else 'REPEAT';q.width=183
            put(q.inputs[0],uv);return q.outputs[0]
        pos=node('NewGeometry',-2240,-850).outputs['Position']
        separate=node('SeparateXYZ',-2020,-960);L(pos,separate.inputs[0])
        X,Y,Z=separate.outputs
        u=mathop('ADD',-1800,-910,X,Y)
        combine=node('CombineXYZ',-1575,-890,'立面坐标 · 米')
        put(combine.inputs[0],u);put(combine.inputs[1],Z)
        upright=combine.outputs[0]
        wall=mode in ('stucco','tile','glass','metal','base')
        coords=upright if wall else pos
        if mode in ('stucco','tile','glass','base'):
            # Secondary streaks in vertical projection. Geometric height modulates rising damp.
            uv=vector(coords,(.147,.27,.1),-1340,-910)
            wet=tex('rainlime.png',uv,-1060,-920,True)
            value=ramp(wet,-818,-980,.36,.894,.62,1.015)
            color=tint(color,value,.67 if mode!='glass' else .25,255,93)
            low=ramp(Z,-1040,-1250,-.065,.62,.60,1)
            color=tint(color,low,.72,465,93)
        if mode=='glass':
            a=node('TexNoise',-697,-1437,'窗面轻微起伏');a.inputs['Scale'].default_value=1.052;a.inputs['Detail'].default_value=1.42
            put(a.inputs[0],coords)
            relief(a.outputs[0],.27,.011,199,-540)
            rough=tint(rough,ramp(wet,-612,-925,.54,.887,.265,.116),.42,447,-293,'MIX')
            p.inputs['Coat Weight'].default_value=.326
            p.inputs['Coat Roughness'].default_value=.061
            p.inputs['Coat IOR'].default_value=1.51
        else:
            key,scale,amount,rel={
                'stucco':('white_plaster_02',2.22,.42,.0022),
                'tile':('white_plaster_02',2.89,.21,.0013),
                'base':('concrete_wall_007',3.56,.42,.0033),
                'road':('asphalt_02',2.84,.56,.014),
                'walk':('concrete_floor_02',3.64,.4,.008),
                'pave':('concrete_floor_02',2.34,.31,.0023),
                'grass':('grass_path_2',4.56,.32,.018),
                'rubber':('rubberized_track',2.99,.52,.006),
                'metal':('rusty_metal_02',1.39,.105,.00074)
            }[mode]
            uv=vector(coords,(1/scale,)*3,-1340,-1570)
            pic=tex(key+'_Diffuse.jpg',uv,-1060,-1510)
            rgh=tex(key+'_Rough.jpg',uv,-1060,-1830)
            nrm=tex(key+'_nor_gl.jpg',uv,-1060,-2150)
            # Use the measured texture for local contrast, independent of its mean brightness.
            light={'stucco':.68,'tile':.68,'road':.185,'base':.31,'walk':.32,'pave':.32,'grass':.12,'rubber':.16,'metal':.28}[mode]
            influence=ramp(pic,-605,-1520,.024,light*1.94,.48,1.52)
            color=tint(color,influence,amount,667,107)
            if mode=='metal':
                speck=ramp(rgh,-578,-1737,.54,.89,.003,.049)
                color=tint(color,pic,speck,895,102,'MIX')
            if mode=='tile':
                q=node('TexBrick',-396,-1010,'釉砖 · 灰缝与烧制色差')
                q.offset=0;q.offset_frequency=2
                put(q.inputs[0],coords)
                for k,z in [('Color1',(.897,.886,.879,1)),('Color2',(1.054,1.061,1.072,1)),('Mortar',(.57,.56,.56,1)),('Scale',1.),('Mortar Size',.0023),('Mortar Smooth',.25),('Brick Width',.235),('Row Height',.08)]:put(q.inputs[k],z)
                color=tint(color,q.outputs[0],.76,915,95)
                relief(q.outputs[0],.34,.0015,211,-1140)
            if mode in ('walk','pave','road','grass','rubber'):
                # World-space tangent conversion for horizontal XY runs.
                n=node('NormalMap',-642,-2111);n.space='WORLD';n.inputs[0].default_value={'pave':.043,'walk':.21,'road':.28,'grass':.39,'rubber':.27}[mode]
                put(n.inputs[1],nrm)
                if norm:norm=tint(norm,n.outputs[0],.65,361,-1220,'MIX')
                else:norm=n.outputs[0]
            else:
                chan=node('SeparateXYZ',-642,-2111);put(chan.inputs[0],nrm)
                relief(chan.outputs[2],.33,.0022,461,-1126)
            relief(pic,.44,rel,745,-1200)
            if mode=='pave':
                # Preserve calm puddles between dry patches.
                p.inputs['Coat Weight'].default_value=.44
                rough=tint(rough,rgh,.048,862,-351,'MIX')
            else:
                rough=tint(rough,rgh,.17 if mode!='metal' else .085,856,-351,'MIX')
        put(p.inputs['Base Color'],color);put(p.inputs['Roughness'],rough)
        if norm:put(p.inputs['Normal'],norm)
        p.location=(1263,180)
        for n in t.nodes:
            if n.type=='OUTPUT_MATERIAL':n.location=(1667,175)
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.users<1:continue
        n=m.name
        def has(*words):return any(k in n for k in words)
        mode=None
        if has('暖白面砖','绛红釉砖','杏色面砖','陶面砖','外墙砖','釉面砖','白色面砖','米杏面砖','奶白釉面','瓷砖 |','杏色墙砖','陶红墙砖','砖红腰墙'):mode='tile'
        elif has('蓝灰窗','绿玻璃','青灰玻璃','钟楼玻璃','课室入夜','看台西 · 玻璃','附楼 · 玻璃'):mode='glass'
        elif has('雨庭 · 石板'):mode='pave'
        elif has('柏油'):mode='road'
        elif has('磨砂花岗','混凝土','花岗岩','火烧板','磨石','灰麻踏步','水泥路面','散水','方砖','走道地砖','踏步','城景 · 校道','架空层地砖','屋面','砂砾'):mode='walk'
        elif has('橘红聚氨酯','起跑区','赭红界外区','红橡胶','绿橡胶'):mode='rubber'
        elif has('体 · 草坪','边坡草地','河岸 | 草甸','滨河公园 | 草坪'):mode='grass'
        elif has('劈开砖','砂岩','水刷石','台面漆','低红墙','水泥','踢脚','墙脚','仿石砖','灰抹面','砂浆墙','暖黄山墙','青灰釉面','勒脚'):mode='base'
        elif has('墙','象牙白护板','檐口','浅黄压顶','浅赭','石米白','窗套','压顶','檐线'):mode='stucco'
        elif has('承重柱','桁架','钢管','钢梁','窗型材','铁','氧化铝','铝合金','铝灰','拉丝钢','雨棚','窗框','落水管','彩钢蓝瓦','银灰包框','金属','银镜不锈钢'):mode='metal'
        if mode:treatment(m,mode)
    print('PACKED TEXTURES',len(loaded))
finish_surfaces()
