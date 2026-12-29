"""Light response, glazing, and the skyline beyond the campus."""
from math import sin,cos,pi,tau,hypot,atan2
from random import Random
import bpy
from mathutils import Vector
from detail_utils import Mesh,Graph,mat,group,rgb


def lighting():
    scene=bpy.context.scene
    sky=scene.world.node_tree
    bg=next(n for n in sky.nodes if n.type=='BACKGROUND')
    sun=next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN').data
    # Preserve the warm shift for the tower, bridge, football and sunset.
    # More indirect light in recesses, harder shadows at midday, no change
    # to the original cut times or the winter lamps.
    for f,end,power,angle,fill,color in (
        (1,300,4.56,.022,.482,(1.,.827,.649)),
        (301,430,4.26,.031,.74,(1.,.683,.461)),
        (431,486,4.55,.029,.59,(1.,.817,.641)),
        (487,770,3.53,.052,.55,(1.,.883,.751)),
        (771,912,4.41,.031,.54,(1.,.76,.555)),
        (913,1008,4.24,.044,.341,None)):
        for fr in (f,end):
            for prop,v in [('energy',power),('angle',angle),('color',color)]:
                if v is None:continue
                setattr(sun,prop,v)
                sun.keyframe_insert(data_path=prop,frame=fr)
            bg.inputs[1].default_value=fill
            bg.inputs[1].keyframe_insert('default_value',frame=fr)
    # Use a multisampled distance pass for daylight, including the skyline.
    # The old Z pass is deliberately retained for the night snow particles.
    ct=scene.node_tree
    q=next(n for n in ct.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and -.001<n.inputs[1].default_value<-.0001)
    haze=next(n for n in ct.nodes if n.type=='MIX_RGB')
    for f,val,color in [(1,-.00032,(.375,.502,.646,1)),(912,-.00032,(.375,.502,.646,1)),
                        (913,-.00035,(1.,.665,.428,1)),(1008,-.00035,(1.,.665,.428,1)),
                        (1009,-.00053,(.072,.105,.166,1)),(1104,-.00053,(.072,.105,.166,1))]:
        for sock,new in ((q.inputs[1],val),(haze.inputs[2],color)):
            sock.default_value=new
            sock.keyframe_insert('default_value',frame=f)
    layer=scene.view_layers[0]
    layer.use_pass_mist=True
    layer.update_render_passes()
    mist=scene.world.mist_settings
    mist.falloff='LINEAR';mist.start=12;mist.depth=1490
    src=next(n for n in ct.nodes if n.type=='R_LAYERS')
    mult=ct.nodes.new('CompositorNodeMath')
    mult.label='日间 · 多采样空气透视'
    mult.operation='MULTIPLY';mult.location=(-483,526)
    ct.links.new(src.outputs['Mist'],mult.inputs[0])
    blend=ct.nodes.new('CompositorNodeMath')
    blend.operation='MULTIPLY';blend.location=(100,-514);blend.label='夜景 · 雪幕'
    ct.links.new(haze.inputs[0].links[0].from_socket,blend.inputs[0])
    final=ct.nodes.new('CompositorNodeMath')
    final.operation='ADD';final.location=(199,531)
    ct.links.new(mult.outputs[0],final.inputs[0])
    ct.links.new(blend.outputs[0],final.inputs[1])
    ct.links.new(final.outputs[0],haze.inputs[0])
    for fr,opacity in [(1,.163),(72,.163),(73,.47),(162,.47),(163,.155),(300,.155),
                       (301,.442),(370,.442),(371,.174),(824,.174),(825,.267),(912,.267),
                       (913,.296),(1008,.296),(1009,0),(1392,0)]:
        for socket,value in ((mult.inputs[1],opacity),(blend.inputs[1],float(fr>=1009))):
            socket.default_value=value
            socket.keyframe_insert('default_value',frame=fr)
    scene.frame_set(268)


