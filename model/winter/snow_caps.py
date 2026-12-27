"""Fresh snow on the south entrance. Geometry follows entry.py, in metres.

Use build(col) in the loaded campus file. No operators or original data edits.
"""
import bpy
import random
from math import sin, cos, pi, tau, sqrt, ceil


def _powder():
    m = bpy.data.materials.new('新雪 · 门楣的细晶与融雪边')
    m.use_nodes = True
    m.diffuse_color = (.83, .89, .95, 1)
    nt = m.node_tree
    link = nt.links.new
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['IOR'].default_value = 1.31
    bs.inputs['Roughness'].default_value = .72
    if 'Sheen Weight' in bs.inputs:
        bs.inputs['Sheen Weight'].default_value = .145
        bs.inputs['Sheen Roughness'].default_value = .53

    def node(kind, x, y):
        a = nt.nodes.new('ShaderNode' + kind)
        a.location = (x, y)
        return a

    coords = node('TexCoord', -1190, 320)

    def field(y, scale, detail):
        a = node('TexNoise', -932, y)
        a.inputs['Scale'].default_value = scale
        a.inputs['Detail'].default_value = detail
        a.inputs['Roughness'].default_value = .64
        link(coords.outputs['Object'], a.inputs['Vector'])
        return a.outputs['Fac']

    # Centimetre-scale crust under sub-millimetre ice crystals.
    lumps = field(400, 22, 3.7)
    grain = field(30, 159, 2.25)
    flecks = field(-337, 1090, 1.4)
    ramp = node('ValToRGB', -588, 398)
    for stop, pos, rgb in zip(ramp.color_ramp.elements, (.19, .83),
                              ((.685, .76, .843, 1), (.922, .95, .985, 1))):
        stop.position, stop.color = pos, rgb
    link(lumps, ramp.inputs['Fac'])
    link(ramp.outputs[0], bs.inputs['Base Color'])
    rough = node('MapRange', -326, 195)
    for i, val in enumerate((.45, .777, .774, .215), 1):
        rough.inputs[i].default_value = val
    rough.clamp = True
    link(grain, rough.inputs[0])
    link(rough.outputs[0], bs.inputs['Roughness'])
    last = None
    for i, (height, strength, scale) in enumerate(((lumps, .38, .0037),
                                                  (grain, .35, .00116),
                                                  (flecks, .27, .00026))):
        b = node('Bump', -693+i*220, -167-i*100)
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = scale
        link(height, b.inputs['Height'])
        if last is not None:
            link(last, b.inputs['Normal'])
        last = b.outputs['Normal']
    link(last, bs.inputs['Normal'])
    return m


