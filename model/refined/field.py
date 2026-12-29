"""南操场。以已发布模型的米制坐标细化运动区，东侧田径场不共用新增面层。"""
import math
import random

import bpy
from mathutils import Vector


class Finish:
    """Append a local wear treatment to the existing packed PBR surface."""

    def __init__(self, target):
        self.tree = target.node_tree
        self.shader = next(n for n in self.tree.nodes if n.type == 'BSDF_PRINCIPLED')
        self.shader.location = (3930, 160)
        for n in self.tree.nodes:
            if n.type == 'OUTPUT_MATERIAL':
                n.location = (4310, 170)
        self.pos = self.node('NewGeometry', 0, 0, '实景坐标 · 米').outputs['Position']

    def node(self, kind, column, row, label=''):
        n = self.tree.nodes.new('ShaderNode' + kind)
        n.location = (1200 + column * 224, 350 - row * 370)
        n.label = label
        return n

    def feed(self, dest, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, dest)
        elif dest.type == 'RGBA' and isinstance(value, (int, float)):
            dest.default_value = (value, value, value, 1.0)
        else:
            dest.default_value = value

    def original(self, name):
        socket = self.shader.inputs[name]
        if socket.is_linked:
            return socket.links[0].from_socket
        return tuple(socket.default_value) if socket.type == 'RGBA' else socket.default_value

    def noise(self, scale, detail, column, row, label, vector=None):
        n = self.node('TexNoise', column, row, label)
        self.feed(n.inputs['Vector'], self.pos if vector is None else vector)
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = .68
        return n.outputs['Fac']

    def remap(self, x, a, b, lo, hi, column, row, label=''):
        n = self.node('MapRange', column, row, label)
        n.clamp = True
        for slot, val in zip(n.inputs, (x, a, b, lo, hi)):
            self.feed(slot, val)
        return n.outputs[0]

    def calc(self, op, a, b, column, row):
        n = self.node('Math', column, row)
        n.operation = op
        self.feed(n.inputs[0], a)
        if b is not None:
            self.feed(n.inputs[1], b)
        return n.outputs[0]

    def vec(self, op, a, b, column, row):
        n = self.node('VectorMath', column, row)
        n.operation = op
        self.feed(n.inputs[0], a)
        self.feed(n.inputs[1], b)
        return n.outputs['Value' if op == 'DISTANCE' else 'Vector']

    def mix(self, a, b, w, column, row, label='', blend='MIX'):
        n = self.node('MixRGB', column, row, label)
        n.blend_type = blend
        for slot, val in zip(n.inputs, (w, a, b)):
            self.feed(slot, val)
        return n.outputs[0]

    def bump(self, height, strength, depth):
        n = self.node('Bump', 10, 4)
        self.feed(n.inputs['Height'], height)
        self.feed(n.inputs['Distance'], depth)
        self.feed(n.inputs['Strength'], strength)
        if self.shader.inputs['Normal'].is_linked:
            self.feed(n.inputs['Normal'], self.original('Normal'))
        self.feed(self.shader.inputs['Normal'], n.outputs[0])


