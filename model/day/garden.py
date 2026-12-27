def paving():
    group('04  铺装 / 文化路 / 小品')
    road=mat('雨浥 · 柏油','494a48',.48,0,.007,17,.30)
    line=mat('漆白标线','dfdace',.63,0,.003,7,.17)
    traffic=mat('引导线','d6a14b',.53,0,.003,3,.24)
    soil=mat('早秋 · 土壤','514439',.8,0,.065,2,.29)
    green=mat('边坡草地','687542',.77,0,.017,3,.42)
    sill=mat('道牙 · 火烧板','afa79b',.44,0,.003,8,.22)
    t=Batch();b=t.box;r=t.rod
    b(mat('城市 · 路基','8e8879',.8,0,.01,.09,.38),0,0,-.659,4000,4000,1.118)
    b(road,23,-14,-.156,1970,15,.163)
    for i in range(-70,71):b(traffic,8*i,-14,-.071,3.86,.126,.006)
    for x in [-210,344]:
        b(road,x,-90,-.136,18,620,.142)
        for k in range(-60,28):b(line,x,k*8,-.064,.135,4.71,.008)
    b(road,13,214,-.131,647,8,.119)
    for i in range(-31,36):b(line,i*8,214,-.067,4.16,.11,.013)
    for x in [-100,-33,34,98,155,281]:
        b(road,x,104,-.121,5.72,210,.092)
    for y in [9,48,78,122,174,207]:
        b(road,-1,y,-.111,197.37,7,.088)
    for y in [34,70,106,141,178,207]:b(road,126,y,-.101,55,4,.102)
    for x in [-210,342]:
        for j in range(-7,8):b(line,x+j*.86,-14,-.059,.47,14.64,.008)
    b(cement,0,-23,-.101,687,3,.169)
    b(cement,0,-2.76,-.109,685,7.39,.189)
    b(sill,0,-6.44,-.054,655,.21,.095)
    for x in range(-154,166,3):
        if abs(x)<28:continue
        b(green,x,2.65,.01,3.1,4.82,.23)
    t.done('文化路与校内道路')
    # rain-darkened square granite. Separate joints and broad continuous rain patches
    pave=[]
    for i,c in enumerate(['b9b8b4','b0b1b0','b9bcbd','c0bebb','c5c3bb','c3bfbb','797773','898686','9c827b','a08781']):
        m=mat('雨庭 · 石板 %02d'%i,c,.34,0,.0017,12,.143)
        tree=m.node_tree;N=tree.nodes.new;L=tree.links.new
        p=tree.nodes['Principled BSDF']
        coord=N('ShaderNodeTexCoord');coord.location=(-1130,-550)
        tx=N('ShaderNodeTexNoise');tx.location=(-740,-510);L(coord.outputs['Object'],tx.inputs[0])
        tx.inputs['Scale'].default_value=.218;tx.inputs['Detail'].default_value=6;tx.inputs['Roughness'].default_value=.61
        ramp=N('ShaderNodeValToRGB');ramp.location=(-490,-560)
        for j,e in enumerate(ramp.color_ramp.elements):
            e.position=(.465,.539)[j];val=(.047,.45)[j];e.color=(val,val,val,1)
        L(tx.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],p.inputs['Roughness'])
        p.inputs['Coat Weight'].default_value=.31;L(ramp.outputs[0],p.inputs['Coat Roughness'])
        p.inputs['IOR'].default_value=1.54
        pave.append(m)
    t=Batch();b=t.box
    b(basalt,0,42,-.063,62,87,.118)
    b(basalt,0,-3.23,-.062,39.6,6.46,.116)
    for i in range(-34,34):
        x=(i+.5)*.9
        for j in range(-8,106):
            if j<0 and abs(x)>19.6:continue
            y=(j+.5)*.8
            cen=abs(x)<22.5 and 20<y<72.2
            m=pick(pave[:6] if cen or j<0 else pave[8:])
            if (x*x+(y-34)**2)<39:m=pave[8]
            if cen and (abs(i+.5) in (8.5,23.5,24.5) or (j-26)%13==0):m=pave[6 if (j-26)%13 else 7]
            if j in (24,90) and abs(x)<22.6:m=pave[7]
            b(m,x,y,-.013,.894,.794,.026)
    for s in (-1,1):
        b(traffic,25.17*s,42,.003,.125,76,.005)
        b(traffic,29*s,42,.003,.116,76,.005)
        for i in range(46):
            b(sill,22.54*s,19.44+i*1.16,.045,.26,1.146,.145)
        for i in range(9):
            b(basalt,23.18*s,21.4+i*6.55,.002,.44,.86,.006)
            for k in range(10):b(alum,23.18*s,21.05+i*6.55+k*.077,.009,.4,.024,.012)
    t.done('花岗岩广场 · 分缝及雨水')
    t=Batch();b=t.box;r=t.rod
    for sign in (-1,1):
        for i in range(19):
            if sign>0 and i in (1,2):continue
            x=sign*(22+4*i)
            b(pale,x,0,1.08,.52,.57,2.25)
            b(basalt,x,0,2.21,.57,.62,.13)
            b(cement,x+sign*2,0,.34,4,.39,.74)
            for j in range(21):b(alum,x+(j/5.25)*sign,0,1.39,.037,.039,1.53)
            for z in [1.82,1.98,.83]:b(alum,x+sign*2,0,z,4,.07,.055)
        for y in [12.2,38.4,72.9,117.4]:
            if sign<0 and 20<y<50:continue
            x=sign*29.47 if sign<0 or y>13 else 34.7
            r(dark,(x,y,-.18),(x,y,5.95),.095,.062)
            r(basalt,(x,y,-.19),(x,y,.7),.19)
            for dx in [-.38,.38]:
                r(dark,(x,y,5.57),(x+dx,y,5.84),.05)
                b(dark,x+dx,y,5.9,.4,.38,.17)
                b(pale,x+dx,y,6.15,.292,.29,.39)
                b(dark,x+dx,y,6.38,.41,.39,.061)
        for x,y,R in [(sign*17.7,64.3,3.86),(sign*10.48,53.25,1.93)]+([(6.32,45,1.81)] if sign==1 else []):
            r(sill,(x,y,-.05),(x,y,.084),R,n=48,smooth=False)
            r(soil,(x,y,.084),(x,y,.116),R-.17,n=48,smooth=False)
    t.done('围栏、花基、庭灯与木椅')
    t=Batch();b=t.box
    # East-side parking and speed bump
    paving=mat('方砖 · 东侧','989387',.5,0,.009,5,.13)
    b(paving,40,27,-.049,18.7,56,.086)
    for j in range(12):
        b(line,34+j*1.03,22,.001,.083,5.2,.01)
    for i in range(33):
        b(dark if i%2==0 else traffic,22+i*.361,18,.038,.361,.46,.089)
        b(dark if i%2==0 else traffic,-22-i*.361,18,.038,.361,.46,.089)
    t.done('车位与减速带')
maroon=mat('木作 · 栗色','783233',.46,0,.004,6,.29)
paving()
