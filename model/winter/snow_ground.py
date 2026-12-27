"""Winter ground layer for Wenhua Road and the front court.

The displacements are generated once, in metres. The same compaction field drives
the colour and gloss of the road, the boot marks and their displaced edges.
"""
import math
import bpy
import numpy as np


def _surface(name, road=False):
    mat = bpy.data.materials.new('冬夜地表 · ' + name)
    mat.diffuse_color = (.75, .795, .826, 1)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.location = (780, 80)
    next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').location = (1090, 80)
    p.inputs['IOR'].default_value = 1.324
    p.inputs['Coat IOR'].default_value = 1.332
    p.inputs['Coat Roughness'].default_value = .199
    ntlink = nt.links.new

    def node(kind, x, y, label=''):
        n = nt.nodes.new('ShaderNode' + kind)
        n.location = (x, y)
        n.label = label
        return n

    def remap(socket, bounds, x, y):
        n = node('MapRange', x, y)
        ntlink(socket, n.inputs[0])
        for idx, val in enumerate(bounds):
            n.inputs[1+idx].default_value = val
        n.clamp = True
        return n.outputs[0]

    position = node('NewGeometry', -1450, -190).outputs['Position']
    a = node('Attribute', -1210, 560, '雪面压实程度')
    a.attribute_name = 'compression'
    grain = node('TexNoise', -965, -330, '细碎雪晶')
    grain.inputs['Scale'].default_value = 193.
    grain.inputs['Detail'].default_value = 1.7
    ntlink(position, grain.inputs['Vector'])
    vec = node('VectorMath', -1220, 36)
    vec.operation = 'MULTIPLY'
    vec.inputs[1].default_value = (.41, 1.45, 1.) if road else (1., 1., 1.)
    ntlink(position, vec.inputs[0])
    n = node('TexNoise', -966, 130, '雪团与消融斑')
    n.inputs['Scale'].default_value = 16.7 if road else 10.1
    n.inputs['Detail'].default_value = 4.9
    n.inputs['Roughness'].default_value = .726
    ntlink(vec.outputs[0], n.inputs['Vector'])
    snow = node('Math', -489, 450)
    snow.operation = 'ADD'
    ntlink(a.outputs['Fac'], snow.inputs[0])
    ntlink(remap(n.outputs[0], (.21, .79, -.35, .387), -716, 110), snow.inputs[1])
    ramp = node('ValToRGB', 52, 446, '新雪 / 湿雪 / 压实雪泥')
    colors = [(.856, .897, .932), (.711, .767, .817),
              (.382, .396, .393) if road else (.506, .572, .645),
              (.128, .128, .12) if road else (.293, .322, .332),
              (.051, .049, .046) if road else (.173, .179, .186)]
    elems = ramp.color_ramp.elements
    for i, t in enumerate([.015, .205, .45, .754, .987]):
        e = elems[0] if i == 0 else (elems[-1] if i == 4 else elems.new(t))
        e.position = t
        e.color = (*colors[i], 1)
    ntlink(snow.outputs[0], ramp.inputs[0])
    ntlink(ramp.outputs[0], p.inputs['Base Color'])
    ntlink(remap(snow.outputs[0], (.04, .93, .804, .311), 361, 273), p.inputs['Roughness'])
    ntlink(remap(snow.outputs[0], (.24, .86, .016, .325), 361, -29), p.inputs['Coat Weight'])
    ice = node('Bump', -401, -334)
    ntlink(grain.outputs['Fac'], ice.inputs['Height'])
    ice.inputs['Distance'].default_value = .00173
    ice.inputs['Strength'].default_value = .36
    clods = node('Bump', 59, -224, '辙边碎雪')
    ntlink(ice.outputs[0], clods.inputs['Normal'])
    ntlink(n.outputs['Fac'], clods.inputs['Height'])
    clods.inputs['Distance'].default_value = .012
    clods.inputs['Strength'].default_value = .47 if road else .334
    ntlink(clods.outputs[0], p.inputs['Normal'])
    return mat


