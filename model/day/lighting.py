# Evening luminaires tied to the final cut. Keep the classroom windows in their own materials.
def illumination():
    group('00  晚自习 / 入口照明')
    def light(name,pos,dest,power,color,r=2):
        data=bpy.data.lights.new(name,'AREA' if dest else 'POINT')
        ob=bpy.data.objects.new(name,data);col.objects.link(ob)
        ob.location=pos
        if dest:ob.rotation_euler=(Vector(dest)-Vector(pos)).to_track_quat('-Z','Y').to_euler();data.shape='DISK';data.size=r
        else:data.shadow_soft_size=r
        data.color=rgb(color)[:3];time_switch(data,'energy',0.,power)
    light('文化路 · 路灯',(-8,-8,8),(1,0,1),1250,'ffe4c6',4)
    light('校门 · 柱墙照明',(7,-7,6),(9,0,2),390,'dff4ff',3)
    for s in [-1,1]:
        light('值班室 · 光', (s*9.72,1.3,2.5),None,149,'cff0ff',.66)
        light('柱廊 · 泛光', (s*9,86,6.83),(s*9,87,1),550,'ffd492',3)
        light('旗台 · 侧光',(s*12,57,6),(s*8,79,4),1400,'ffe8c6',3)
        light('广场灯',(s*28.84,38.4,5.77),None,462,'fff2d9',.48)
        light('雕塑灯',(s*2,31.6,.44),(0,34,5.17),223,'ffdfab',.42)
        light('石阶 · 壁灯',(s*6.23,84.4,6.95),None,103,'ffe5bf',.49)
    light('门厅 · 光',(0,89,5.6),(0,83,1.38),925,'d0efff',4)
    light('天空冷光',(0,30,45),(0,87,8),6700,'a6d3ff',41)
    m=bpy.data.materials.get('钟塔夜光')
    if m:time_switch(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',0.,3.9)
    for m in bpy.data.materials:
        if '贴金浮雕' in m.name:
            time_switch(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',.13,.65)
    # Shift sun along the cuts for amber tower light
    for fr,direction in [(1,(.86,.56,-.64)),(300,(.86,.56,-.64)),(301,(-.85,.56,-.32)),(430,(-.86,.54,-.31)),(431,(.82,.51,-.47)),(486,(.79,.54,-.46)),(487,(-.73,.78,-.80)),(770,(-.78,.66,-.74)),(771,(.73,.58,-.44)),(912,(.68,.62,-.39)),(913,(.86,-.52,-.15)),(1008,(.87,-.51,-.13))]:
        lamp.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
        lamp.keyframe_insert('rotation_euler',frame=fr)
    for fr,color in [(300,(1,.79,.57)),(301,(1,.58,.34)),(430,(1,.58,.34)),(431,(1,.77,.54)),(486,(1,.75,.52)),(487,(1,.855,.708)),(770,(1,.838,.68)),(771,(1,.73,.48)),(912,(1,.65,.42)),(913,(1,.49,.18)),(1008,(1,.44,.16))]:
        sun.color=color;sun.keyframe_insert('color',frame=fr)
    for fr,val in [(1,.41),(300,.41),(301,.67),(430,.67),(431,.41),(486,.41),(487,.49),(770,.49),(771,.41),(912,.41),(913,.31),(1008,.31),(1009,.058),(1104,.058)]:
        bg.inputs[1].default_value=val;bg.inputs[1].keyframe_insert('default_value',frame=fr)
    for fr,ang,energy in [(1,.035,4.8),(486,.035,4.8),(487,.091,3.05),(770,.091,3.05),(771,.035,4.8),(1008,.035,4.8)]:
        sun.angle=ang;sun.keyframe_insert('angle',frame=fr)
        sun.energy=energy;sun.keyframe_insert('energy',frame=fr)
    sc.frame_set(151)
illumination()
