"""Camera finishing: depth haze, soft halation and local late sun."""
def optical_finish():
    group("00  光影 / 长廊晨雾与傍晚薄霭")
    def veil(n,pos,size,k,first,last,anisotropy):
        vol=bpy.data.materials.new(n);vol.use_nodes=True
        tree=vol.node_tree;tree.nodes.clear()
        scatter=tree.nodes.new("ShaderNodeVolumeScatter")
        scatter.inputs["Color"].default_value=(.94,.94,.98,1)
        scatter.inputs["Density"].default_value=k
        scatter.inputs["Anisotropy"].default_value=anisotropy
        end=tree.nodes.new("ShaderNodeOutputMaterial");end.location=(280,150)
        tree.links.new(scatter.outputs[0],end.inputs["Volume"])
        b=Batch();b.box(vol,*pos,*size)
        obj=b.done(n);obj.display_type='WIRE';obj.visible_shadow=False
        for fr,h in [(1,True),(first-1,True),(first,False),(last,False),(last+1,True)]:
            obj.hide_render=h;obj.keyframe_insert('hide_render',frame=fr)
    veil('花架附近 · 斜照散射',(-24.2,30.8,3.7),(17.6,23.2,7.2),.00185,371,430,.37)
    veil('落日 · 边缘散射',(3,15,21),(310,260,44),.000153,913,1008,.54)
    sc.cycles.volume_bounces=0
    ct=sc.node_tree;N=ct.nodes.new;L=ct.links.new
    coeff=next(a for a in ct.nodes if a.type=='MATH' and a.operation=='MULTIPLY' and a.inputs[1].default_value<-.00001 and a.inputs[1].default_value>-.0006)
    coeff.inputs[1].default_value=-.00033
    # Outliers in the Z pass from a single scattered ray must not reach the plate.
    clean=N('CompositorNodeDespeckle');clean.location=(385,-205)
    clean.inputs['Color Threshold'].default_value=.014
    clean.inputs['Neighbor Threshold'].default_value=.39
    L(g,clean.inputs['Image'])
    soft=N('CompositorNodeBlur');soft.location=(545,-191)
    soft.filter_type='GAUSS';soft.inputs['Size'].default_value=(3.6,3.6)
    L(clean.outputs[0],soft.inputs[0]);L(soft.outputs[0],mix.inputs[0])
    glow=N('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='LOW';glow.location=(795,164)
    glow.inputs['Threshold'].default_value=1.66
    glow.inputs['Smoothness'].default_value=.62
    glow.inputs['Size'].default_value=.355
    glow.inputs['Strength'].default_value=.158
    L(mix.outputs[0],glow.inputs[0])
    out.location=(1120,90);L(glow.outputs[0],out.inputs[0])
    if hasattr(sc.render,'compositor_device'):sc.render.compositor_device='GPU'
    sc.cycles.filter_width=1.25
    sc.frame_set(603)
optical_finish()