def _turf(mat, band):
    # Reference 879 has two greens of similar hue. In 863, worn areas expose
    # grey-green backing and granules, especially at the goalmouths.
    f = Finish(mat)
    rgb = [(0.100, .181, .053, 1), (.179, .257, .076, 1), (.092, .159, .052, 1)][band]
    mat.diffuse_color = rgb
    for n in f.tree.nodes:
        if n.type == 'VALTORGB' and n.name == 'Color Ramp':
            for stop, gain in zip(n.color_ramp.elements, (.72, 1.28)):
                stop.color = tuple(c*gain for c in rgb[:3]) + (1,)
    # The field-specific noise is continuous across the 22 original rolls.
    grain = f.noise(44., 1.9, 1, 4, '草丝断面')
    tufts = f.noise(5.2, 4.8, 1, 2, '倒伏与填充颗粒')
    density = f.remap(tufts, .28, .7, .60, 1.30, 3, 2)
    mottling = f.remap(grain, .29, .71, .50, 1.44, 3, 4)
    p = f.vec('SUBTRACT', f.pos, (77, -130, 0), 1, 0)
    n = f.node('VectorMath', 2, 0)
    n.operation = 'ABSOLUTE'
    f.feed(n.inputs[0], p)
    goal = f.vec('DISTANCE', n.outputs[0], (0, 51, 0), 3, 0)
    center = f.vec('DISTANCE', p, (0, 0, 0), 3, 1)
    worn = f.calc('MINIMUM', goal, center, 4, 0)
    traffic = f.remap(worn, 1., 11., .60, .19, 5, 0, '门前与中圈踩踏')
    patches = f.noise(.78, 6.2, 4, 3, '局部褪色')
    clear = f.remap(patches, .45, .625, 0., 1., 5, 3)
    wear = f.calc('MULTIPLY', clear, traffic, 6, 2)
    base = f.mix(f.original('Base Color'), (.223, .227, .127, 1), wear, 7, 0, '受损草皮')
    base = f.mix(base, density, .75, 8, 0, '纤维束', 'MULTIPLY')
    base = f.mix(base, mottling, .72, 9, 0, '填充胶粒', 'MULTIPLY')
    f.feed(f.shader.inputs['Base Color'], base)
    f.feed(f.shader.inputs['Sheen Weight'], .073)
    f.feed(f.shader.inputs['Sheen Tint'], (.31, .37, .18, 1))
    f.bump(grain, .23, .006)


def _track(mat, oval):
    f = Finish(mat)
    grain = f.noise(125, 2.1, 1, 4, 'EPDM 胶粒')
    wear = f.noise(3.9, 4.3, 1, 2, '鞋底摩擦')
    rubber = f.remap(grain, .34, .63, .56, 1.42, 6, 4)
    staining = f.remap(wear, .28, .71, .78, 1.15, 6, 3)
    base = f.original('Base Color')
    if oval:
        # Distance to the straight centre segment yields the same radius on
        # the straights and both bends, including their tangent points.
        q = f.vec('MINIMUM', f.pos, (77, -87.805, 0), 1, 0)
        q = f.vec('MAXIMUM', q, (77, -172.195, 0), 2, 0)
        r = f.vec('DISTANCE', f.pos, q, 3, 0)
        offset = f.remap(wear, .18, .82, -36.64, -36.36, 3, 2)
        phase = f.calc('ADD', r, offset, 4, 0)
        phase = f.calc('MULTIPLY', phase, math.tau/1.22, 5, 0)
        path = f.calc('COSINE', phase, None, 6, 0)
        central = f.remap(path, -.94, .80, .30, .0, 7, 0, '跑道中央磨痕')
        use = f.remap(r, 37, 46, 1., .48, 7, 1, '内圈磨损较重')
        w = f.calc('MULTIPLY', use, central, 8, 0)
        base = f.mix(base, (.175, .058, .039, 1), w, 9, 0, '踩踏压实')
    base = f.mix(base, staining, .83, 10, 0, '摩擦色差', 'MULTIPLY')
    base = f.mix(base, rubber, .82, 11, 0, '塑胶面', 'MULTIPLY')
    f.feed(f.shader.inputs['Base Color'], base)
    rough = f.mix(f.original('Roughness'), .71, .45, 9, 2, '湿干交界')
    f.feed(f.shader.inputs['Roughness'], rough)
    f.bump(grain, .36, .0028)


def _markings(ob, is_pitch):
    # Decals were 2–15 mm above their supporting surfaces. Preserve original
    # crossing order while eliminating false grazing shadows under the lines.
    ob.visible_shadow = False
    if is_pitch:
        first, z, step = .033, .02346, .00013
    else:
        first, z, step = .011, .0030, .00014
    for v in ob.data.vertices:
        v.co.z = z - ob.location.z + round((v.co.z - first)*1000)*step
    ob.data.update()
    mat = ob.data.materials[0].copy()
    mat.name = '体 · 场地白色草丝' if is_pitch else '体 · 渗入式分道漆'
    ob.data.materials[0] = mat
    f = Finish(mat)
    grain = f.noise(177. if is_pitch else 125., 2.1, 1, 3, '纤维与颗粒')
    mottled = f.noise(24, 4., 1, 0, '掉色边缘')
    mask = f.calc('MULTIPLY', grain, mottled, 3, 0)
    worn = f.remap(mask, .205, .334, .048, .91 if is_pitch else .8, 5, 0)
    ground = (.103, .129, .048, 1) if is_pitch else (.4, .089, .058, 1)
    finish = f.mix(f.original('Base Color'), ground, worn, 7, 0, '标线磨损')
    f.feed(f.shader.inputs['Base Color'], finish)
    f.bump(grain, .41, .004 if is_pitch else .0026)


