"""Parked vehicles, built in the namespace of base.py. Front points south."""
def parked_cars():
    group('前院 · 东侧停车位')
    paint=[mat('车漆 · 珍珠白','e6e6df',.215,.32),mat('车漆 · 云母银灰','747e87',.21,.61),
           mat('车漆 · 瓷白','f5f3e8',.198,.25)]
    for m in paint:
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Coat Weight'].default_value=.82
        p.inputs['Coat Roughness'].default_value=.123
    tyre=mat('汽车 · 胎壁','1d1e20',.693,0,.001,78,.13)
    trim=mat('汽车 · 密封胶','141719',.397,.08)
    rim=mat('汽车 · 铝合金','a7aaad',.238,.75)
    glass=mat('汽车 · 隔热玻璃','1d2b33',.088,.49)
    tail=mat('汽车 · 尾灯','a50d12',.192,.34)
    lamp=mat('汽车 · 灯罩','d4e2e6',.134,.47)
    plate=mat('汽车 · 蓝牌','18437c',.26,.16)
    for j,x in enumerate((35.,39.,42.)):
        suv=j==1
        t=Batch()
        colr=paint[j]
        w=(.893,.937,.872)[j]
        l=(2.323,2.365,2.241)[j]
        r=.348 if suv else .314
        h=1.047 if suv else .927
        ht=(1.461,1.701,1.425)[j]
        def box(m,x,y,z,a,b,c):
            t.box(m,x,y,z,a,b,c)
        def bodyline(s,station):
            y,k,z=station
            return [(s*w*k*u,y*l,zz) for u,zz in
                    ((.862,.171),(.986,.267),(1.,z-.136),(.969,z-.051),(.864,z),(.52,z+.026),(0,z+.037))]
        stations=[(-1,.791,h-.304),(-.979,.905,h-.242),(-.917,.986,h-.193),
                  (-.804,1.,h-.14),(-.493,1,h-.051),(-.299,1,h-.016),
                  (.045,1,h),(.43,1,h+.035),(.747,1,h+.061),
                  (.907,.978,h+.042),(.985,.892,h-.012),(1,.774,h-.054)]
        for s in (-1,1):
            rows=[bodyline(s,q) for q in stations]
            for a,b in zip(rows,rows[1:]):
                for k in range(len(a)-1):
                    quad=(a[k],b[k],b[k+1],a[k+1])
                    t.face(trim if k==0 else colr,*(quad if s>0 else quad[::-1]))
        for q in [stations[0],stations[-1]]:
            face=bodyline(1,q)+bodyline(-1,q)[-2::-1]
            t.face(colr,*(face if q[0]<0 else face[::-1]))
        box(trim,0,0,.224,w*1.73,l*1.84,.118)
        # Cabin profiles: scuttle, A pillars, roof crown and rear glass.
        cab=[(-.503,h-.074,.848),(-.196,ht-.106,.672),(-.115,ht-.04,.661),
             (.13,ht,.655),(.594 if suv else .358,ht-.046,.67),
             (.816 if suv else .47,ht-.12,.693),(.921 if suv else .758,h+.037,.831)]
        for s in (-1,1):
            def side(q):
                y,z,u=q
                return (s*u*w,l*y,z)
            def foot(q):
                y=q[0]
                return (s*w*.906,y*l,h+.11*y-.031)
            for i,(a,b) in enumerate(zip(cab,cab[1:])):
                p,q=side(a),side(b)
                ca=(0,p[1],p[2]+.029)
                cb=(0,q[1],q[2]+.029)
                top=(p,q,cb,ca)
                t.face(glass if i in (0,5) else colr,*(top if s==1 else top[::-1]))
                pane=(foot(a),foot(b),q,p)
                t.face(glass,*(pane if s==1 else pane[::-1]))
                t.rod(colr,p,q,.038,n=8)
                t.rod(rim,foot(a),foot(b),.014,n=6)
                if i in (0,5):
                    t.rod(trim,ca,p,.023,n=6)
            for k in (2,3,5):
                t.rod(trim if k==3 else colr,foot(cab[k]),side(cab[k]),.055 if k==3 else .039,n=8)
            if suv:
                t.rod(rim,(s*.537,-.34,ht-.008),(s*.537,1.54,ht-.041),.033,n=7)
            for f in (-.45,.119,.557):
                t.rod(trim,(s*w*.99,l*f,.308),(s*w*1.001,l*f,h-.093),.006,n=5)
            for f in (.017,.447):
                box(rim,s*w,l*f,h-.173,.043,.169,.034)
            t.rod(trim,(s*.747,-.727,h+.014),(s*.954,-.765,h+.098),.031,n=7)
            t.ball(colr,s*.995,-.761,h+.135,.128,.093,.069,n=14)
            box(glass,s*.991,-.69,h+.134,.169,.019,.085)
            for y in (-l*.596,l*.609):
                def disc(m,a,b,rad):
                    t.rod(m,(s*a,y,r),(s*b,y,r),rad,n=36,smooth=False)
                disc(trim,w-.182,w+.004,r*1.069)
                disc(tyre,w-.142,w+.026,r)
                disc(rim,w+.024,w+.034,r*.716)
                disc(trim,w+.033,w+.036,r*.646)
                for i in range(10):
                    a=tau*i/10
                    t.rod(rim,(s*(w+.045),y,r),
                          (s*(w+.043),y+cos(a)*r*.668,r+sin(a)*r*.668),.024,.016,n=6)
                disc(rim,w+.033,w+.071,r*.207)
                disc(trim,w+.069,w+.073,r*.097)
            t.ball(lamp,s*w*.733,-l*.983,h-.374,.179,.061,.064,n=12)
            t.ball(tail,s*w*.725,l*.984,h-.201,.211,.06,.073,n=12)
        box(trim,0,-l-.001,.391,1.19,.043,.193)
        for i in range(4):
            box(rim,0,-l-.027,.322+.041*i,1.126,.012,.008)
        for s in (-1,1):
            box(plate,0,s*(l+.042),.466,.441,.024,.14)
            box(rim,0,s*(l+.018),.274,1.281,.046,.031)
        ob=t.done(('东侧 · 白色轿车','东侧 · 灰色 SUV','东侧 · 白色紧凑轿车')[j])
        ob.location=(x,22,0)
parked_cars()
