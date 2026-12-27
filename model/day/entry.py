"""肥城一中｜门柱、伸缩门与金球飘带。使用米制，南门地面为原点。"""
import bpy
import math, random, os
from math import sin, cos, pi, sqrt, tau
from mathutils import Vector, Matrix

rng = random.Random(89254)
u = rng.uniform

def group(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

portal = group('南门 · 校名柱与伸缩门')
plaza = group('前庭 · 金球与飘带')


def color(s):
    def comp(i):
        f = int(s[i:i+2], 16) / 255.
        return f / 12.92 if f < .04045 else ((f+.055)/1.055)**2.4
    return tuple(comp(i) for i in (0, 2, 4)) + (1.,)

def mat(name, hexcol, rough=.5, metal=0., grain=None, scale=100):
    m = bpy.data.materials.new('前庭 | ' + name)
    m.use_nodes = True
    m.diffuse_color = color(hexcol)
    m.roughness, m.metallic = rough, metal
    tree = m.node_tree
    p = tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if grain:
        tc = tree.nodes.new('ShaderNodeTexCoord')
        tex = tree.nodes.new('ShaderNodeTexNoise')
        ramp = tree.nodes.new('ShaderNodeValToRGB')
        tc.location = (-1050, 20)
        tex.location = (-830, 20)
        ramp.location = (-540, 20)
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = 2.8
        ramp.color_ramp.elements[0].position = .23
        ramp.color_ramp.elements[1].position = .78
        ramp.color_ramp.elements[0].color = color(hexcol)
        ramp.color_ramp.elements[1].color = color(grain)
        tree.links.new(tc.outputs['Object'],tex.inputs['Vector'])
        tree.links.new(tex.outputs['Fac'],ramp.inputs['Fac'])
        tree.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
    return m

stone = mat('枣红花岗岩', '362026', .215, .094, '88554a', 101)
dark = mat('芝麻黑', '1a1c21', .32, .04, '555352', 76)
basalt = dark
light = mat('灰麻踏步', '888787', .59, 0, 'c3bfb6', 69)
pink = mat('浅红石材', 'b1968f', .44, 0, 'd8c8b4', 97)
gold = mat('贴金浮雕','ffca62', .235, .7)
aged = mat('校名字铜','bc9962',.329,.68)
gold.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('915213')
gold.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .20
white = mat('釉面砖','ecede7', .36)
edge = white
gray = mat('水泥勾缝','a3a59e', .66)

alu = mat('铝型材','bac2bf', .29, .74)
chrome = mat('银镜不锈钢','e3e7e6', .147, .935)
brushed = mat('拉丝钢板','b0b9bc', .28, .83)
red = mat('警示灯带','f52433', .245, .25)
red.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=color('ff1129')
red.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=3.7
ink = mat('铸铁','202c33', .4, .42)
roof = mat('深色屋面','37434b', .46, .31)
glass = mat('青灰玻璃','172d34', .112, .39)
glass.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .69

# Each mesh belongs to one physical subassembly. Geometry stays editable in
# local coordinates, including the analytic stainless-steel sweep profiles.
class Mesh:
    def __init__(self):
        self.v, self.f, self.m, self.mi, self.sm = [], [], [], [], []
    def add(self, pts, faces, material, smooth=False):
        if material not in self.m:
            self.m.append(material)
        idx = self.m.index(material)
        offset = len(self.v)
        self.v.extend(pts)
        for face in faces:
            self.f.append(tuple(i+offset for i in face))
            self.mi.append(idx)
            self.sm.append(smooth)
    def face(self, pts, material):
        self.add(pts,[range(len(pts))],material)
    def box(self, x,y,z,w,d,h,m):
        self.add([(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1)
                  for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                 [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def ring(self,x,y,profile,m,n=128):
        # Revolve a closed, counter-clockwise (radius,height) profile.
        k=len(profile)
        coords=[(x+r*cos(tau*i/n), y+r*sin(tau*i/n),z)
                for i in range(n) for r,z in profile]
        faces=[]
        for i in range(n):
            a=i*k
            b=(i+1)%n*k
            for j in range(k):
                l=(j+1)%k
                faces.append((a+j,b+j,b+l,a+l))
        self.add(coords,faces,m)
    def rod(self, a,b,r,m,n=12,r2=None):
        a,b=Vector(a),Vector(b)
        v=(b-a).normalized()
        s=v.orthogonal().normalized()
        t=v.cross(s)
        dirs=[s*cos(tau*i/n)+t*sin(tau*i/n) for i in range(n)]
        coords=[a+r*d for d in dirs]+[b+(r2 if r2 else r)*d for d in dirs]
        faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        self.add(coords,faces+[tuple(reversed(range(n))),tuple(range(n,2*n))],m)
    def round(self,x,y,z,r,b,c,m,n=20,k=12,smooth=True):
        pts=[(x,y,z-c)]
        for j in range(1,k):
            e=pi*j/k
            for i in range(n):
                a=tau*i/n
                pts.append((x+r*sin(e)*cos(a),y+b*sin(e)*sin(a),z-c*cos(e)))
        pts.append((x,y,z+c))
        faces=[]
        for i in range(n):
            lo=i+1
            hi=(i+1)%n+1
            faces.append((0,hi,lo))
            for j in range(k-2):
                faces.append((lo,hi,hi+n,lo+n))
                lo+=n
                hi+=n
            faces.append((lo,hi,len(pts)-1))
        self.add(pts,faces,m,smooth)
    def finish(self,name,collection,bev=0,loc=(0,0,0)):
        data=bpy.data.meshes.new(name)
        data.from_pydata(self.v,[],self.f)
        for m in self.m:
            data.materials.append(m)
        data.polygons.foreach_set('material_index',self.mi)
        data.polygons.foreach_set('use_smooth',self.sm)
        data.update()
        obj=bpy.data.objects.new(name,data)
        obj.location=loc
        collection.objects.link(obj)
        if bev:
            edge=obj.modifiers.new('磨圆棱边','BEVEL')
            edge.width=bev
            edge.segments=3
            edge.limit_method='ANGLE'
            edge.angle_limit=.60
            edge.harden_normals=True
            wn=obj.modifiers.new('加权法线','WEIGHTED_NORMAL')
            wn.keep_sharp=True
        return obj

# 866 实拍的校名笔画轮廓。每两个字节为一个轮廓点，依次是图像坐标 u、v。
outlines=[
    # 肥
    ["48384738473946394539453a443a443b443c443d443e443f44404441444245424642464147414841494149404a404b404c404c3f4d3f4e3f4e3e4f3e503e503d513d523d523c533c543c543b553b563b563a573a573958395939593859375a375a365b365c365c355b355b345b335b325b315b305b2f5b2e5c2e5c2d5b2d5b2c5c2c5d2c5d2d5e2d5f2d5f2e602e612e612f622f62306231623263326333633463356235623662376238613861396039603a5f3a5f3b5e3b5e3c5d3c5c3c5c3d5b3d5a3d5a3e593e583e583f573f563f56405540544053405341524151415142504250434f434e434e444d444c444c454b454a454945494648464746464645464446434642464146414540453f453f443f433f423f413f403e403e3f3e3e3e3d3e3c3f3c3f3b3f3a3f394039403840374036403540344134413341324131423142304330432f422f422e412e402e402d3f2d3f2c402c412c422c422b432b432a442a452a45294629472947284828492849274a274b274b264c264d264d254e254f255025512552255325542555255526562656275628572857295629562a562b552b552c542c542d542e532e532f522f52305231523251325133503350344f344f354e354d354d364c364b364b374a374a384938","2a4729472847284627462745274427432742284228412840283f283e293e293d293c293b293a2a3a2a392a382a372a362b362b352b342b332b322c322c312c302d302d2f2d2e2d2d2d2c2d2b2d2a2e2a2e292e282f282f272f2630263027312731283129322933293328342835283527362736263726382639263a263a273b273b283b293b2a3b2b3b2c3b2d3b2e3b2f3b303b313b323b333b343b353b363b373b383b393b3a3c3a3c3b3c3c3c3d3c3e3c3f3c403c413c423c433c443c453c463c473c483b483b493b4a3c4a3c4b3c4c3b4c3b4d3a4d394d384d374d364d354d344d334d324d314d304d304c2f4c2f4b2e4b2e4a2d4a2d492c492c482c472b47","483248314830482f482e482d472d462d462e452e442e442f443045304531463146324732","324332423142314130413040303f303e303d313d313c313b323b323a313a303a303b303c2f3c2f3d2f3e2e3e2e3f2e402e412e422e432e442e452f452f462e462e472f4730473048314831493249334934493549364937493849384838473747374638463845374537443644364535453544354334433343","352e352d342d332d332e322e312e312f31303030303130323132323233323331343135313530352f"],
    # 城
    ["45524452445143514251415141504050404f404e404d404c3f4c3e4c3e4d3d4d3d4e3c4e3c4f3b4f3a4f3a503950385038513751375236523552355334533454335432543154315530552f552e552d552c552b552b542a542a532b532b522a522a512a502b502c502d502d4f2d4e2e4e2f4e304e304d304c314c324c334c334b344b344a354a354935483648374837473746374537443644364337433843384237423642354235433443334332433143314430442f442e442d442c442c452b452a4529452845284427442743284329432a432b432c432c422d422e422f42304230413141324133413441344035403640363f363e353e353d363d373d383d383c383b383a393a39393a393a383b383c383c393d393e393f394039403a403b413b413c423c423d433d433e423e423f413f403f3f3f3f403e403e413e423e433f433f423f4140414042404340443f443f45404540444144414342434242424143414340433f433e443e443d443c453c453b463b463a46394739483949394a394a3a4a3b4b3b4b3a4c3a4c394d394e394e384f384f374f364f354f344e344e354e364d364d354d344d334d324d314d304d2f4d2e4e2e4e2f4e304f304f314f32503251325133513452345235533554355436553655355635573557365836583758385839583a573a573b573c563c563d573d573e583e593e593f5a3f5a405b405b415b425b435b445b455a455a465a475a485a495a4a5a4b5a4c5b4c5b4d5b4e5c4e5c4f5c505c515d515d525e525e515f515f5060506150614f614e624e624d624c624b634b634a624a62496349634863476346624662456145614460445f445f4360436143624363436443644464456545654665476548664866496549654a654b654c654d654e644e644f634f6350635162516252625361536154605460555f555f565e565e575f575f585f596059605a605b605c615c615d615e615f61606161606160625f625e625d625d615c615c605c5f5c5e5c5d5b5d5b5c5b5b5b5a5b595b585a58595858585758575756575656555654565455535553545254525351535152515151505050504f504e504d504c4f4c4f4b4f4a4e4a4e494d494c494b494b484b474a474a464a454a444b444b434c434c424d424d414d404e404e3f4d3f4c3f4c404b404b414a414a42494249434944494549464947494848484849484a474a474b474c474d464d464e464f465046514551","6733663365336534643463346335623562366136603660375f375e375d375d365c365b365b355a355a345a335933593259315930592f5a2f5b2f5c2f5d2f5e2f5f2f602f602e612e622e622f632f642f652f662f672f682f692f6a2f6a3069306931683168326732","514650465047504850495149514a524a534a53495348544854475347534653455344524452455145","58535852575257515750574f574e574d564d564e554e554f544f54505350525052515351545155515552545253525353545355535653575357545854"],
    # 第
    ["453b453c443c443d453d453e453f45404541464146404740484049404a404b404c404c3f4d3f4e3f4f3f503f50405140524052415341534253435344534553465347534852485249524a524b514b514c514d504d504e4f4e4f4f4e4f4d4f4c4f4c504b504a504950495148514850475046504550454f444f444e434e424e424d414d414e414f4150415141524153415441554156415741584159415a415b415c415d415e415f41604161416240623f623e623e613d613d603d5f3d5e3d5d3d5c3d5b3d5a3d593d583d573d563d553d543d533d523d513d503d4f3d4e3c4e3b4e3a4e3a4f394f3950385038513751365136523653355335543454345533553255325631563157305730582f582e582e572d572c572c562c552c542d542d532d522e522e512f512f503050304f314f324f324e334e334d334c344c354c354b364b364a364936483647364637463745374437433742374137403840383f383e383d373d363d363c353c353b363b363a3639373937383838383739373a373a36393639353934393339323931383137313631363235323533343333333334323432353135313630362f362f372e372d372c372c362c352c342d342d332e332e322e312f312f3030303130312f322f332f332e342e352e352d362d362c362b372b382b382a392a39293a293b293b283a283a273b273c273c283d283d293d2a3e2a3e2b3e2c3d2c3d2d3d2e3c2e3c2f3c303c313c323c333c343d343d333e333f3340334032413241314130412f412e422e422d422c432c432b442b442a44294428452845274526442644254424452446244625472547264826482748284829482a472a472b472c482c492c4a2c4b2c4b2d4b2e4b2f4a2f4a304a314931483148324732463246334533453444344334433542354135413642364336433544354535453446344734483448354935493649374938483848394739473a463a463b","4d464d454d444c444c434b434a43494349444844474446444645454545464547454844484449444a454a454b464b464c474c474b484b494b4a4b4b4b4b4a4c4a4c494d494d484d47","2e2c2e2d2e2e2e2f2e302e312d312d302d2f2d2e2c2e2b2e2b2d2a2d2a2c2a2b2b2b2c2b2d2b2e2b"],
    # 一
    ["533154315432553256325732573358335933593459355a355a365a375a385a395a3a593a593b583b573b563b553b543b533b523b513b513a503a4f3a4f3b4e3b4d3b4c3b4b3b4a3b493b483b473b463b463c453c443c433c423c423d413d403d3f3d3f3e3e3e3d3e3d3f3c3f3b3f3a3f3a40394038403740364036413541344133413241314130412f412e412d412c412c402b402b3f2a3f2a3e2a3d2a3c293c293b293a2939283928382837283629362a362b362c362d362e362f363036313632363336343634353535363537353734383439343a343b343c343c333d333e333f33403340324132423243324432453246324732483249324a324a314b314c314d314e314f31503151315231"],
    # 中
    ["456245614560455f455e455d455c455b455a445a445943594259415940593f593e593e5a3d5a3c5a3b5a3a5a3a5b395b385b375b375a365a3659365835583557355635553554355335523452345134503350334f324f324e324d314d314c314b304b304a2f4a2f492f482e482e472e462d462d452d442c442c432c422c412d412d422e422e432f432f44304430453046314631473247324833483349334a344a344b354b354c364c364d374d374e384e384f394f39503a503b503b4f3c4f3d4f3d4e3e4e3e4d3f4d404d404c404b414b414a424a434a43494449444845484547454645454544454345424541454044404340434142414141404140423f423e423e433d433c433c443b443a443a453945384537453746364635463446334633453245314531443044304330423142324232413341334034403540353f363f373f383f383e393e3a3e3a3d3b3d3c3d3d3d3e3d3e3c3f3c403c413c413b423b433b443b453b453a4539453845374536453545344533453245314530452f442f442e442d432d432c442c442b452b462b472b472a482a4829482848274927492849294a294a2a4b2a4c2a4c2b4c2c4c2d4b2d4b2c4b2b4a2b492b482b482c482d492d4a2d4a2e4a2f4b2f4b304c304c314c324d324d334d344d354e354e364e374f374f365036503750385039503a513a513b523b533b543b543a553a553b563b573b573c563c563d573d573e583e583f593f59405a405a415a425b425b435b445b455b465a465a4759475847584857485648564955495449544a534a524a524b514b514c514d524d524e534e534f53505450545155515552555355545454545553555356525651565155505550564f564e564d564d574c574b574b584b594a594a5a4a5b4a5c4a5d4a5e4a5f4a604a61496149624963496449654966496749684969496a496b496c496d496e496f486f476f476e466e456e456d446d446c446b446a44694468456845674566456545644563","5c685d685d675e675e685f68606860695f695f6a5e6a5d6a5d695c695b695a695a685a675b675c67"],
    # 学
    ["2f5a2f592f582f572f562f5530553054315431533152315132513250324f324e334e334d334c334b334a344a3449344834473446354635453544364436433642374237413841384039403a403a41394139423a423b423b413b403b3f3a3f393f393e383e383d373d373c373b373a37393738373738373836383538343833393339323a323a313a303b303c303c2f3d2f3e2f3f2f402f412f41304131413240324033403441344133413242324231433143304430442f452f462f472f482f492f49304a304b304b314c314c304d304d2f4e2f4e2e4f2e4f2d502d502c512c512b522b532b542b552b552a562a572a572b582b592b592c5a2c5a2d5a2e5a2f5a305a3159315932593358335834573457355635563655365537543754385338533954395539563957395839583a593a5a3a5b3a5c3a5c3b5d3b5e3b5f3b5f3c603c613c623c623d633d633e643e643f653f65406640674067416841684269426943694469456a456a4669466947694868486849674966496549644963496249624a614a604a5f4a5f495f485e485e495d495d4a5c4a5c495c485d485d475c475b475b465b455b445c445c435c425c415c405b405b3f5a3f593f583f573f563f553f543f5440534052405140504050414f414e414e424d424c424b424b434a434a4449444844484547454645464646474747474648464845494549464a464b464c464d464d454e454f4550455145524553455445544655465547564756485649564a564b564c554c554d544d544e534e534f524f525051505151505150524f524f534e534e544f54505450555155515652565356535754575557565756585758585859585a585b585b595c595c5a5d5a5d5b5e5b5e5c5e5d5e5e5f5e5f5f5f605e605e615d615c615b615a615a62596258625762576357645765586558665867586858695769576a576b576c576d576e566e566f556f55705470537053715271517150714f714f704e704d704c704c6f4b6f4a6f4a6e496e496d486d486c476c466c466b456b456a446a4469446844674466446544644463446244614460445f445e455e465e465d455d445d445c445b455b455c465c465b465a455a455945584458445744564455445445544553465346524752475146514551445143514251415141504050404f3f4f3f4e3e4e3e4d3e4c3d4c3d4d3c4d3c4e3b4e3b4f3b503a503a513a523a53395339543955395638563857385838593759375a375b375c375d365d365e355e345e335e325e315e315d315c305c305b2f5b","4d674d684e684f684f6950695169526953695368536753665365536453635263516350634f634f644f654f664e664e654e644e634d634d644c644b644b654b664c664d66","473546354535453645374437443843384339433a423a423b423c413c413d403d403e3f3e3f3f403f413f423f423e433e443e443d453d463d463c473c483c483b493b493a4a3a4b3a4b394c394c384b384a384a374937483748364736"],
    # 款
    ["2f5d2f5e305e305d315d315c325c325b335b335c345c345d345e335e335f325f315f3160306030612f612f6230623061316132613361346134623463346435643664376437653865386639663a663b663b653b643c643d643e643e653e663e673d673d683d693c693c6a3d6a3d6b3e6b3e6c3d6c3d6d3d6e3d6f3d703e703e713d713d723c723b723a723a733a743974387438733773377236723671357135703470346f346e346d336d336c326c316c316b316a306a2f6a2f692e692e682d682c682c672c662c652b652a652a66296629672867286828692769276a276b266b256b246b246a256a25692669266827682767276628662865296529642a642a632b632b622a62296228622863276327622662266126602560256124612460245f235f235e235d245d245e255e255d245d245c245b235b235a23592459245825582658265727572756275527542854285328522952295329542a542a552955295628562857295729562a562a552b552b562c562c552b552b542c542c532d532d522e522f52305230533054315432543255335533563357325732583158315930592f592f5a305a305b305c2f5c","39c28438c28438c28338c28238c28138c28039c2803ac2803bc2803cc2803cc2813cc2823cc2833bc2833ac28339c283","304330442f442f452e452e462e472f473047314732473246334634463546364637463747384738483849384a374a364a364b354b354c344c344d354d354e344e344f334f324f314f304f304e2f4e2f4d2f4c2f4b304b304a314a324a324931493049304a2f4a2e4a2e4b2e4c2e4d2d4d2c4d2b4d2b4c2a4c2a4d294d294e294f284f2850285128522752275327542654265526562556255724572456235623552354235324532452245124502550254f264f264e264d274d274c274b284b284a28492949294829472a472a46294629452a452a442b442b432a432a422942294129402a402b402c402d402d3f2e3f2f3f303f303e313e323e323f32403241314131423143","303830372f372f36303630352f352e352e362d362d352c352c342c332c322b322b312a312a302930292f292e2a2e2a2d2b2d2b2c2c2c2d2c2e2c2f2c2f2b302b302a302931293229322a332a332b342b352b352c352d342d342e332e332f3330343034313531363137313732363236333533343333333233323432353236323732383239323a313a313b313c303c2f3c2f3b2f3a2f393039","2b592a592a58295828582859285a275a275b265b265c265d275d285d295d295e285e285f275f27602761286129612a612a602b602c602c5f2d5f2d5e2c5e2b5e2a5e2a5d2a5c2b5c2b5d2c5d2c5c2d5c2d5b2d5a2c5a2b5a","317a307a2f7a2e7a2d7a2c7a2b7a2b792b782b772a772a762a752a742a732b732c732d732e732f73307331733273327432753276317631773178307830772f772e772e782f78307830793179","292b292a2a2a2b2a2b2b2b2c2a2c292c282c272c272d272e262e262f252f2530263027302731283129312a312a3229322933283328322732263225322531243124302330232f232e232d232c232b232a2329232824282528252926292729272a282a282b","3e7a3d7a3c7a3b7a3b793b783b773c773d773d783e783e79","37c28037c28137c28236c28235c28234c28233c28233c28133c280337f347f357f367f377f387f38c280","2c302d302d312e312e302e2f2f2f2f2e2e2e2d2e2d2f2c2f2b2f2b30","2ec28e2ec28f2ec2902dc2902dc28f2dc28e2dc28d2dc28c2ec28c2ec28d","3c7b3d7b3e7b3e7c3e7d3d7d3d7c3c7c3b7c3b7b"],
]
X=9.92
def relief(loops,index,x,z,w,h):
    contours=[]
    for encoded in loops:
        values=tuple(map(ord,bytes.fromhex(encoded).decode('utf8')))
        pts=[Vector((values[j],-values[j+1])) for j in range(0,len(values),2)]
        # Smooth only the stepped sampling artefact. Winding preserves counters.
        for _ in range(6 if index<6 else 2):
            pts=[.50*p+.25*(pts[j-1]+pts[(j+1)%len(pts)]) for j,p in enumerate(pts)]
        contours.append(pts)
    data=bpy.data.curves.new('校名浮雕','CURVE')
    data.dimensions='2D'
    data.extrude=.019 if index<6 else .008
    data.fill_mode='BOTH'
    data.bevel_depth=.002 if index<6 else .001
    data.bevel_resolution=2
    polys=[pt for line in contours for pt in line]
    lx=min(p.x for p in polys);hx=max(p.x for p in polys)
    ly=min(p.y for p in polys);hy=max(p.y for p in polys)
    for line in contours:
        path=data.splines.new('POLY')
        path.points.add(len(line)-1)
        for v,p in zip(path.points,line):
            v.co=((p.x-lx)/(hx-lx)*w-w/2,(p.y-ly)/(hy-ly)*h-h/2,0,1)
        path.use_cyclic_u=True
    o=bpy.data.objects.new('校名 · '+'肥城第一中学款'[index],data)
    data.materials.append(aged)
    portal.objects.link(o)
    o.rotation_euler.x=pi/2
    o.location=(X+x,-.817 if index<6 else -.807,z)
for j,dims in enumerate([(-.02,4.73,.618,.455),(-.009,4.095,.644,.558),
          (-.017,3.405,.579,.621),(.019,2.706,.497,.177),(.014,2.021,.511,.646),
          (.052,1.231,.566,.618),(-.511,2.727,.218,1.031)]):
    relief(outlines[j],j,*dims)

b=Mesh()
b.box(X,0,.083,1.873,1.635,.19,light)
b.box(X,0,2.88,1.748,1.535,5.42,dark)
for j in range(8):
    z=.178+(j+.5)*.676
    b.box(X,0,z,1.777,1.598,.672,stone)
# 890: the circular bore is cut through the cap, below a separate notch.
# Each sector has a shared rim and a radial intersection with the outer slab.
b.finish('东门柱 · 八层整面枣红石板',portal,.003)
b=Mesh()
zc=6.132
def punctured_cap():
    angles=[tau*i/112 for i in range(112)]
    for dx in (-.8885,.8885):
        for dz in (-.543,.472):
            angles.append(math.atan2(dz,dx)%tau)
    angles=sorted(angles)
    pts=[];fs=[]
    for a in angles:
        u,v=cos(a),sin(a)
        d=min(.8885/max(abs(u),1.e-7),(.472 if v>0 else .543)/max(abs(v),1.e-7))
        pts.extend((X+r*u,y,zc+r*v) for y,r in ((-.799,.369),(-.799,d),(.799,d),(.799,.369)))
    for k in range(len(angles)):
        a=4*k;c=4*((k+1)%len(angles))
        for i in range(4):fs.append((a+i,a+(i+1)%4,c+(i+1)%4,c+i))
    b.add(pts,fs,stone)
punctured_cap()
for side in (-1,1):
    b.box(X+side*.5885,0,6.855,.6,1.598,.493,stone)
    for z in (5.665,6.333):
        b.box(X+side*.696,-.8,z,.384,.006,.006,dark)
b.box(X,-.046,6.899,.58,1.187,.124,stone)
b.finish('东门柱 · 圆形贯通孔、凹槽和退进横梁',portal,.003)
b=Mesh()
b.ring(0,0,[(.365,-.018),(.521,-.018),(.521,.119),(.514,.127),(.373,.127),(.365,.119)],stone)
b.ring(0,0,[(.514,.125),(.52,.126),(.52,.13),(.514,.13)],aged)
ring=b.finish('东门柱 · 镂空圆环',portal,.002,(X,-.794,zc))
ring.rotation_euler.x=pi/2
b=Mesh()
cam_shell=mat('校门 · 摄像头外壳','b1ab95',.4,.27)
for y0,z0,y1,z1 in [(-.373,6.87,-.42,6.683),(-.42,6.683,-.469,6.51),
                    (-.469,6.51,-.49,6.248)]:
    b.rod((X+.092,y0,z0),(X+.092,y1,z1),.012,ink,8)
b.rod((X+.355,-.47,6.009),(X+.087,-.47,6.009),.022,brushed)
b.rod((X+.087,-.47,6.009),(X+.087,-.47,6.097),.025,alu)
b.box(X+.087,-.515,6.153,.143,.232,.123,cam_shell)
b.box(X+.087,-.559,6.223,.166,.315,.017,cam_shell)
b.box(X+.087,-.638,6.147,.121,.018,.094,ink)
b.rod((X+.087,-.642,6.15),(X+.087,-.661,6.15),.04,alu,24)
b.rod((X+.087,-.662,6.15),(X+.087,-.664,6.15),.031,glass,24)
for s in (-1,1):
    b.rod((X+.087+s*.047,-.64,6.153),(X+.087+s*.047,-.65,6.153),.009,white,8)
b.finish('东门柱 · 横向支臂与摄像头',portal,.002)

# A tapered masonry pier terminates each expanding rail.
foil=[mat('奖牌 · 拉丝铜 '+str(i),code,.31+.026*i,.68)
      for i,code in enumerate(('e0b462','d3aa66','d1ad71','e3c383','c79954','ccab7b'))]
etch=mat('奖牌 · 蚀刻','5e422a',.45,.26)
def plaque(x,y,z,w,h):
    face=rng.choice(foil)
    b.box(x,y,z,w,.037,h,aged)
    b.box(x,y-.023,z,w-.021,.013,h-.021,etch)
    b.box(x,y-.031,z,w-.03,.015,h-.03,face)
    for sx in (-1,1):
        for sz in (-1,1):
            a=x+sx*(w/2-.031);c=z+sz*(h/2-.031)
            b.rod((a,y-.038,c),(a,y-.043,c),.006,aged,8)
    # The source does not resolve the inscriptions. Vary their engraved
    # stroke density instead of inventing names of honours or organisations.
    style=rng.randrange(4)
    for k,count in enumerate(rng.choice([(6,11,4),(0,8,6),(8,6,3),(5,10,7)])):
        pitch=min(w*.78/max(1,count),(.048,.087,.044)[k])
        zz=z+h*((.173,.001,-.207)[k]+(.061 if style==0 else .0))
        h0=h*(.096 if k==1 else .049)
        dx=.185*w if k==2 and style!=1 else 0.
        for j in range(count):
            a=x+dx+(j-(count-1)/2)*pitch
            # Thin front faces only, keeping the bevel on the real plate edges.
            for off in (-.273,.273):
                span=pitch*u(.22,.36)
                zz1=zz+(off-.093)*h0;zz2=zz+(off+.096)*h0
                b.face([(a+u1,y-.0393,v1) for u1,v1 in [(-span,zz1),(span,zz1),(span,zz2),(-span,zz2)]],etch)
            cx=a+pitch*u(-.152,.157)
            b.face([(cx+u1*pitch,y-.0395,zz+v1*h0) for u1,v1 in [(-.103,-.48),(.044,-.48),(.106,.476),(-.029,.476)]],etch)
def frustum(b,m,left,right,z0,z1,a,c,y,depth):
    b.add([(p,t,z) for x0,x1,z in ((left,right,z0),(a,c,z1))
           for p,t in ((x0,y-depth/2),(x1,y-depth/2),(x1,y+depth/2),(x0,y+depth/2))],
          [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
for sign in (-1,1):
    b=Mesh()
    label='东' if sign==1 else '西'
    for k in range(4):
        a=5.733+k*.246
        m=7.699
        p,q=(a,m) if sign==1 else (-m,-a)
        r,s=(a+.246,m) if sign==1 else (-m,-a-.246)
        frustum(b,stone,p,q,.642*k,.642*(k+1)-.003,r,s,0,1.407)
    b.rod((sign*6.85,0,2.541),(sign*6.85,0,4.47),.031,chrome,12)
    b.round(sign*6.85,0,4.48,.052,.052,.052,alu)
    b.box(sign*6.89,0,.967,1.144,.627,1.934,ink)
    plaque(sign*7.172,-.722,2.119,.624,.444)
    b.finish(label+' · 楔形石门墩',portal,.006)

def retractable(label,left,right,n,drive):
    b=Mesh()
    for j in range(n+1):
        x=left+(right-left)*j/n
        for sign in (-1,1):
            y=sign*.255
            lo=.084 if j%2==0 else .105
            b.rod((x,y,lo),(x,y,1.56),.029,chrome,10)
            b.rod((x,y,1.50),(x,y,1.604),.038,brushed,12)
            if j%2==0:
                b.rod((x,y-.048,.071),(x,y+.048,.071),.069,ink,14)
                b.rod((x,y-.053,.071),(x,y+.053,.071),.03,chrome,12)
                b.rod((x,y-.057,.071),(x,y+.057,.071),.014,ink,8)
                b.rod((x,y,.101),(x,y,.201),.046,brushed,10)
            if j:
                for k in range(2):
                    bottom=.257+k*.484
                    for d in (-1,1):
                        y0=y-.036*d
                        b.rod((x,y0,bottom+.307+d*.307),
                              (last,y0,bottom+.307-d*.307),.018,chrome,8)
                        b.rod((x,y-.076,bottom+.307+d*.307),
                              (x,y+.078,bottom+.307+d*.307),.029,alu,8)
                for h in (.564,1.048):
                    for a,b0,r0,m0 in [(-.055,.055,.029,brushed),(-.063,-.051,.021,chrome),
                                      (-.068,-.062,.009,ink)]:
                        b.rod(((x+last)/2,y+a,h),((x+last)/2,y+b0,h),r0,m0,8)
        for k in range(10):
            t=pi*k/10;s=pi*(k+1)/10
            b.rod((x,.255*cos(t),1.554+.125*sin(t)),
                  (x,.255*cos(s),1.554+.125*sin(s)),.032,chrome,8)
        last=x
    b.finish('伸缩门 · '+label+'交叉连杆',portal)
    b=Mesh()
    x=drive
    b.box(x,0,.808,.301,.662,1.379,chrome)
    b.box(x,-.338,1.265,.254,.033,.432,ink)
    b.rod((x,-.355,1.29),(x,-.378,1.29),.124,alu,24)
    b.rod((x,-.379,1.29),(x,-.382,1.29),.114,glass,24)
    for j in (-1,0,1):
        b.box(x,-.39,1.29+j*.016,.127,.01,.009,red)
    b.box(x,-.338,.944,.194,.023,.038,stone)
    b.box(x,-.336,.545,.244,.019,.669,brushed)
    b.box(x,-.349,.546,.216,.013,.622,chrome)
    b.rod((x+.059,-.348,.732),(x+.059,-.366,.732),.017,ink,10)
    for j in range(7):
        b.box(x,-.357,.288+j*.022,.17,.006,.008,roof)
    for a in (-1,1):
        for z in (.246,.843,1.088,1.439):
            b.rod((x+a*.101,-.345,z),(x+a*.101,-.36,z),.006,alu,6)
    b.round(x,0,1.482,.151,.333,.166,chrome,24)
    for a in (-1,1):
        for y in (-.256,.256):
            b.rod((x+a*.141,y-.041,.085),(x+a*.141,y+.041,.085),.085,ink,16)
            b.rod((x+a*.141,y-.045,.085),(x+a*.141,y+.045,.085),.045,alu,16)
    b.finish('伸缩门 · '+label+'机头',portal,.012)
retractable('中跨',-5.823,5.624,30,5.684)
retractable('东翼',7.63,8.931,5,8.942)
retractable('西翼',-9.059,-7.653,5,-8.938)

# Honours wall and its three punched square apertures.
b=Mesh()
frustum(b,stone,-14.196,-9.112,-.09,.928,-13.977,-9.112,0,1.279)
frustum(b,white,-13.977,-9.112,.928,1.896,-13.757,-9.112,0,1.279)
frustum(b,white,-13.757,-9.112,2.41,3.613,-13.356,-9.112,0,1.279)
frustum(b,white,-13.757,-12.254,1.896,2.41,-13.66,-12.254,0,1.279)
for i in range(2):
    b.box(-11.686+i*.573,0,2.153,.113,1.279,.514,white)
b.box(-9.826,0,2.153,1.43,1.279,.514,white)
for j in range(4):
    for k in range(6):
        if j==2 and k in (2,3): continue
        if j==3 and k>0: continue
        plaque(-12.981+k*.637,-.659,3.273-j*.46,.594,.388)
b.finish('西翼 · 荣誉墙',portal,.007)
# Photograph 890 shows unbroken red granite below the plaques, rather than a hatch.
# Three elliptical, grey-stone shelves step out from the seam by the name pillar.
wall_start=X+.8885
ww=3.64
wx=wall_start+ww/2
b=Mesh()
b.box(wx,-.032,2.171,ww,1.419,4.423,dark)
for j in range(7):
    low=-.031+j*.631
    for k in range(5):
        b.box(wall_start+(k+.5)*ww/5,-.034,low+.315,ww/5-.004,1.476,.625,stone)
b.box(wx,-.037,4.396,ww+.023,1.495,.034,dark)
b.finish('东翼 · 七层红色石材与竖缝',portal,.0025)
def ledges():
    top=mat('挑板 · 银灰火烧板','68686b',.65,.14,'bcb8af',98)
    lower=mat('挑板 · 石材背阴','39383a',.64,.07,'827e76',96)
    joint=mat('挑板 · 勾缝','59554e',.68)
    panels=[mat('挑板 · 灰麻 '+str(i+1),c,.45,.11,'a9a79f',142)
            for i,c in enumerate(('47484c','404345','555251','46464a','4b4c49'))]
    for i,(z,w,d,h) in enumerate([(3.118,1.186,.433,.391),(2.326,1.384,.489,.413),
                                  (1.499,1.612,.562,.439)]):
        m=Mesh();x=wall_start-.004;y=-.759
        lo=z-h*.5;hi=z+h*.5
        def on_arc(a,z,shift=0):return (x+(w+shift)*sin(a),y-(d+shift)*cos(a),z)
        # Stone cladding segments and narrow joints, with a continuous quarter ellipse.
        for k in range(9):
            a0=k*pi/18;a1=a0+pi/18
            for j in range(7):
                a=a0+j*pi/126;c=a+pi/126
                m.face([(x,y,hi),on_arc(a,hi),on_arc(c,hi)],top)
                m.face([(x,y,lo),on_arc(c,lo),on_arc(a,lo)],lower)
                m.face([on_arc(a,lo),on_arc(c,lo),on_arc(c,hi),on_arc(a,hi)],panels[(i+3*k)%5])
            if k:
                m.face([on_arc(a0-.0024,lo,.0015),on_arc(a0+.0024,lo,.0015),
                        on_arc(a0+.0024,hi,.0015),on_arc(a0-.0024,hi,.0015)],joint)
        m.face([(x,y,lo),on_arc(0,lo),on_arc(0,hi),(x,y,hi)],lower)
        m.face([(x,y,lo),(x,y,hi),(x+w,y,hi),(x+w,y,lo)],lower)
        m.finish('东翼 · 第%d级弧形灰麻挑板'%(i+1),portal)
ledges()

def awards():
    # Corners of the actual inscriptions in 890, ordered clockwise from top left.
    # Preserve their wear and the photographed text, including indistinct small print.
    quads=[
        [(332,390,417,397,421,446,334,439),(426,397,505,404,510,453,431,447),
         (514,405,591,410,598,458,523,453),(598,411,672,416,680,463,608,458),
         (679,417,747,423,753,465,690,463)],
        [(334,455,420,462,424,514,335,510),(430,462,513,467,518,520,435,515),
         (520,469,602,473,609,525,526,521),(608,474,684,478,693,529,616,525),
         (691,478,763,482,772,531,700,528)],
        [(529,540,611,543,618,598,536,595),(619,544,696,547,706,600,627,597),
         (704,548,779,550,790,602,718,600)],
        [(538,616,623,618,633,677,546,676),(632,619,710,621,722,677,642,677),
         (718,622,791,624,797,677,731,677)],
        [(549,698,634,698,646,765,558,765)]]
    plate=mat('荣誉 · 890 实拍铭文','dfbc7a',.33,.53)
    img=bpy.data.images['plaques.png']
    nt=plate.node_tree
    uv=nt.nodes.new('ShaderNodeTexCoord');uv.location=(-935,165)
    tex=nt.nodes.new('ShaderNodeTexImage');tex.location=(-705,165)
    tex.image=img;tex.interpolation='Linear';tex.extension='EXTEND'
    tint=nt.nodes.new('ShaderNodeMixRGB');tint.location=(-345,165)
    tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.
    tint.inputs[2].default_value=(1.,.787,.506,1.)
    p=nt.nodes.get('Principled BSDF')
    nt.links.new(uv.outputs['UV'],tex.inputs['Vector'])
    nt.links.new(tex.outputs['Color'],tint.inputs[1])
    nt.links.new(tint.outputs[0],p.inputs['Base Color'])
    m=Mesh();q=Mesh();uvlist=[]
    for row,rowquad in enumerate(quads):
        for column,co in enumerate(rowquad):
            k=column if row<2 else column+2
            x=wall_start+(k+.5)*.69+.026;z=4.115-.443*row
            w,h=.649,.394
            m.box(x,-.79,z,w,.049,h,rng.choice(foil))
            m.box(x,-.811,z,w-.013,.014,h-.013,aged)
            q.face([(x+sx*(w*.5-.011),-.819,z+sz*(h*.5-.011))
                     for sx,sz in ((-1,1),(1,1),(1,-1),(-1,-1))][::-1],plate)
            uvlist.extend([(co[i]/800.,1.-co[i+1]/1067.) for i in (6,4,2,0)])
    m.finish('东翼 · 十七块奖牌与铜包边',portal,.0035)
    front=q.finish('东翼 · 原照牌文 5＋5＋3＋3＋1',portal)
    layer=front.data.uv_layers.new(name='890 实拍铭牌')
    for loop in front.data.loops:layer.data[loop.index].uv=uvlist[loop.vertex_index]
awards()
b=Mesh()
# Compact rectangular floodlight on a short bracket at the far end in 890.
fx=wall_start+ww-.082
b.rod((fx,-.761,3.735),(fx,-1.064,3.908),.022,ink,10)
b.box(fx,-1.093,3.96,.324,.081,.219,ink)
for i in range(3):
    for j in range(2):
        b.box(fx+(i-1)*.092,-1.14,3.96+(j-.5)*.089,.078,.025,.071,light)
b.finish('东翼 · 壁灯与支架',portal,.004)
for sign in (-1,1):
    b=Mesh()
    label='东' if sign==1 else '西'
    # Lateral guard kiosks set behind the plane of the gate.
    x=sign*10.588
    b.box(x,3.168,.112,4.473,4.553,.246,basalt)
    b.box(x,3.181,.641,4.241,4.202,.824,white)
    b.box(x,3.181,1.945,4.142,4.1,1.82,glass)
    for dx in (-2.088,2.088):
        for dy in (-2.062,2.062):
            b.box(x+dx,3.181+dy,1.978,.153,.153,1.93,edge)
    for z,h in [(1.027,.125),(2.414,.069),(2.847,.129)]:
        b.box(x,3.181,z,4.288,4.225,h,edge)
    for j in range(5):
        b.box(x,3.181+(j-2)*.768,1.976,4.213,.045,1.821,alu)
        b.box(x+(j-2)*.768,3.181,1.976,.049,4.188,1.816,alu)
    b.box(x,3.181,2.974,4.966,4.978,.163,white)
    b.box(x,3.181,3.108,5.114,5.125,.161,stone)
    b.box(x,3.181,3.199,4.973,4.994,.083,roof)
    # Thin rain lip, window channels and a corner downpipe on the guardroom.
    b.box(x,3.181,3.025,5.174,5.167,.04,alu)
    for z in (1.113,2.362,2.785):
        b.box(x,3.181,z,4.238,4.176,.025,brushed)
    for j in range(4):
        xp=x+(j-1.5)*.768
        b.box(xp+.288,1.052,1.617,.023,.068,.169,brushed)
        b.box(xp,1.081,2.739,.646,.058,.033,ink)
    b.rod((x-sign*2.16,5.26,.187),(x-sign*2.16,5.26,2.935),.054,gray,10)
    for z in (.32,1.41,2.56):b.box(x-sign*2.116,5.253,z,.162,.179,.038,alu)
    b.finish(label+' · 门卫岗亭',portal,.012)
    b=Mesh()
    a=wall_start+ww+.151 if sign==1 else 14.014
    n=round((22-a)/3.97)
    for j in range(n+1):
        xx=sign*(a+(22-a)*j/n)
        b.box(xx,0,1.014,.358,.49,2.068,white)
        b.box(xx,0,2.085,.447,.555,.125,light)
    for z in (.58,1.677,1.827):
        b.box(sign*(a+22)/2,0,z,22-a,.074,.061,alu)
    b.box(sign*(a+22)/2,0,.21,22-a,.279,.467,light)
    for j in range(1,round((22-a)/.121)):
        xx=sign*(a+j*.121)
        b.rod((xx,0,.369),(xx,0,1.994),.018,alu,8)
        b.rod((xx,0,1.99),(xx,0,2.047),.022,alu,8,.002)
    b.finish(label+' · 金属栅栏',portal,.004)
    b=Mesh()
    for j in range(5):
        xx=sign*(6.1+1.8*j)
        for z,zt,r,m in [(-.08,.026,.196,dark),(.012,.037,.167,chrome),
                         (.026,.624,.118,brushed),(.616,.673,.122,red),(.661,.721,.127,chrome),(.721,.743,.113,alu)]:
            b.rod((xx,-3.9,z),(xx,-3.9,zt),r,m,32)
        for z in (.051,.573,.704):
            b.rod((xx,-3.9,z),(xx,-3.9,z+.011),.128 if z>.7 else .12,ink,24)
        for a in range(4):
            x0=xx+.145*cos(a*pi/2+.72)
            y0=-3.9+.145*sin(a*pi/2+.72)
            b.rod((x0,y0,.034),(x0,y0,.044),.012,alu,6)
    b.finish(label+' · 升降路桩',portal,.004)

# Central sculpture. Three polished shafts and their short flanking pipes
# stand within a continuous loop with an eccentric horizontal upper sweep.
base=(0,34,0)
b=Mesh()
russet=mat('广场 | 红砂石','76473c',.49,.025,'bc8a75',91)
for i in range(4):
    r=6.32-.616*i
    b.box(0,0,.061+.136*i,r,r,.143,russet)
    b.box(0,0,.126+.136*i,r+.044,r+.044,.032,pink)
    for n in range(1,7):
        x=(n-3.5)*r/7
        for s in (-1,1):
            b.box(x,s*(r*.5-.14),.142+.136*i,.006,.316,.004,gray)
            b.box(s*(r*.5-.14),x,.142+.136*i,.316,.006,.004,gray)
            b.box(x,s*r*.5,.061+.136*i,.006,.006,.112,dark)
            b.box(s*r*.5,x,.061+.136*i,.006,.006,.112,dark)
b.box(0,0,.572,3.815,3.215,.102,dark)
b.box(0,0,.825,3.673,3.073,.439,stone)
b.box(0,0,1.084,3.781,3.188,.115,russet)
b.box(0,0,1.153,3.587,3.022,.033,dark)
for s in (-1,1):
    for x in (-1.17,-.39,.39,1.17):
        b.box(x,s*1.537,.825,.007,.007,.419,dark)
    for y in (-.76,0,.76):b.box(s*1.837,y,.825,.007,.007,.419,dark)
b.finish('旭日 · 花岗岩台座',plaza,.013,base)
mirror=mat('银色飘带','dbe3e5',.215,.821)
solar=mat('日出金球','fac953',.213,.834)
b=Mesh()
for x,y,z0,z,r in [(0,0,1.144,10.163,.196),(-.272,.18,1.144,9.814,.159),
                    (.234,.163,1.144,9.584,.123),(-.576,.226,1.15,7.961,.142),
                    (-.82,.246,1.15,6.562,.115),(.47,.245,1.146,8.717,.097)]:
    b.rod((x,y,z0),(x,y,z),r,chrome,40)
    b.rod((x,y,z-.94),(x,y,z+.017),r*1.33,mirror,40)
    b.rod((x,y,z-.965),(x,y,z-.901),r*1.363,brushed,40)
    b.rod((x,y,z-.019),(x,y,z+.022),r*1.371,alu,40)
b.finish('旭日 · 银柱',plaza,.008,base)
b=Mesh()
b.round(0,0,10.44,.456,.456,.456,solar,64,32)
for j in range(8):
    a=tau*j/8
    b.rod((.408*cos(a),0,10.44+.408*sin(a)),(.933*cos(a),0,10.44+.933*sin(a)),
          .036,solar,16,.022)
b.finish('旭日 · 金球与日芒',plaza,0,base)

keys=[Vector(p) for p in [
    (-.305,.137,5.904,.151),(-1.187,.316,5.929,.184),
    (-1.995,.222,5.735,.244),(-2.086,-.122,5.476,.245),
    (-1.643,-.419,5.204,.164),(-.813,-.49,5.069,.093),
    (-.013,-.364,5.001,.052),(.499,-.171,4.841,.072)]]
# The loop continues behind the shafts and returns to the front in a
# broad brushed-steel stroke. The ends taper where they meet.
turn=[Vector(p) for p in [
    (-.62,.043,5.878,.051),(-.011,.085,5.793,.133),
    (.679,.144,5.431,.152),(.913,.077,4.896,.197),
    (.757,-.221,4.131,.234),(.119,-.546,3.403,.343),
    (-.56,-.761,2.651,.419),(-.76,-.701,1.892,.499),
    (-.423,-.40,1.417,.437),(.11,-.071,1.475,.356),
    (.659,.062,1.975,.254),(1.085,.145,2.738,.201),
    (1.231,.197,3.553,.139),(1.106,.188,3.986,.045)]]
rise=[Vector(p) for p in [
    (-1.322,-.091,1.784,.165),(-1.101,-.203,2.479,.191),
    (-.609,-.251,3.066,.206),(.173,-.207,3.647,.197),(.918,-.07,4.606,.058)]]

def ribbon(name,path):
    def interp(t):
        q=t*(len(path)-1)
        j=min(len(path)-2,int(q))
        f=q-j
        a,b,c,d=path[max(0,j-1)],path[j],path[j+1],path[min(j+2,len(path)-1)]
        return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f*f*f)
    b=Mesh()
    pts=[]
    steps=len(path)*16
    N=20
    for j in range(steps+1):
        t=j/steps
        v=interp(t)
        direction=Vector((interp(min(1,t+.001))-interp(max(0,t-.001)))[:3]).normalized()
        lateral=Vector((0,1,0)).cross(direction).normalized()
        depth=direction.cross(lateral).normalized()
        twist=.249*sin(tau*t-.4)
        for k in range(N):
            a=tau*k/N
            s,c=sin(a),cos(a)
            xx=math.copysign(abs(c)**.714,c)
            yy=math.copysign(abs(s)**.714,s)*.634
            pts.append(Vector(v[:3])+v.w*(lateral*(xx*cos(twist)-yy*sin(twist))+
                                            depth*(xx*sin(twist)+yy*cos(twist))))
    b.add(pts,[(i*N+k,i*N+(k+1)%N,(i+1)*N+(k+1)%N,(i+1)*N+k)
               for i in range(steps) for k in range(N)],mirror,True)
    b.face(pts[:N][::-1],brushed)
    b.face(pts[-N:],brushed)
    b.finish(name,plaza,0,base)
ribbon('旭日 · 环形飘带',keys)
ribbon('旭日 · 主飘带',turn)
ribbon('旭日 · 副飘带',rise)