def build(col):
    rng = np.random.default_rng(1226895)
    clean = _surface('庭前初雪')
    slush = _surface('文化路 · 压雪与薄冰', True)
    result = []

    def axis(*points):
        out = [np.linspace(a, b, count, endpoint=False)
               for a, b, count in zip(points[:-2:2], points[2::2], points[1::2])]
        return np.concatenate(out + [np.array([points[-1]], dtype=float)])

    def grid(name, x, y, z, pressure, material):
        # Vertices laid out south to north. Avoid large Python face lists.
        d = bpy.data.meshes.new(name)
        coords = np.stack((x, y, z), axis=2).astype(np.float32)
        d.vertices.add(x.size)
        d.vertices.foreach_set('co', coords.ravel())
        base = np.arange(x.size, dtype=np.int32).reshape(x.shape)[:-1, :-1]
        span = x.shape[1]
        ids = (base[..., None] + np.array((0, 1, span+1, span), dtype=np.int32)).ravel()
        d.loops.add(ids.size)
        d.loops.foreach_set('vertex_index', ids)
        d.polygons.add(base.size)
        d.polygons.foreach_set('loop_start', np.arange(0, ids.size, 4, dtype=np.int32))
        d.polygons.foreach_set('use_smooth', np.ones(base.size, dtype=bool))
        a = d.attributes.new('compression', 'FLOAT', 'POINT')
        a.data.foreach_set('value', np.clip(pressure, 0., 1.).astype(np.float32).ravel())
        d.materials.append(material)
        d.update(calc_edges=True)
        ob = bpy.data.objects.new(name, d)
        col.objects.link(ob)
        result.append(ob)

    def field(x, y, sx, sy):
        # Smoothly interpolated irregularities, in world coordinates.
        u, v = x/sx, y/sy
        i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
        u, v = u-i, v-j
        u, v = u*u*(3.-2.*u), v*v*(3.-2.*v)
        # Wrapping table keeps a sparse far mesh inexpensive.
        noise = rng.uniform(-1., 1., (512, 512))
        def sample(a, b):
            return noise[(j+b) % 512, (i+a) % 512]
        return ((1-u)*sample(0, 0)+u*sample(1, 0))*(1-v) + ((1-u)*sample(0, 1)+u*sample(1, 1))*v

    # Follow multiple overlapping pairs of car wheels. Different traffic
    # directions create independent sets of furrows with a thin berm on each side.
    xs = axis(-218., 47, -53., 57, -22., 412, 32., 51, 62., 53, 226.)
    ys = np.linspace(-21.518, -6.46, 411)
    x, y = np.meshgrid(xs, ys)
    pebbles = field(x, y, .13, .055)
    crust = field(x, y, .71, .284)
    lumps = field(x, y, 2.07, .60)
    press = np.zeros_like(x)
    edge = np.zeros_like(x)
    for centre, strength in [(-8.55, .88), (-8.94, .68), (-9.67, .59),
                             (-11.82, .83), (-12.19, .44), (-12.51, .63),
                             (-15.42, .75), (-15.95, .81), (-16.61, .39),
                             (-18.63, .64), (-19.46, .93), (-19.93, .45)]:
        a, b = rng.uniform(0, math.tau, 2)
        spread = rng.uniform(.705, .865)
        path = centre + .111*np.sin(xs*rng.uniform(.10, .207)+a)
        path += .046*np.sin(xs*.067+b)+.29*np.sin(xs*.025+a)
        width = rng.uniform(.086, .13)
        for side in (-1, 1):
            d = np.abs(y - path - side*spread + pebbles*.016)
            mask = np.exp(-np.square(d/width)*1.11)
            # Uncompressed islands left by the grooves in the tread
            tread = .09*np.cos(xs*43.+b) * np.cos(d*83.)
            pressure = strength*mask*(.902+tread+.125*crust+.136*pebbles)
            press = 1.-(1.-press)*(1.-pressure)
            edge = np.maximum(edge, np.exp(-np.square((d-width*1.23)/.061))*strength)
    # A turning wheel interrupts the otherwise straight grain near the entrance.
    for radius, factor in ((15.6, .57), (17.08, .46)):
        dist = np.abs(np.hypot(x+14.85, y-3.55)-radius)
        mask = factor*np.exp(-np.square(dist/.079))*np.clip((x+23)/13, 0., 1.)
        press = np.maximum(press, mask)
        edge = np.maximum(edge, .63*np.exp(-np.square((dist-.117)/.041))*mask**.17)
    press = np.clip(press, 0, 1)
    margin = np.exp(-np.square((y+6.48)/.36))+np.exp(-np.square((y+21.5)/.42))
    z = -.0745 + .043 + .008*crust + .006*lumps + .0055*pebbles
    z += .015*edge*(.92+.46*pebbles+.4*crust) - .038*press + .016*margin
    # Cover lane paint but let the wet, compressed ice get close to it.
    z = np.maximum(z, -.0708 + .004*(pebbles+1))
    z = np.maximum(z, -.0618 - .047*np.clip(np.abs(y+14.)-.10, 0., 1.))
    grime = .115 + .099*pebbles+.084*crust+.062*lumps+.86*press
    grid('01 · 文化路  /  覆雪、轮胎沟和侧向雪脊', x, y, z, grime, slush)

    # High resolution follows the pedestrian paths. Footprints have a heel,
    # forefoot, narrow arch and little rims of expelled snow, without decals.
    xs = axis(-170., 53, -41., 52, -16., 780, 18., 44, 41., 47, 175.)
    ys = axis(-6.51, 29, -4.78, 116, .01, 19, 2.36)
    x, y = np.meshgrid(xs, ys)
    lumpy = field(x, y, .262, .169)
    particles = field(x, y, .046, .041)
    cover = field(x, y, 2.12, 1.27)
    steps = np.zeros_like(x)
    spray = np.zeros_like(x)

    def shoe(x0, y0, dx, dy, scale, force):
        left, right = np.searchsorted(xs, (x0-.22, x0+.22))
        down, up = np.searchsorted(ys, (y0-.22, y0+.22))
        if left >= right or down >= up:
            return
        ix = np.s_[down:up, left:right]
        u, v = (x[ix]-x0)/scale, (y[ix]-y0)/scale
        a, b = u*dx + v*dy, v*dx-u*dy
        toe = ((a-.048)/.093)**2 + (b/.055)**2
        heel = ((a+.088)/.057)**2 + ((b+.003)/.044)**2
        arch = ((a+.024)/.057)**2 + ((b-.011)/.033)**2
        dist = np.minimum(np.minimum(toe, heel), arch)
        tread = np.clip(1.26-dist*.94, 0., 1.)
        steps[ix] = np.maximum(steps[ix], force*tread)
        spray[ix] = np.maximum(spray[ix], force*np.exp(-np.square((dist-1.73)*.87)))

    def crossing(x0, y0, angle, count):
        size, stride = rng.uniform(.82, 1.11), rng.uniform(.47, .672)
        for step in range(count):
            s = (-1)**step
            yaw = angle + s*.088 + rng.normal(0., .078)
            d = s*rng.uniform(.059, .112)
            dx, dy = math.cos(angle), math.sin(angle)
            shoe(x0+d*dy, y0-d*dx, math.cos(yaw), math.sin(yaw), size, rng.uniform(.66, 1.))
            gait = stride*rng.uniform(.80, 1.16)
            x0 += dx*gait
            y0 += dy*gait
            angle += rng.normal(0., .039)
    for a, b, theta in [(-15.2, -2.15, -.021), (15., -3.01, 3.116),
                         (-14.9, -1.61, -.077), (15.6, -4.64, 3.092),
                         (-15.6, -2.69, -.081), (16.4, -1.23, 3.29)]:
        crossing(a, b, theta, 56)
    for xx in (-4.76, -1.83, .06, .72, 4.16, 8.0):
        crossing(xx, -6.54, rng.uniform(1.21, 1.83), 16)
    for xx, yy in [(-6.2, -1.16), (6.38, -1.3), (8.71, -1.86), (-.52, -.65)]:
        for k in range(27):
            a = rng.uniform(0, math.tau)
            shoe(xx+rng.normal(0, .609), yy+rng.normal(0, .402),
                 math.cos(a), math.sin(a), rng.uniform(.77, 1.03), rng.uniform(.46, .99))
    for s in [-1, 1]:
        for k in range(6):
            d = np.hypot(x-s*(6.1+1.8*k), y+3.9)
            spray += np.exp(-np.square((d-.169)/.082))*.82
    # Ramp rises slightly at the curb. A soft bank remains against the gate.
    edge = np.exp(-np.square((y+6.28)/.163))
    walk = np.exp(-np.square((y+2.66)/1.89))*np.exp(-np.square(x/15.73))
    lip = np.exp(-np.square((y+.329)/.18))
    z = .046+.0093*lumpy+.005*particles+.007*cover+.008*edge+.008*lip
    z += .012*spray-.034*steps + walk*(.004*particles-.0055)
    z = np.maximum(.009, z)
    z -= .044*np.clip((-6.34-y)/.17, 0., 1.)
    z -= .011*np.clip((np.abs(x)-19.2)/.54, 0., 1.)
    pressure = .056+.096*lumpy+.095*particles+.669*steps+.141*walk
    grid('02 · 校门外  /  鞋印、桩边积雪和路沿', x, y, z, pressure, clean)

    xs = axis(-187., 70, -25., 283, 31., 69, 180.)
    ys = axis(-27., 9, -24.7, 40, -21.52, 2, -21.34)
    x, y = np.meshgrid(xs, ys)
    snow = field(x, y, .31, .113)
    z = .023 + .009*snow + .007*field(x, y, 1.68, .55)
    z -= .057*np.clip((y+21.55)/.21, 0., 1.)
    grid('03 · 文化路南  /  人行道', x, y, z, .09+.12*snow, clean)

    # Rear apron and school square have much less traffic.
    xs = axis(-100., 20, -31., 150, 31., 20, 100.)
    ys = axis(2.31, 70, 27., 96, 90.)
    x, y = np.meshgrid(xs, ys)
    drifts = field(x, y, 1.81, 1.14)
    wear = (.32*np.exp(-((np.abs(x)-4.66-.46*np.sin(.14*y))/.58)**2)
            +.26*np.exp(-((np.abs(x)-25.46)/.92)**2))
    z = .045+.012*drifts+.006*field(x, y, .612, .81) - .034*wear
    z -= .008*np.clip((np.abs(x)-31.)/.57, 0., 1.)
    grid('04 · 前庭  /  风积薄雪与步道', x, y, z, .023+wear+.046*drifts, clean)
    return result
