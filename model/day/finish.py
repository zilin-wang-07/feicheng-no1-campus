def organize():
    # Keep the neighboring stadium and housing separate from school objects.
    surround=group('90  校外环境  /  街区、河岸与东侧体育场')
    south=group('03  文化路以南  /  学校运动场')
    north=group('02  文化路以北  /  教学区')
    for c in list(sc.collection.children):
        n=c.name
        if n.startswith(('90 ','03  文化','02  文化','00  ')):continue
        if n.startswith(('城景','远景','校外','环境','河','北河','北岸','滨河','公园','06  ')):par=surround
        elif n.startswith(('南区','足球','南操场')):par=south
        else:par=north
        par.children.link(c);sc.collection.children.unlink(c)
    for o in list(bpy.data.objects):
        if '南操场 · 北侧附楼' in o.name:
            for c in o.users_collection:c.objects.unlink(o)
            south.objects.link(o)
    # Improve edit pivots without changing render-space texture coordinates.
    for f in list(bpy.data.fonts):
        if f.filepath and f.filepath!='<builtin>':bpy.data.fonts.remove(f)
    cam=bpy.data.cameras.new('总平面 · 正北');cam.type='ORTHO';cam.ortho_scale=470;cam.clip_end=1500
    ob=bpy.data.objects.new('16 | 校园总平面 · 北向上',cam);bpy.data.collections['00  光线与分镜  /  24 fps'].objects.link(ob)
    ob.location=(12,-5,370)
    sc['说明']='文化路本部 · 外景概念复原。照片优先，尺寸与背面为估算。时间轴标记自动切换 15 个镜头。'
    sc['单位']='1 单位 = 1 m，X 向东，Y 向北。原点设在校门中点。'
    sc['范围']='主楼、前庭与西南钟塔在北区。南侧隔文化路为本校运动场。家属院和东侧田径场是外部环境。'
    notes=bpy.data.texts.new('读我 · 肥城一中')
    notes.write('肥城一中   |   雨过天晴\n\n'+sc['说明']+'\n'+sc['单位']+'\n'+sc['范围']+'\n\n')
    for m in sc.timeline_markers:notes.write('%04d     %s\n'%(m.frame,m.name))
    notes.write('\n采用 17 张本地实景照片与三段实拍视频、用户提供的地图边界与 Esri World Imagery 作为参考。\n户外场景，不含室内。云层为 Poly Haven · Kloppenheim 06 Pure Sky (CC0)，已打包。\n实拍 890、891 用于核对校名墙、教学楼端窗和前庭。端窗位于 01 教学楼集合，东西可独立编辑。')
    sc['看台']='第 487–770 帧。日常场景，两翼露天，中央主席台。'
    sc.frame_set(603)
organize()
