def link(o): bpy.context.scene.collection.objects.link(o)
def skin_mat(n,col=(0.80,0.56,0.45),scale=1000,st=1.0,sss=0.3,rough=0.48,tint=False,wrinkle=0.0,lines=0.0):
    x=mat(n,col,rough); t=x.node_tree; b=t.nodes["Principled BSDF"]
    try:
        b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2); b.inputs["Subsurface Scale"].default_value=0.004
    except Exception as e: print("sss",e)
    tc=t.nodes.new("ShaderNodeTexCoord")
    vo=t.nodes.new("ShaderNodeTexVoronoi"); vo.feature='DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value=scale
    nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=scale*0.25; nz.inputs["Detail"].default_value=7
    ml=t.nodes.new("ShaderNodeMath"); ml.operation='MULTIPLY_ADD'; ml.inputs[1].default_value=0.6
    t.links.new(tc.outputs["Object"],vo.inputs["Vector"]); t.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    t.links.new(vo.outputs["Distance"],ml.inputs[0]); t.links.new(nz.outputs["Fac"],ml.inputs[2])
    bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=st; bp.inputs["Distance"].default_value=0.0008
    hout=ml.outputs[0]
    if lines>0:
        n3=t.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value=scale*0.22; n3.inputs["Detail"].default_value=3; n3.inputs["Distortion"].default_value=0.6
        t.links.new(tc.outputs["Object"],n3.inputs["Vector"])
        sb=t.nodes.new("ShaderNodeMath"); sb.operation='SUBTRACT'; sb.inputs[1].default_value=0.5; t.links.new(n3.outputs["Fac"],sb.inputs[0])
        ab=t.nodes.new("ShaderNodeMath"); ab.operation='ABSOLUTE'; t.links.new(sb.outputs[0],ab.inputs[0])
        lt=t.nodes.new("ShaderNodeMath"); lt.operation='LESS_THAN'; lt.inputs[1].default_value=0.0022; t.links.new(ab.outputs[0],lt.inputs[0])
        LM=lt
        ms=t.nodes.new("ShaderNodeMath"); ms.operation='MULTIPLY'; ms.inputs[1].default_value=lines*1.6; t.links.new(lt.outputs[0],ms.inputs[0])
        hs=t.nodes.new("ShaderNodeMath"); hs.operation='SUBTRACT'; t.links.new(ml.outputs[0],hs.inputs[0]); t.links.new(ms.outputs[0],hs.inputs[1]); hout=hs.outputs[0]
    t.links.new(hout,bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    # redness mottling
    n2=t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=40; n2.inputs["Detail"].default_value=4; t.links.new(tc.outputs["Object"],n2.inputs["Vector"])
    mx=t.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["A"].default_value=(*col,1); mx.inputs["B"].default_value=(col[0]*1.05,col[1]*0.78,col[2]*0.74,1)
    t.links.new(n2.outputs["Fac"],mx.inputs["Factor"]); colout=mx.outputs[2]
    if lines>0:
        dk=t.nodes.new("ShaderNodeMix"); dk.data_type='RGBA'; dk.inputs["B"].default_value=(col[0]*0.45,col[1]*0.30,col[2]*0.28,1)
        t.links.new(LM.outputs[0],dk.inputs["Factor"]); t.links.new(colout,dk.inputs["A"]); colout=dk.outputs[2]
    if tint:
        at=t.nodes.new("ShaderNodeAttribute"); at.attribute_name="tint"
        mm=t.nodes.new("ShaderNodeMix"); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs["Factor"].default_value=1.0
        t.links.new(colout,mm.inputs["A"]); t.links.new(at.outputs["Color"],mm.inputs["B"]); colout=mm.outputs[2]
    t.links.new(colout,b.inputs["Base Color"])
    if wrinkle>0:
        sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0])
        wv=t.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='Z'; wv.inputs["Scale"].default_value=70; wv.inputs["Distortion"].default_value=5; wv.inputs["Detail"].default_value=2
        t.links.new(tc.outputs["Object"],wv.inputs["Vector"])
        bp2=t.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value=wrinkle; bp2.inputs["Distance"].default_value=0.0006
        t.links.new(wv.outputs["Fac"],bp2.inputs["Height"]); t.links.new(bp.outputs["Normal"],bp2.inputs["Normal"]); t.links.new(bp2.outputs["Normal"],b.inputs["Normal"])
    return x
