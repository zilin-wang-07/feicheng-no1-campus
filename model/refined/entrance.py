"""肥城一中南门。对 v1.0.0 场景运行一次，保留原相机、铭文和季节动画。"""
from math import cos, hypot, pi, sin, tau
import bpy
import numpy as np
from mathutils import Vector


# 旧门拱和机头、新门拱和机头。单位 m。按 866、893 照片留出折叠门收口间隙。
SPANS = (
    ('中跨', 30, (-5.823, 5.624, 5.684), (-5.682, 5.363, 5.599)),
    ('东翼', 5, (7.630, 8.931, 8.942), (7.780, 8.642, 8.858)),
    ('西翼', 5, (-9.059, -7.653, -8.938), (-8.704, -7.754, -8.938)),
)


def _color(s):
    return tuple(((int(s[k:k+2], 16) / 255 + .055) / 1.055)**2.4
                 for k in (0, 2, 4)) + (1.,)


def _material(name, color, roughness, metal):
    m = bpy.data.materials.new('南门 · ' + name)
    m.use_nodes = True
    m.diffuse_color = _color(color)
    m.metallic, m.roughness = metal, roughness
    bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = m.diffuse_color
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = roughness
    bs.location = (550, 200)
    next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL').location = (865, 200)
    return m, bs


def _node(mat, kind, x, y, label):
    n = mat.node_tree.nodes.new('ShaderNode' + kind)
    n.label, n.location = label, (x, y)
    return n


