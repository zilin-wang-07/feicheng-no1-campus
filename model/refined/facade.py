"""Recess the two classroom wings of the published campus model.

All dimensions are metres. The stepped frontage and window centres come from
day/mainhall.py. Interiors are representative sets, not a measured floor plan.
"""
import math
import random
import bmesh
import bpy
from mathutils import Vector
from array import array


class Parts:
    """Combine little pieces by purpose, leaving doors and the existing ACs intact."""
    def __init__(self):
        self.v, self.faces, self.slots = [], [], {}
        self.indices = array('i')
        self.smooth = []

    def add(self, mat, verts, faces, smooth=False):
        n = len(self.v)
        self.v.extend(verts)
        i = self.slots.setdefault(mat, len(self.slots))
        for face in faces:
            if smooth:
                self.smooth.append(len(self.faces))
            self.faces.append(tuple(n + a for a in face))
            self.indices.append(i)

    def box(self, m, x, y, z, w, d, h):
        self.add(m, [(x+a*w*.5, y+b*d*.5, z+c*h*.5) for c in (-1,1)
                     for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],
                 ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

    def pane(self, m, x, y, z, w, h):
        self.add(m, [(x+a*w*.5,y,z+b*h*.5) for a,b in
                     ((-1,-1),(1,-1),(1,1),(-1,1))], [(0,1,2,3)])

    def finish(self, collection, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.faces)
        for m in self.slots:
            mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index', self.indices)
        for i in self.smooth:
            mesh.polygons[i].use_smooth = True
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        return obj


def _rgb(hexcode):
    return tuple(((int(hexcode[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)


def _material(label, color, rough=.65, metal=0, light=None):
    m = bpy.data.materials.new('教室 · '+label)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color = _rgb(color)
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    if light:
        tint, day, study, snow = light
        p.inputs['Emission Color'].default_value = _rgb(tint)
        val = p.inputs['Emission Strength']
        for f, value in ((1,day),(1008,day),(1009,study),(1104,study),(1105,snow)):
            val.default_value = value
            val.keyframe_insert(data_path='default_value', frame=f)
        # The subtle fill represents indirect light inside closed rooms.
        # Keep small glowing surfaces out of Cycles' explicit light sampler.
        m.cycles.emission_sampling = 'NONE'
    return m


def _pane_material(i, color):
    """A single thin pane with Fresnel reflection, no nested refraction shells."""
    m = bpy.data.materials.new('南窗 · 透景 %02d' % i)
    m.use_nodes = True
    m.diffuse_color = (.073,.111,.131,1)
    nt = m.node_tree
    nt.nodes.clear()
    def node(kind,x,y):
        n = nt.nodes.new('ShaderNode'+kind)
        n.location = x,y
        return n
    link = nt.links.new
    pos = node('NewGeometry',-960,180)
    wav = node('TexNoise',-740,200)
    wav.inputs['Scale'].default_value = 1.26
    wav.inputs['Detail'].default_value = 1.4
    link(pos.outputs['Position'],wav.inputs['Vector'])
    bump = node('Bump',-500,100)
    bump.inputs['Distance'].default_value = .009
    bump.inputs['Strength'].default_value = .31
    link(wav.outputs['Fac'],bump.inputs['Height'])
    gloss = node('BsdfAnisotropic',-248,-55)
    gloss.inputs['Roughness'].default_value = .049+.012*i
    gloss.inputs['Color'].default_value = (.91,.96,.99,1)
    link(bump.outputs['Normal'],gloss.inputs['Normal'])
    fr = node('Fresnel',-240,365)
    fr.inputs['IOR'].default_value = 1.70 + i*.066
    link(bump.outputs['Normal'],fr.inputs['Normal'])
    trans = node('BsdfTransparent',-245,164)
    trans.inputs['Color'].default_value = _rgb(color)
    mix = node('MixShader',20,160)
    for k,n in enumerate((fr,trans,gloss)):
        link(n.outputs[0],mix.inputs[k])
    link(mix.outputs[0],node('OutputMaterial',250,160).inputs[0])
    return m


def _islands(bm):
    for v in bm.verts:
        if v.tag:
            continue
        v.tag = True
        vs = [v]
        for a in vs:
            for edge in a.link_edges:
                b = edge.other_vert(a)
                if not b.tag:
                    b.tag = True
                    vs.append(b)
        pts = [v.co for v in vs]
        lo = Vector(tuple(map(min, zip(*pts))))
        hi = Vector(tuple(map(max, zip(*pts))))
        yield vs, (lo+hi)*.5, hi-lo


def _openings(obj, walls, is_wall):
    """Select entire disconnected pieces by role and extent, never face index."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    remove = []
    checked = 0
    for verts, (x,y,z), (w,d,h) in _islands(bm):
        mat = mesh.materials[verts[0].link_faces[0].material_index]
        if is_wall:
            if w>130 and h>22:
                # Pull back the very large solid that used to fill the entire school.
                for v in verts:
                    if v.co.y<99:
                        v.co.y = 99.75
                checked += 1
            elif h>22 and abs(x)<55:
                remove.extend(verts)
                checked += 1
            elif w>130 and d>14 and h<1.3 and (h<.03 or z<1):
                # The plinth and horizontal scoring used to slice through the rooms.
                remove.extend(verts)
                for s in (-1,1):
                    walls.box(mat,0,y+s*(d-.18)*.5,z,w,.18,h)
                    walls.box(mat,s*(w-.18)*.5,y,z,.18,d-.36,h)
        elif y<93 and abs(x)<55.5:
            name = mat.name
            old_shade = name=='窗洞' and (w>3 or abs(w-.767)<.002)
            old_frame = name=='窗框 · 铝灰' and (h>1.4 or w>3 or abs(h-.43)<.001)
            if old_shade or old_frame or name.startswith(('课室入夜 · ', '窗帘 · ', '教学楼 · 压条胶边')):
                remove.extend(verts)
                if old_shade and w>3:
                    checked += 1
    if checked != (6 if is_wall else 60):
        bm.free()
        raise ValueError('当前主楼尺寸与 v1.0.0 不一致，停止修改 '+obj.name)
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def _folds(batch, mat, rng, x, y, z, direction, width):
    # Soft, slanted, uneven gathers behind the frame. The fabric never crosses
    # the glass plane, even on the more bunched curtains.
    n = max(10,round(width/.024))
    phase = rng.random()*math.tau
    waves = rng.uniform(7.,10.) * min(1,width/.92)
    drift = rng.uniform(-.063,.058)
    floor = rng.uniform(.89,.965)
    rows = 5
    verts = []
    faces = []
    for i in range(n+1):
        u = i/n
        for j in range(rows+1):
            v = j/rows
            theta = phase+u*waves*math.tau+.58*math.sin(7*u+v*2.7)+.16*v
            hem = (.008*math.sin(theta)+.014*math.sin(u*8+phase))*v
            s = (width+drift*v+.028*math.sin(5*v)*v)*u
            ripple = (.046+.022*v)*math.cos(theta)+.007*math.cos(theta*2+.35)
            verts.append((x+direction*s,y+.409+ripple,z+.563-(.563+floor)*v+hem))
            if i and j:
                q = len(verts)-1
                face = (q-rows-2,q-rows-1,q,q-1)
                faces.append(face if direction>0 else face[::-1])
    batch.add(mat,verts,faces,True)


def apply():
    s = bpy.context.scene
    if '细化 · 教学楼' in bpy.data.collections:
        raise ValueError('教学楼已细化')
    rng = random.Random(865891)
    leaves = random.Random(1267)
    c = bpy.data.collections.new('细化 · 教学楼')
    s.collection.children.link(c)
    walls, windows, cloth, rooms, fittings = (Parts() for _ in range(5))
    _openings(s.objects['主楼 · 象牙色墙面与绛红水平线'],walls,True)
    for wing in ('西','东'):
        _openings(s.objects[wing+'翼 · 六层窗格、窗帘与空调外机'],walls,False)
    plaster = bpy.data.materials['教学楼 · 暖白面砖']
    frame = bpy.data.materials['窗框 · 铝灰']
    seal = bpy.data.materials['教学楼 · 压条胶边']
    glazing = [_pane_material(i,color) for i,color in enumerate(
        ('d9e7e9','cddddd','c3d3dc','d4dfe5'))]
    paint = _material('橄榄灰墙裙','789592')
    floor = _material('地砖','92887a')
    wood = _material('书桌 · 榉木','ac8359')
    edge = _material('铝合金 · 滑轨','838c8b',.31,.61)
    door = _material('后门 · 浅栗木','8d6650')
    board = _material('墨绿板面','254039')
    fixture = _material('灯盘与吊杆','939593',.38,.32)
    book = [_material('封面 '+str(i),col) for i,col in enumerate(('9ab6ca','995744','ece3d2'))]
    paper = _material('书页','e1d7bd',.84)
    chalk = _material('粉笔','d4dacd',.97)
    dark = _material('桌脚护套与拉手','322f2c',.55)
    # Two broad artificial fill lamps on the plaza used to mirror as white
    # discs at eye height across the glazing. Keep their diffuse contribution.
    for ob in s.objects:
        if ob.type=='LIGHT' and ob.name.startswith('旗台 · 侧光'):
            ob.visible_glossy=False
    palettes = []
    for j,(tint,study,snow) in enumerate([
            ('edf4fb',.005,.002),('f5efdb',.87,.13),('d5ecff',1.2,.55),('e6eeff',.62,.06)]):
        def lit(name,col,k,day):
            return _material(name+' '+str(j), col, light=(tint,day,k*study,k*snow))
        lining = lit('墙面','d3cfc2',.61,.013)
        ceiling = lit('顶棚','dedcd2',.76,.012)
        lamps = lit('灯管','f3f1e6',4.4,.046)
        high = lit('走廊气窗','596568',.085,.073)
        colors = ('a3b0b5','8e9b9f','d0cbbd','afb3aa')
        fabrics = [lit('棉布帘 '+str(i),v,.22+i*.024,.022) for i,v in enumerate(colors)]
        for fabric in fabrics:
            fabric.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.31
        palettes.append((lining,ceiling,lamps,high,fabrics))

    # Outside the classroom bays retain the full-depth masonry and end recesses.
    walls.box(plaster,0,95.425,11.26,19.30,8.65,23.02)
    for side in (-1,1):
        walls.box(plaster,side*61.7,96.175,11.30,10.6,7.15,22.96)
    limits = (9.65,18.9,27.6,37.4,47.,56.4)
    for side in (-1,1):
        for i,y in enumerate((91.1,92.6,91.64,92.6,91.64)):
            x = side*(14.24+9.25*i)
            left,right = sorted((side*limits[i],side*limits[i+1]))
            a,b = (-.18,22.78) if y>92 else (-.25,22.77)
            def strip(x1,x2,z1,z2,depth=.23):
                walls.box(plaster,(x1+x2)/2,y+depth/2,(z1+z2)/2,x2-x1,depth,z2-z1)
            strip(left,x-3.54,a,b)
            strip(x-.41,x+.41,a,b)
            strip(x+3.54,right,a,b)
            for bound in (left,right):
                xc = bound+(.061 if bound==left else -.061)
                walls.box(plaster,xc,(y+.23+99.75)/2,(a+b)/2,.122,99.75-y-.23,b-a)
            base = a
            for k in range(6):
                z = 2.31+k*3.61
                for sign in (-1,1):
                    xc = x+sign*1.975
                    strip(xc-1.565,xc+1.565,base,z-1.034)
                    if k==5:
                        strip(xc-1.565,xc+1.565,z+1.128,b)
                base = z+1.128
                # Each room has a consistent study-light colour, including the
                # room surfaces seen through open sliding sashes.
                idx = rng.choice((0,0,0,1,2,2,3))
                lining,ceiling,lamps,high,fabrics = palettes[idx]
                shade = rng.choice(fabrics)
                for sign in (-1,1):
                    xc = x+sign*1.975
                    win = windows.box
                    for dx in (-1.562,1.562):
                        win(frame,xc+dx,y-.018,z+.047,.068,.334,2.174)
                    for dz in (-1.012,.554,1.107):
                        win(frame,xc,y-.025,z+dz,3.116,.302,.057)
                    for dz in (-.975,.52):
                        win(seal,xc,y-.085,z+dz,3.061,.128,.021)
                    win(edge,xc,y-.17,z-1.022,3.182,.077,.034)
                    if k==0:
                        for dx in (-1.552,1.552):
                            for dz in (-.828,.378):
                                win(edge,xc+dx,y-.229,z+dz,.047,.158,.044)
                    # Fixed outside leaves, two travelling inside leaves.
                    slide = rng.choice((-1,1)) if k and rng.random()<.38 else 0
                    glass = rng.choice(glazing)
                    for j in (-1,1):
                        for fixed in (True,False):
                            gap = rng.uniform(.145,.542) if j==slide and not fixed else 0.
                            xx = xc+j*(1.155 if fixed else .388+gap)
                            yy = y-(.106 if fixed else .041)
                            for offset in (-.372,.372):
                                win(frame,xx+offset,yy,z-.226,.033,.061,1.488)
                                win(seal,xx+offset*.941,yy-.009,z-.226,.011,.017,1.463)
                            if not fixed:
                                win(edge,xx-j*.367,yy+.051,z-.31,.026,.046,.175)
                            windows.pane(glass,xx,yy,z-.227,.706,1.49)
                    for j in range(4):
                        xx = xc+(j-1.5)*.774
                        windows.pane(glass,xx,y-.094,z+.832,.764,.508)
                        if j<3:
                            win(frame,xx+.387,y-.108,z+.832,.04,.063,.511)
                    win(edge,xc,y+.424,z+.583,3.254,.049,.044)
                    left_width,right_width = rng.choice(((.15,.33),(.24,.19),(.52,.28),
                                                        (1.08,.25),(.36,1.25),(1.37,1.33)))
                    for j,width in ((-1,left_width),(1,right_width)):
                        width *= rng.uniform(.81,1.09)
                        if j==slide:
                            width = min(width,.51)
                        _folds(cloth,shade,rng,xc+j*1.571,y,z,-j,width)

                r = rooms.box
                width = right-left-.24
                xm = (right+left)/2
                r(lining,xm,99.645,z-.43,width,.175,3.27)
                r(paint,xm,99.533,z-1.51,width,.052,1.095)
                for u in (left+.128,right-.128):
                    r(lining,u,(99.52+y+.24)*.5,z+.072,.014,99.28-y,2.10)
                    r(paint,u,(99.52+y+.24)*.5,z-1.51,.015,99.28-y,1.095)
                r(ceiling,xm,(99.69+y)/2,z+1.174,width,99.69-y,.046)
                r(floor,xm,(99.69+y)/2,z-2.088,width,99.69-y,.047)
                r(door,x+2.92,99.476,z-.99,.947,.076,2.16)
                r(high,x+2.92,99.433,z-.381,.68,.017,.58)
                for kx in (-.483,.483):
                    r(edge,x+2.92+kx,99.451,z-.999,.038,.116,2.19)
                r(edge,x+2.92,99.451,z+.103,1.004,.116,.039)
                r(dark,x+2.51,99.418,z-1.101,.047,.066,.137)
                r(edge,x+2.56,99.385,z-1.082,.138,.022,.023)
                for j in range(6):
                    r(high,x-2.85+j*.938,99.527,z+.568,.869,.074,.53)
                yc=(99.66+y)*.5
                r(board,left+.179,yc,z-.313,.09,3.65,1.31)
                r(edge,left+.216,yc,z-.974,.16,3.71,.056)
                r(edge,left+.194,yc,z+.342,.082,3.71,.032)
                for sy in (-1.83,1.83):
                    r(edge,left+.194,yc+sy,z-.313,.082,.039,1.31)
                r(wood,left+.258,yc-.68,z-.917,.07,.136,.056)
                for sy in (.16,.27,.65):
                    r(chalk,left+.264,yc+sy,z-.939,.014,.084,.014)
                # A chalked geometry exercise with a median and axis ticks.
                def stroke(ay,az,by,bz,b=.0052):
                    dy,dz=by-ay,bz-az
                    n=math.hypot(dy,dz)
                    rooms.add(chalk,[(left+.225,yc+v-t*dz*b/n,z+w+t*dy*b/n)
                                     for v,w,t in ((ay,az,-1),(by,bz,-1),(by,bz,1),(ay,az,1))],[(0,1,2,3)])
                if leaves.random()<.68:
                    stroke(-1.54,-.592,-.13,-.592)
                    stroke(-1.4,-.74,-1.4,.168)
                    stroke(-1.4,-.592,-.74,.103)
                    stroke(-.74,.103,-.246,-.592)
                    for j in range(7):
                        stroke(-.74,.101-.1*j,-.74,.048-.1*j)
                        stroke(-1.23+.153*j,-.592,-1.23+.153*j,-.55)
                for dy in (1.69,4.33):
                    for dx in (-2.5,0,2.5):
                        r(fixture,x+dx,y+dy,z+.872,1.22,.21,.072)
                        r(lamps,x+dx,y+dy,z+.829,1.182,.166,.043)
                        for h in (-.43,.43):
                            r(fixture,x+dx+h,y+dy,z+1.027,.018,.018,.274)
                # The first rows and staggered book stacks read mostly in aerial views.
                for dy in (1.12,2.53,3.45,4.87,5.76):
                    for row in range(6):
                        xx = x-2.28+1.01*row+rng.uniform(-.063,.063)
                        yy = y+dy+rng.uniform(-.064,.064)
                        r(wood,xx,yy,z-1.289,.481,.687,.051)
                        r(edge,xx-.154,yy,z-1.444,.031,.587,.314)
                        for h in (-.232,.232):
                            r(edge,xx,yy+h,z-1.688,.163,.034,.755)
                        # Seats face the board on the west wall. Keep each
                        # seat inside its own row, including the shifted desks.
                        sx=xx+.421
                        r(wood,sx,yy,z-1.625,.365,.387,.036)
                        r(wood,sx+.174,yy,z-1.283,.028,.395,.188)
                        for h in (-.149,.149):
                            r(edge,sx-.123,yy+h,z-1.846,.026,.026,.451)
                            r(edge,sx+.147,yy+h,z-1.655,.024,.026,.826)
                            for leg in (-.123,.147):
                                r(dark,sx+leg,yy+h,z-2.047,.033,.033,.035)
                        if rng.random()<.45:
                            h = rng.uniform(.052,.217)
                            cover = rng.choice(book)
                            qty = round(h/.027)
                            offset = leaves.uniform(-.135,.155)
                            for j in range(qty):
                                w=leaves.uniform(.168,.222)
                                d=w*1.397
                                bx=xx-.05+leaves.uniform(-.023,.023)
                                by=yy+offset+leaves.uniform(-.02,.02)
                                t=h/qty
                                bz=z-1.2635+t*j
                                color=cover if j==qty-1 else leaves.choice(book)
                                r(paper,bx,by,bz+(t-.003)*.5,w,d,t-.003)
                                r(color,bx,by,bz+t-.0015,w+.005,d+.005,.003)
                                r(color,bx-w*.5,by,bz+t*.5,.005,d+.005,t)
                # Round guards sit directly on the original vertical fan grille.
                for j in ((-1,1) if i==0 else (1,)):
                    u = x+side*j*4.08
                    h = z+1.934
                    for q in range(6):
                        fittings.box(edge,u+.431,y-.295,h+.021*q,.009,.278,.009)
                    for radius in (.091,.149,.205):
                        ring = [(u-.078+rr*math.cos(n*math.pi/12),y-.6148,
                                 h+rr*math.sin(n*math.pi/12)) for n in range(24)
                                for rr in (radius-.003,radius+.003)]
                        fittings.add(edge,ring,[(n,n+1,(n+3)%48,(n+2)%48) for n in range(0,48,2)])
    for part,name in ((walls,'南立面 · 窗洞与侧墙'),(windows,'南立面 · 双轨窗与密封条'),
                      (cloth,'教室 · 窗后布帘'),(rooms,'教室 · 纵深与晚自习灯光'),
                      (fittings,'外机 · 护圈与通风条')):
        part.finish(c,name)
    c['说明'] = '窗位、楼层与原工程相同。教室内部为从室外观看而配置，布置和尺度依据画面估算。'
    s.frame_set(s.frame_current)
    return c