def _tiers(mat):
    f = Finish(mat)
    sep = f.node('SeparateXYZ', 1, 0)
    f.feed(sep.inputs[0], f.pos)
    # Distance from the junction between two rows. Works on both the tread
    # and the riser, even when opposite wings share a single material.
    depth = f.calc('SUBTRACT', 24.22, sep.outputs['X'], 2, 0)
    x = f.calc('DIVIDE', depth, .948, 3, 0)
    z = f.calc('DIVIDE', sep.outputs['Z'], .432, 3, 1)
    row = f.calc('SUBTRACT', z, x, 4, 0)
    dirt = f.remap(row, .035, .42, .48, .0, 5, 0, '梯座内角积灰')
    chips = f.remap(row, .73, .96, .0, .28, 5, 1, '踏面边缘')
    coord = f.vec('MULTIPLY', f.pos, (4.3, 4.6, .83), 1, 2)
    rain = f.noise(1.45, 4.2, 2, 2, '泄水与粉化', coord)
    dirt = f.calc('MULTIPLY', dirt, f.remap(rain, .31, .63, .20, 1, 4, 2), 6, 0)
    wear = f.noise(16., 3.5, 4, 4, '边沿掉漆')
    chips = f.calc('MULTIPLY', chips, f.remap(wear, .45, .66, 0., 1., 5, 3), 6, 1)
    base = f.mix(f.original('Base Color'), (.076, .082, .068, 1), dirt, 7, 0, '积尘')
    base = f.mix(base, (.49, .44, .36, 1), chips, 8, 0, '露底水泥')
    fade = f.remap(rain, .29, .70, .82, 1.09, 6, 2)
    base = f.mix(base, fade, .83, 9, 0, '水渍', 'MULTIPLY')
    f.feed(f.shader.inputs['Base Color'], base)