def build(col):
    rng = random.Random(896900)
    rnd = rng.uniform
    snow = _powder()
    verts, faces, objects = [], [], []

    def link_part(name):
        mesh = bpy.data.meshes.new('门前雪 · ' + name)
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(snow)
        mesh.polygons.foreach_set('use_smooth', [True] * len(faces))
        mesh.update()
        obj = bpy.data.objects.new(mesh.name, mesh)
        col.objects.link(obj)
        objects.append(obj)
        verts.clear()
        faces.clear()

    def sheet(w, d, height, surface, spacing=.042, mask=None):
        """Closed draped cap. The local surface maps (u, v, displacement) to XYZ."""
        nx = max(6, ceil(w / spacing))
        ny = max(6, ceil(d / spacing))
        a, b, c = [rnd(0., tau) for _ in range(3)]
        first = len(verts)
        radius = min(.83 * height, w * .26, d * .26)
        # Parameter samples gather at the lip so the last roll reads in silhouette.
        def param(i, n):
            t = i / n
            return t - .63 * sin(t*tau) / tau

        us = [param(i, nx) for i in range(nx+1)]
        vs = [param(i, ny) for i in range(ny+1)]
        for j, v in enumerate(vs):
            for i, u in enumerate(us):
                x, y = w*u, d*v
                dist = min(x, w-x, y, d-y)
                q = max(0., 1.-dist/radius)
                lip = sqrt(max(0., 1.-q*q))
                cloud = (.078*sin(7*x+3*y+a) + .064*sin(17*y-10*x+b)
                         + .043*sin(33*x+23*y+c)+.033*sin(94*y-56*x+c)
                         + rnd(-.036, .035))
                fall = .105 * sin(68*x+37*y+a)*q
                rise = height*(.346+.654*lip+cloud+fall)
                if mask is not None:
                    rise *= mask(u, v)
                vert = surface(u, v, rise)
                verts.append(vert)
                if i and j:
                    m = first+j*(nx+1)+i
                    faces.append((m-nx-2, m-nx-1, m, m-1))
        rim = ([(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] +
               [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)])
        boundary = [first+j*(nx+1)+i for i,j in rim]
        underside = len(verts)
        for i,j in rim:
            u, v = us[i], vs[j]
            # Turn the wind-scalloped margin back into the supporting surface.
            h = height * rnd(.145, .307)
            du, dv = min(.46, h/w), min(.46, h/d)
            verts.append(surface(u+(1-2*u)*du, v+(1-2*v)*dv, -h))
        centre = len(verts)
        verts.append(surface(.5, .5, -.35*height))
        for k, high in enumerate(boundary):
            nxt = (k+1) % len(rim)
            faces.append((boundary[nxt], high, underside+k, underside+nxt))
            faces.append((centre, underside+nxt, underside+k))

    def flat(x, y, z, w, d, h=.050, spacing=.055, extra=None):
        lip = h*.195 if extra is None else extra
        w += 2*lip
        d += 2*lip
        def xyz(u,v,r):
            wx = .0035*sin(v*d*52+z)*(2*u-1)
            wy = .0031*sin(u*w*47+x)*(2*v-1)
            return (x+(u-.5)*w+wx, y+(v-.5)*d+wy, z+r)
        sheet(w,d,h,xyz,spacing)

    # Each arch of the retractable gate catches its own strip. 898 clearly shows
    # bare chrome between consecutive arches and lit drive heads below the caps.
    for left,right,n,drive in [(-5.823,5.624,30,5.684), (7.63,8.931,5,8.942),
                               (-9.059,-7.653,5,-8.938)]:
        for k in range(n+1):
            centre = left+(right-left)*k/n
            width, h = rnd(.081,.093), rnd(.031,.049)
            ta, tb, phase = rnd(-1.42,-1.206), rnd(1.136,1.394), rnd(0,tau)
            def arch(u,v,r):
                theta = ta+(tb-ta)*v
                ax = (u-.5)*width
                drift = .0024*sin(17*v+phase)+.0018*sin(36*v)
                roof = .032 - .0175*(2*u-1)**2
                return (centre+ax+drift, (.255+roof*.5)*sin(theta),
                        1.554+.125*cos(theta)+roof+r)
            sheet(width,.573,h,arch,.016,lambda u,v: .41+.59*sin(pi*v)**.68)
        def motor(u,v,r):
            x,y = (2*u-1)*.097,(2*v-1)*.21
            return drive+x,y,1.482+.166*sqrt(1-(x/.151)**2-(y/.333)**2)+r
        sheet(.194,.42,.035,motor,.024)
    link_part('伸缩门三跨 · 冠管与机头')

    for side in (-1,1):
        flat(side*7.208,0,2.565,.982,1.407,rnd(.046,.055),.037)
        # 898: prevailing wind plastered the inside face of the west pier;
        # the opposite side received only a few remnants along its upper edge.
        def batter(u,v,r):
            z = .14+2.427*v
            return (side*(5.733+z*(.246/.642)-r), -side*(u-.5)*1.395, z)
        def patch(u,v):
            weather = (.29*sin(18*u+7*v)+.22*cos(13*u-44*v)+.19*cos(54*u+51*v)
                       +.12*sin(129*u+12*v)+.14*sin(61*v))
            if side < 0:
                return max(-.15, min(1.,.75+weather-.63*v**2+.32*sin(14*v)))
            return max(-.12, min(1.,weather-.53+v**8*.95))
        sheet(1.395,2.427,.026,batter,.034,patch)
        flat(side*6.85,0,4.528,.078,.074,.019,.011,extra=0.)
    link_part('楔形石门座 · 风积雪与融蚀斜面')

    x0 = 9.92
    for side in (-1,1):
        flat(x0+side*.5885,0,7.1015,.600,1.598,.058,.042)
    flat(x0,-.046,6.961,.58,1.187,.041,.043)
    def ring(u,v,r):
        theta = -1.05+2.06*u
        return x0+.521*sin(theta),-.928+.157*v,6.132+.521*cos(theta)+r
    sheet(1.076,.157,.041,ring,.018,lambda u,v:.31+.69*sin(pi*u))
    flat(12.6285,-.037,4.413,3.663,1.495,.057)
    flat(14.3665,-1.093,4.0695,.324,.081,.022,.014)
    link_part('东门柱 · 双肩、凹梁、圆环上沿与铜牌墙帽')

    # The three grey ledges are genuine quarter ellipses, partly sheltered
    # by the ledge above. Keep snow below the bottom row of brass plaques.
    for j,(z,w,d,h) in enumerate([(3.3135,1.186,.433,.059),
                                 (2.5325,1.384,.489,.047),
                                 (1.7185,1.612,.562,.054)]):
        def ledge(u,v,r):
            # Square to quarter-circle transform with no singular fan at the pole.
            a, b = u, 1-v
            xx = a*sqrt(1-.5*b*b)
            yy = b*sqrt(1-.5*a*a)
            lip = .008+.005*sin(44*xx+18*yy+j)+.0025*cos(85*xx-17*yy)
            return (10.805+xx*(w+lip),-.773-yy*(d-.014+lip),z+r)
        sheet(w,d,h,ledge,.019,lambda u,v: 1. if not j else .41+.59*(1-v**1.8))
    link_part('荣誉墙 · 三道灰麻弧板薄雪')

    flat(-11.234,0,3.613,4.244,1.279,.057,.061)
    for x in (-11.998,-11.399,-10.807):
        flat(x,-.553,1.896,.456,.161,.025,.024)
    for side in (-1,1):
        flat(10.588*side,3.181,3.2405,4.981,4.996,.065,.113)
        a=14.5995 if side==1 else 14.014
        for j in range(3):
            flat(side*(a+(22-a)*j/2),0,2.1475,.447,.555,.047)
        for k in range(2):
            x=side*(a+(22-a)*(k+.5)/2)
            flat(x,0,1.8575,(22-a)/2-.35,.074,.026,.061)
            flat(x,0,.4435,(22-a)/2-.35,.279,.037,.072)
        for j in range(15):
            if side==1 and j<2:continue
            x=side*(22+4*j)
            flat(x,0,2.275,.57,.62,.056,.078)
            flat(x+side*2,0,.71,3.486,.39,.047,.095)
            flat(x+side*2,0,2.0075,3.486,.07,.024,.095)
    link_part('西荣誉墙、镂空窗下沿、门房屋顶与两侧围墙')

    for side in (-1,1):
        for j in range(5):
            x=side*(6.1+1.8*j)
            radius=rnd(.117,.126)
            def bollard(u,v,r):
                a,b=2*u-1,2*v-1
                xx=a*sqrt(1-.5*b*b)
                yy=b*sqrt(1-.5*a*a)
                edge=radius+.0024*sin(11*xx+7*yy)
                return x+edge*xx,-3.9+edge*yy,.742+r
            sheet(.245,.245,rnd(.028,.047),bollard,.014,
                  lambda u,v: .725+.275*sin(pi*u)*sin(pi*v))
    link_part('升降路桩 · 十顶独立雪冠')
    return objects
