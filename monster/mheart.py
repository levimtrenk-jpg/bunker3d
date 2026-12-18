# Heart from line B's caffeine/XL video (Levi 18.12: use the XL heart). Model: NIH 3D Print Exchange 3DPX-022787, CC0.
def _groove_mask(nt,tc,A,B,w0,w1):
    # 1 near the segment A-B (measured in the x-z plane of Object coords), 0 beyond w1
    A=Vector(A); B=Vector(B); d=B-A
    sub=nt.nodes.new("ShaderNodeVectorMath"); sub.operation='SUBTRACT'; sub.inputs[1].default_value=A; nt.links.new(tc.outputs["Object"],sub.inputs[0])
    flat=nt.nodes.new("ShaderNodeVectorMath"); flat.operation='MULTIPLY'; flat.inputs[1].default_value=(1,0,1); nt.links.new(sub.outputs[0],flat.inputs[0])
    dd=Vector((d.x,0,d.z)); dot=nt.nodes.new("ShaderNodeVectorMath"); dot.operation='DOT_PRODUCT'; dot.inputs[1].default_value=dd/dd.length_squared; nt.links.new(flat.outputs[0],dot.inputs[0])
    cl=nt.nodes.new("ShaderNodeClamp"); nt.links.new(dot.outputs["Value"],cl.inputs[0])
    sc=nt.nodes.new("ShaderNodeVectorMath"); sc.operation='SCALE'; sc.inputs[0].default_value=dd; nt.links.new(cl.outputs[0],sc.inputs["Scale"])
    df=nt.nodes.new("ShaderNodeVectorMath"); df.operation='DISTANCE'; nt.links.new(flat.outputs[0],df.inputs[0]); nt.links.new(sc.outputs[0],df.inputs[1])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=w0; mr.inputs["From Max"].default_value=w1; mr.inputs["To Min"].default_value=1; mr.inputs["To Max"].default_value=0; nt.links.new(df.outputs["Value"],mr.inputs[0])
    return mr.outputs[0]
