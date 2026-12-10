# Channel signature set v2: a REAL giant wooden table (legs, apron, stretchers, thick planked top) standing on a turquoise studio floor.
# Everything the video explains sits tiny on top. Top surface is z=TOP. Origin at the middle of the table top, front edge toward -Y.
import bpy, math, random
from mathutils import Vector
random.seed(11)
import os
PAL={'emerald':((0.02,0.20,0.12),(0.05,0.42,0.26),(0.02,0.30,0.17),(0.04,0.5,0.3)),
     'violet':((0.10,0.05,0.22),(0.26,0.14,0.52),(0.14,0.07,0.30),(0.30,0.16,0.6)),
     'pine':((0.01,0.14,0.08),(0.03,0.30,0.17),(0.02,0.22,0.12),(0.03,0.35,0.2)),
     'jade':((0.02,0.22,0.18),(0.06,0.5,0.4),(0.03,0.36,0.28),(0.05,0.45,0.35)),
     'sage':((0.10,0.18,0.12),(0.30,0.42,0.30),(0.2,0.3,0.2),(0.25,0.35,0.25)),
     'olive':((0.10,0.16,0.02),(0.30,0.38,0.06),(0.2,0.28,0.04),(0.26,0.34,0.05)),
     'teal':((0.04,0.38,0.34),(0.05,0.62,0.55),(0.03,0.42,0.38),(0.07,0.6,0.52))}
