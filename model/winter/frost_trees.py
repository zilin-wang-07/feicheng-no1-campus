"""Winter trees for the gate, modelled from 895 and 900. One unit is one metre."""
import bpy
import random
from math import sin, cos, sqrt, pi, tau
from mathutils import Vector as V


def _colour(hexstr):
    return tuple(((int(hexstr[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)


def _mat(name,colour,r=.73):
    m=bpy.data.materials.new('寒枝 · '+name);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    m.diffuse_color=_colour(colour)
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=r
    return m


def _bark(white=False):
    # Patches of exposed inner bark surrounded by thin, raised flaking plates.
    m=_mat('老树干的石灰底' if white else '悬铃木斑驳的树皮','ddd9ca' if white else '80674d',.78)
    nt=m.node_tree; L=nt.links.new; p=nt.nodes['Principled BSDF']
    def new(kind,x,y):
        n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    tc=new('TexCoord',-1200,50)
    sq=new('VectorMath',-970,120);sq.operation='MULTIPLY';sq.inputs[1].default_value=(1.07,1.09,.63)
    L(tc.outputs['Object'],sq.inputs[0])
    def noise(y,k,detail):
        n=new('TexNoise',-730,y);n.inputs['Scale'].default_value=k
        n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.62
        L(sq.outputs[0],n.inputs['Vector']);return n.outputs[0]
    plates=noise(350,5.6,4.4);micro=noise(-78,72,3.4);grain=noise(-482,315,2.)
    rr=new('ValToRGB',-480,425);r=rr.color_ramp
    colors=('625441','bbac98','c3baa6','d7d0bb','e5ddc9','f3ecd9') if white else (
        '292521','3c302a','554639','81715b','988668','bfac87')
    for i,at in enumerate((.26,.419,.432,.535,.546,.69)):
        e=r.elements[i] if i<2 else r.elements.new(at)
        e.position=at;e.color=_colour(colors[i])
    L(plates,rr.inputs[0])
    mix=new('MixRGB',-206,360);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.33
    L(rr.outputs[0],mix.inputs[1]);L(micro,mix.inputs[2]);L(mix.outputs[0],p.inputs['Base Color'])
    last=None
    for i,(height,depth,strength) in enumerate(((rr.outputs[0],.006,.38),(micro,.004,.52),(grain,.0016,.56))):
        b=new('Bump',-524+182*i,-162-i*102)
        b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=depth
        L(height,b.inputs['Height'])
        if last:L(last,b.inputs['Normal'])
        last=b.outputs['Normal']
    L(last,p.inputs['Normal'])
    return m


def _snow():
    m=_mat('晶雪','e8f1ff',.76)
    nt=m.node_tree; L=nt.links.new;p=nt.nodes['Principled BSDF']
    p.inputs['IOR'].default_value=1.31
    p.inputs['Sheen Weight'].default_value=.22
    tc=nt.nodes.new('ShaderNodeTexCoord');tc.location=(-840,50)
    last=None
    for j,(k,d) in enumerate(((39,.009),(480,.0009))):
        n=nt.nodes.new('ShaderNodeTexNoise');n.location=(-648,100-j*365)
        n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=3.8
        L(tc.outputs['Object'],n.inputs['Vector'])
        b=nt.nodes.new('ShaderNodeBump');b.location=(-397+j*209,80-j*340)
        b.inputs['Strength'].default_value=.45;b.inputs['Distance'].default_value=d
        L(n.outputs[0],b.inputs['Height'])
        if last:L(last,b.inputs['Normal'])
        last=b.outputs['Normal']
    L(last,p.inputs['Normal'])
    return m


class _Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.indices=[];self.mat={}
    def add(self,mat,points,faces):
        n=len(self.v)
        self.v.extend(points);idx=self.mat.setdefault(mat,len(self.mat))
        for f in faces:
            self.f.append(tuple(n+i for i in f));self.indices.append(idx)
    def finish(self,col,name):
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.v,[],self.f)
        for mat in self.mat:m.materials.append(mat)
        m.polygons.foreach_set('material_index',self.indices)
        m.polygons.foreach_set('use_smooth',[True]*len(self.indices))
        m.update();o=bpy.data.objects.new(name,m);col.objects.link(o)
        return o


def build(col):
    rnd=random.Random(900895);u=rnd.uniform;pick=rnd.choice
    up=V((0,0,1))
    bark=_bark();lime=_bark(True);snow=_snow()
    wood=_mat('枝梢','5d4833');husk=_mat('种荚','7d5226')
    leaves=[_mat('晚叶 %d'%i,c) for i,c in enumerate(('8c5930','74502d','be8538','6b6f2f','9c8137','b4671a'))]
    needles=[_mat('雪松 %d'%i,c) for i,c in enumerate(('162e26','253f32','30473d','354d43'))]
    def polar(a,r,h):return V((r*cos(a),r*sin(a),h))
    def along(p,q,r,s,m,n=4):
        t=q-p
        if t.length<.00005:return
        t.normalize();a=t.orthogonal().normalized();b=t.cross(a)
        ring=[a*cos(tau*i/n)+b*sin(tau*i/n) for i in range(n)]
        obj.add(m,[p+x*r for x in ring]+[q+x*s for x in ring],
                [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    def lump(p,r,z,m,n=6):
        points=[p+V((0,0,-z))]
        for x in (-.44,.42):
            for j in range(n):
                a=tau*j/n
                points.append(p+polar(a,r*u(.79,1.04),z*x))
        points.append(p+V((0,0,z)))
        faces=[]
        for j in range(n):
            a=1+j;b=1+(j+1)%n
            faces.extend(((0,b,a),(a,b,b+n,a+n),(a+n,b+n,2*n+1)))
        obj.add(m,points,faces)
    def stroke(ctrl,radii,n=13,sub=3,cap=0,white=False):
        # Smooth centreline through hand-placed fork positions. Radius modulation
        # is phase coherent along the grain, including the whitewashed section.
        pts=list(map(V,ctrl));ps=[];rs=[]
        for j in range(len(pts)-1):
            a,b,c,d=pts[max(j-1,0)],pts[j],pts[j+1],pts[min(j+2,len(pts)-1)]
            for k in range(sub):
                t=k/sub
                ps.append(b+((c-a)*t+(a*2-b*5+c*4-d)*t*t+(-a+b*3-c*3+d)*t*t*t)*.5)
                rs.append((1-t)*radii[j]+t*radii[j+1])
        ps.append(pts[-1]);rs.append(radii[-1])
        p0=u(0,tau);a=None;verts=[];f=[];f2=[]
        cv=[];cf=[];sides=16 if n>17 else 8
        for j,(p,r) in enumerate(zip(ps,rs)):
            t=(ps[min(j+1,len(ps)-1)]-ps[max(0,j-1)]).normalized()
            if a is None:a=t.orthogonal().normalized()
            a=(a-t*a.dot(t)).normalized();b=t.cross(a)
            for i in range(n):
                ang=tau*i/n
                rr=r*(1+.048*sin(3*ang+p0+.023*j)+.029*cos(8*ang+j*.018)+.018*sin(13*ang-j*.031)+u(-.017,.017))
                v=p+(a*cos(ang)+b*sin(ang))*rr
                verts.append(v)
                if j:
                    s=j*n+i;h=j*n+(i+1)%n
                    fs=f2 if white and p.z<=1.248 else f
                    fs.append((s-n,h-n,h,s))
            if cap:
                across=t.cross(up).normalized()
                normal=across.cross(t)
                crest=cap*(.88+.16*sin(.54*j+p0)+.09*cos(1.84*j)+u(-.1,.115))
                crest*=min(1,.46+j*.27,.26+(len(ps)-j-1)*.32)
                shift=.06*sin(j*.3)+u(-.04,.035)
                for h in range(sides+1):
                    v=2*h/sides-1;ang=1.33*v+shift
                    depth=(1-v*v)**.48*crest+r*(1+.034*sin(8*ang+.35*j))-.006
                    extra=u(-.0045,.0045) if n>17 else u(-.002,.002)
                    if h==0 or h==sides:depth=r*.79
                    cv.append(p+(normal*cos(ang)+across*sin(ang))*(depth+extra))
                    if j and h:
                        q=len(cv)-1
                        cf.append((q-sides-2,q-sides-1,q,q-1))
                if n>17 and j%2==0 and rnd.random()<.76:
                    # Snow clings beyond the main ridge in rounded, broken lips.
                    for sign in [-1,1]:
                        if rnd.random()<.29:continue
                        loc=p+normal*(r*.60+crest*.14)+sign*across*(r*.78+crest*.22)
                        length=u(.014,.042)
                        lump(loc,length,length*u(.76,1.5),snow)
        f.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
        if f2:
            # Share the section boundary so the lime wash follows the trunk.
            first=len(obj.f);obj.add(bark,verts,f+f2)
            idx=obj.mat.setdefault(lime,len(obj.mat))
            for i in range(first+len(f),len(obj.f)):obj.indices[i]=idx
        else:obj.add(bark,verts,f)
        if cap:obj.add(snow,cv,cf)
    def leaf(p,a,size,near):
        h=polar(a,1,0);v=polar(a+pi/2,1,0)
        d=(h*u(.22,1.17)-up*u(.48,1.10)).normalized()
        bend=u(-.7,.7);side=(v+bend*d.cross(v)).normalized();face=d.cross(side)
        start=p+d*size*.17
        if near:along(p,start,.0015,.0012,wood,3)
        outline=[(-.31,-.06),(-.43,.22),(-.29,.17),(-.51,.53),(-.25,.47),
                 (-.23,.676),(-.17,.54),(0,1),(.17,.54),(.235,.676),
                 (.25,.47),(.51,.53),(.29,.17),(.43,.22),(.31,-.06)]
        if not near:outline=outline[1:14:2]
        curve=u(-.26,.14)
        points=[start+size*(d*.29+face*.012)]
        for x,y in outline:
            points.append(start+size*(d*y+side*x+face*(abs(x)*.34+curve*y*y+u(-.037,.047))))
        obj.add(pick(leaves),points,[(0,j+1,1+(j+1)%len(outline)) for j in range(len(outline))])
        if near and rnd.random()<.58:
            along(start,points[8],.001,.00032,husk,3)
            if rnd.random()<.27:lump(start+up*.01,size*.16,size*.1,snow)
    def fruit(p,near):
        tip=p+polar(u(0,tau),u(.015,.053),-u(.11,.23))
        along(p,tip,.0022,.0014,wood,3)
        lump(tip,.021,.025,husk,8 if near else 5)
        if near:
            for i in range(10):
                d=polar(i*2.3999,.018,u(-.013,.013))
                along(tip+d*.83,tip+d*1.24,.002,.0004,wood,3)
            if rnd.random()<.69:lump(tip+up*.019,.015,.009,snow)
    def twig(p,vec,r,depth,near=False,heavy=False):
        end=p+vec
        mid=p+vec*.44+polar(u(0,tau),vec.length*.095,u(-.05,.05)*vec.length)
        along(p,mid,r,r*.78,wood,6 if near else 4)
        along(mid,end,r*.81,r*.49,wood,6 if near else 4)
        if r>.02 and abs(vec.z)<vec.length*.83:
            along(p+up*r*.86,mid+up*r*.78,r*.70,r*.57,snow,5)
            along(mid+up*r*.78,end+up*r*.51,r*.57,r*.25,snow,5)
        if depth:
            for i in range(3 if near or depth>1 else 2):
                d=vec.normalized()+polar(u(0,tau),u(.56,1.13),u(-.34,.51))
                root=end if i==0 else mid.lerp(end,u(-.15,.73))
                twig(root,d.normalized()*vec.length*u(.45,.75),r*.57,depth-1,near,heavy)
        else:
            if rnd.random()<(.49 if heavy else .175):
                for i in range(rnd.randint(2,5)):
                    leaf(end.lerp(mid,u(.02,.55)),u(0,tau),u(.098,.182),near)
            elif rnd.random()<(.205 if near else .085):fruit(end,near)

    # 900, south kerb. A low Y-shaped pollard frames the upper third of the image.
    obj=_Mesh()
    stroke([(-5.73,-20.6,-.12),(-5.73,-20.6,.11),(-5.7,-20.6,.7),(-5.7,-20.595,1.24),
            (-5.74,-20.58,1.97),(-5.73,-20.55,2.41),(-5.78,-20.54,2.81),
            (-5.51,-20.5,3.27),(-5.38,-20.41,3.82),(-5.15,-20.46,5.8)],
           [.36,.29,.218,.203,.215,.242,.282,.185,.148,.092],44,9,white=True)
    west=[(-5.68,-20.56,2.64),(-6.03,-20.57,2.846),(-6.38,-20.48,2.914),
          (-6.88,-20.37,3.023),(-7.35,-20.31,3.1),(-7.84,-20.27,3.17),
          (-8.26,-20.16,3.355),(-8.77,-20.07,3.69),(-9.32,-19.98,4.58)]
    stroke(west,[.204,.183,.156,.128,.114,.098,.079,.058,.025],32,10,.073)
    stroke([west[3],(-7.22,-20.16,3.23),(-7.48,-19.98,3.5),(-7.84,-20.05,3.81),
            (-8.31,-20.08,4.47)],[.103,.081,.069,.049,.028],24,11,.046)
    stroke([west[5],(-8.34,-19.97,3.265),(-8.97,-19.65,3.51),(-9.69,-19.39,3.67),
            (-10.44,-19.33,4.04)],[.066,.057,.044,.032,.013],22,11,.039)
    # Broken snags and recessed knots at old branch scars.
    for i in [1,2,4,6]:
        p=V(west[i]);base=p+V((0,-.104,.021));q=base+V((-.028,-.081,.028))
        s=.068-.0055*i
        along(p,base,s*1.4,s,bark,14);along(base,q,s,s*.84,bark,14)
        lump(q,s*.72,s*.68,wood,10);lump(q+up*s*.77,s*.71,s*.46,snow,9)
    for i in range(29):
        j=rnd.randint(3,7);p=V(west[j]).lerp(V(west[j+1]),u(.05,.95))
        angle=u(0,tau)
        twig(p,polar(angle,u(.32,.77),u(.19,.82)),u(.012,.026),2,True,True)
    for i in range(10):
        p=V((-8.97,-19.65,3.51)).lerp(V((-10.44,-19.33,4.04)),u(0,1))
        twig(p,polar(u(1.5,4.2),u(.4,.85),u(.008,.39)),u(.012,.021),2,True,True)
    for i in range(11):
        p=V(west[rnd.randint(2,6)])
        v=polar(u(.35,2.63),u(.29,.66),u(-.19,.16))
        twig(p,v,.008,1,True,i%2==0)
        if i%2:fruit(p+v,True)
    for i in range(13):
        p=V((-5.75,-20.515,2.84))
        twig(p,polar(u(.57,1.98),u(.64,1.39),u(.55,1.84)),u(.032,.058),2,True,False)
    obj.finish(col,'文化路 · 近景悬铃木和枝头积雪')

    # Dormant street trees on the far pavement, aligned along the fence.
    for index,(x,y,h) in enumerate([(-21.85,-5.02,10.7),(-31.2,-5.12,12.6),
                                     (-41.94,-5.0,10.92),(-52,-5.22,11.3),
                                     (-63,-5.1,10.5),(20.6,-5.16,11.8)]):
        obj=_Mesh()
        foot=V((x,y,0));top=foot+polar(u(0,tau),u(.1,.3),u(2.36,2.84))
        stroke([foot-up*.09,foot+up*.15,foot+up*1.22,top-up*.37,top],
               [.322,.239,.193,.181,.206],16,5,white=True)
        for j in range(5):
            ang=j*2.3999+index*.55+u(-.2,.2)
            arm=polar(ang,u(2.64,4.3),h-top.z-u(.3,2.1))
            a=top+arm*.23+polar(ang,.53,-.56);b=top+arm*.53+polar(ang+.4,.51,-.37)
            c=top+arm*.75+polar(ang-.5,.22,.15);d=top+arm
            stroke([top-up*.17,a,b,c,d],[.128,.094,.067,.038,.015],10,3,.039)
            for k in range(8 if index<3 else 6):
                root=pick((a,b,c,d)).lerp(c,u(.05,.7))
                axis=polar(ang+u(-1.5,1.5),u(.48,1.52),u(.41,1.74))
                twig(root,axis,u(.02,.042),2 if index<3 else 1,False,k==0)
        for j in range(11):
            p=foot+polar(u(0,tau),u(.12,.43),.059)
            lump(p,u(.117,.234),u(.08,.183),snow,8)
        obj.finish(col,'路北 · 冬日行道树 %02d'%(index+1))

    # Cedars have layered sprays, pendulous tips and flecks of exposed needles.
    for index,(x,y,h) in enumerate([(-22.89,4.38,11.4),(-32.3,4.87,13.12),(-46.5,4.9,10.7)]):
        obj=_Mesh();foot=V((x,y,.016))
        along(foot,foot+up*h,.21,.014,bark,10)
        for j in range(72):
            t=.137+.849*j/72
            p=foot+up*(t*h);ang=j*2.399963+u(-.3,.3);axis=polar(ang,1,0)
            cross=polar(ang+pi*.5,1,0)
            l=h*(1.05-t)**.77*u(.233,.411)
            reach=p+axis*l+up*((t-.7)*.38+u(-.31,.36))
            mid=p.lerp(reach,.55)+up*u(.05,.23)
            along(p,mid,.037,.026,wood);along(mid,reach,.026,.006,wood)
            for k in range(11):
                fr=(k+1)/11
                c=p.lerp(reach,fr)+up*(.09*sin(pi*fr))
                lateral=cross*((1 if k%2 else -1)*u(.34,.83)*l*(1.18-fr)*.43)
                tip=c+axis*l*u(.11,.28)+lateral-up*u(.036,.271)
                base=c.lerp(tip,.36)+up*.11
                wd=u(.098,.201)*min(l,1.21);vec=(tip-c).normalized().cross(up)
                off=vec*wd
                obj.add(pick(needles),[c,base+off,tip,base-off,base+up*.056],
                        [(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
                for g in range(4):
                    root=c.lerp(tip,g*.21)+up*.04;end=root+vec*u(-wd,wd)-up*u(.11,.32)+axis*.119
                    obj.add(pick(needles),[root-off*.42,root+off*.42,end],[(0,1,2)])
                if rnd.random()<.66:
                    d=up*u(.025,.058);centre=base+up*.078+d
                    obj.add(snow,[c+d,base+off*.88+d,tip+d,base-off*.88+d,centre],
                            [(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
        obj.finish(col,'校垣 · 雪松 %02d'%(index+1))