class Batch:
    """Group small details per region without creating thousands of objects."""

    def __init__(self, collection):
        self.collection = collection
        self.verts, self.faces, self.indices, self.mats = [], [], [], []

    def add(self, mat, pts, faces):
        if mat not in self.mats:
            self.mats.append(mat)
        offset = len(self.verts)
        self.verts.extend(pts)
        self.faces.extend(tuple(offset+j for j in f) for f in faces)
        self.indices.extend([self.mats.index(mat)]*len(faces))

    def box(self, mat, center, size):
        x, y, z = center
        a, b, c = [v*.5 for v in size]
        v = [(x+i*a,y+j*b,z+k*c) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.add(mat, v, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def tube(self, mat, a, b, radius, sides=8):
        a, b = Vector(a), Vector(b)
        axis = (b-a).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        pts = [p + radius*(u*math.cos(j*math.tau/sides)+v*math.sin(j*math.tau/sides))
               for p in (a, b) for j in range(sides)]
        faces = [(j,(j+1)%sides,(j+1)%sides+sides,j+sides) for j in range(sides)]
        self.add(mat, pts, faces+[tuple(reversed(range(sides))),tuple(range(sides,sides*2))])

    def done(self, name):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.verts, [], self.faces)
        for mat in self.mats:
            data.materials.append(mat)
        data.polygons.foreach_set('material_index', self.indices)
        data.update()
        ob = bpy.data.objects.new(name, data)
        self.collection.objects.link(ob)
        return ob


def _center_fibers(collection):
    # Fill only the gap originally left in the dense pitch patch for the
    # halfway stripe. Neither the leather nor the original blades are changed.
    b = Batch(collection)
    rng = random.Random(73802)
    U = rng.uniform
    white = bpy.data.materials['体 · 石灰线'].copy()
    white.name = '体 · 中线纤维 · 象牙白'
    p = next(n for n in white.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (.65, .626, .53, 1)
    green = [bpy.data.materials['草丝 · '+str(i)] for i in (2,3,4,5)]
    grit = bpy.data.materials['草坪填充 · 1']
    for _ in range(5250):
        x = rng.gauss(92., 1.14)
        y = U(-.078, .078)
        if x < 89 or x > 96:
            continue
        edge = .056 + .0022*math.sin(x*87) + U(-.002, .002)
        is_white = abs(y) < edge
        m = white if is_white else rng.choice(green)
        if rng.random() < .07:
            m = grit
        y -= 130.
        h = U(.004, .014) * min(1., x-89, 96-x)
        if h < .001:
            continue
        if m == grit:
            h = min(.003, h)
        for __ in range(2):
            angle = U(0,math.tau)
            u, v = math.cos(angle), math.sin(angle)
            w = U(.00039,.00109)
            d = U(.24,1.18)*h
            a = (x-v*w, y+u*w, .02285)
            c = (x+v*w, y-u*w, .02285)
            mid = (x+u*d*.35,y+v*d*.35,.023+h*.62)
            left = (mid[0]-v*w*.71,mid[1]+u*w*.71,mid[2])
            right = (mid[0]+v*w*.71,mid[1]-u*w*.71,mid[2])
            b.add(m,[a,c,right,left,(x+u*d,y+v*d,.023+h)],[(0,1,2,3),(3,2,4)])
    return b.done('中线 · 白色纤维与磨损接边')


def _drains(collection):
    # Continue the original perforated rubber covers around the two bends.
    b = Batch(collection)
    cover = bpy.data.materials['体 · 橡胶盖板']
    hole = bpy.data.materials['体 · 橡胶沟槽阴面']
    r = 36.268
    num = round(math.pi*r/.844)
    unit = math.pi/num
    for sign in (-1,1):
        cy = -130 + sign*42.195

        def patch(m, start, end, ri, ro, z):
            pts = [(77+rad*math.cos(a), cy+rad*math.sin(a), z)
                   for a,rad in ((start,ri),(start,ro),(end,ro),(end,ri))]
            b.add(m, pts, [(0,1,2,3)])

        for j in range(num):
            start = (math.pi if sign < 0 else 0)+j*unit
            patch(cover, start, start+unit, r-.18, r+.18, .0074)
            patch(hole, start, start+.012/r, r-.173, r+.173, .0086)
            for k in range(6):
                a = start+(k+.5)*unit/6
                for off in (-.102,0,.102):
                    patch(hole,a-.0415/r,a+.0415/r,r+off-.014,r+off+.014,.0086)
    return b.done('跑道 · 两端弧形盖板与三列排水槽')


def _stand(collection):
    b = Batch(collection)
    metal = bpy.data.materials['体 · 桁架 · 热镀锌角钢']
    gray = bpy.data.materials['体 · 承重柱 · 银灰漆']
    dark = bpy.data.materials['体 · 暗色钢材']
    seam = bpy.data.materials['体 · 踏面 · 分缝']
    # Panels and slip joints on the podium, following its existing edge.
    for i in range(1,19):
        b.box(seam, (12.235+i*12.19/19,-130.,2.5664), (.008,17.06,.001))
    for i in range(1,27):
        b.box(seam,(18.33,-138.54+i*17.08/27,2.5666),(12.18,.008,.001))
    # Closure strip below the folded fascia and return joints on its ends.
    b.box(dark,(25.169,-130,7.971),(.015,18.24,.023))
    for i in range(-5,6):
        y = -130+i*1.525
        b.box(metal,(25.169,y,8.496),(.008,.012,1.014))
    for sign in (-1,1):
        for i in range(1,8):
            x = 14.125 + i*10.96/8
            z = 8.326 + (x-14.125)*.063
            b.box(metal,(x,-130+sign*9.129,z-.52),(.016,.012,1.02))
        # The rear gutter joins the two existing rainwater pipes. Catch boxes
        # surround their exposed ends, just above the corrugated sheets.
        y = -130+sign*7.17
        b.box(metal,(14.382,y,8.407),(.30,.38,.076))
        b.box(dark,(14.382,y,8.446),(.214,.31,.003))
        for dx in (-.066,0,.066):
            b.box(gray,(14.382+dx,y,8.451),(.019,.329,.012))
        # Small conduit and fixing clips behind each column speaker.
        y = -130+sign*7.684
        b.tube(dark,(22.905,y,6.98),(22.905,y,8.185),.012)
        b.tube(dark,(22.905,y,8.185),(22.72,y,8.395),.012)
        for z in (7.18,7.67,8.08):
            b.box(metal,(22.909,y,z),(.048,.079,.024))
        # Tie both feet of each rear loudspeaker back to the parapet.
        # The painted wall face is at x=12.5775, the feet end at z=5.285.
        for j in range(4):
            center = -130+sign*(13.65+11.9*j)
            for yy in (center-.226,center+.226):
                b.box(gray,(12.59,yy,5.203),(.032,.143,.446))
                b.box(gray,(12.886,yy,5.259),(.614,.099,.057))
                b.tube(metal,(12.594,yy,5.077),(13.126,yy,5.245),.032)
                for z in (5.021,5.376):
                    b.tube(dark,(12.605,yy,z),(12.623,yy,z),.017,6)
            b.tube(dark,(12.568,center,5.48),(13.073,center,5.68),.012)
    for x in (14.248,14.522):
        b.box(metal,(x,-130,8.393),(.014,17.96,.097))
    b.box(metal,(14.385,-130,8.39),(.26,17.96,.012))
    for i in range(-8,9):
        b.box(gray,(14.385,-130+i*1.014,8.445),(.309,.028,.012))
    # Thin drain surrounds and fasteners on the three rows of existing vents.
    for sign in (-1,1):
        for row in (1,5,9):
            x = 24.22 - .948*row
            z = .432*(row+1)-.215
            for k in range(3):
                y = -130+sign*(17.85+k*14.4+(-2.27 if k%2 else 2.27))
                for s in (-1,1):
                    b.box(metal,(x+.017,y+s*.23,z),(.024,.018,.202))
                    b.box(metal,(x+.017,y,z+s*.098),(.024,.475,.013))
                    b.tube(dark,(x+.027,y+s*.23,z),(x+.033,y+s*.23,z),.008)
    return b.done('西看台 · 铺装、雨斗、音箱线与泄水格栅')


def apply():
    """Apply once to the v1.0.0 campus scene. No operators or file I/O."""
    title = '细化 · 运动场'
    if title in bpy.data.collections:
        return
    obj = bpy.data.objects
    track = obj['01  |  南区 · 砖红跑道与两端半圆区']
    pitch = obj['03  |  南区 · 磨损人工草坪']
    group = bpy.data.collections.new(title)
    bpy.context.scene.collection.children.link(group)
    # The original inner semicircle overlapped the first 18 mm of the
    # innermost lane. Bring its surface beneath the track before lowering paint.
    for face in track.data.polygons:
        if len(face.vertices) > 100 and abs(face.center.z-.006)<.0001:
            for idx in face.vertices:
                track.data.vertices[idx].co.z = .00165
    track.data.update()
    for i,m in enumerate(track.data.materials):
        if m.name in ('体 · 橘红聚氨酯', '体 · 起跑区'):
            local = m.copy()
            local.name = '南区 · '+m.name[4:]
            track.data.materials[i] = local
            _track(local, '聚氨酯' in m.name)
    for i,m in enumerate(pitch.data.materials):
        local = m.copy()
        local.name = '南区 · 草坪卷材 '+str(i+1)
        pitch.data.materials[i] = local
        _turf(local,i)
    _markings(obj['02  |  南区 · 400 m 跑道与分道线'],False)
    _markings(obj['04  |  南区 · 中圈与边线'],True)
    for color in ('天蓝','粉红','湖绿'):
        _tiers(bpy.data.materials['体 · 台面漆 · '+color])
    _drains(group)
    _center_fibers(group)
    _stand(group)