def finger_obj(name,p0,p1,r0=0.0092,r1=0.0080,up=(0,0,1),nail=True,curl=0.0,crease=1.0,mt=None):
    mt=mt or SKIN
    p0=Vector(p0); p1=Vector(p1); T=p1-p0; L=T.length; T.normalize(); upv=Vector(up).normalized(); B=T.cross(upv).normalized(); N=B.cross(T).normalized()
    rnd=random.Random(__import__('zlib').crc32(name.encode())&0xffff)
    joints=[(0.0185,0.0016),(0.0445,0.0020),(0.0865,0.0016)]
    sub=[(-0.0034,0.25),(-0.0016,0.5),(0.0,1.0),(0.0017,0.55),(0.0033,0.35),(0.0050,0.22)]
    cdat=[]
    for sj,dj in joints:
        for off,fa in sub: cdat.append((sj+off+rnd.uniform(-0.0004,0.0004),dj*fa*rnd.uniform(0.7,1.2)*crease))
    for _k in range(9): cdat.append((rnd.uniform(0.006,0.095),0.0005*rnd.uniform(0.6,1.4)*crease))
    RT=0.0074
    def surf(s,ang,extra=0.0):
        t=1.0-s/L; base=r0+(r1-r0)*t
        base*=1.0-0.10*math.exp(-(s/0.0095)**2)  # slight narrowing toward tip
        base*=1.0+0.08*math.exp(-((s-0.0185)/0.0052)**2)+0.11*math.exp(-((s-0.0445)/0.0062)**2)+0.09*math.exp(-((s-0.0865)/0.0062)**2)  # knuckles wider
        base*=1.0-0.03*math.exp(-((s-0.031)/0.0050)**2)-0.03*math.exp(-((s-0.065)/0.0080)**2)  # shafts slimmer
        if s<RT: sc=math.sqrt(max(0.0,1-((RT-s)/RT)**2))
        else: sc=1.0
        sn=math.sin(ang); w=max(0.0,sn)**0.8
        cr=0.0
        for sj,d in cdat: cr+=d*math.exp(-((s-sj)/0.00075)**2)
        # skin fold around nail
        phi=ang-math.pi/2
        nf=0.0
        if 0.0016<s<0.0128: nf=0.00032*math.exp(-((abs(phi)-0.60)/0.09)**2)
        cut=0.00050*math.exp(-((s-0.0131)/0.0007)**2)*math.exp(-(phi/0.5)**4)
        rr=(base-cr*w+cut-nf+extra)*sc
        wd=rr; hg=rr*(0.86 if sn>0 else 0.92)
        c=p0+T*(L-s)+N*(curl*math.sin(math.pi*t))
        return c+B*math.cos(ang)*wd+N*sn*hg
    M=56; ns=int(L/0.00045)
    bm=bmesh.new(); rings=[]
    uv=bm.loops.layers.uv.new("uv")
    for i in range(ns+1):
        s=L*(1-i/ns); rings.append([bm.verts.new(surf(s,2*math.pi*a/M)) for a in range(M)])
    for i in range(ns):
        for a in range(M):
            f=bm.faces.new((rings[i][a],rings[i][(a+1)%M],rings[i+1][(a+1)%M],rings[i+1][a]))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); link(o)
    for pg in me.polygons: pg.use_smooth=True
    me.materials.append(mt); out=[o]
    if nail:
        nl,nj=24,16; bm=bmesh.new(); uvl=bm.loops.layers.uv.new("uv"); g=[]
        for i in range(nl+1):
            row=[]
            for j in range(nj+1):
                s=0.0009+(0.0138-0.0009)*i/nl; ph=(j/nj-0.5)*2*0.62
                row.append(bm.verts.new(surf(s,math.pi/2+ph,0.00030)))
            g.append(row)
        for i in range(nl):
            for j in range(nj):
                f=bm.faces.new((g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]))
                for lp,(ii,jj) in zip(f.loops,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): lp[uvl].uv=(jj/nj,ii/nl)
        nme=bpy.data.meshes.new(name+"n"); bm.to_mesh(nme); bm.free(); no=bpy.data.objects.new(name+"n",nme); link(no)
        for pg in nme.polygons: pg.use_smooth=True
        sd=no.modifiers.new("s","SOLIDIFY"); sd.thickness=0.00022; sd.offset=-1
        NM=mat("nail"+name,(0.93,0.70,0.68),0.10,coat=1.0); t=NM.node_tree; b=t.nodes["Principled BSDF"]
        tc=t.nodes.new("ShaderNodeTexCoord"); sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["UV"],sp.inputs[0])
        cr=t.nodes.new("ShaderNodeValToRGB"); el=cr.color_ramp.elements; el[0].position=0.0; el[0].color=(0.97,0.90,0.88,1); el[1].position=1.0; el[1].color=(0.80,0.52,0.45,1)
        e2=el.new(0.10); e2.color=(0.95,0.68,0.66,1); e3=el.new(0.78); e3.color=(0.95,0.66,0.64,1); e4=el.new(0.88); e4.color=(0.99,0.92,0.90,1)
        t.links.new(sp.outputs[1],cr.inputs["Fac"]); t.links.new(cr.outputs["Color"],b.inputs["Base Color"])
        wv=t.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='X'; wv.inputs["Scale"].default_value=34; wv.inputs["Distortion"].default_value=2.0
        t.links.new(tc.outputs["UV"],wv.inputs["Vector"]); bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.12; bp.inputs["Distance"].default_value=0.0001
        t.links.new(wv.outputs["Fac"],bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"])
        nme.materials.append(NM); out.append(no)
    return out