BGN=os.environ.get('BG','pine'); P_LO,P_HI,P_FL,P_EM=PAL[BGN]
TW,TD=64.0,40.0       # table top width (x), depth (y)
TOP=18.0              # height of the top surface above the floor
TH=1.7                # top thickness
def _wood(name,tint,seed,ax='X',tex=1.0,rough=0.6):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value={'X':(0.06,1.0,1.0),'Y':(1.0,0.06,1.0),'Z':(1.0,1.0,0.06)}[ax]
    mp.inputs["Location"].default_value=(seed*7.3,seed*3.1,seed*1.7)
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"])
    def wave(sc,dist,det):
        w=nt.nodes.new("ShaderNodeTexWave"); w.wave_type='BANDS'; w.bands_direction={'X':'Y','Y':'X','Z':'X'}[ax]; w.inputs["Scale"].default_value=sc*tex; w.inputs["Distortion"].default_value=dist; w.inputs["Detail"].default_value=det; w.inputs["Detail Scale"].default_value=2.0
        nt.links.new(mp.outputs["Vector"],w.inputs["Vector"]); return w
    w1=wave(7,12,6); w2=wave(55,7,4)
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=2.2; nz.inputs["Detail"].default_value=9; nt.links.new(mp.outputs["Vector"],nz.inputs["Vector"])
    # knots: voronoi on unsquashed coords
    vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=0.5; vo.feature='DISTANCE_TO_EDGE' if False else 'F1'
    tcv=nt.nodes.new("ShaderNodeMapping"); tcv.inputs["Location"].default_value=(seed*5.1,seed*2.3,0); tcv.inputs["Scale"].default_value=(0.18,0.55,0.55) if ax=='X' else (0.55,0.55,0.18)
    nt.links.new(tc.outputs["Object"],tcv.inputs["Vector"]); nt.links.new(tcv.outputs["Vector"],vo.inputs["Vector"])
    kn=nt.nodes.new("ShaderNodeMapRange"); kn.inputs["From Min"].default_value=0.0; kn.inputs["From Max"].default_value=0.12; kn.inputs["To Min"].default_value=1.0; kn.inputs["To Max"].default_value=0.0; kn.clamp=True
    nt.links.new(vo.outputs["Distance"],kn.inputs["Value"])
    m1=nt.nodes.new("ShaderNodeMath"); m1.operation='MULTIPLY_ADD'; m1.inputs[1].default_value=0.55; nt.links.new(w1.outputs["Fac"],m1.inputs[0]); nt.links.new(nz.outputs["Fac"],m1.inputs[2])
    m2=nt.nodes.new("ShaderNodeMath"); m2.operation='MULTIPLY_ADD'; m2.inputs[1].default_value=0.34; nt.links.new(w2.outputs["Fac"],m2.inputs[0]); nt.links.new(m1.outputs[0],m2.inputs[2])
    ramp=nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color=(tint[0]*0.5,tint[1]*0.46,tint[2]*0.46,1); ramp.color_ramp.elements[1].color=(tint[0]*1.55,tint[1]*1.5,tint[2]*1.45,1); ramp.color_ramp.elements[1].position=0.62; ramp.color_ramp.elements[0].position=0.12
    nt.links.new(m2.outputs[0],ramp.inputs[0])
    mk=nt.nodes.new("ShaderNodeMix"); mk.data_type='RGBA'; mk.inputs[7].default_value=(tint[0]*0.2,tint[1]*0.17,tint[2]*0.15,1)
    nt.links.new(kn.outputs[0],mk.inputs[0]); nt.links.new(ramp.outputs["Color"],mk.inputs[6]); nt.links.new(mk.outputs[2],b.inputs["Base Color"])
    # bumps: grain + pores + fine scratches
    sc=nt.nodes.new("ShaderNodeTexNoise"); sc.inputs["Scale"].default_value=2500; sc.inputs["Detail"].default_value=4
    mps=nt.nodes.new("ShaderNodeMapping"); mps.inputs["Scale"].default_value={'X':(0.03,1.0,1.0),'Y':(1.0,0.03,1.0),'Z':(1.0,1.0,0.03)}[ax]; nt.links.new(tc.outputs["Object"],mps.inputs["Vector"]); nt.links.new(mps.outputs["Vector"],sc.inputs["Vector"])
    h=nt.nodes.new("ShaderNodeMath"); h.operation='ADD'; nt.links.new(w2.outputs["Fac"],h.inputs[0]); nt.links.new(sc.outputs["Fac"],h.inputs[1])
    bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=1.6; bm.inputs["Distance"].default_value=0.02; nt.links.new(h.outputs[0],bm.inputs["Height"])
    bm2=nt.nodes.new("ShaderNodeBump"); bm2.inputs["Strength"].default_value=0.6; bm2.inputs["Distance"].default_value=0.01; nt.links.new(kn.outputs[0],bm2.inputs["Height"]); nt.links.new(bm.outputs["Normal"],bm2.inputs["Normal"])
    nt.links.new(bm2.outputs["Normal"],b.inputs["Normal"])
    # roughness varies with grain (worn patches)
    rr=nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value=rough*0.55; rr.inputs["To Max"].default_value=rough*1.9; nt.links.new(nz.outputs["Fac"],rr.inputs["Value"]); nt.links.new(rr.outputs["Result"],b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value=0.06; b.inputs["Coat Roughness"].default_value=0.45; b.inputs["Specular IOR Level"].default_value=0.45
    return m
def _box(loc,size,m,bw=0.05,seg=3,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.scale=(size[0]/2,size[1]/2,size[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bw:
        md=o.modifiers.new("b","BEVEL"); md.width=bw; md.segments=seg
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
def _floor(col,em):
    m=bpy.data.materials.new("floor"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(0.05,0.05,0.05); nt.links.new(tc.outputs["Object"],mp.inputs["Vector"])
    br=nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value=1.0; br.inputs["Mortar Size"].default_value=0.012; br.inputs["Mortar Smooth"].default_value=0.3; br.inputs["Brick Width"].default_value=8.0; br.inputs["Row Height"].default_value=1.6; br.inputs["Color1"].default_value=(*col,1); br.inputs["Color2"].default_value=(col[0]*1.25,col[1]*1.25,col[2]*1.25,1); br.inputs["Mortar"].default_value=(col[0]*0.35,col[1]*0.35,col[2]*0.35,1)
    br.inputs["Bias"].default_value=0.0; mp2=nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value=(0.6,0.6,0.6); nt.links.new(tc.outputs["Object"],mp2.inputs["Vector"]); nt.links.new(mp2.outputs["Vector"],br.inputs["Vector"])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=0.08; nz.inputs["Detail"].default_value=6; nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    mix=nt.nodes.new("ShaderNodeMix"); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=0.35
    nt.links.new(br.outputs["Color"],mix.inputs[6]); nt.links.new(nz.outputs["Color"],mix.inputs[7]); nt.links.new(mix.outputs[2],b.inputs["Base Color"])
    bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=0.4; bm.inputs["Distance"].default_value=0.02; nt.links.new(br.outputs["Fac"],bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.38; b.inputs["Coat Weight"].default_value=0.4; b.inputs["Coat Roughness"].default_value=0.25
    b.inputs["Emission Color"].default_value=(*em,1); b.inputs["Emission Strength"].default_value=0.1
    return m
def build_stage(W,S,mat,put,light):
    # --- turquoise studio: floor + backdrop dome that does not light the set
    W.node_tree.nodes["Background"].inputs[0].default_value=(*P_FL,1); W.node_tree.nodes["Background"].inputs[1].default_value=1.0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=500,segments=48,ring_count=24,location=(0,0,0)); d=bpy.context.object
    m=bpy.data.materials.new("dome"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sp.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-5; mr.inputs["From Max"].default_value=260; nt.links.new(sp.outputs["Z"],mr.inputs["Value"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*P_HI,1); cr.color_ramp.elements[1].color=(*P_LO,1); nt.links.new(mr.outputs["Result"],cr.inputs[0])
    nrm=nt.nodes.new("ShaderNodeVectorMath"); nrm.operation='NORMALIZE'; nt.links.new(tc.outputs["Object"],nrm.inputs[0])
    dp=nt.nodes.new("ShaderNodeVectorMath"); dp.operation='DOT_PRODUCT'; dp.inputs[1].default_value=(0.25,0.95,0.12); nt.links.new(nrm.outputs[0],dp.inputs[0])
    gl=nt.nodes.new("ShaderNodeMapRange"); gl.inputs["From Min"].default_value=0.55; gl.inputs["From Max"].default_value=1.0; gl.inputs["To Min"].default_value=0.55; gl.inputs["To Max"].default_value=1.55; nt.links.new(dp.outputs["Value"],gl.inputs["Value"])
    ml=nt.nodes.new("ShaderNodeMix"); ml.data_type='RGBA'; ml.blend_type='MULTIPLY'; ml.inputs[0].default_value=1.0
    gcol=nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(gl.outputs["Result"],gcol.inputs[0]); nt.links.new(gl.outputs["Result"],gcol.inputs[1]); nt.links.new(gl.outputs["Result"],gcol.inputs[2])
    nt.links.new(cr.outputs["Color"],ml.inputs[6]); nt.links.new(gcol.outputs[0],ml.inputs[7])
    em=nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value=0.6; nt.links.new(ml.outputs[2],em.inputs[0])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0],o.inputs[0]); d.data.materials.append(m)
    d.visible_diffuse=False; d.visible_transmission=False; d.visible_shadow=False
    # floor: matte turquoise studio floor, receives the soft table shadow
    bpy.ops.mesh.primitive_plane_add(size=1200,location=(0,0,-TOP)); f=bpy.context.object
    fm=_floor(P_FL,P_EM)
    f.data.materials.append(fm)
    # --- table top: planks, end-grain edge, seams, nails, cracks
    plank=3.2; n=int(TD/plank); tints=[(0.60,0.31,0.14),(0.52,0.26,0.115),(0.68,0.35,0.16),(0.47,0.23,0.10),(0.58,0.29,0.13),(0.72,0.38,0.18)]
    for i in range(n):
        y=-TD/2+plank*(i+0.5); lenx=TW-random.random()*0.2
        z=-TH/2+random.uniform(-0.012,0.012)
        _box((0,y,z),(lenx,plank-0.05,TH),_wood(f"pl{i}",tints[i%6],i+1),0.09,3)
        for sx in (-TW/2+2.4,TW/2-2.4):
            bpy.ops.mesh.primitive_cylinder_add(location=(sx,y,0.01),radius=0.13,depth=0.05,vertices=16); c=bpy.context.object
            c.data.materials.append(mat("nail",(0.22,0.22,0.24),0.35,metal=1.0))
        if i%3==1:   # a hairline crack along the grain
            cx=random.uniform(-TW/3,TW/3); _box((cx,y+random.uniform(-0.5,0.5),0.004),(random.uniform(5,12),0.035,0.02),mat("crack",(0.03,0.015,0.008),0.9),0)
    # dark core under planks
    _box((0,0,-TH-0.02),(TW-0.4,TD-0.4,0.1),mat("core",(0.02,0.012,0.008),0.9),0)
    # --- understructure: apron, legs, stretchers, corner blocks
    wd=_wood("legw",(0.27,0.13,0.06),31,'Z',0.9); wa=_wood("aprw",(0.30,0.15,0.07),37,'X'); wy=_wood("aprw2",(0.30,0.15,0.07),38,'Y')
    ins=3.0; lx=TW/2-ins; ly=TD/2-ins; lw=3.6
    for sx in (-1,1):
        for sy in (-1,1):
            _box((sx*lx,sy*ly,-TH-(TOP-TH)/2),(lw,lw,TOP-TH),wd,0.14,3)           # leg
            _box((sx*lx,sy*ly,-TOP+0.35),(lw+0.5,lw+0.5,0.7),mat("foot",(0.05,0.045,0.04),0.8),0.1)     # foot cap
    for sy in (-1,1): _box((0,sy*ly,-TH-1.9),(2*lx-lw+0.4,0.9,3.8),wa,0.1,3)      # long aprons
    for sx in (-1,1): _box((sx*lx,0,-TH-1.9),(0.9,2*ly-lw+0.4,3.8),wy,0.1,3)       # short aprons
    for sy in (-1,1): _box((0,sy*ly,-TOP+5.5),(2*lx-lw+0.4,0.9,1.6),wa,0.08,3)    # lower stretchers
    _box((0,0,-TOP+5.5),(0.9,2*ly,1.6),wy,0.08,3)                                  # centre stretcher
    for sx in (-1,1):
        for sy in (-1,1):
            for k,(dx,dy) in enumerate(((sx*-1.4,0),(0,sy*-1.4))):  # corner brace blocks
                _box((sx*lx+dx*0.0+(-sx*1.6),sy*ly+(-sy*1.6),-TH-1.4),(1.4,1.4,2.4),wd,0.1,2,rot=(0,0,math.radians(45)))
            for zz in (-TH-1.2,-TH-2.7): bpy.ops.mesh.primitive_cylinder_add(location=(sx*lx,sy*ly+(-sy*1.9)*0,zz),radius=0.17,depth=0.08,vertices=16,rotation=(math.pi/2,0,0)); c=bpy.context.object; c.location=(sx*lx*0.99,sy*(ly+0.46),zz); c.data.materials.append(mat("bolt",(0.2,0.2,0.22),0.35,metal=1.0))
    # --- scale props: pencil, coin, paper clips, pushpins, eraser
    yelw=mat("pen",(0.95,0.7,0.05),0.3,coat=0.8)
    bpy.ops.mesh.primitive_cylinder_add(location=(-14,-9,0.55),radius=0.5,depth=15,vertices=6,rotation=(0,math.pi/2,0.35)); p=bpy.context.object; p.data.materials.append(yelw)
    bpy.ops.mesh.primitive_cone_add(location=(-14-7.9*math.cos(0.35),-9-7.9*math.sin(0.35),0.55),radius1=0.5,radius2=0.06,depth=1.8,vertices=6,rotation=(0,-math.pi/2,0.35)); t=bpy.context.object; t.data.materials.append(mat("wd",(0.8,0.6,0.4),0.5))
    bpy.ops.mesh.primitive_cylinder_add(location=(-4,-14,0.12),radius=1.15,depth=0.24,vertices=64); cn=bpy.context.object; cn.data.materials.append(mat("coin",(0.85,0.6,0.2),0.25,metal=1.0))
    _box((12,-12,0.45),(4,2,0.9),mat("eras",(0.9,0.4,0.5),0.7),0.2)
    for (x,y,c) in ((20,10,(0.1,0.5,0.9)),(22,8.4,(0.9,0.2,0.2))):
        bpy.ops.mesh.primitive_cone_add(location=(x,y,0.5),radius1=0.5,radius2=0.12,depth=1.0,vertices=24); q=bpy.context.object; q.data.materials.append(mat("pp",c,0.25,coat=0.8))
    # --- lights: big soft key top-left warm, weak cool fill right, warm rim behind; soft shadows
    light('AREA',(-34,-30,50),135000,(1,0.9,0.75),size=45,rot=(math.radians(35),math.radians(-30),0))
    light('AREA',(46,-18,30),16000,(0.7,0.88,1),size=40,rot=(math.radians(60),math.radians(40),0))
    light('AREA',(0,40,28),24000,(1,0.7,0.45),size=26,rot=(math.radians(150),0,0))

    # --- extra small details for realism (scale props + wear)
    # coffee ring stain (flat thin torus, semi-dark)
    bpy.ops.mesh.primitive_torus_add(location=(-22,6,0.012),major_radius=2.1,minor_radius=0.09,major_segments=64,minor_segments=8); r=bpy.context.object; r.scale=(1,1,0.12)
    r.data.materials.append(mat("stain",(0.09,0.04,0.015),0.4,coat=0.5))
    bpy.ops.mesh.primitive_circle_add(location=(-22,6,0.01),radius=2.05,fill_type='NGON',vertices=64); dsk=bpy.context.object; dsk.data.materials.append(mat("stain2",(0.2,0.09,0.035),0.45,coat=0.4))
    # paper clip from tubes
    def tube(pts,rad,m):
        cu=bpy.data.curves.new("pc","CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=4
        sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
        for i,p in enumerate(pts): sp.points[i].co=(*p,1)
        sp.order_u=4; sp.use_endpoint_u=True
        o=bpy.data.objects.new("pc",cu); bpy.context.collection.objects.link(o); cu.materials.append(m)
    steelm=mat("clip",(0.7,0.7,0.72),0.2,metal=1.0)
    tube([(8,-5,0.08),(11,-5,0.08),(11.4,-4.2,0.08),(8.6,-4.2,0.08),(8.2,-4.7,0.08),(10.4,-4.7,0.08)],0.07,steelm)
    tube([(14,-7,0.08),(17,-7,0.08),(17.4,-6.2,0.08),(14.6,-6.2,0.08),(14.2,-6.7,0.08),(16.4,-6.7,0.08)],0.07,steelm)
    # rubber band (flat torus), screws
    bpy.ops.mesh.primitive_torus_add(location=(-10,12,0.07),major_radius=1.6,minor_radius=0.07,major_segments=48,minor_segments=6); rb=bpy.context.object; rb.scale=(1,0.6,1.0); rb.data.materials.append(mat("rub",(0.8,0.55,0.1),0.5))
    for (x,y,a) in ((-2,16,0.4),(1,15,1.3)):
        bpy.ops.mesh.primitive_cylinder_add(location=(x,y,0.12),radius=0.12,depth=2.2,vertices=12,rotation=(math.pi/2,0,a)); sc=bpy.context.object; sc.data.materials.append(mat("scr",(0.55,0.55,0.58),0.3,metal=1.0))
        bpy.ops.mesh.primitive_cylinder_add(location=(x+1.1*math.cos(a),y+1.1*math.sin(a),0.12),radius=0.26,depth=0.1,vertices=16,rotation=(math.pi/2,0,a)); hd=bpy.context.object; hd.data.materials.append(mat("scr2",(0.5,0.5,0.54),0.3,metal=1.0))
    # pencil shavings curls
    for k in range(7):
        x=-30+random.uniform(-1.5,1.5); y=-4+random.uniform(-1.5,1.5); a=random.uniform(0,6)
        bpy.ops.mesh.primitive_torus_add(location=(x,y,0.07),rotation=(math.radians(random.uniform(60,90)),0,a),major_radius=0.35,minor_radius=0.025,major_segments=16,minor_segments=4); w=bpy.context.object; w.data.materials.append(mat("shav",(0.85,0.7,0.45),0.5))
    # floor dust: tiny scuff marks and sawdust specks
    for k in range(40):
        x=random.uniform(-60,60); y=random.uniform(-60,40)
        if abs(x)<34 and abs(y)<24: continue
        bpy.ops.mesh.primitive_uv_sphere_add(location=(x,y,-TOP+0.05),segments=8,ring_count=4); q=bpy.context.object; q.scale=(random.uniform(0.2,0.6),random.uniform(0.2,0.6),0.04); q.data.materials.append(mat("dust",(0.7,0.65,0.55),0.8))
    # spot light pool on the table (floor falls off into darkness)
    d=bpy.data.lights.new("pool",'SPOT'); d.energy=420000; d.spot_size=math.radians(62); d.spot_blend=0.9; d.color=(1,0.93,0.82); d.shadow_soft_size=8
    po=bpy.data.objects.new("pool",d); bpy.context.collection.objects.link(po); po.location=(-6,-14,95); po.rotation_euler=(math.radians(6),math.radians(-4),0)
