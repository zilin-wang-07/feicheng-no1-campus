"""Classroom partition and the section of terrazzo corridor in view 928."""
from math import pi,cos,sin
from random import Random
import bpy
from kit import Mesh,Graph,rgb,mat,finish_surface,glow,pane,text
from shell import paint

def terrazzo(name,bg,light,dark,other):
    m=mat(name,bg,.294)
    g=Graph(m)
    def chips(scale,base,c1,c2,y):
        t=g.node('TexVoronoi',-1880,y,'石粒')
        g.put(t.inputs[0],g.pos)
        t.inputs['Scale'].default_value=scale
        t.distance='CHEBYCHEV'
        d=g.noise(scale*2.1,1.54,-1790,y-352)
        v=g.calc(t.outputs['Distance'],g.calc(d,.45,'MULTIPLY',-1520,y-187),'ADD',-1330,y+30)
        mix=g.span(v,.433,.473,1,0,-1110,y+35)
        rand=g.node('RGBToBW',-1440,y+271);g.put(rand.inputs[0],t.outputs['Color'])
        chip=g.mix(rgb(c1),rgb(c2),g.span(rand.outputs[0],.22,.78,0,1,-1180,y+263),-915,y+222)
        return g.mix(base,chip,mix,-677,y+205)
    n=g.noise(3.71,5,-1970,1065)
    a=g.mix(rgb(bg),rgb(other),n,-1390,1210)
    c=chips(141,a,light,dark,510)
    col=chips(63,c,light,dark,-455)
    grain=g.noise(287,2,-1255,-1120)
    g.assign(Base_Color=col,Roughness=g.span(n,.21,.82,.177,.376,-625,1085),Normal=g.bump(grain,.00054,.2,-552,-825))
    g.place(128,376)
    return m