LAD=((0.02,-0.4,0.42),(0.36,-0.3,-0.55))
def heart_mat():
    # myocardium: dark red-brown, mottled, fine fibre relief, moist (roughness 0.45, no coat); yellow lobulated fat in the AV groove, the front groove and at the base
    m=bpy.data.materials.new("heartm"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value=0.45; b.inputs["Specular IOR Level"].default_value=0.4
    b.inputs["Subsurface Weight"].default_value=0.2; b.inputs["Subsurface Radius"].default_value=(1.0,0.2,0.1); b.inputs["Subsurface Scale"].default_value=0.04
    tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
    lob=nt.nodes.new("ShaderNodeTexVoronoi"); lob.inputs["Scale"].default_value=14; nt.links.new(tc.outputs["Object"],lob.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=4; nz.inputs["Detail"].default_value=10; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    up=nt.nodes.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value=0.33; up.inputs["From Max"].default_value=0.38; zw=nt.nodes.new("ShaderNodeMath"); zw.operation='MULTIPLY_ADD'; zw.inputs[1].default_value=0.22; nt.links.new(nz.outputs["Fac"],zw.inputs[0]); nt.links.new(sep.outputs["Z"],zw.inputs[2])
    nt.links.new(zw.outputs[0],up.inputs[0])
    dn=nt.nodes.new("ShaderNodeMapRange"); dn.inputs["From Min"].default_value=0.4; dn.inputs["From Max"].default_value=0.45; dn.inputs["To Min"].default_value=1; dn.inputs["To Max"].default_value=0; nt.links.new(zw.outputs[0],dn.inputs[0])
    av=nt.nodes.new("ShaderNodeMath"); av.operation='MULTIPLY'; nt.links.new(up.outputs[0],av.inputs[0]); nt.links.new(dn.outputs[0],av.inputs[1])   # fat band in the AV groove only
    gr=_groove_mask(nt,tc,(LAD[0][0],0,LAD[0][2]),(LAD[1][0],0,LAD[1][2]+0.25),0.03,0.08)
    mx=nt.nodes.new("ShaderNodeMath"); mx.operation='MAXIMUM'; nt.links.new(av.outputs[0],mx.inputs[0]); nt.links.new(gr,mx.inputs[1])
    pt=nt.nodes.new("ShaderNodeMapRange"); pt.inputs["From Min"].default_value=0.72; pt.inputs["From Max"].default_value=0.76; nt.links.new(nz.outputs["Fac"],pt.inputs[0])   # odd patches
    mx2=nt.nodes.new("ShaderNodeMath"); mx2.operation='MAXIMUM'; nt.links.new(mx.outputs[0],mx2.inputs[0]); nt.links.new(pt.outputs[0],mx2.inputs[1])
    edge=nt.nodes.new("ShaderNodeMath"); edge.operation='MULTIPLY'; nt.links.new(mx2.outputs[0],edge.inputs[0]); nt.links.new(nz.outputs["Fac"],edge.inputs[1])
    fm=nt.nodes.new("ShaderNodeMapRange"); fm.inputs["From Min"].default_value=0.22; fm.inputs["From Max"].default_value=0.34; nt.links.new(edge.outputs[0],fm.inputs[0])
    mus=nt.nodes.new("ShaderNodeValToRGB"); mus.color_ramp.elements[0].color=(0.13,0.016,0.014,1); mus.color_ramp.elements[1].color=(0.34,0.05,0.04,1); nt.links.new(nz.outputs["Fac"],mus.inputs[0])
    fat=nt.nodes.new("ShaderNodeValToRGB"); fat.color_ramp.elements[0].color=(0.55,0.32,0.07,1); fat.color_ramp.elements[1].color=(0.86,0.64,0.24,1); nt.links.new(lob.outputs["Distance"],fat.inputs[0])
    cm=nt.nodes.new("ShaderNodeMix"); cm.data_type='RGBA'; nt.links.new(fm.outputs[0],cm.inputs[0]); nt.links.new(mus.outputs[0],cm.inputs[6]); nt.links.new(fat.outputs[0],cm.inputs[7]); nt.links.new(cm.outputs[2],b.inputs["Base Color"])
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value=45; wv.inputs["Distortion"].default_value=9; wv.inputs["Detail"].default_value=6; wv.bands_direction='DIAGONAL'; nt.links.new(tc.outputs["Object"],wv.inputs[0])
    n3=nt.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value=60; n3.inputs["Detail"].default_value=12; nt.links.new(tc.outputs["Object"],n3.inputs[0])
    lm=nt.nodes.new("ShaderNodeMath"); lm.operation='MULTIPLY'; lm.inputs[1].default_value=0.6; nt.links.new(lob.outputs["Distance"],lm.inputs[0])
    hmix=nt.nodes.new("ShaderNodeMix"); hmix.data_type='FLOAT'; nt.links.new(fm.outputs[0],hmix.inputs[0]); nt.links.new(wv.outputs["Fac"],hmix.inputs[2]); nt.links.new(lm.outputs[0],hmix.inputs[3])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=0.4; nt.links.new(n3.outputs["Fac"],ad.inputs[0]); nt.links.new(hmix.outputs[0],ad.inputs[2])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.25; bp.inputs["Distance"].default_value=0.01; nt.links.new(ad.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    fr=nt.nodes.new("ShaderNodeMapRange"); fr.inputs["To Min"].default_value=0.42; fr.inputs["To Max"].default_value=0.6; nt.links.new(fm.outputs[0],fr.inputs[0]); nt.links.new(fr.outputs[0],b.inputs["Roughness"])
    return m
def heart_nih_mat():
    # one scanned mesh, so regions come from shape: concave grooves -> yellow fat lobules, raised ridges -> coronary vessels,
    # the top (great vessels, local +Y) -> pale artery wall, the bottom tube (IVC) -> dark vein; muscle elsewhere
    m=heart_mat(); m.name="heartm_nih"; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    mus_=[n for n in nt.nodes if n.type=='VALTORGB' and abs(n.color_ramp.elements[0].color[0]-0.13)<1e-3][0]
    mus_.color_ramp.elements[0].color=(0.09,0.008,0.008,1); mus_.color_ramp.elements[1].color=(0.26,0.025,0.022,1)
    base=mus_.outputs[0]      # plain muscle (the sculpted heart's position-based fat bands don't fit this mesh)
    geo=nt.nodes.new("ShaderNodeNewGeometry"); tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
    lob=nt.nodes.new("ShaderNodeTexVoronoi"); lob.inputs["Scale"].default_value=60; nt.links.new(tc.outputs["Object"],lob.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=18; nz.inputs["Detail"].default_value=8; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    cav=nt.nodes.new("ShaderNodeMapRange"); cav.inputs["From Min"].default_value=float(os.environ.get("PC0","0.476")); cav.inputs["From Max"].default_value=float(os.environ.get("PC1","0.503")); cav.inputs["To Min"].default_value=1; cav.inputs["To Max"].default_value=0; nt.links.new(geo.outputs["Pointiness"],cav.inputs[0])
    fm=nt.nodes.new("ShaderNodeMath"); fm.operation='MULTIPLY'; nt.links.new(cav.outputs[0],fm.inputs[0])
    nm=nt.nodes.new("ShaderNodeMapRange"); nm.inputs["From Min"].default_value=0.3; nm.inputs["From Max"].default_value=0.55; nt.links.new(nz.outputs["Fac"],nm.inputs[0]); nt.links.new(nm.outputs[0],fm.inputs[1])
    rid=nt.nodes.new("ShaderNodeMapRange"); rid.inputs["From Min"].default_value=float(os.environ.get("PR0","0.53")); rid.inputs["From Max"].default_value=float(os.environ.get("PR1","0.57")); nt.links.new(geo.outputs["Pointiness"],rid.inputs[0])
    fat=nt.nodes.new("ShaderNodeValToRGB"); fat.color_ramp.elements[0].color=(0.40,0.24,0.07,1); fat.color_ramp.elements[1].color=(0.60,0.42,0.16,1); nt.links.new(lob.outputs["Distance"],fat.inputs[0])
    m1=nt.nodes.new("ShaderNodeMix"); m1.data_type='RGBA'; nt.links.new(fm.outputs[0],m1.inputs[0]); nt.links.new(base,m1.inputs[6]); nt.links.new(fat.outputs[0],m1.inputs[7])
    m2=nt.nodes.new("ShaderNodeMix"); m2.data_type='RGBA'; nt.links.new(rid.outputs[0],m2.inputs[0]); nt.links.new(m1.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(0.40,0.04,0.035,1)
    vy=nt.nodes.new("ShaderNodeMapRange"); vy.inputs["From Min"].default_value=0.2; vy.inputs["From Max"].default_value=0.3; nt.links.new(sep.outputs["Y"],vy.inputs[0])
    m3=nt.nodes.new("ShaderNodeMix"); m3.data_type='RGBA'; nt.links.new(vy.outputs[0],m3.inputs[0]); nt.links.new(m2.outputs[2],m3.inputs[6]); m3.inputs[7].default_value=(0.56,0.38,0.31,1)
    iv=nt.nodes.new("ShaderNodeMapRange"); iv.inputs["From Min"].default_value=-0.4; iv.inputs["From Max"].default_value=-0.45; nt.links.new(sep.outputs["Y"],iv.inputs[0])
    m4=nt.nodes.new("ShaderNodeMix"); m4.data_type='RGBA'; nt.links.new(iv.outputs[0],m4.inputs[0]); nt.links.new(m3.outputs[2],m4.inputs[6]); m4.inputs[7].default_value=(0.14,0.07,0.18,1)
    # superior vena cava (viewer's left of the aorta, local +Z) darker blue-purple
    zz=nt.nodes.new("ShaderNodeMapRange"); zz.inputs["From Min"].default_value=float(os.environ.get("SVZ0","0.1")); zz.inputs["From Max"].default_value=float(os.environ.get("SVZ1","0.14")); nt.links.new(sep.outputs["Z"],zz.inputs[0])
    sv=nt.nodes.new("ShaderNodeMath"); sv.operation='MULTIPLY'; nt.links.new(zz.outputs[0],sv.inputs[0]); nt.links.new(vy.outputs[0],sv.inputs[1])
    m5=nt.nodes.new("ShaderNodeMix"); m5.data_type='RGBA'; nt.links.new(sv.outputs[0],m5.inputs[0]); nt.links.new(m4.outputs[2],m5.inputs[6]); m5.inputs[7].default_value=(0.16,0.08,0.20,1)
    rn=nt.nodes.new("ShaderNodeTexNoise"); rn.inputs["Scale"].default_value=40; rn.inputs["Detail"].default_value=10; nt.links.new(tc.outputs["Object"],rn.inputs[0])
    rr_=nt.nodes.new("ShaderNodeMapRange"); rr_.inputs["To Min"].default_value=0.88; rr_.inputs["To Max"].default_value=1.08; nt.links.new(rn.outputs["Fac"],rr_.inputs[0])
    cx=nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(rr_.outputs[0],cx.inputs[0]); cx.inputs[1].default_value=0.92; cx.inputs[2].default_value=0.92
    m6=nt.nodes.new("ShaderNodeMix"); m6.data_type='RGBA'; m6.blend_type='MULTIPLY'; m6.inputs[0].default_value=1.0; nt.links.new(m5.outputs[2],m6.inputs[6]); nt.links.new(cx.outputs[0],m6.inputs[7])
    nt.links.new(m6.outputs[2],b.inputs["Base Color"])
    for n_ in nt.nodes:     # finer, irregular muscle-fibre relief instead of regular waves
        if n_.type=='TEX_WAVE': n_.inputs["Scale"].default_value=140; n_.inputs["Distortion"].default_value=18; n_.inputs["Detail"].default_value=12; n_.inputs["Detail Roughness"].default_value=0.7
        if n_.type=='BUMP': n_.inputs["Strength"].default_value=0.14
    b.inputs["Specular IOR Level"].default_value=0.3
    return m
def heart_nih(loc,scale=2.5,beat=0.0):
    # NIH 3D Print Exchange 3DPX-022787 "Human Heart 3d Model" (CC0, public domain). STL: local +Y = up (superior), local +X faces the viewer (anterior).
    bpy.ops.wm.stl_import(filepath=os.path.join(CD,'assets','heart_nih_22787.stl'))
    h=bpy.context.selected_objects[0]; h.name="heart"
    for p_ in h.data.polygons: p_.use_smooth=True
    h.data.materials.append(heart_nih_mat())
    k=scale*(1+0.04*beat); h.scale=(k,k,k); h.rotation_euler=(math.radians(90),0,math.radians(-90)+0.25); h.location=loc
    return h
