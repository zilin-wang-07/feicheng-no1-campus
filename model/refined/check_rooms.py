"""Read-only checks for the south classroom frontage of an open, refined blend.

blender -b --factory-startup --disable-autoexec build/refined.blend --python-exit-code 1 -P model/refined/check_rooms.py
"""
from collections import Counter
from math import isclose
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sampler(obj, graph):
    """Cast north in the same world-space coordinates as the survey model."""
    require(obj.type == 'MESH' and not obj.hide_render, f'{obj.name} 未启用渲染')
    evaluated = obj.evaluated_get(graph)
    tree = BVHTree.FromObject(obj, graph)
    matrix = evaluated.matrix_world.copy()
    inverse = matrix.inverted()
    direction = inverse.to_3x3() @ Vector((0, 1, 0))

    def hit(x, z):
        origin = inverse @ Vector((x, 88, z))
        point, _, face, _ = tree.ray_cast(origin, direction)
        if point is None:
            return float('inf'), ''
        slot = evaluated.data.polygons[face].material_index
        return (matrix @ point).y, evaluated.material_slots[slot].name

    return hit


def check_windows(scene):
    graph = bpy.context.evaluated_depsgraph_get()
    def rays(name):
        return sampler(scene.objects[name], graph)
    front = rays('南立面 · 窗洞与侧墙')
    mass = rays('主楼 · 象牙色墙面与绛红水平线')
    panes = rays('南立面 · 双轨窗与密封条')
    curtains = rays('教室 · 窗后布帘')
    inside = rays('教室 · 纵深与晚自习灯光')
    depths, gaps = [], []
    probes = 0
    # Two fixed lower lights and all four upper lights. The two moving
    # inner sashes can be open, so they are counted separately by material.
    samples = [(dx, .06) for dx in (-1.155, 1.155)]
    samples += [(j * .774, .854) for j in (-1.5, -.5, .5, 1.5)]
    for side, wing in ((-1, '西'), (1, '东')):
        original = rays(wing+'翼 · 六层窗格、窗帘与空调外机')
        for bay, y in enumerate((91.10, 92.60, 91.64, 92.60, 91.64)):
            center = side * (14.24 + 9.25 * bay)
            for level in range(6):
                z = 2.31 + 3.61 * level
                for offset in (-1.975, 1.975):
                    x = center + offset
                    tag = f'{wing}翼 {level+1} 层第 {bay+1} 间，窗心 X={x:.3f}'
                    for dx, dz in samples:
                        pos, name = panes(x+dx, z+dz)
                        require(name.startswith('南窗 · 透景') and y-.14 < pos < y,
                                f'{tag}，偏移 {dx}, {dz} 米处未命中玻璃，命中 {name}')
                        obstruction = min(test(x+dx, z+dz)[0] for test in (front, mass, original))
                        require(obstruction > 99.4, f'{tag}，旧窗或墙体挡住窗洞，Y={obstruction:.3f}')
                        probes += 1
                    rear, name = inside(x, z-.21)
                    require(name.startswith('教室 · 墙面') and 99.4 < rear < 99.75,
                            f'{tag}，后墙位置异常，Y={rear:.3f}')
                    depths.append(rear - y)
                    for dx in (-1.5, 1.5):
                        pos, name = curtains(x+dx, z-.2)
                        require(name.startswith('教室 · 棉布帘') and .23 < pos-y < .55,
                                f'{tag}，窗帘位置异常，Y={pos:.3f}')
                        gaps.append(pos-y)
    print(f'窗洞 {len(depths)} 组，玻璃抽测 {probes} 条射线均命中，窗洞内未测到残余墙体')
    print(f'外墙面至教室后墙 {min(depths):.2f}–{max(depths):.2f} 米，'
          f'{len(gaps)} 幅帘布的抽测点在外墙面后 {min(gaps):.2f}–{max(gaps):.2f} 米')


def check_parts(scene, allow_legacy=False):
    fac = bpy.data.collections['细化 · 教学楼']
    require(not fac.hide_render, '教学楼细化集合已被隐藏')
    panes = scene.objects['南立面 · 双轨窗与密封条'].data
    glazing = {i for i, m in enumerate(panes.materials) if m.name.startswith('南窗 · 透景')}
    count = sum(p.material_index in glazing for p in panes.polygons)
    require(count == 120 * 8, f'预计有 960 块玻璃，查到 {count} 块')
    room = scene.objects['教室 · 纵深与晚自习灯光'].data
    totals = Counter()
    # Count tabletop and seat top faces independently of mesh creation order.
    for p in room.polygons:
        if p.normal.z < .999:
            continue
        mat = room.materials[p.material_index].name
        if mat == '教室 · 书桌 · 榉木':
            if isclose(p.area, .481*.687, abs_tol=.0001):
                totals['桌'] += 1
            elif isclose(p.area, .365*.387, abs_tol=.0001):
                totals['椅'] += 1
        elif mat == '教室 · 地砖':
            totals['室'] += 1
        elif mat.startswith('教室 · 灯管'):
            totals['灯'] += 1
    print(f"玻璃 {count} 块，教室 {totals['室']} 间，课桌 {totals['桌']} 张，"
          f"座椅 {totals['椅']} 把，灯具 {totals['灯']} 盏")
    require(totals['室'] == 60 and totals['灯'] == 360, '楼层分隔或室内灯具数量异常')
    require(totals['桌'] == 1800, '课桌数量异常')
    if allow_legacy and totals['椅'] == 0:
        print('旧样片工程，已跳过座椅检查')
    else:
        require(totals['椅'] == totals['桌'], '座椅数量与课桌数量不一致')


def check_lighting(scene):
    lamps = [bpy.data.materials['教室 · 灯管 '+str(i)] for i in range(4)]
    def power(frame):
        scene.frame_set(frame)
        return tuple(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
                     for m in lamps)
    day = power(268)
    require(day == power(1008), '日间灯光提前切换')
    study = power(1009)
    require(study == power(1104), '晚自习灯光提前切换')
    winter = power(1105)
    require(winter == power(1392), '雪夜灯光时段异常')
    require(all(a < c < b for a, b, c in zip(day[1:], study[1:], winter[1:]))
            and study[0] < .1 and winter[0] < .1, '教室点亮或熄灯状态异常')
    print(f'灯管最大发光强度，日间 {max(day):.3f}，第 1009 帧晚自习 {max(study):.3f}，'
          f'第 1105 帧雪夜 {max(winter):.3f}')


def main():
    scene = bpy.context.scene
    frame, subframe = scene.frame_current, scene.frame_subframe
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    try:
        scene.frame_set(268)
        check_windows(scene)
        check_parts(scene, '--allow-pre-seat' in args)
        check_lighting(scene)
    finally:
        scene.frame_set(frame, subframe=subframe)
    print('教学楼检查通过，已恢复原时间轴位置，未保存工程')


if __name__ == '__main__':
    main()