def _noise(mat, coord, x, y, title, scale, detail):
    n = _node(mat, 'TexNoise', x, y, title)
    mat.node_tree.links.new(coord, n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    return n.outputs['Fac']


def _range(mat, x, y, title, field, a, b, c, d):
    n = _node(mat, 'MapRange', x, y, title)
    for i, val in enumerate((a, b, c, d), 1):
        n.inputs[i].default_value = val
    n.clamp = True
    mat.node_tree.links.new(field, n.inputs[0])
    return n.outputs[0]


def _ramp(mat, x, y, title, field, keys):
    n = _node(mat, 'ValToRGB', x, y, title)
    mat.node_tree.links.new(field, n.inputs['Fac'])
    stops = n.color_ramp.elements
    for i, (v, col) in enumerate(keys):
        e = stops[0] if i == 0 else stops[-1] if i == len(keys)-1 else stops.new(v)
        e.position, e.color = v, _color(col)
    return n.outputs['Color']


def _stone():
    """用世界坐标统一柱身、侧墙和圆环的矿物尺度，避免通用建筑雨痕贯穿整块石材。"""
    m, bs = _material('磨光枣红花岗石', '583332', .245, .0)
    link = m.node_tree.links.new
    point = _node(m, 'NewGeometry', -1340, 415, '石板空间').outputs['Position']
    crystals = _noise(m, point, -1070, 582, '长石及黑云母', 102, 2.05)
    mottling = _noise(m, point, -1070, 123, '矿带', 5.6, 4.6)
    base = _ramp(m, -780, 625, '石英与暗色矿物', crystals,
                 [(.20, '272123'), (.375, '412A2C'), (.455, '523331'),
                  (.573, '60403B'), (.685, '79554D'), (.775, '9C7967')])
    mix = _node(m, 'MixRGB', -424, 565, '花斑')
    mix.blend_type = 'MULTIPLY'
    link(_range(m, -805, 180, '矿脉分布', mottling, .24, .75, .51, .0), mix.inputs[0])
    link(base, mix.inputs[1])
    mix.inputs[2].default_value = _color('987F82')
    parts = _node(m, 'SeparateXYZ', -1060, -317, '距地高度')
    link(point, parts.inputs[0])
    base_wet = _node(m, 'MixRGB', 18, 493, '墙脚返潮')
    base_wet.blend_type = 'MULTIPLY'
    link(_range(m, -812, -221, '泛湿区', parts.outputs['Z'], .063, .445, .57, 0), base_wet.inputs[0])
    link(mix.outputs[0], base_wet.inputs[1])
    base_wet.inputs[2].default_value = _color('746469')
    link(base_wet.outputs[0], bs.inputs['Base Color'])
    link(_range(m, -330, 45, '局部磨损', mottling, .24, .77, .177, .296),
         bs.inputs['Roughness'])
    bump = _node(m, 'Bump', 79, -214, '研磨后残留的微孔')
    bump.inputs['Strength'].default_value = .097
    bump.inputs['Distance'].default_value = .00032
    link(crystals, bump.inputs['Height'])
    link(bump.outputs[0], bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value = .39
    bs.inputs['IOR'].default_value = 1.52
    return m


def _metal(name, tint, rough, strength, brass=False):
    m, bs = _material(name, tint, rough, .71 if brass else .91)
    link = m.node_tree.links.new
    pos = _node(m, 'NewGeometry', -1030, 230, '表面位置').outputs['Position']
    if brass:
        field = _noise(m, pos, -747, 295, '铜表面的氧化斑', 13.6, 4.7)
        colors = _ramp(m, -438, 425, '铜色变化', field,
                       [(.21, '94733E'), (.464, 'BC9457'), (.741, 'CFB275')])
        link(colors, bs.inputs['Base Color'])
    else:
        v = _node(m, 'VectorMath', -790, 359, '纵向拉丝')
        v.operation = 'MULTIPLY'
        v.inputs[1].default_value = (1., 1., .041)
        link(pos, v.inputs[0])
        field = _noise(m, v.outputs[0], -490, 305, '轧制细纹', 215, 1.8)
    link(_range(m, -117, 242, '表面光泽', field, .23, .76,
                rough - strength, rough + strength), bs.inputs['Roughness'])
    return m


def _warning():
    m, bs = _material('防撞桩与机头 · 透红灯罩', '9F1D20', .22, .09)
    bs.inputs['Emission Color'].default_value = (1, .0028, .006, 1)
    power = bs.inputs['Emission Strength']
    # 白天下灯罩透暗红，夜景有独立的高亮红圈。
    first = bpy.context.scene.frame_current
    keys = [(1, .055), (912, .055), (913, .28), (1008, 1.6), (1009, 4.2),
            (1104, 4.2), (1105, 6.7), (1200, 6.7), (1201, 2.25), (1296, 2.25),
            (1297, 7.3), (1392, 7.3)]
    for f, val in keys:
        power.default_value = val
        power.keyframe_insert(data_path='default_value', frame=f)
    power.default_value = np.interp(first, *zip(*keys))
    return m


class _Batch:
    """按机械部件合批。圆管侧面与端盖分别使用平滑和硬边法线。"""
    def __init__(self):
        self.vertices, self.faces, self.materials, self.slots, self.smooth = [], [], [], [], []

    def shape(self, mat, verts, faces, smooth_count=0):
        if mat not in self.materials:
            self.materials.append(mat)
        slot = self.materials.index(mat)
        start = len(self.vertices)
        self.vertices.extend(verts)
        for i, face in enumerate(faces):
            self.faces.append(tuple(start + j for j in face))
            self.slots.append(slot)
            self.smooth.append(i < smooth_count)

    def tube(self, mat, a, b, radius, sides=12):
        a, b = Vector(a), Vector(b)
        axis = (b-a).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        ring = [radius * (u*cos(tau*i/sides)+v*sin(tau*i/sides)) for i in range(sides)]
        verts = [pos+d for pos in (a, b) for d in ring]
        faces = [(j, (j+1)%sides, (j+1)%sides+sides, j+sides) for j in range(sides)]
        faces += [tuple(reversed(range(sides))), tuple(range(sides, 2*sides))]
        self.shape(mat, verts, faces, sides)

    def section(self, mat, a, b, width, depth, edge):
        """八边倒角扁管，伸缩中前后两层相互避让。"""
        a, b = Vector(a), Vector(b)
        d = (b-a).normalized()
        normal = Vector((0, 1, 0))
        across = normal.cross(d)
        w, h, r = width/2, depth/2, edge
        cross = ((-w+r,-h), (w-r,-h), (w,-h+r), (w,h-r),
                 (w-r,h), (-w+r,h), (-w,h-r), (-w,-h+r))
        verts = [p+u*across+v*normal for p in (a, b) for u,v in cross]
        faces = [(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
        self.shape(mat, verts, faces + [tuple(reversed(range(8))),tuple(range(8,16))])

    def arch(self, mat, x):
        # 连续管面保留原拱顶外轮廓，和雪冠共用 255 × 125 mm 半轴。
        verts, faces = [], []
        for i in range(17):
            t = pi*i/16
            dy, dz = .125*cos(t), .255*sin(t)
            k = .032/hypot(dy, dz)
            for j in range(10):
                a = tau*j/10
                verts.append((x+.033*cos(a), .255*cos(t)+dy*k*sin(a),
                              1.554+.125*sin(t)+dz*k*sin(a)))
                if i:
                    n = (i-1)*10
                    faces.append((n+j,n+(j+1)%10,n+10+(j+1)%10,n+10+j))
        self.shape(mat, verts, faces, len(faces))

    def mesh(self, name):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.vertices, [], self.faces)
        for m in self.materials:
            data.materials.append(m)
        data.polygons.foreach_set('material_index', self.slots)
        data.polygons.foreach_set('use_smooth', self.smooth)
        data.update()
        return data

    def finish(self, col, name):
        ob = bpy.data.objects.new(name, self.mesh(name))
        col.objects.link(ob)
        return ob


def _gate(label, count, limits, steel, shine, rubber):
    left, right, _ = limits
    pitch = (right-left)/count
    body = _Batch()
    for i in range(count+1):
        x = left+pitch*i
        body.arch(shine, x)
        for side in (-1, 1):
            y = side*.255
            body.section(shine, (x,y,.065 if i%2 == 0 else .041),
                         (x,y,1.56), .068, .057, .011)
            body.tube(steel, (x,y,1.50), (x,y,1.57), .044, 12)
            if i%2 == 0:
                # 倒 U 形轮叉。外露的轮轴与橡胶轮实际相接。
                body.tube(rubber, (x,y-.033,.069), (x,y+.033,.069), .069, 16)
                body.tube(shine, (x,y-.050,.069), (x,y+.050,.069), .032, 12)
                for direction in (-1,1):
                    yy = y+direction*.041
                    body.section(steel,(x,yy,.066),(x,yy,.148),.067,.013,.003)
                body.section(steel,(x,y,.144),(x,y,.173),.070,.095,.006)
                body.tube(rubber,(x,y-.054,.069),(x,y+.054,.069), .013, 8)
            else:
                body.section(rubber, (x,y,.026), (x,y,.050), .070,.061,.007)
    # 实拍 893 的菱形格。斜撑从立柱底部起，跨过两列半，在两柱间铰接。
    for side in (-1,1):
        for direction in (-1,1):
            y = side*(.184+direction*.012)
            for i in range(-2, count+3):
                def on_axis(t):
                    h = min(count, max(0, i+direction*t))
                    return left+h*pitch, y, .268+abs(h-i)*.39
                a, b = on_axis(0), on_axis(2.5)
                if abs(a[0]-b[0]) > .0001:
                    body.section(steel,a,b,.048,.020,.004)
        for row in range(6):
            z = .268+.195*row
            between = row%2
            for k in range(count+1-between):
                x = left+pitch*(k+.5*between)
                tip = .214 if between else .228
                body.tube(shine,(x,side*.154,z),(x,side*tip,z),.023,8)
                if between:
                    body.tube(rubber,(x,side*tip,z),(x,side*(tip+.005),z),.009,6)
    orig = bpy.data.objects['伸缩门 · '+label+'交叉连杆']
    orig.data = body.mesh('南门 · '+label+'扁钢、滑轮与可折叠菱格')


def _counterweights(col, steel, shine, rubber, led):
    """机头、镶边及法兰。保留现有物体和镜头中的路桩位置。"""
    details = _Batch()
    for label, n, old, new in SPANS:
        _gate(label,n,new,steel,shine,rubber)
        x = new[2]
        drive = bpy.data.objects['伸缩门 · '+label+'机头']
        drive.location.x += x-old[2]
        # 四只主动轮收入机箱两侧，最低点保持落地，外缘与墙面留缝。
        for v in drive.data.vertices:
            if v.co.z < .171 and .207 < abs(v.co.y) < .305:
                side = 1 if v.co.x > old[2] else -1
                dx = v.co.x-(old[2]+side*.141)
                v.co.x = old[2]+side*.081+dx*(.074/.085)
                v.co.z *= .074/.085
        drive.data.update()
        end = new[1] if x>new[1] else new[0]
        for y in (-.255,.255):
            for z in (.31,1.38):
                details.section(steel, (end,y,z), (x,y,z), .063,.045,.004)
        for slot in drive.material_slots:
            if slot.name == '前庭 | 银镜不锈钢':
                slot.material = shine
            elif slot.name == '前庭 | 拉丝钢板':
                slot.material = steel
            elif slot.name == '前庭 | 警示灯带':
                slot.material = rubber
        # 黑底点阵取代三道满亮的粗红条。图示向大门中部的运行方向。
        direction = -1 if x > 0 else 1
        for j in range(-3, 4):
            for k in range(-5, 6):
                on = k == 4-abs(j) or (j == 0 and -4 <= k <= 4)
                if on:
                    dx = k*direction*.014
                    z = 1.29+.016*j
                    details.tube(led,(x+dx,-.383,z),(x+dx,-.397,z),.0058,8)
        for side in (-1, 1):
            xx = x+side*.132
            details.section(steel,(xx,-.332,.155),(xx,-.332,1.466),.012,.012,.002)
    details.finish(col,'机头 · 端面护条和点阵指示灯')

    collars = _Batch()
    for side in (-1,1):
        ob = bpy.data.objects[('东' if side == 1 else '西')+' · 升降路桩']
        for slot in ob.material_slots:
            if slot.name == '前庭 | 拉丝钢板':
                slot.material = steel
            elif slot.name == '前庭 | 银镜不锈钢':
                slot.material = shine
            elif slot.name == '前庭 | 警示灯带':
                slot.material = led
        for j in range(5):
            x, y = side*(6.1+1.8*j), -3.9
            for z, top, r, mat in ((.035,.051,.138,rubber),(.052,.075,.126,shine),
                                    (.597,.616,.124,steel),(.615,.624,.125,rubber),
                                    (.666,.679,.129,shine),(.706,.718,.128,steel)):
                collars.tube(mat,(x,y,z),(x,y,top),r,36)
            for k in range(6):
                a = k*tau/6+.25*j
                xx, yy = cos(a),sin(a)
                collars.tube(rubber,(x+.118*xx,y+.118*yy,.694),
                             (x+.128*xx,y+.128*yy,.694),.006,8)
    collars.finish(col,'升降路桩 · 伸缩密封套、灯圈与内六角扣件')


def _replace_stone():
    stone = _stone()
    brass = _metal('校名 · 拉丝黄铜', 'BF9955', .326, .056, True)
    for ob in bpy.data.collections['南门 · 校名柱与伸缩门'].objects:
        for slot in ob.material_slots:
            if slot.name == '前庭 | 枣红花岗岩':
                slot.material = stone
            elif slot.name == '前庭 | 校名字铜' and ob.name.startswith('校名 · '):
                slot.material = brass
        if ob.name.endswith('楔形石门墩'):
            # 原暗色矩形从斜坡中穿出，调至和斜面平齐的窄边检修盖。
            insert = ob.data.materials.find('前庭 | 铸铁')
            ids = {i for p in ob.data.polygons if p.material_index == insert for i in p.vertices}
            for i in ids:
                v = ob.data.vertices[i].co
                side = 1 if v.x > 0 else -1
                v.z = 1.35 if v.z < 1 else 1.90
                v.x = side*(5.733+v.z*.246/.642+(-.005 if abs(v.x)<6.89 else .018))
                v.y *= .78
            ob.data.update()


def _positions(obj):
    coords = np.empty(len(obj.data.vertices)*3, np.float32)
    obj.data.vertices.foreach_get('co', coords)
    return coords.reshape(-1, 3)


def _move_caps():
    # snow_caps.py 的每个独立拱顶为 6 × 36 网格，机头为 9 × 18。
    obj = bpy.data.objects['门前雪 · 伸缩门三跨 · 冠管与机头']
    co = _positions(obj)
    def sheet_size(a,b):
        return (a+1)*(b+1)+2*(a+b)+1
    index = 0
    for label, n, old, new in SPANS:
        centres = zip(np.linspace(old[0],old[1],n+1), np.linspace(new[0],new[1],n+1))
        for a,b in centres:
            end = index+sheet_size(6,36)
            assert abs(co[index:end,0].mean()-a) < .012, label
            co[index:end,0] += b-a
            index = end
        end = index+sheet_size(9,18)
        assert abs(co[index:end,0].mean()-old[2]) < .012, label
        co[index:end,0] += new[2]-old[2]
        index = end
    assert index == len(co)
    obj.data.vertices.foreach_set('co',co.ravel())
    obj.data.update()

    # 两道斜面贴雪来自 893。消去悬离地面的直边及穿插进石材的碎片。
    obj = bpy.data.objects['门前雪 · 楔形石门座 · 风积雪与融蚀斜面']
    co = _positions(obj)
    x, y, z = co.T
    delta = 5.733+z*.246/.642-np.abs(x)
    mask = (z<2.57) & (np.abs(delta)<.065) & (np.abs(y)<.704)
    drop = np.clip((.435-z)/.295,0,1)*.127
    z[mask] -= drop[mask]
    depth = .010+.0022*np.sin(25*y+8*z)+.0023*np.sin(41*y-14*z)
    delta = np.where(delta>-.0036, np.maximum(depth,delta), delta)
    x[mask] = np.sign(x[mask])*(5.733+z[mask]*.246/.642-delta[mask])
    obj.data.vertices.foreach_set('co',co.ravel())
    obj.data.update()


def _drifting_snow(col):
    """根据原网格 compression 调整雪面，保留鞋跟、鞋尖和车辙。"""
    walk = bpy.data.objects['02 · 校门外  /  鞋印、桩边积雪和路沿']
    co = _positions(walk)
    x, y, z = co.T
    attr = walk.data.attributes['compression']
    pressure = np.empty(len(co), np.float32)
    attr.data.foreach_get('value', pressure)
    detail = np.clip((17.5-np.abs(x))/2.2,0,1) * np.clip((1.6-y)/1.4,0,1)
    detail *= np.clip((y+6.35)/.53, 0, 1)
    # 逆风处堆起松雪。路桩周围稍厚，通行带保留起伏的实拍脚窝。
    lo = np.sin(9*x+3*y)*np.cos(12*y-1.91*x)
    hi = np.sin(36*x+13*y)*np.sin(19*x-33*y)
    gust = np.sin(4.65*x+6.03*y)*np.cos(8.45*x-2.48*y)
    t = np.abs(x)
    nearest = 6.1+1.8*np.clip(np.rint((t-6.1)/1.8),0,4)
    radius = np.hypot(x-np.sign(x)*nearest, y+3.9)
    collar = np.exp(-((radius-.148)/.104)**2)
    wall = np.exp(-((y+.774)/.215)**2)*np.clip((t-5.8)*2,0,1)
    rail = np.exp(-((y+.337)/.163)**2)*np.clip((5.84-t)*2,0,1)
    bank = (.039*collar+.044*wall+.014*rail)*(1+.33*gust+.11*hi)
    wake = np.clip((pressure-.27)/.51,0,1)
    z += detail*(bank + (.009*hi+.009*lo+.007*gust+.010)*(1-wake) - .006*wake)
    z[:] = np.where(detail > 0, np.maximum(z,.009), z)
    compact = np.clip(pressure+detail*(.058*hi+.068*lo+.046*gust+.159*wake-.101*collar),0,1)
    attr.data.foreach_set('value',compact.astype(np.float32))
    walk.data.vertices.foreach_set('co',co.ravel())
    walk.data.update()

    # 贴住人行道前沿并向车道卷落，补齐原两张单面雪层之间的黑缝。
    rim = co[y==y.min()]
    assert np.all(np.diff(rim[:,0])>0)
    verts, faces = [], []
    for i,(xx,yy,zz) in enumerate(rim):
        wave = .008*sin(xx*4.7)+.006*cos(xx*17.9)
        verts.extend([(xx,yy,zz), (xx,yy-.025,zz+.004+wave*.3),
                      (xx,yy-.068+wave,zz-.010), (xx,yy-.104+wave,-.078)])
        for k in range(3):
            j = 4*i+k
            if i:
                faces.append((j-4,j-3,j+1,j))
    skirt = _Batch()
    skirt.shape(walk.data.materials[0], verts, faces, len(faces))
    obj = skirt.finish(col,'校门外 · 路缘卷雪')
    compression = obj.data.attributes.new('compression','FLOAT','POINT')
    compression.data.foreach_set('value',np.tile(np.array([.07,.065,.112,.22],np.float32),len(rim)))
    # 与原雪面复用同一个显隐动作，不改变场景帧或相机。
    obj.animation_data_create()
    obj.animation_data.action = walk.animation_data.action
    obj.animation_data.action_slot = walk.animation_data.action_slot
    obj.hide_render, obj.hide_viewport = walk.hide_render, walk.hide_viewport


def _service(col):
    from detail_utils import Mesh, mat
    from math import cosh
    # 与照片 865 中柱头左侧的入线及垂度对应，冬景使用原积雪线缆。
    dark = mat('南门 · 室外护套', '282628', .56)
    steel = mat('南门 · 引线卡箍', '807D79', .41, .64)
    m = Mesh()
    m.bar(steel,(-20.2,-.382,0),(-20.2,-.382,9.99),.092,16,.054)
    for z in (6.128,9.84):
        m.bar(dark,(-20.2,-.382,z-.087),(-20.2,-.382,z+.087),.09,16)
    m.box(steel,9.024,-.432,6.77,.036,.120,.189)
    m.finish('南门 · 引线杆与柱端固定件',col,.003)
    m = Mesh()
    for i in (0,1):
        last=None
        for j in range(81):
            f=j/80
            p=(-20.2+29.22*f,-.382-.05*f-.176*sin(pi*f),
               6.730+.065*i+140*(cosh(29.22*(1-f)/140)-1)+.051*i*sin(3*pi*f))
            if last is not None:
                m.bar(dark,last,p,.0105,8)
            if j%16==10:
                m.bar(steel,(p[0]-.011,p[1],p[2]),(p[0]+.011,p[1],p[2]),.017,8)
            last = p
    wire=m.finish('南门 · 日景双线',col)
    for fr,hidden in ((1,False),(1104,False),(1105,True)):
        wire.hide_render=wire.hide_viewport=hidden
        wire.keyframe_insert(data_path='hide_viewport',frame=fr)
        wire.keyframe_insert(data_path='hide_render',frame=fr)
    data=bpy.data.lights.new('校名 · 暖色侧光','AREA')
    data.shape='DISK'
    data.size=2.85
    data.color=(1.,.759,.495)
    lamp=bpy.data.objects.new(data.name,data)
    col.objects.link(lamp)
    lamp.location=(7.43,-4.52,4.81)
    lamp.rotation_euler=(Vector((9.92,-.8,3.3))-lamp.location).to_track_quat('-Z','Y').to_euler()
    for fr,energy in ((1,0),(1008,0),(1009,118),(1104,118),(1105,0)):
        data.energy=energy
        data.keyframe_insert(data_path='energy',frame=fr)


def apply():
    if bpy.data.collections.get('细化 · 校门'):
        raise ValueError('已完成校门细化，请从原始发布版开始。')
    col = bpy.data.collections.new('细化 · 校门')
    bpy.context.scene.collection.children.link(col)
    _replace_stone()
    _counterweights(col, _metal('拉丝钢板', 'BAC2C3', .259, .078),
                    _metal('镜光不锈钢', 'D6D9DA', .158, .049),
                    _material('耐磨轮胎和胶垫', '212225', .618, 0)[0], _warning())
    _move_caps()
    _drifting_snow(col)
    _service(col)
    return col
