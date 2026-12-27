"""校名石落款。参考本校实拍 866 的笔锋和印面、890 的整体比例。
Contours use the 380×1050 signature and 522×522 seal reference crops.
Only change the small dedication. All dimensions below are metres.
"""
from math import pi
import bpy

# Each string is a closed contour. A leading '-' indicates a counter.
ZHONG=[
'166 125 181 125 197 121 225 102 249 90 245 76 243 63 256 67 267 78 288 91 299 103 293 109 279 117 272 133 274 145 281 153 281 165 266 175 261 182 257 229 255 258 256 279 250 281 236 279 232 275 234 255 239 235 242 200 241 181 222 198 212 205 204 203 193 196 193 186 202 169 191 167 180 157 171 143',
'-179 130 196 133 218 117 246 103 236 124 216 158 208 153 191 143']
SHI=[
'163 316 171 326 186 327 207 316 233 308 251 311 263 321 260 333 248 351 224 378 214 393 214 409 247 402 278 395 308 394 320 400 331 410 327 426 314 438 285 457 285 465 290 475 286 480 291 493 271 493 248 491 236 486 230 477 228 460 233 450 245 442 268 441 284 430 294 416 267 421 239 431 223 436 216 446 215 461 205 469 194 465 179 450 167 481 142 528 126 568 119 573 108 573 102 564 93 555 93 546 110 521 141 463 161 417 172 382 189 359 175 349 164 336']
SHU=[
'171 580 190 583 196 584 213 574 247 566 265 565 278 568 281 574 275 583 261 595 226 610 223 627 234 625 244 630 245 638 226 646 219 670 256 643 273 634 284 636 291 645 287 654 268 666 245 678 231 687 227 700 220 711 197 712 207 701 195 702 151 712 138 712 132 707 134 688 140 706 155 704 206 690 215 651 203 659 186 663 179 660 179 650 189 635 207 616 195 620 192 625 191 617 176 608 168 589 187 602 194 602 190 594',
'-199 590 211 582 238 573 228 585 203 605 203 596',
'-207 607 229 590 243 573 271 570 265 579 255 586 226 602',
'-218 613 216 631 216 642 202 650 186 656 191 643 202 628',
'-224 632 237 629 230 637 222 640',
'116 792 157 753 187 726 202 713 216 714 237 704 264 695 276 699 284 709 282 734 282 773 278 784 266 791 245 791 229 785 214 773 205 774 198 770 195 757 198 734 202 720 175 747 141 786 134 805 131 810 118 809 114 804',
'-228 728 242 718 265 708 272 715 274 748 273 775 264 782 248 780 229 772 219 762 225 752 236 753 250 759 256 752 256 741 251 740 248 749 237 743 224 744']
# Negative channels from the photograph, including the small enclosed islands on
# the left. The less legible right half is a contour study, no typeset seal text.
SEAL=[
'74 110 84 89 108 87 208 88 271 79 305 84 354 78 383 73 425 92 424 207 428 282 405 286 414 319 431 350 432 432 376 435 209 431 97 435 80 410 88 317 74 266',
'-94 148 102 130 147 133 162 113 238 111 286 99 321 107 329 125 339 106 356 103 370 88 387 102 397 134 416 151 379 160 402 183 407 211 394 231 375 199 361 195 357 217 340 224 250 218 250 127 236 125 169 127 169 146 230 144 232 193 167 195 171 228 147 227 143 208 94 214 95 195 146 194 151 183 141 175 109 181 98 173 106 154 143 164 152 151 135 143',
'-172 159 227 158 223 177 186 178 169 172',
'-94 261 104 242 167 240 185 257 149 265 109 265 108 349 105 399 96 405',
'-125 311 189 309 244 317 248 257 275 246 320 244 301 270 279 278 286 303 315 283 320 248 359 247 380 241 385 262 370 287 356 306 343 299 360 265 341 257 329 284 336 307 366 318 393 351 410 369 400 389 378 402 343 410 362 396 386 376 378 361 348 344 335 322 313 307 296 302 265 313 262 332 291 328 303 345 291 367 269 373 250 394 244 383 257 357 276 354 278 344 248 347 237 363 216 383 127 384',
'145 334 171 335 223 338 209 354 163 356 149 352',
'268 134 283 130 294 147 281 164 295 197 279 210 268 173',
'304 135 317 124 322 151 308 181 306 157']