def materials():
    for m in list(bpy.data.materials):
        if not m.use_nodes or not m.users:continue
        name=m.name
        if name.startswith('教学楼 · 镀膜窗片'):
            # The panes in the facade are thick box meshes with solid walls
            # behind. Do not add a second refracting interface on top of them.
            g=Graph(m);g.place(600,270)
            n=int(name[-2:])
            shift=g.noise(.91,2,-920,686,label='板面弹性挠曲')
            normal=g.bump(shift,.016,.52,-285,704)
            film=g.span(g.noise(7,3,-925,-632),.35,.69,.043,.152,-465,-475)
            g.assign(Base_Color=g.mix(g.source('Base Color'),(.62,.885,1.,1),.68,237,775,'MULTIPLY'),
                     Metallic=.69 if n<5 else .74,Transmission_Weight=.52,Normal=normal,
                     Coat_Normal=normal,Coat_Weight=.89,Coat_Roughness=.053,Roughness=film)
        elif name.startswith(('蓝灰窗 |','钟楼玻璃 ·','城景 · 看台西 · 玻璃','城景 · 操场附楼 · 玻璃')):
            g=Graph(m);g.place(1890,164)
            ripple=g.noise(1.3,1.7,-760,705,label='玻璃轻微起伏')
            normal=g.bump(ripple,.011,.38,1320,-1497)
            g.assign(Roughness=g.span(ripple,.31,.76,.052,.123,1209,568),Metallic=.46,
                     Coat_Weight=.71,Coat_Roughness=.057,Coat_Normal=normal,Normal=normal,
                     Coat_Tint=(.77,.941,1.,1),IOR=1.52)
        elif name.startswith(('树叶 ','凌霄 | 叶色','麦冬 · 青叶')):
            g=Graph(m);g.place(300,331)
            rough=g.span(g.noise(12.5,2,-780,880),.21,.79,.345,.625,-345,847)
            leaf=g.noise(.96,2,-950,-254,label='枝梢受光差')
            shade=g.span(leaf,.246,.74,.71,1.32,-700,-259)
            tinted=g.mix(g.source('Base Color'),shade,.9,-161,501,'MULTIPLY')
            g.assign(Base_Color=tinted,Roughness=rough,Coat_Weight=.12,Coat_Roughness=.264)
            for n in g.tree.nodes:
                if n.type=='MIX_SHADER':
                    n.location=723,210;g.out.location=940,220
                    n.inputs[0].default_value=min(.345,n.inputs[0].default_value+.071)
        elif name in ('长廊 | 朱漆','长廊 | 暗红木','长廊 | 牌面'):
            g=Graph(m);g.place(731,195)
            grain=g.noise(5.7,4,-771,807,g.scale(g.pos,(5.2,.41,6.4),-1030,806),'木纹')
            wear=g.span(grain,.27,.74,.60,1.16,-481,753)
            tinted=g.mix(g.source('Base Color'),wear,.76,-191,790,'MULTIPLY')
            g.assign(Base_Color=g.mix(tinted,(.69,.95,.987,1),.87,76,730,'MULTIPLY'),
                     Roughness=g.span(grain,.3,.65,.52,.35,-320,-529),
                     Normal=g.bump(grain,.00085,.24,31,-455),Coat_Weight=.125,Coat_Roughness=.251)
        elif name in ('悬铃木 · 树皮','树干刷白'):
            g=Graph(m);g.place(861,332)
            pat=g.noise(7.6,3,-640,977,g.scale(g.pos,(1.26,1.26,.731),-919,947),'斑驳树皮')
            factor=g.span(pat,.469,.509,0,.73 if '悬铃木' in name else .19,-352,861)
            var=g.mix(g.source('Base Color'),rgb('a9a18a' if '悬铃木' in name else '827365'),factor,11,729)
            g.assign(Base_Color=var,Normal=g.bump(pat,.007,.29,327,-315,g.source('Normal')))
        elif name in ('教学楼 · 暖白面砖','前院 | 淡黄色外墙砖','西南钟塔 | 米杏面砖','教学楼 · 绛红釉砖','天桥 · 外包板','城景 · 操场附楼 · 杏色面砖'):
            g=Graph(m);g.place(2160,294)
            # Concave reveals retain grime and moisture. Keep this a
            # short-range *albedo* effect, never a screen-space shadow.
            q=g.node('AmbientOcclusion',984,1147,'窗沿与墙裙的积尘')
            q.inputs['Distance'].default_value=.42
            q.samples=4
            try:q.only_local=False
            except AttributeError:pass
            wash=g.span(q.outputs['AO'],0,.96,.59,1,1213,1170)
            mottle=g.noise(.41,5,655,1622,g.scale(g.pos,(1,1,.27),428,1596),'外墙色差')
            var=g.span(mottle,.27,.71,.783,1.061,1080,1543)
            base=g.mix(g.source('Base Color'),wash,.76,1424,774,'MULTIPLY')
            g.assign(Base_Color=g.mix(base,var,.9,1670,742,'MULTIPLY'))


