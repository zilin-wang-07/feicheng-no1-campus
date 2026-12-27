"""Parallel trench slots and the podium's paved apron."""
def grounds():
    stem=material('场边石材 · 水洗青砂','9E9992',.72,0,6,.31)
    tilemat=[material('水泥 · 铺块 '+str(i),c,.745,0,4.2,.193) for i,c in enumerate(('BEB2A6','C6BBB0','C0B7AC','B8ADA0'))]
    matdark=material('橡胶沟槽阴面','532A23',.8)
    rubber=material('橡胶盖板','A64C3B',.763,0,21,.3)
    rnd=random.Random(16)
    slab(27.068,cy,-.014,6.33,111,stem)
    for j in range(111):
        for k in range(8):
            slab(24.625+k*.751,cy-55+j,-.003,.742,.987,tilemat[rnd.randrange(4)])
    for s in (-1,1):
        x=77+s*36.268
        slab(x,cy,.0074,.36,84.42,rubber)
        for i in range(100):
            y=cy+(i-49.5)*.844
            slab(x,y+.42,.0086,.345,.012,matdark)
            for j in range(6):
                for off in (-.102,0,.102):
                    slab(x+off,y-.36+.137*j,.0086,.028,.083,matdark)
    flush('16 | 分缝混凝土地坪及场地内沿三排泄水孔')
    # Faded top edge and narrow contact strip reveal successive risers at eye level.
    stripe=[material('台面漆 · 磨白 '+str(i),c,.69,0,3.8,.26) for i,c in enumerate(('83C4E1','E5ACA1','86C9BE'))]
    darker=[material('台面漆 · 下沿 '+str(i),c,.78,0,5,.33) for i,c in enumerate(('419DC9','C67870','42A496'))]
    for side in [-1,1]:
        for row in range(11):
            x=24.22-.948*row
            z=.432*(1+row)
            for i in range(3):
                y=cy+side*(10.65+7.2+i*14.4)
                block(x-.01,y,z-.016,.054,13.051,.032,stripe[i])
                block(x+.001,y,z-.407,.006,13.051,.044,darker[i])
    flush('17 | 梯座边沿褪色与根脚积灰')
grounds()