def apply(col):
    rng=Random(928);b=Mesh();tiles=Mesh();sash=Mesh()
    plaster=paint('走廊 · 白色腻子','d2d3d6','e8e9e9',False)
    paintg=paint('教室 · 门侧绿漆','165b46','3c7763',True)
    floor=terrazzo('走廊 · 青白水磨石','99a496','f9f5dd','4d4c48','b1b4a2')
    band=terrazzo('走廊 · 砖红镶边','6e3d37','cc9482','512f32','98615c')
    foot=finish_surface('走廊 · 红褐踢脚','66312e','884940',19,.294,.00043)
    white=[finish_surface('瓷砖 · '+str(i),v,'f8f7f3',13,.212,.00035) for i,v in enumerate(('d1d3d4','d2d0cc','c5c9c4','d6d5ca'))]
    joint=mat('走廊 · 嵌缝水泥','8a8982',.78)
    alu=finish_surface('夹窗 · 铝合金','706d62','b0a998',33,.30,.00065,.58)
    seal=mat('夹窗 · 黑色硅胶','28292b',.52)
    ledge=finish_surface('走廊 · 磨石台面','887b6c','ede4d0',108,.25,.00054)
    glass=pane('夹窗 · 普通玻璃','eef3f6',.064,.086)
    obscure=pane('夹丝压花玻璃','99a199',.099,.234)
    rib=mat('压花筋','7a8176',.33,.28)
    x0,x1=-3.04,13.49
    mid=(x0+x1)*.5
    # Level floor with flush transverse bands, the runner and a skirting.
    b.box(joint,mid,9.21,-.032,x1-x0,2.94,.042)
    for y in (7.902,10.498):
        tiles.box(band,mid,y,-.011,x1-x0,.204,.022)
        if y>9:tiles.box(foot,mid,10.584,.079,x1-x0,.036,.158)
    end=x0
    for x in (-2.9,1.62,5.445,9.40,13.39):
        tiles.box(band,x,9.2,-.011,.154,2.392,.022)
        tiles.box(floor,(end+x-.077)/2,9.2,-.011,x-.077-end-.001,2.392,.022)
        end=x+.077
    tiles.box(band,(end+x1)*.5,9.2,-.011,x1-end,2.392,.022)
    b.box(plaster,mid,9.2,3.299,x1-x0,2.933,.078)
    for x in (x0,1.76,5.45,9.41,x1):
        b.box(plaster,x,9.19,3.159,.202,2.88,.204)
    # South partition. The two entrances extend down through the baseboard.
    # At the door thresholds the skirting is intentionally interrupted.
    def tile_face(xa,xb,y,zmax,sgn):
        i=0
        while xa<xb-.003:
            w=min(xb-xa,.302)
            z=.159
            while z<zmax-.005:
                h=min(zmax-z,.302)
                tiles.box(rng.choice(white),xa+w/2,y+.005*sgn,z+h/2,w-.0019,.013,h-.0019)
                z+=h
            xa+=w
    def solid(xa,xb,z0,z1):
        x=(xa+xb)/2;w=xb-xa
        b.box(plaster,x,7.70,(z0+z1)/2,w,.2,z1-z0)
        if z0==0:
            h=min(z1,1.26)
            b.box(paintg,x,7.598,h/2,w,.012,h)
            b.box(foot,x,7.59,.044,w,.014,.088)
            tile_face(xa,xb,7.80,min(z1,1.669),1)
            tiles.box(foot,x,7.817,.079,w,.036,.158)
    def window(xa,xb,y,side,obscured=False):
        x=(xa+xb)*.5;w=xb-xa
        count=3 if w<2.7 else 4
        sash.box(ledge if obscured else white[0],x,y,1.007,w+.092,.342,.042)
        for z in (1.05,2.386,2.894):
            sash.box(alu,x,y,z,w,.088,.049)
        for i in range(count+1):
            xx=xa+i*w/count
            sash.box(alu,xx,y,1.975,.048,.079,1.886)
            if i in (0,count):continue
            sash.box(alu,xx,y+side*.047,1.673,.019,.04,.112)
        for i in range(count):
            xx=xa+(i+.5)*w/count
            for z,h in ((1.718,1.301),(2.64,.473)):
                width=w/count-.035
                for edge in (-1,1):
                    sash.box(seal,xx+edge*(width/2-.007),y+side*.027,z,.018,.028,h)
                sash.face(obscure if obscured else glass,[(xx+u*width*.5,y,z+v*h*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
                if obscured:
                    for q in range(1,29):
                        sash.box(rib,xx+(q/29-.5)*width,y-.003,z,.0027,.002,h)
    start=x0
    for xa,xb,isdoor in ((.41,1.61,True),(1.84,4.032,False),(5.468,7.76,False),(7.98,9.18,True)):
        solid(start,xa,0,3.26)
        if not isdoor:
            solid(xa,xb,0,1.007)
            window(xa,xb,7.702,1)
        solid(xa,xb,2.95 if isdoor else 2.91,3.26)
        start=xb
    solid(start,x1,0,3.26)
    # Frosted office lights across the corridor.
    start=x0
    for xa,xb in ((-2.3,.68),(1.61,4.09),(5.90,8.62),(9.83,12.87)):
        b.box(plaster,(start+xa)*.5,10.70,1.63,xa-start,.20,3.26)
        tile_face(start,xa,10.60,1.669,-1)
        b.box(plaster,(xa+xb)/2,10.70,.504,xb-xa,.20,1.008)
        tile_face(xa,xb,10.60,1.002,-1)
        b.box(plaster,(xa+xb)/2,10.70,3.085,xb-xa,.20,.35)
        window(xa,xb,10.70,-1,True)
        start=xb
    b.box(plaster,(start+x1)/2,10.7,1.63,x1-start,.2,3.26)
    tile_face(start,x1,10.60,1.669,-1)
    b.box(plaster,mid,12.48,1.65,x1-x0,.184,3.33)
    for x in (1.34,5.61,9.6):
        b.box(plaster,x,10.55,2.43,.337,.254,1.66)
        for k in range(5):tiles.box(white[0],x,10.552,.31+.302*k,.342,.276,.299)
        tiles.box(foot,x,10.55,.079,.341,.28,.158)
    for x in (x0,x1):
        b.box(plaster,x,9.24,1.63,.128,2.96,3.26)
        tiles.box(foot,x,9.24,.079,.166,2.92,.158)
        for i in range(9):
            for j in range(5):
                tiles.box(rng.choice(white),x,7.953+i*.312,.31+.302*j,.148,.310,.30)
    # Steel cable tray returned along the classroom side and a run of bulb sockets.
    zinc=finish_surface('桥架 · 镀锌钢','777779','a1a3a6',8,.48,.43e-3,.61)
    cable=mat('走廊 · 电缆','24252a',.75)
    b.box(zinc,mid,7.946,3.138,x1-x0,.286,.105)
    for k in range(17):
        x=x0+.26+k
        b.box(zinc,x,7.95,3.128,.03,.304,.122)
        b.bar(zinc,(x,8.063,3.142),(x,8.063,3.26),.006)
        b.box(cable,x-.027,8.09,3.14,.012,.004,.089)
    bulb=glow('走廊 · 瓷座白炽灯泡','fff7dd',13)
    for x in (-1.275,3.54,7.59,11.534):
        for za,zb,r,r2,m in ((3.242,3.26,.086,.09,white[0]),(3.18,3.242,.032,.073,white[1]),(3.146,3.18,.027,.027,zinc),(3.12,3.146,.046,.026,bulb),(3.068,3.12,.046,.046,bulb),(3.058,3.068,.034,.046,bulb)):
            b.bar(m,(x,9.127,za),(x,9.127,zb),r,32,r2)
    b.finish('北廊 · 穿梁桥架、抹灰隔墙与吸顶灯',col,.0022)
    tiles.finish('北廊 · 磨石地坪、砖红镶边与墙砖',col,.00072)
    sash.finish('北廊 · 内窗、压花玻璃、窗锁与窗台',col)
    notices(col)

def notices(col):
    rng=Random(628)
    t=Mesh()
    red=mat('走廊 · 正红','ae1620',.51)
    gold=mat('走廊 · 金边','c99544',.29,.65)
    ink=mat('宣传栏 · 墨色','343234')
    paper=mat('宣传栏 · 象牙白','f3f0e4')
    teal=mat('宣传栏 · 湖色','237e87')
    pink=mat('宣传栏 · 粉纸','e8a8b4')
    blue=mat('宣传栏 · 靛蓝','2b4762')
    dark=mat('宣传栏 · 胡桃木','5d3423')
    chrome=mat('挂钩 · 电镀钢','898b8f',.27,.84)
    for xa,xb,line in [(-2.31,.68,'每天向前一步'),(1.61,4.09,'踏实笃行'),(5.9,8.62,'胸怀远大理想'),(9.83,12.87,'用心做好每件事')]:
        x=(xa+xb)/2
        t.box(red,x,10.565,.571,xb-xa,.038,.704)
        text(col,line,(x,10.544,.568),'-Y',xb-xa-.235,.425,paper,depth=.0014)
    for x in (1.05,4.88,9.18):
        t.box(teal,x,10.57,1.47,.351,.062,.113)
        text(col,'轻声慢步',(x,10.535,1.47),'-Y',.32,.072,paper)
    # Bulletin papers and wall hooks are all newly drawn. No photo scans.
    t.box(paper,4.75,7.826,1.175,1.245,.021,1.061)
    text(col,'宣 传 栏',(5.026,7.853,1.607),'+Y',.412,.095,red)
    for i in range(3):
        x=4.75+(i-1)*.39
        c=(paper,teal,pink)[i]
        t.box(c,x,7.84,1.178,.365,.004,.572)
        t.box(blue,x,7.844,1.392,.329,.003,.073)
        text(col,('学习计划','校园阅读','值日安排')[i],(x,7.848,1.391),'+Y',.262,.043,paper)
        for j in range(16):
            wide=rng.uniform(.19,.321)
            t.box(ink,x+.159-wide/2,7.844,1.322-.0234*j,wide,.001,.004)
        for side in (-1,1):
            t.box(gold,x+side*.145,7.848,1.433,.037,.002,.028)
    for x in (1.722,7.874,9.665,-.041):
        for z in (1.747,1.88):
            t.bar(chrome,(x,7.801,z),(x,7.91,z-.023),.008)
            t.bar(chrome,(x,7.91,z-.023),(x,7.93,z+.011),.008)
    for x in (-1.368,10.821):
        t.box(dark,x,7.825,2.34,1.16,.043,.764)
        t.box(paper,x,7.848,2.34,1.095,.008,.698)
        text(col,'静以修身',(x,7.856,2.35),'+Y',.899,.245,ink,'kai')
        t.box(red,x,7.844,1.586,1.33,.06,.204)
        text(col,'学 习 园 地',(x,7.878,1.586),'+Y',.95,.117,paper)
        for j in range(4):
            for k in range(2):
                u=x+(j-1.5)*.333;z=1.19-k*.498
                t.box(pink,u,7.842,z,.301,.006,.452)
                for r in range(17):t.box(ink,u,7.846,z+.185-r*.022,rng.uniform(.145,.268),.001,.004)
    t.box(gold,-2.948,9.17,2.201,.066,1.742,.81)
    t.box(paper,-2.908,9.17,2.201,.014,1.692,.759)
    for j,line in enumerate(('博 学 之　审 问 之','慎 思 之　明 辨 之','笃 行 之')):
        text(col,line,(-2.891,9.17,2.383-j*.2),'+X',1.295 if j<2 else .63,.125,red,'kai')
    t.box(red,-2.95,9.17,1.016,.062,2.093,1.22)
    t.box(paper,-2.91,9.17,1.016,.035,2.06,1.183)
    for j in range(6):
        for k in range(18):t.box(ink,-2.889,8.335+j*.337,1.484-k*.053,.005,rng.uniform(.18,.298),.006)
    t.finish('北廊 · 横幅、宣传栏、挂钩和班务栏',col,.00051)
