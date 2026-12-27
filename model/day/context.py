"""Surroundings of Wenhua Road, Feicheng.

Units are metres. South gate (0, 0). East is +X, north is +Y.
Near blocks use the approximate footprints of June 2025 Esri / Vantor
imagery. Heights, rooftop appliances, exterior details and distant blocks
are illustrative. No satellite imagery is embedded in this file.

Execute with Blender 4.5. This module leaves cameras and lighting untouched.
"""


def _build_fc_context():
    import bpy
    import math
    from random import Random

    rng = Random(195201)
    scene = bpy.context.scene
    layer = bpy.data.collections.new("城景 | 文化路周边")
    scene.collection.children.link(layer)
    mats = []

    def mat(name, rgb, rough=0.79, metallic=0.0, mottling=0):
        color = tuple(((c/255+.055)/1.055)**2.4 for c in bytes.fromhex(rgb)) + (1.0,)
        m = bpy.data.materials.new("城景 · " + name)
        m.diffuse_color = color
        m.use_nodes = True
        shader = m.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = rough
        shader.inputs["Metallic"].default_value = metallic
        if mottling:
            nodes, wire = m.node_tree.nodes, m.node_tree.links.new
            coord = nodes.new("ShaderNodeTexCoord")
            noise = nodes.new("ShaderNodeTexNoise")
            ramp = nodes.new("ShaderNodeValToRGB")
            coord.location, noise.location, ramp.location = (-1020, 60), (-790, 60), (-510, 60)
            wire(coord.outputs["Object"], noise.inputs["Vector"])
            noise.inputs["Scale"].default_value = .64
            noise.inputs["Detail"].default_value = 3.6
            for i, st in enumerate(ramp.color_ramp.elements):
                st.position = (.31, .69)[i]
                st.color = tuple(v*(1+mottling*(2*i-1)) for v in color[:3])+(1.,)
            wire(noise.outputs["Fac"], ramp.inputs[0])
            wire(ramp.outputs[0], shader.inputs["Base Color"])
        mats.append(m)
        return len(mats) - 1

    stone = mat("石米白", "ddd7c7")
    ivory = mat("砂岩黄", "cfbda1")
    buff = mat("浅赭", "c4a390")
    beige = mat("浅水泥", "b9b7b0")
    slate = mat("瓦灰", "696e70")
    terra = mat("暖陶", "ab6352")
    pearl = mat("檐线", "e0dfd7")
    zinc = mat("风化锌", "939da0", .55, .18)
    blue = mat("蓝钢板", "668fa9", .54, .18)
    roof1 = mat("水泥屋面", "bdb3a1", mottling=.19)
    roof2 = mat("灰屋面", "a09a91", mottling=.18)
    tar = mat("勒脚", "726c69")
    glass = [mat("远窗" + str(i), c, .36, .23)
             for i, c in enumerate(("485b63", "596b74", "748489", "384754"))]
    solar = mat("集热板", "3a5663", .35, .3)
    paving = mat("水泥路面", "b3aa9c", mottling=.15)
    yard = mat("院落", "b9afa2", mottling=.12)
    path = mat("校道", "958e83")
    track = mat("跑道", "ba6752")
    grass1 = mat("草场", "62875b")
    grass2 = mat("草场浅", "709066")
    court = mat("球场", "527a71")
    line_mat = mat("白线", "e2d8c4")
    light_glass = mat("远处窗带", "77818a")
    skyline = [mat("远楼" + str(i), c)
               for i, c in enumerate(("a7a6a2", "acaca4", "bbb5aa", "aba19a"))]
    V, F, I = [], [], []

    def flush(label):
        if not V:
            return
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(V, [], F)
        used = sorted(set(I))
        for ix in used:
            mesh.materials.append(mats[ix])
        lut = {j: i for i, j in enumerate(used)}
        mesh.polygons.foreach_set("material_index", [lut[i] for i in I])
        mesh.update()
        ob = bpy.data.objects.new(label, mesh)
        layer.objects.link(ob)
        V.clear()
        F.clear()
        I.clear()

    def face(points, m):
        start = len(V)
        V.extend(points)
        F.append(tuple(range(start, len(V))))
        I.append(m)

    def box(x, y, z, w, d, h, m, cap=None):
        # z is base elevation. Counter-clockwise faces seen from outside.
        a, b, p, q, t = x - w/2, x + w/2, y - d/2, y + d/2, z + h
        i = len(V)
        V.extend([(a,p,z), (b,p,z), (b,q,z), (a,q,z),
                  (a,p,t), (b,p,t), (b,q,t), (a,q,t)])
        F.extend([(i+3,i+2,i+1,i), (i,i+1,i+5,i+4), (i+1,i+2,i+6,i+5),
                  (i+2,i+3,i+7,i+6), (i+3,i,i+4,i+7), (i+4,i+5,i+6,i+7)])
        I.extend([m, m, m, m, m, m if cap is None else cap])

    def pad(x, y, z, w, d, m):
        a, b, p, q = x - w/2, x + w/2, y - d/2, y + d/2
        face([(a,p,z), (b,p,z), (b,q,z), (a,q,z)], m)

    def pane(x, y, z, dx, dy, height, m):
        face([(x-dx/2, y-dy/2, z), (x+dx/2, y+dy/2, z),
              (x+dx/2, y+dy/2, z+height), (x-dx/2, y-dy/2, z+height)], m)

    def hip(x, y, z, w, d, rise, m):
        a, b, p, q = x - w/2, x + w/2, y - d/2, y + d/2
        k = min(w, d) * .32
        l, r = (a+k, y, z+rise), (b-k, y, z+rise)
        face([(a,p,z), (b,p,z), r, l], m)
        face([(b,p,z), (b,q,z), r], m)
        face([(b,q,z), (a,q,z), l, r], m)
        face([(a,q,z), (a,p,z), l], m)
        box(x, y, z+rise-.07, w-2*k+.25, .24, .17, m)

    def slab(x, y, w, d, n, wall, roof=None, detail=1, school=False):
        # Near residential blocks are divided into repeating bays.
        fh = 3.66 if school else 3.04
        top = n * fh + .45
        roofmat = rng.choice((roof1, roof2))
        box(x, y, -.1, w, d, top+.1, wall, roofmat)
        box(x, y, -.09, w+.28, d+.28, .83, tar)
        box(x, y, top-.29, w+.66, d+.66, .3, pearl, roofmat)
        if roof is not None:
            hip(x, y, top+.01, w+.94, d+.94, min(2.8, .14*d), roof)
        else:
            for s in (-1, 1):
                box(x, y+s*(d/2-.06), top, w+.22, .23, .63, pearl)
                box(x+s*(w/2-.06), y, top+.006, .23, d+.22, .63, pearl)
        bays = max(2, round(w / (3.75 if school else 3.42)))
        step = (w-1.3)/bays
        for s in (-1, 1):
            for k in range(n):
                z = k*fh + 1.18
                if detail == 0:
                    pane(x, y+s*(d/2+.055), z, -s*(w-2), 0, fh*.45, glass[1])
                else:
                    for i in range(bays):
                        xx = x + (i - (bays-1)*.5)*step
                        mid = (i % 4 in (1, 2)) and not school
                        ww = step*(.78 if school or mid else .57)
                        pane(xx, y+s*(d/2+.035), z, -s*ww, 0, fh*.54, rng.choice(glass))
                        if detail > 1:
                            pane(xx, y+s*(d/2+.048), z, -s*.068, 0, fh*.54, pearl)
                            pane(xx, y+s*(d/2+.056), z+fh*.36, -s*ww, 0, .074, pearl)
                            box(xx, y+s*(d/2+.094), z-.11, ww+.23, .31, .12, beige)
                            if not mid and not school and rng.random() < .26:
                                # Small AC units, front grilles and mounting battens.
                                bx = xx+ww*.21
                                box(bx, y+s*(d/2+.26), z-.86, .89, .42, .64, pearl)
                                pane(bx, y+s*(d/2+.48), z-.78, -s*.68, 0, .47, zinc)
                    if school:
                        box(x, y+s*(d/2+.064), z-.38, w+.06, .24, .23, pearl)
                if detail:
                    for j in (-1, 1):
                        pane(x+s*(w/2+.04), y+j*d*.244, z, 0, s*1.36, fh*.48, glass[1])
            if detail == 0:
                for k in range(n):
                    for j in (-1,0,1):
                        pane(x+s*(w/2+.036),y+j*d*.246,k*fh+1.16,0,s*1.7,fh*.48,glass[(j+k)%4])
                for i in range(1, bays):
                    xx = x + (i - bays*.5)*step
                    pane(xx, y+s*(d/2+.09), .76, -s*.7, 0, top-1.14, wall)
        if detail==0 and roof is None:
            for fx in [-.291,.117]:
                box(x+w*fx,y,top,4.31,3.92,1.68,beige,roof1)
                box(x+w*fx,y,top+1.68,4.49,4.15,.17,pearl,roof1)
        if detail > 0:
            cores = max(1, round(w/16))
            for i in range(cores):
                xx = x+(i-(cores-1)*.5)*w/cores
                if roof is None:
                    box(xx, y+d*.18, top, 4.3, 4.7, 2.06, beige, roof2)
                    box(xx, y+d*.18, top+2.06, 4.7, 5.1, .21, pearl, roof1)
                if school:
                    box(xx, y-d/2-.55, 3.15, 5.5, 2.7, .22, beige)
                    box(xx, y-d/2-.17, 0, 3.35, .45, 3.14, glass[3])
                else:
                    # Protruding enclosed balconies and recessed staircase.
                    box(xx, y+d/2+.45, -.04, 3.62, 1.08, top+.4, beige, roof2)
                    box(xx, y+d/2+1.03, .28, 1.6, .13, top-.54, glass[1])
                    box(xx, y-d/2-.5, .15, 4.1, 1.27, top-.16, ivory)
                    for k in range(n):
                        z = .89+k*fh
                        box(xx, y-d/2-.62, z-.17, 4.3, 1.42, .26, pearl)
                        pane(xx, y-d/2-1.16, z+.18, 3.86, 0, 1.79, rng.choice(glass))
                        pane(xx, y-d/2-1.18, z+.18, .115, 0, 1.79, pearl)
                        box(xx, y+d/2+1.1, z-.27, 1.82, .14, .75, beige)
            if detail > 1 and not school:
                # Tilted collectors, water drums and rooftop ventilation shafts.
                for j in range(max(1, int(w/3.6))):
                    if rng.random() < .22:
                        continue
                    sx = x-w/2 + 2.28 + 3.48*j
                    sy = y-d*.28 + rng.uniform(-.23, .23)
                    zz = top+.27
                    if roof is not None:
                        zz += 1.28
                        if abs(sx-x)>w/2-4:
                            continue
                    face([(sx-1,sy-.7,zz), (sx+1,sy-.7,zz),
                          (sx+1,sy+.7,zz+.91), (sx-1,sy+.7,zz+.91)], solar)
                    box(sx, sy+.7, zz+.86, 2.25, .41, .45, zinc)
                    if roof is None:
                        box(sx, sy+.68, top, .24, .24, 1.23, tar)
                        box(sx-.7, sy+1.8, top, .67, .64, .97, beige)
        return top

    # Main-site residential rows between the clock building and athletics field.
    pad(126, 103, -.079, 57, 207, paving)
    for i, y in enumerate((15, 51, 88, 124, 160, 197)):
        pad(126, y+10.3, -.044, 56, 5.0, path)
        slab(126, y, 51.6, 13.2, (5, 5, 6, 5, 5, 5)[i],
             (buff, ivory, stone, beige, buff, stone)[i], None, 2)
        if i < 5:
            for j in range(6):
                xx = 104 + j*8.6
                pad(xx, y+15.5, -.025, .11, 4.7, pearl)
        flush("东侧住宅 · %02d" % (i+1))
    pad(65, 164, -.078, 59, 84, paving)
    for i, y in enumerate((144.5, 171.5, 197)):
        slab(65, y, 53.1, 12.5, 5, [ivory, buff, beige][i], None, 2)
    slab(65, 124, 54.4, 8.75, 1, beige, blue, 0)
    flush("北侧住宅 · 三排")

    # West of the blue canopy. Preserve the small forecourt and L-shaped wing.
    pad(-149, 102, -.078, 95, 206, yard)
    slab(-142, 75, 77, 13, 5, stone, None, 2)
    slab(-136, 110, 42, 14.4, 5, ivory, None, 2)
    slab(-173.5, 109.6, 30.5, 13.6, 4, beige, None, 1)
    for i, yy in enumerate((141, 181)):
        slab(-123, yy, 41.0, 13.5, 5, [buff, stone][i], None, 2)
        slab(-170, yy+2, 33, 14, 5, [stone, beige][i], None, 1)
    slab(-142, 156, 81, 6.5, 1, beige, zinc, 0)
    flush("西侧住宅 · 围合院落")
    pad(-145, 27, -.054, 75, 48, paving)
    slab(-141, 48, 61, 9.8, 3, buff, terra, 1, True)
    slab(-184, 27, 12, 48, 3, ivory, None, 1, True)
    slab(-166, 7, 23, 9, 2, buff, slate, 1)
    box(-133, 4, -.05, 11, 7, 3.3, buff, terra)
    flush("西南小院")

    # Walled, planted campuses directly opposite the main gate.
    pad(16, -142, -.084, 409, 235, yard)
    # Service lane jogs west to pass the six-storey building behind the bleachers.
    pad(-5, -85.5, -.071, 7.2, 82, path)
    pad(-9, -129.6, -.070, 15.2, 6.3, path)
    pad(-13, -161.3, -.071, 7.2, 57.1, path)
    pad(-9, -193, -.070, 15.2, 6.3, path)
    pad(-5, -222, -.071, 7.2, 51.8, path)
    pad(129, -138, -.071, 7.8, 220, path)
    pad(-105, -138, -.071, 8, 215, path)
    pad(-83, -77, -.068, 202, 6, path)
    slab(-133, -36, 68, 13, 5, stone, None, 1, True)
    slab(-133, -70, 68, 13, 5, stone, None, 1, True)
    slab(-166, -53, 11, 21, 4, ivory, None, 1, True)
    slab(-126, -53, 8, 20, 4, ivory, None, 1, True)
    for y in (-36, -70):
        box(-99, y, -.05, 9.5, 16, 21.4, ivory, slate)
        box(-99, y, 21.35, 10.3, 17, .65, pearl)
    slab(-134, -114, 74, 16, 5, beige, None, 1, True)
    slab(-135, -233, 75, 17, 5, stone, None, 1, True)
    flush("文化路南 · 邻校西侧")

    def west_backdrop():
        # Seen across the field in panorama 879, left is south. Long façades
        # face the field (+X). Depth and the concealed ground floor are inferred.
        R = Random(87940)
        apricot = mat("看台西 · 杏色墙砖", "e4c6ab", .76, 0, .065)
        grout = mat("看台西 · 分隔线", "af8e76", .78)
        lintel = mat("看台西 · 米白水刷石", "ded4c2", .72, 0, .11)
        rust = mat("看台西 · 陶红墙砖", "8c4944", .72, 0, .13)
        claret = mat("看台西 · 暗红面砖", "723b39", .78, 0, .08)
        plaster = mat("看台西 · 冷灰抹面", "b4b4ad", .78, 0, .24)
        rain = mat("看台西 · 落水管", "bba38d", .51, .16)
        seal = mat("看台西 · 窗内阴影", "20272a", .64)
        metal = mat("看台西 · 窗格", "9fa6a8", .31, .35)
        panel = mat("看台西 · 深蓝太阳能板", "243449", .24, .48)
        panes = [mat("看台西 · 玻璃%02d"%i, c, .16, .41)
                 for i,c in enumerate(("243034","37474e","43565c","283840","344246"))]
        curtain = [mat("看台西 · 窗帘%02d"%i, c, .79)
                   for i,c in enumerate(("7e9695","c3c6ad","5b7b96","77908a"))]

        def pole(x,y,z,h,r,m,n=10):
            i=len(V)
            for level in (z,z+h):
                for j in range(n):
                    a=math.tau*j/n
                    V.append((x+r*math.cos(a),y+r*math.sin(a),level))
            for j in range(n):
                k=(j+1)%n
                F.append((i+j,i+k,i+k+n,i+j+n))
                I.append(m)
            F.append(tuple(range(i+n,i+2*n)))
            I.append(m)
            F.append(tuple(reversed(range(i,i+n))))
            I.append(m)

        def east_window(x,y,z,w,h,trim=metal,split=True):
            pane(x+.014,y,z-.051,0,w+.129,h+.101,seal)
            pane(x+.034,y,z,0,w,h,R.choice(panes))
            if R.random()<.23:
                pane(x+.045,y+R.choice((-.233,.233))*w,z+.013,0,w*.448,h*.684,R.choice(curtain))
            box(x+.096,y,z-.12,.275,w+.247,.109,lintel)
            for k in ((-.5,0,.5) if split else (-.5,.5)):
                box(x+.081,y+k*w,z,.102,.059,h,trim)
            for dz in (0,h*.709,h):
                box(x+.088,y,z+dz-.023,.094,w+.039,.051,trim)
            if R.random()<.105:
                # Partly open side of a sliding window.
                pane(x+.063,y-w*.333,z+.035,0,w*.271,h*.65,seal)
                box(x+.156,y-w*.193,z+.021,.067,.054,h*.677,trim)

        def collector(x,y,z):
            # Seen end-on from the field: alternating tilted panels and braces.
            for s in (-1,1):
                u=x+s*2.055
                box(u,y+.755,z,.078,.093,1.985,zinc)
                box(u,y-.755,z,.074,.09,.336,zinc)
                box(u,y,z+.117,.093,1.909,.075,zinc)
                face([(u,y-.77,z+.33),(u,y+.716,z+1.944),
                      (u,y+.716,z+1.793),(u,y-.68,z+.277)],zinc)
                face([(u,y+.71,z+.19),(u,y+.79,z+.206),
                      (u,y-.63,z+.554),(u,y-.75,z+.517)],metal)
            for k in range(4):
                a=x-2.12+k*1.06
                b=a+1.039
                q=[(a,y-.805,z+.312),(b,y-.805,z+.312),
                   (b,y+.776,z+1.969),(a,y+.776,z+1.969)]
                face(q,panel)
                face([(u,v,h-.066) for u,v,h in reversed(q)],slate)
                face([q[1],(b,q[1][1],q[1][2]-.066),
                      (b,q[2][1],q[2][2]-.066),q[2]],metal)
            box(x,y+.774,z+1.935,4.321,.084,.071,zinc)
            box(x,y-.794,z+.253,4.325,.081,.082,zinc)

        # Fourteen equal punched windows per storey, recurring pairs of pipes,
        # slight corner returns, limestone sills and a projecting open stair.
        front,back=7.96,-7.47
        lo,hi=-186.15,-134.05
        cy=(lo+hi)/2
        cx=(front+back)*.5
        w=front-back
        d=hi-lo
        pitch=(d-1.04)/14
        fh=3.429
        top=.21+6*fh
        box(cx,cy,-.10,w,d,top+.1,apricot,roof1)
        box(cx,cy,-.065,w+.13,d+.13,.665,grout)
        for s in (-1,1):
            box(cx+s*(w/2-.031),cy,top,.222,d+.08,.72,apricot)
            box(cx,cy+s*(d/2-.072),top,w,.197,.721,apricot)
            box(cx+s*(w/2-.031),cy,top+.72,.28,d+.09,.07,lintel)
            box(cx,cy+s*(d/2-.072),top+.72,w,.28,.073,lintel)
        for k in range(6):
            z=.214+k*fh
            for dz in (.836,2.741):
                box(front+.012,cy,z+dz,.031,d,.032,grout)
                box(cx,lo-.012,z+dz,w,.031,.032,grout)
            for j in range(14):
                yy=cy+(j-6.5)*pitch
                east_window(front,yy,z+.904,1.697,1.781)
                pane(back-.037,yy,z+.904,0,-1.77,1.78,R.choice(panes))
                box(back-.089,yy,z+.788,.227,1.939,.126,lintel)
                box(back-.083,yy,z+.896,.065,.07,1.78,metal)
            for s in (-1,1):
                for u in (-4.86,-1.66,1.66,4.86):
                    pane(cx+u,cy+s*(d/2+.045),z+.886,-s*1.652,0,1.781,R.choice(panes))
                    box(cx+u,cy+s*(d/2+.083),z+.879,.069,.094,1.8,metal)
                    box(cx+u,cy+s*(d/2+.082),z+2.158,1.687,.109,.061,metal)
                    box(cx+u,cy+s*(d/2+.109),z+.787,1.85,.26,.108,lintel)
            # Round-ended balcony, recessed stair core and concrete guard.
            box(cx+3.36,hi+1.15,z,4.28,2.286,.166,beige)
            pole(cx+3.36,hi+2.28,z,.178,2.142,beige,28)
            pole(cx+3.36,hi+2.28,z+.153,1.214,2.152,apricot,28)
            box(cx+3.36,hi+1.144,z+.162,4.302,2.293,1.208,apricot)
            for s in (-1,1):
                pole(cx+3.36+s*1.661,hi+1.61,z+1.258,fh-1.238,.167,lintel)
            pole(cx+3.36,hi+1.673,z,fh,.863,grout,18)
        for j in (1,4,6,8,11,14):
            yy=lo+.52+j*pitch
            pole(front+.176,yy,.14,top+.328,.083,rain)
            box(front+.146,yy,top+.152,.33,.261,.32,tar)
            for k in range(12):
                box(front+.15,yy,.458+k*fh*.5,.246,.208,.066,grout)
        for j in range(9):
            y=cy+(j-4)*4.846
            collector(4.168,y,top+.018)
            collector(-2.434,y,top+.018)
        for y in (-178.94,-146.73):
            pole(.87,y,top,.25,.227,tar)
            pole(.87,y,top+.23,4.102,.026,zinc,7)
        flush("南操场 · 西南六层楼与双排太阳能板")

        # Other buildings follow only the visible portions of the panorama.
        # Behind the south end: white frame, red spandrels and condenser boxes.
        def wing(x0,x1,y0,y1,levels,wall,pitch,fh,belt=None):
            x=(x1+x0)/2
            y=(y0+y1)/2
            w,d=x1-x0,y1-y0
            ztop=.26+levels*fh
            box(x,y,-.083,w,d,ztop+.083,wall,roof2)
            box(x,y,.018,w+.153,d+.142,.54,tar)
            for s in (-1,1):
                box(x+s*(w/2-.04),y,ztop,.187,d,.749,wall)
                box(x,y+s*(d/2-.044),ztop,w,.202,.75,wall)
            nb=round((d-1.04)/pitch)
            dx=(d-1.04)/nb
            for k in range(levels):
                z=.26+fh*k
                for j in range(nb):
                    yy=y+(j-(nb-1)/2)*dx
                    if belt:
                        box(x1+.042,yy,z+.051,.13,dx-.061,.984,belt)
                    east_window(x1,yy,z+1.073,dx*.661,fh*.524)
                    pane(x0-.034,yy,z+1.08,0,-dx*.621,fh*.506,glass[1])
                    if belt and j%3==1 and k>0:
                        box(x1+.287,yy+.12,z+.245,.441,.82,.574,stone)
                        box(x1+.526,yy+.12,z+.318,.052,.701,.43,slate)
                        for t in range(5):
                            box(x1+.562,yy+.12,z+.341+.083*t,.029,.706,.018,zinc)
                if k in (1,levels-1):
                    box(x1+.068,y,z-.146,.156,d+.216,.134,lintel)
                for s in (-1,1):
                    nx=max(3,round(w/3.7))
                    for j in range(nx):
                        xx=x+(j-(nx-1)/2)*(w-1.53)/nx
                        pane(xx,y+s*(d/2+.044),z+1.08,-s*2.048,0,fh*.524,R.choice(panes))
                        box(xx,y+s*(d/2+.074),z+1.08,.083,.072,fh*.524,metal)
                        box(xx,y+s*(d/2+.094),z+.973,2.231,.213,.101,lintel)
                    if k==levels-1:
                        box(x,y+s*(d/2+.088),z-.141,w,.194,.14,lintel)
            if belt:
                for j in range(0,nb+1,2):
                    box(x1+.216,y+(j-nb/2)*dx,.16,.511,.612,ztop+.49,wall)
            return ztop

        h=wing(-32,-11,-226,-191,6,pearl,3.29,3.23,terra)
        for y in (-219,-209,-199):
            box(-18,y,h,2.121,2.515,1.235,beige,roof1)
            box(-17.74,y+.168,h+1.255,1.931,.42,.38,zinc)
        wing(-80,-36,-222,-207,5,lintel,3.7,3.46,terra)
        flush("南操场 · 南端浅色楼与红色窗裙")

        # Brick-red return just past the round-ended balcony.
        wing(-91,-23,-151,-136,4,rust,3.42,3.58)
        wing(-37,-20,-135,-122,4,claret,3.41,3.58)
        # North of the rostrum: stacked red wings with a pale vertical shaft,
        # a lower gray volume in front and a low projecting strip of windows.
        wing(-91,-42,-117,-101,4,claret,3.33,3.581)
        h=wing(-76,-35,-84,-49,5,rust,3.73,3.74)
        wing(-34,-18,-78,-45,4,rust,3.381,3.65)
        for yy in (-78.1,-72.58,-55.23):
            pole(-34.691,yy,.1,h+.64,.081,lintel)
        box(-33.46,-80.977,-.092,3.14,3.74,h+1.235,stone,roof2)
        box(-33.46,-80.977,h+1.13,3.41,4.025,.236,tar)
        for i in range(5):
            box(-34.736,-71.1,3.731*i+1.056,1.064,4.604,.97,lintel)
            box(-34.736,-63.4,3.731*i+1.056,1.064,4.604,.97,lintel)
        for yy in (-69.43,-55.96):
            pole(-39.16,yy,h,2.087,.044,zinc,8)
        wing(-27,-11,-113,-85,2,plaster,4.07,3.533)
        box(-10.12,-99.74,-.076,1.751,21.34,5.44,plaster,roof2)
        box(-9.03,-99.74,5.346,.884,21.823,.281,slate)
        for j in range(7):
            east_window(-9.222,-108.48+j*2.909,2.34,2.23,1.995)
        flush("南操场 · 主席台后灰楼与红褐教学楼")

    west_backdrop()
    # Northern edge of the school sports field. Cream structural frame, low
    # brick-red spandrels and ribbon glazing modelled after the training photo.
    def field_annex():
        red=mat("操场附楼 · 砖红腰墙","a4554c",.78,0,.15)
        cream=mat("操场附楼 · 杏色面砖","e6d3b6",.72,0,.079)
        panel=mat("操场附楼 · 象牙白护板","ced2cf",.55,.07,.055)
        frame=mat("操场附楼 · 银灰窗框","e2e2dc",.28,.38)
        windows=[mat("操场附楼 · 玻璃 "+str(i),c,.145,.47) for i,c in
                 enumerate(("37424a","52626c","66777c","495458","708084","324047"))]
        shadow=mat("操场附楼 · 门内","262c31",.65)
        xr=Random(876)
        cx=71.; pitch=9.31; fh=3.51
        top=.36+fh*3
        box(cx,-31.61,-.092,74.96,10.18,.46,tar)
        box(cx,-31.45,.365,74.65,9.66,3*fh,cream,roof2)
        box(cx,-31.72,top-.09,75.03,10.43,.20,cream,roof1)
        pad(cx,-38.54,-.023,76.1,4.97,paving)
        for s in (-1,1):
            front=s==-1
            y=-36.61 if front else -26.38
            box(cx,y,top+.095,74.91,.24,.58,red)
            box(cx,y,top+.667,75.06,.32,.119,cream)
            if front:
                box(cx,y,top+1.516,74.95,.26,.251,cream)
                box(cx,y-.01,top+1.767,75.08,.275,.052,beige)
            for k in range(9):
                x=cx+(k-4)*pitch
                box(x,y+s*.162,-.006,.439,.533,top+(1.816 if front else .81),cream)
                if k in (2,6):
                    box(x+.267,y+s*.431,.24,.089,.081,top-.09,zinc)
            for floor in range(3):
                base=.36+floor*fh
                box(cx,y+s*.035,base+fh-.421,74.93,.453,.462,cream)
                for bay in range(8):
                    x=cx+(bay-3.5)*pitch
                    door=not floor and bay in (0,4,7)
                    if door:
                        box(x,y+.043*s,base,3.12,.10,3.05,shadow)
                        for half in (-1,1):
                            xx=x+half*.719
                            box(xx,y+.117*s,base+.025,1.382,.071,2.68,windows[0])
                            box(xx,y+.181*s,base+.045,1.415,.079,.212,zinc)
                            box(x+half*1.443,y+.178*s,base,.074,.094,3.05,frame)
                            box(x+half*.138,y+.248*s,base+.911,.036,.073,.556,frame)
                        box(x,y+.166*s,base,.073,.093,2.697,frame)
                        for t in range(3):
                            box(x,y+s*(.68+t*.345),.213-.138*t,3.97,.726,.144,beige)
                        box(x-1.674,y+.211*s,base,.369,.411,3.107,cream)
                    for j in range(12):
                        xx=x+(j-5.5)*.738
                        if door and 4<=j<=7: continue
                        m=red if not floor or 4<=j<=7 else panel
                        box(xx,y-.013*s,base,.739,.215,1.048,m)
                        if j%4==0:
                            box(xx+1.107,y+.124*s,base+1.019,2.954,.212,.081,cream if m==red else pearl)
                        pane(xx,y+.003*s,base+1.102,-s*.741,0,1.981,xr.choice(windows))
                        box(xx-.369,y+.061*s,base+1.097,.037,.067,1.988,frame)
                        if j%2==0:
                            box(xx-.369,y+.078*s,base+1.097,.066,.066,1.988,frame)
                        if (j+floor+bay)%5==2:
                            pane(xx,y+.021*s,base+1.125,-s*.657,0,1.312,shadow)
                            box(xx+.252,y+.074*s,base+1.107,.047,.052,1.354,zinc)
                    box(x,y+.086*s,base+2.443,8.925,.084,.068,frame)
                    box(x,y+.067*s,base+3.031,8.925,.095,.057,frame)
            if s<0:
                whiteend=mat("艺体楼 · 白色面砖","edebe3",.67,0,.064)
                box(33.422,-31.62,-.017,.281,10.59,11.64,whiteend)
                box(33.271,-31.62,0,.077,10.61,1.034,red)
                box(33.262,-31.62,1.037,.083,10.62,.073,frame)
                box(33.423,-31.62,11.603,.378,10.605,.138,whiteend)
                continue
            for dy in (-4.21,-1.61,1.61,4.21):
                box(cx+s*37.33,-31.52+dy,.10,.22,.30,top+.6,cream)
            for floor in range(3):
                z=.36+floor*fh
                box(cx+s*37.38,-31.51,z+.017,.212,9.99,.411,red)
                for dy in (-2.81,0.,2.81):
                    pane(cx+s*37.36,-31.51+dy,z+1.08,0,s*1.99,1.99,windows[3])
                    box(cx+s*37.39,-31.51+dy,z+1.079,.07,.07,1.977,frame)
                    box(cx+s*37.408,-31.51+dy,z+2.441,.086,2.,.071,frame)
                box(cx+s*37.398,-31.51,z+3.08,.182,10.09,.387,cream)
            box(cx+s*37.28,-31.55,top+.099,.271,10.37,.617,cream)
        for i in range(8):
            box(cx+(i-3.5)*9.31,-31.47,top+.111,.045,9.38,.011,beige)
    field_annex()
    flush("南操场 · 北侧附楼")
    slab(180, -69, 78, 14, 5, buff, slate, 1, True)
    slab(180, -138, 76, 14, 5, ivory, slate, 1, True)
    for x in (144, 216):
        for y in (-69, -138):
            box(x, y, -.06, 10.3, 19, 20.2, stone, roof2)
            box(x, y, 20.12, 11, 19.8, .42, pearl)
            for k in range(5):
                for j in range(5):
                    pane(x-5.181,y-7.2+3.6*j,1.42+3.81*k,0,-2.12,1.89,glass[(k+j)%4])
    flush("文化路南 · 教学楼群")

    def oval(x, y, r, run, z, base, lanes=0):
        def ring(radius):
            points = []
            for s in (1, -1):
                for k in range(33):
                    a = math.pi*k/32
                    points.append((x+s*radius*math.cos(a), y+s*(run*.5+radius*math.sin(a)), z))
            return points
        face(ring(r), base)
        for k in range(lanes):
            rr = r-1.26*k-.8
            u, v = ring(rr), ring(rr-.108)
            for i in range(len(u)):
                face([(a,b,z+.006) for a,b,_ in (u[i-1], u[i], v[i], v[i-1])], line_mat)

    def field(x, y, w, d, z):
        for k in range(14):
            pad(x, y+(k-6.5)*d/14, z, w, d/14, (grass1, grass2)[k%2])
        for s in (-1, 1):
            pad(x+s*(w/2-2), y, z+.012, .21, d-4, line_mat)
            pad(x, y+s*(d/2-2), z+.012, w-4, .21, line_mat)
            pad(x, y+s*(d/2-16.6), z+.012, 38, .21, line_mat)
            for a in (-19, 19):
                pad(x+a, y+s*(d/2-9.3), z+.012, .21, 14.6, line_mat)
        pad(x, y, z+.012, w-4, .21, line_mat)
        for k in range(48):
            face([(x+r*math.cos(math.tau*i/48), y+r*math.sin(math.tau*i/48), z+.016)
                  for i, r in [(k, 9.25), (k+1, 9.25), (k+1, 9.04), (k, 9.04)]], line_mat)

    def courts(x, y, count):
        pad(x, y, -.059, count*17.3+3, 34, track)
        for i in range(count):
            xx = x+(i-(count-1)/2)*17.3
            pad(xx, y, -.047, 15, 28, court)
            for s in (-1, 1):
                pad(xx, y+s*13.7, -.036, 14.6, .135, line_mat)
                pad(xx+s*7.3, y, -.036, .135, 27.4, line_mat)
                box(xx, y+s*14, -.045, .16, .16, 3.16, pearl)
                box(xx, y+s*13.1, 3.02, 1.85, .11, 1.11, pearl)
            pad(xx, y, -.036, 14.6, .135, line_mat)

    # The detailed school field across Wenhua Road lives in stadium.py.
    courts(70, -239, 5)
    courts(178, -173, 4)
    courts(-65, -177, 3)
    for x,y,w in ((-138,-166,60), (180,-213,75)):
        pad(x, y, -.062, w+6, 39, track)
        pad(x, y, -.046, w, 32, court)
        for i in range(7):
            pad(x+(i-3)*w/7, y, -.032, .14, 31, line_mat)
    flush("校外 · 南邻球场")

    # Lower-detail blocks receding behind the skyline. No parks or river
    # surfaces here, to keep them independently editable in the main module.
    def district(xs, ys, profile=(4, 5, 6), skip=None):
        for y in ys:
            for x in xs:
                if skip is not None and skip(x, y):
                    continue
                s = rng.choice(profile)
                slab(x+rng.uniform(-2, 2), y+rng.uniform(-2, 2),
                     rng.uniform(37, 52), rng.uniform(12, 16), s,
                     rng.choice((stone, buff, ivory, beige)),
                     rng.choice((blue, terra, slate, None, None)), 0)

    district((-275, -341, -405), (27, 55, 83, 111, 139, 167, 195),
             (2, 3, 4, 5), lambda x,y: (x < -380 and y < 80) or (x < -300 and 85<y<135))
    district((-275, -345, -415, -485, -555), range(-240, -25, 36))
    flush("西侧街区")
    district((257, 309), range(-242, -29, 29), (2, 3, 4))
    district((389, 453, 517, 581), range(-241, 209, 33), (2, 3, 3, 4, 5))
    flush("东侧街区")
    district((-152, -78, -8, 135, 212, 277, 385, 467), range(-495, -266, 41))
    oval(63, -348, 43, 77, -.055, track, 5)
    field(63, -348, 67, 98, -.032)
    flush("南侧街区")

    def horizon(x, y, w, d, h, m):
        box(x, y, -.1, w, d, h+.1, m, roof2)
        if h > 33:
            box(x, y, h, w*.56, d*.63, 3.25, m, slate)
        for i in range(1, max(2, int(h/4.7))):
            z = i*4.65-1.16
            for s in (-1, 1):
                pane(x, y+s*(d/2+.17), z, -s*(w-2.5), 0, 1.83, light_glass)
        if w > 25:
            for j in (-1, 1):
                box(x+j*w*.25, y, .01, 2.66, d+1.08, h+.43, m)

    for sign in (-1, 1):
        for i in range(5):
            for j in range(-12, 13):
                if rng.random()<.26 or (sign==1 and i==0 and abs(j)<2):
                    continue
                x = j*85+rng.uniform(-10,10)
                y = sign*(487+i*104+rng.uniform(-18,18)+(80 if sign==-1 else 0))
                n = rng.choice((4, 5, 6, 7)) if i < 2 else rng.choice((5, 6, 8, 11, 16))
                horizon(x, y, rng.uniform(39,61), rng.uniform(14,22), n*3.08, rng.choice(skyline))
        for i in range(3):
            for j in range(-6, 6):
                if rng.random()<.21 or 210 <= j*75 <= 400:
                    continue
                x = sign*(720+110*i+rng.uniform(-13,13))
                y = j*75+rng.uniform(-14,14)
                horizon(x, y, rng.uniform(32,62), 19, rng.choice((15, 19, 23, 28, 37)), rng.choice(skyline))
        flush("远景轮廓 · " + ("北与东" if sign>0 else "南与西"))
    print("[Feicheng] Context: %d objects, %d polygons" %
          (len(layer.objects), sum(len(o.data.polygons) for o in layer.objects)))


_build_fc_context()
del _build_fc_context