def path(line,n):
    a=list(map(float,line.lstrip('-').split()))
    assert not len(a)%2
    pts=list(zip(a[::2],a[1::2]))
    for _ in range(n):
        pts=[(x*t+u*(1-t),y*t+v*(1-t)) for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]) for t in (.77,.23)]
    area=sum(u*y-x*v for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))
    if (area<0)!=line.startswith('-'):pts.reverse()
    return pts

def build():
    old=bpy.data.objects.get('校名 · 款')
    portal=bpy.data.objects['校名 · 肥'].users_collection[0]
    if old:bpy.data.objects.remove(old,do_unlink=True)
    for ob in list(portal.objects):
        if ob.name.startswith('校名落款 · '):bpy.data.objects.remove(ob,do_unlink=True)
    name='门柱 · 落款浅金铜'
    mat=bpy.data.materials.get(name)
    if not mat:
        mat=bpy.data.objects['校名 · 肥'].data.materials[0].copy()
        mat.name=name
        node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        node.inputs['Base Color'].default_value=(.492,.389,.264,1)
        node.inputs['Metallic'].default_value=.61
        node.inputs['Roughness'].default_value=.412
        mat.diffuse_color=(.492,.389,.264,1)
        # Cloudy tarnish on the face and fine pits in the aged casting.
        nt=mat.node_tree
        def add(kind,label,x,y):
            n=nt.nodes.new('ShaderNode'+kind);n.label=label;n.location=(x,y)
            return n
        tex=add('TexCoord','物体坐标，米',-1240,70)
        mottling=add('TexNoise','铜色深浅',-1030,240)
        fine=add('TexNoise','金属表面细孔',-1030,-130)
        for n,scale,rough in ((mottling,29,.66),(fine,435,.69)):
            n.inputs['Scale'].default_value=scale
            n.inputs['Detail'].default_value=4
            n.inputs['Roughness'].default_value=rough
            nt.links.new(tex.outputs['Object'],n.inputs['Vector'])
        colors=add('ValToRGB','微氧化与柔和金色',-680,270)
        for el,pos,c in zip(colors.color_ramp.elements,(.235,.77),((.334,.264,.18,1),(.655,.547,.376,1))):
            el.position=pos;el.color=c
        nt.links.new(mottling.outputs['Fac'],colors.inputs['Fac'])
        nt.links.new(colors.outputs[0],node.inputs['Base Color'])
        roughness=add('MapRange','微小光泽变化',-670,-18)
        roughness.inputs['To Min'].default_value=.238
        roughness.inputs['To Max'].default_value=.581
        nt.links.new(fine.outputs['Fac'],roughness.inputs['Value'])
        nt.links.new(roughness.outputs[0],node.inputs['Roughness'])
        bump=add('Bump','浅浮雕铜面',-400,-180)
        bump.inputs['Strength'].default_value=.26
        bump.inputs['Distance'].default_value=.00021
        nt.links.new(fine.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],node.inputs['Normal'])
    for i,(char,lines) in enumerate(zip(('中','石','署','方印'),(ZHONG,SHI,SHU,SEAL))):
        seal=i==3
        curves=[]
        for line in lines:
            coords=path(line,2 if seal else 3)
            if seal:pts=[(9.318+(u-252)*.000198,2.495-(v-255)*.000198) for u,v in coords]
            else:pts=[(9.317+(u-215)*.000843,2.713-(v-688)*.000886) for u,v in coords]
            curves.append(pts)
        xs,zs=zip(*(p for line in curves for p in line))
        x=(min(xs)+max(xs))/2;z=(min(zs)+max(zs))/2
        title='校名落款 · %02d %s'%(i+1,char)
        data=bpy.data.curves.new(title,'CURVE')
        data.dimensions='2D'
        data.fill_mode='BOTH'
        data.extrude=.00172 if seal else .00327
        data.bevel_depth=.00014 if seal else .00042
        data.bevel_resolution=3
        data.materials.append(mat)
        for pts in curves:
            poly=data.splines.new('POLY')
            poly.points.add(len(pts)-1);poly.use_cyclic_u=True
            for pt,(a,b) in zip(poly.points,pts):
                pt.co=(a-x,b-z,0,1)
        o=bpy.data.objects.new(title,data)
        portal.objects.link(o);o.rotation_euler.x=pi/2
        o.location=(x,-.7989-data.extrude,z)
        o['照片依据']='866、890 实拍' if not seal else '866 方印，内部细纹依可见轮廓近似描绘'
        print(title,'x z w h',*(round(t,5) for t in (x,z,max(xs)-min(xs),max(zs)-min(zs))))
    bpy.context.scene['校名落款']='竖排中石署，下置一枚方印。方印内部按实拍轮廓近似。'
    bpy.context.view_layer.update()