def hills(layer):
    # A skyline, not surveyed terrain. Three staggered ridges, with side
    # spurs flowing down toward town. Avoid the dark stripes of radial walls.
    source=bpy.data.objects['远山 · 三层缓坡']
    source.hide_render=True
    source.hide_viewport=True
    hills=Mesh()
    rng=Random(127)
    for j,(radius,height,col) in enumerate([(1270,54,'566557'),(1670,79,'586965'),(2060,106,'586573')]):
        m=mat('远山 · 林带 %d'%(j+1),col,.94)
        g=Graph(m);g.place(306,218)
        value=g.span(g.noise(.015,5,-1518,693),.26,.71,.71,1.14,-1109,751)
        g.assign(Base_Color=g.mix(g.source('Base Color'),value,.64,-398,678,'MULTIPLY'))
        vs=[];fs=[]
        n=2200;rows=9
        for i in range(n):
            a=i*tau/n
            sr=radius+64*sin(8*a+j)+30*sin(a*25+j*.5)
            v=sin(a*5+j*3)*.24+sin(a*13+.9*j)*.119+sin(a*25+j)*.083+sin(58*a+j)*.042
            crest=height*(1+v)+1.12*sin(a*102)+.79*sin(a*223)+rng.uniform(-.72,.82)
            for k in range(rows):
                slope=k/(rows-1)
                r=sr-300*slope+sin(42*a+slope*3)*17+3*sin(132*a+k)
                h=crest*(1-slope**1.45)-4+sin(slope*pi)*(7*sin(29*a+k*.23)+4*sin(61*a+k*.07))+rng.uniform(-.84,1.1)
                vs.append((r*cos(a),r*sin(a),h))
                if k:
                    p=i*rows+k-1;t=((i+1)%n)*rows+k-1
                    fs.append((p,t,t+1,p+1))
        hills.add(m,vs,fs,True)
    hills.finish('三层远山 · 林缘与支脊',layer)
    # Break up the uniform pale strips on the far gables by varying each
    # continuous window bank instead of modifying the near classroom blocks.
    colors=[mat('远楼玻璃 · %d'%i,c,.265,.33) for i,c in enumerate(('384453','465662','4c616c','687878','5b6364'))]
    stucco=[mat('远楼 · 灰墙 %d'%i,c,.72) for i,c in enumerate(('a9a7a2','aba19b','aaa8a0','a9a7a1'))]
    for i,m in enumerate(colors):
        g=Graph(m)
        # Break up the ribbon with vertical piers and sporadic open bays.
        xyz=g.node('SeparateXYZ',-1730,440);g.put(xyz.inputs[0],g.pos)
        length=g.calc(xyz.outputs[0],xyz.outputs[1],'ADD',-1510,367)
        u=g.calc(length,1/(3.15+.13*i),'MULTIPLY',-1290,398)
        offset=g.calc(u,1.,'FRACT',-1090,361)
        edge=g.span(offset,.284,.301,1,0,-798,706)
        scatter=g.noise(.18,1.5,-1013,-212)
        glass=g.mix(m.diffuse_color,rgb('889797'),g.span(scatter,.36,.75,.016,.93,-698,-188),-430,330)
        g.place(212,130)
        g.assign(Base_Color=g.mix(glass,rgb('a09d93'),edge,-165,514),Metallic=.115,Roughness=.43)
    for ob in list(bpy.data.objects):
        if not ob.name.startswith(('远处楼群','远景轮廓 · ')):continue
        data=ob.data
        prev=len(data.materials)
        for m in colors:data.materials.append(m)
        for slot in ob.material_slots[:prev]:
            if '象牙白' in slot.material.name:
                slot.material=stucco[2]
        for f in data.polygons:
            if f.material_index>=prev:continue
            current=data.materials[f.material_index].name
            if '窗' in current or '玻璃' in current:
                f.material_index=prev+rng.randrange(len(colors))
        data.update()


def apply():
    lighting()
    materials()
    hills(group('城市远景'))
