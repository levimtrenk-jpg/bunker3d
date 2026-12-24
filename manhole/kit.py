import os
# kit for the Israeli street (round 4). Exec'd by scenes4.py after the helpers. Units: metres, street runs along x, camera side is -y.
FONT=os.path.join(MD,"fonts","DejaVuSans-Bold.ttf")
def ironW(name="ironW",base=(0.055,0.05,0.047),rust=0.35):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    ao=nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=0.03; ao.samples=8
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=18; nz.inputs["Detail"].default_value=8
    nz2=nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value=220; nz2.inputs["Detail"].default_value=6
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.60; cr.color_ramp.elements[1].position=0.80
    cr.color_ramp.elements[0].color=(*base,1); cr.color_ramp.elements[1].color=(0.16,0.085,0.05,1)          # iron -> rust
    tc=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"],nz.inputs["Vector"]); nt.links.new(tc.outputs["Object"],nz2.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"],cr.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0
    cr2=nt.nodes.new("ShaderNodeValToRGB"); cr2.color_ramp.elements[0].position=0.15; cr2.color_ramp.elements[1].position=0.9
    cr2.color_ramp.elements[0].color=(0.15,0.12,0.09,1); cr2.color_ramp.elements[1].color=(1,1,1,1)         # dirt in the grooves
    nt.links.new(ao.outputs["AO"],cr2.inputs[0]); nt.links.new(cr.outputs["Color"],mx.inputs[6]); nt.links.new(cr2.outputs["Color"],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.35; bp.inputs["Distance"].default_value=0.01; nt.links.new(nz2.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Metallic"].default_value=0.45; b.inputs["Roughness"].default_value=0.7; return m
def etext(s,loc,size,depth,m,rot=(0,0,0),bold=True):
    c=bpy.data.curves.new("t","FONT"); c.body=s[::-1]; c.font=bpy.data.fonts.load(FONT.replace("-he","-la") if os.environ.get("EN") else FONT); c.size=size; c.extrude=depth; c.align_x='CENTER'; c.align_y='CENTER'
    o=bpy.data.objects.new("t",c); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); return o
def studs(r,n_rings,th,M,r0=0.35,r1=0.86,stud=0.012,skip=None):
    for i in range(n_rings):
        rr=r*(r0+(r1-r0)*i/(n_rings-1)); n=max(6,int(2*math.pi*rr/(stud*4.2)))
        for k in range(n):
            a=2*math.pi*k/n+(i%2)*math.pi/n; x,y=rr*math.cos(a),rr*math.sin(a)
            if skip and skip(x,y): continue
            cyl((x,y,th/2+th*0.10),stud*r/0.3,th*0.22,M,seg=8)
def cover_w(r=0.3,txt="ביוב",city="עירית תל אביב"):
    """Israeli municipal lid (refs: Haifa/Jerusalem/Nazareth photos): concentric ring ridges, central emblem plate, arc city text, small BIYUV tab, dark iron"""
    th=r*0.17; M=ironW()
    cyl((0,0,0),r,th,M,seg=96)
    tor((0,0,th/2),r*0.96,th*0.12,M,seg=96,rs=8)
    for rr in (0.36,0.46,0.56,0.66,0.76,0.86):
        tor((0,0,th/2),r*rr,th*0.085,M,seg=96,rs=6)
    cyl((0,0,th/2+th*0.04),r*0.28,th*0.1,M,seg=64); tor((0,0,th/2+th*0.1),r*0.28,th*0.05,M,seg=64,rs=6)
    # emblem: simple tower + wall
    box("emb1",(0,0.0,th/2+th*0.16),(r*0.10,r*0.18,th*0.1),M,0.0); box("emb2",(0,-r*0.1,th/2+th*0.16),(r*0.26,r*0.06,th*0.1),M,0.0); sph((0,r*0.12,th/2+th*0.16),(r*0.06,r*0.06,th*0.05),M,12)
    # city name on the arc, reading right-to-left along the top
    chars=[c for c in city]; n=len(chars); dth=math.radians(10.5); th0=math.pi/2-(n-1)*dth/2
    for i,c in enumerate(chars):
        if c==" ": continue
        a_=th0+(n-1-i)*dth if False else (math.pi/2+(n-1)*dth/2)-i*dth
        # logical order: first char at the right (smaller angle), so go CCW as i grows
        a_=math.pi/2-(n-1)*dth/2+i*dth
        R_=r*0.915; etext(c,(R_*math.cos(a_),R_*math.sin(a_),th/2+0.001),r*0.115,th*0.10,M,rot=(0,0,a_-math.pi/2))
    # tab with the word BIYUV at the bottom
    box("tab",(0,-r*0.60,th/2+th*0.03),(r*0.40,r*0.15,th*0.08),M,0.0); etext(txt,(0,-r*0.60,th/2+th*0.08),r*0.13,th*0.08,M)
    # lifting slots
    for sx in (-1,1): box("slot",(sx*r*0.52,r*0.14,th/2),(r*0.10,r*0.03,th*0.12),pm("slotD",(0.003,0.003,0.003),0.9),0.0)
def cover_sqw(a=0.3,txt="ביוב",city="תל אביב"):
    th=a*0.17; M=ironW()
    box("sqc",(0,0,0),(a*2,a*2,th),M,th*0.15)
    box("sqr",(0,0,th/2),(a*1.86,a*1.86,th*0.12),M,th*0.05)
    for k in range(-5,6):
        for sx in (1,-1): box("sr",(0,k*a*0.16,th*0.6),(a*1.75,a*0.028,th*0.16),M,0.0,rot=(0,0,0)) if sx==1 else box("sr2",(k*a*0.16,0,th*0.6),(a*0.028,a*1.75,th*0.16),M,0.0)
    box("plq",(0,0,th*0.58),(a*1.2,a*0.6,th*0.18),M,0.0); etext(txt,(0,a*0.07,th*0.68),a*0.30,th*0.1,M); etext(city,(0,-a*0.17,th*0.68),a*0.13,th*0.1,M)
# ---------------- street
def tilemat(name="tilesW",c1=(0.52,0.50,0.46),c2=(0.45,0.43,0.40),scale=1.0,bw=0.4):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    br=nt.nodes.new("ShaderNodeTexBrick"); tc=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"],br.inputs["Vector"])
    br.inputs["Color1"].default_value=(*c1,1); br.inputs["Color2"].default_value=(*c2,1); br.inputs["Mortar"].default_value=(0.2,0.19,0.18,1)
    br.inputs["Scale"].default_value=1.0/bw; br.inputs["Mortar Size"].default_value=0.012; br.inputs["Brick Width"].default_value=1.0; br.inputs["Row Height"].default_value=1.0; br.inputs["Bias"].default_value=0.0
    br.offset=0.0
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=40; nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=0.5
    nt.links.new(br.outputs["Color"],mx.inputs[6]); nt.links.new(nz.outputs["Color"],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.9
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.4; bp.inputs["Distance"].default_value=0.01; nt.links.new(br.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
def road(xw=60,y0=-6.0,y1=3.0):
    A=imgtex("asphL","asphalt_04",2.4,0.85,0.9)
    box("road",((0),(y0+y1)/2,-0.05),(xw,y1-y0,0.1),A,0.0)
    rr=random.Random(4)
    for i in range(14):                       # patched asphalt
        w=rr.uniform(0.5,1.8); d=rr.uniform(0.3,0.9); tone=rr.uniform(0.2,0.26)
        box("patch",(rr.uniform(-8,8),rr.uniform(y0+0.4,y1-0.4),0.002),(w,d,0.004),pm("patchM",(tone,tone*0.97,tone*0.93),0.85,bumps=(('noise',500,0.4,None),)),0.0,rot=(0,0,rr.uniform(-0.1,0.1)))
    for i in range(30): box('crk',(rr.uniform(-8,8),rr.uniform(y0+0.3,y1-0.3),0.004),(rr.uniform(0.4,2.2),0.012,0.004),pm('crkM',(0.015,0.015,0.015),0.6),0.0,rot=(0,0,rr.uniform(-0.6,0.6)))
def road_extra(sw_y,xs=0.0):
    W=pm("laneW",(0.75,0.74,0.7),0.85,bumps=(('noise',500,0.5,None),))
    for i in range(10): box("dash",(xs-14+i*3.4,-7.4,0.004),(1.6,0.12,0.004),W,0.0)
    for i in range(3):
        bx=xs-8+i*7.5; box("drainF",(bx,sw_y-0.45,0.006),(0.7,0.32,0.012),MET("drainM",(0.07,0.07,0.07),0.5),0.0)
        for g in range(8): box("drainB",(bx-0.3+g*0.085,sw_y-0.45,0.014),(0.03,0.28,0.014),pm("drainI",(0.01,0.01,0.01),0.6),0.0)
    for i in range(6): box("tire",(xs-6+i*2.2,-5.8+(i%2)*0.9,0.005),(1.6,0.14,0.004),pm("tireM",(0.03,0.03,0.03),0.9),0.0,rot=(0,0,0.04*(i%3-1)))
def sidewalk(y_curb,w=4.0,xw=60):
    box("curb",(0,y_curb,0.07),(xw,0.22,0.16),pm("curbM",(0.62,0.60,0.56),0.85,bumps=(('noise',200,0.3,None),)),0.01)
    box("curbP",(0,y_curb-0.12,0.09),(xw,0.03,0.12),pm("curbRed",(0.55,0.08,0.06),0.8),0.0) if False else None
    box("walk",(0,y_curb+0.11+w/2,0.05),(xw,w,0.1),imgtex("walkL","brick_pavement_03",1.2,0.8,0.8),0.0)
WIN=lambda: pm("winG",(0.02,0.035,0.05),0.12,spec=0.9)
def facade(x,y,w,floors,fh=3.0,col=(0.82,0.76,0.64),bay=3.3,seed=1,shops=True):
    """front of an Israeli apartment block facing -y; x,y = centre of the front face on the ground"""
    rr=random.Random(seed); H=floors*fh; d=8.0
    PL=imgtex("plastL","clay_plaster",3.0,0.9,0.7,2.4)
    box("blk",(x,y+d/2,H/2),(w,d,H),PL,0.0)
    FR=pm("frameW",(0.85,0.85,0.83),0.6); SH=pm("shutT",(0.62,0.50,0.30),0.7,bumps=(('noise',900,0.3,None),)); CONC=pm("balc",(0.70,0.68,0.64),0.9)
    n=int(w//bay)
    for f in range(floors):
        z=f*fh
        for i in range(n):
            cx=x-w/2+bay*(i+0.5)
            if f==0 and shops:
                if i%2==0: box("shopw",(cx,y-0.01,1.4),(bay*0.8,0.04,2.0),WIN(),0.0); box("shutB",(cx,y-0.04,2.9),(bay*0.8,0.08,0.24),SH,0.0)
                else: box("door",(cx,y-0.01,1.1),(1.1,0.06,2.2),pm("doorM",(0.3,0.32,0.34),0.5),0.0)
                continue
            box("win",(cx,y-0.01,z+1.65),(1.5,0.05,1.3),WIN(),0.0); box("wfr",(cx,y-0.015,z+1.65),(1.66,0.03,1.46),FR,0.0); box("wmull",(cx,y-0.05,z+1.65),(0.05,0.03,1.3),FR,0.0); box("wlint",(cx,y-0.06,z+2.35),(1.8,0.12,0.1),CONC,0.0)
            box("wsill",(cx,y-0.08,z+0.95),(1.7,0.16,0.07),FR,0.0)
            sh=rr.random()
            if sh<0.5: box("shut",(cx,y-0.05,z+1.65+rr.uniform(0.15,0.65)),(1.5,0.06,rr.uniform(0.2,0.7)),SH,0.0)         # tris half raised
            if i%2==0:
                box("balc",(cx+bay*0.0,y-0.55,z+0.06),(bay*0.9,1.1,0.12),CONC,0.0); box("rail",(cx,y-1.08,z+0.62),(bay*0.9,0.04,1.0),pm("railM",(0.25,0.25,0.27),0.5),0.0)
                if rr.random()<0.5: box("laundry",(cx+0.2,y-0.9,z+1.0),(0.7,0.02,0.5),pm("clothM",(0.8,0.3,0.25),0.9),0.0)
            if rr.random()<0.25:
                box("ac",(cx+0.9,y-0.3,z+0.5),(0.8,0.35,0.5),pm("acM",(0.85,0.85,0.84),0.6),0.02)
                for g in range(5): box("acg",(cx+0.9,y-0.485,z+0.4+g*0.07),(0.7,0.01,0.025),pm("acG",(0.3,0.3,0.3),0.7),0.0)
            box("tris",(cx,y-0.09,z+2.5),(1.6,0.14,0.16),pm("trisB",(0.7,0.68,0.62),0.85),0.01)
    box("roofB",(x,y+d/2,H+0.15),(w+0.1,d+0.1,0.3),CONC,0.0); box("cornice",(x,y-0.15,H),(w+0.3,0.4,0.2),CONC,0.0)
    for f_ in range(1,floors): box("band",(x,y-0.04,f_*fh+0.05),(w,0.1,0.12),CONC,0.0)
    box("plinth",(x,y-0.04,0.3),(w,0.1,0.6),pm("plinthM",(0.35,0.33,0.3),0.9,bumps=(('noise',200,0.5,None),)),0.0)
    AW=[pm("awnR",(0.65,0.08,0.06),0.8),pm("awnG",(0.07,0.35,0.18),0.8),pm("awnB",(0.08,0.2,0.5),0.8)]; names=[q[::-1] for q in ("FALAFEL","GROCERY","CAFE","KIOSK","BAKERY","FLOWERS")] if os.environ.get("EN") else ["פלאפל","מכולת","קפה","פיצוציה","מאפיה","פרחים"]
    if shops:
        for i in range(0,n,2):
            cx=x-w/2+bay*(i+0.5); box("awn",(cx,y-0.55,2.55),(bay*0.8,1.1,0.05),AW[(i//2+seed)%3],0.0,rot=(math.radians(14),0,0))
            for st in range(5): box("awnS",(cx-bay*0.32+st*bay*0.16,y-0.56,2.56),(bay*0.07,1.1,0.052),pm("awnW",(0.9,0.9,0.88),0.8),0.0,rot=(math.radians(14),0,0))
            box("signB",(cx,y-0.03,3.25),(bay*0.7,0.05,0.42),pm("signBd",(0.9,0.88,0.8),0.6),0.0); etext(names[(i//2+seed)%6],(cx,y-0.07,3.25),0.3,0.01,pm("signT",(0.05,0.05,0.07),0.5),rot=(math.radians(90),0,0))
    for px in (x-w/2+0.15,x+w/2-0.15): cyl((px,y-0.1,H/2),0.045,H,pm("pipeM",(0.5,0.5,0.5),0.5),seg=10)
    box("meter",(x-w/2+2.5,y-0.07,1.4),(0.5,0.12,0.7),pm("meterM",(0.42,0.44,0.46),0.5),0.01); box("gutterStain",(x,y-0.005,0.9),(w,0.01,1.6),pm("stainM",(0.35,0.28,0.2),0.95),0.0)
    for k in range(2):                         # solar boiler: tank + panel
        bx=x-w/2+3+k*4.0
        cyl((bx,y+3,H+0.7),0.28,1.2,pm("tankSW",(0.85,0.86,0.88),0.4),rot=(0,math.radians(90),0),seg=24); box("panel",(bx,y+3.9,H+0.5),(1.2,1.4,0.06),pm("panelB",(0.05,0.09,0.18),0.2),0.0,rot=(math.radians(-25),0,0))
_RC={"objs":None}
def _rc_load():
    if _RC["objs"] is not None: return _RC["objs"]
    import os
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","library","assets","street","blend","realcar.blend")
    before=set(bpy.data.objects)
    with bpy.data.libraries.load(p,link=False) as (df,dt):
        dt.objects=list(df.objects)
    objs=[o for o in dt.objects if o is not None]
    keep=[]
    for o in objs:
        if o.type=='FONT' or o.name.startswith(("plate","txt","caliper")): bpy.data.objects.remove(o,do_unlink=True); continue
        keep.append(o)
    _RC["objs"]=keep
    return keep
def pcar_real(x,y,rz=0.0,col=(0.55,0.6,0.65),s=1.0):
    """the umbrella-video sedan (library/assets/street/blend/realcar.blend), repainted: copies share meshes"""
    src=_rc_load()
    em=bpy.data.objects.new("carRoot",None); bpy.context.scene.collection.objects.link(em)
    em.location=(x,y,0.0); em.rotation_euler=(0,0,rz); em.scale=(s,s,s)
    pm_=bpy.data.materials["carpaint"].copy(); pm_.name="carpaint_%d"%len(bpy.data.materials)
    nt=pm_.node_tree
    for n in nt.nodes:
        if n.type=='VALTORGB':
            n.color_ramp.elements[0].color=(*col,1); n.color_ramp.elements[1].color=tuple(min(1,c*1.5+0.02) for c in col)+(1,)
    for o in src:
        c=o.copy(); bpy.context.scene.collection.objects.link(c)
        c.parent=em; c.matrix_parent_inverse=em.matrix_world.inverted()
        if c.type=='MESH':
            for i,sl in enumerate(c.material_slots):
                if sl.material and sl.material.name=="carpaint": sl.link="OBJECT"; sl.material=pm_
    MB=pm("mirB",(0.01,0.01,0.012),0.3,spec=0.8)
    for sy in (-1,1):
        arm=box("mirArm",(0,0,0),(0.10,0.05,0.03),pm_,0.01); arm.parent=em; arm.location=(0.62,sy*0.95,0.99)
        hs=box("mirHs",(0,0,0),(0.12,0.05,0.11),pm_,0.03); hs.parent=em; hs.location=(0.58,sy*1.03,1.0)
        gl=box("mirGl",(0,0,0),(0.01,0.04,0.09),MB,0.0); gl.parent=em; gl.location=(0.515,sy*1.03,1.0)
    bpy.context.view_layer.update()
    return em

def pcar(x,y,rz=0.0,col=(0.55,0.6,0.65),s=1.0,kind=0):
    if not os.environ.get("OLDCAR"): return pcar_real(x,y,rz,col,s)
    car_detail(x,y,rz,s,col)
    """hatchback-ish car: tapered cabin, wheel arches, mirrors, lamps, plates, door lines"""
    col=tuple(c*0.55 for c in col); P=pm("carP%d_%d"%(int(col[0]*100),int(col[2]*100)),col,0.16,spec=1.0,bumps=(('noise',900,0.05,None),)); G=pm("carG",(0.015,0.02,0.03),0.08,spec=1.0)
    BK=pm("carBk",(0.012,0.012,0.012),0.6); CH=MET("carCh",(0.7,0.7,0.72),0.25)
    c,sn=math.cos(rz),math.sin(rz)
    def at(dx,dy,dz): return (x+(dx*c-dy*sn)*s,y+(dx*sn+dy*c)*s,dz*s)
    B=lambda n,l,sz,m,bw=0.0,r=(0,0,0): box(n,at(*l),(sz[0]*s,sz[1]*s,sz[2]*s),m,bw*s,rot=(r[0],r[1],r[2]+rz))
    B("floor",(0,0,0.38),(4.1,1.7,0.3),P,0.08); B("lower",(0,0,0.62),(4.25,1.8,0.38),P,0.14)
    B("hood",(1.35,0,0.82),(1.3,1.66,0.12),P,0.07,(0,math.radians(-3),0)); B("trunk",(-1.5,0,0.84),(1.0,1.66,0.12),P,0.07,(0,math.radians(3),0))
    B("cabin",(-0.2,0,1.12),(2.0,1.52,0.52),P,0.2); B("roof",(-0.25,0,1.38),(1.5,1.4,0.06),P,0.03)
    B("wsF",(0.75,0,1.14),(0.04,1.4,0.44),G,0.02,(0,math.radians(-28),0)); B("wsR",(-1.17,0,1.14),(0.04,1.4,0.42),G,0.02,(0,math.radians(26),0))
    for sy in (-1,1):
        B("sideG",(-0.2,sy*0.77,1.16),(1.7,0.03,0.3),G,0.03); [B("pillar",(px,sy*0.78,1.16),(0.07,0.05,0.34),P) for px in (-1.0,-0.2,0.6)]
        B("doorL",(0.35,sy*0.9,0.7),(0.012,0.012,0.34),BK); B("doorL2",(-0.5,sy*0.9,0.7),(0.012,0.012,0.34),BK)
        B("mirror",(0.62,sy*0.93,1.0),(0.14,0.12,0.09),P,0.03)
        B("hl",(2.1,sy*0.62,0.7),(0.06,0.3,0.12),emat("hlE",(1,0.95,0.8),5.0)); B("tl",(-2.12,sy*0.65,0.72),(0.05,0.3,0.1),emat("tlE",(1.0,0.05,0.03),4.0))
    B("grille",(2.12,0,0.58),(0.04,0.7,0.14),BK); B("bumpF",(2.1,0,0.42),(0.16,1.76,0.2),BK,0.05); B("bumpR",(-2.1,0,0.42),(0.16,1.76,0.2),BK,0.05)
    B("plateF",(2.16,0,0.42),(0.02,0.5,0.12),pm("plate",(0.95,0.85,0.1),0.4)); B("plateR",(-2.16,0,0.5),(0.02,0.5,0.12),pm("plate",(0.95,0.85,0.1),0.4))
    for dx in (-1.35,1.35):
        for dy in (-0.84,0.84):
            p=at(dx,dy,0.31); r90=math.radians(90)
            cyl(at(dx,dy*1.04,0.33),0.34*s,0.02*s,BK,rot=(math.radians(90),0,rz),seg=24)
            tor(p,0.25*s,0.08*s,pm("tireC",(0.012,0.012,0.013),0.85),rot=(r90,0,rz),seg=32,rs=10)
            o=cyl(p,0.2*s,0.12*s,CH,rot=(r90,0,rz),seg=24)
            for q in o.data.polygons: q.use_smooth=False
            for a_ in range(5):
                ang=a_*2*math.pi/5; cyl((p[0]+(0.0)*s,p[1]+(0.065*s if dy>0 else -0.065*s),p[2]),0.03*s,0.01*s,BK,rot=(r90,0,rz),seg=6)
def car_detail(x,y,rz,s,col):
    """handles, wipers, antenna, roof rails, Israeli plates with digits, light clusters, grille bars, hubcaps spokes"""
    BK=pm("carBk",(0.012,0.012,0.012),0.6); CH=MET("carCh",(0.7,0.7,0.72),0.25); c,sn=math.cos(rz),math.sin(rz)
    at=lambda dx,dy,dz:(x+(dx*c-dy*sn)*s,y+(dx*sn+dy*c)*s,dz*s)
    B=lambda n,l,sz,m,bw=0.0,r=(0,0,0): box(n,at(*l),(sz[0]*s,sz[1]*s,sz[2]*s),m,bw*s,rot=(r[0],r[1],r[2]+rz))
    for sy in (-1,1):
        for dx in (0.3,-0.55): B("handle",(dx,sy*0.915,0.78),(0.14,0.012,0.025),CH,0.01)
        B("rail",(-0.25,sy*0.62,1.42),(1.3,0.03,0.03),BK,0.01)
        B("wheelstrip",(0,sy*0.91,0.5),(3.2,0.01,0.03),BK)
        B("tlC",(-2.12,sy*0.66,0.72),(0.04,0.32,0.13),pm("tlD",(0.5,0.02,0.02),0.2,spec=1.0),0.01); B("fog",(2.12,sy*0.7,0.5),(0.03,0.08,0.05),emat("fogE",(1,0.9,0.6),2.0))
    MUD=pm("carMud",(0.14,0.11,0.08),0.95,bumps=(('noise',200,0.6,None),))
    for sy in (-1,1): B("mud",(0,sy*0.912,0.46),(3.9,0.008,0.14),MUD); B("hlR",(2.13,sy*0.62,0.7),(0.02,0.30,0.14),pm("hlRing",(0.6,0.62,0.65),0.2,spec=1.0),0.01)
    for dx in (-1.35,1.35):
        for dy in (-0.93,0.93):
            for a_ in range(5): B("spoke",(dx,dy,0.31),(0.02,0.012,0.17),CH,0.0,(a_*math.radians(72),0,0))
    for i in range(4): B("gbar",(2.125,0,0.52+i*0.035),(0.012,0.62,0.012),CH)
    B("wiper",(0.72,0.25,1.0),(0.03,0.5,0.01),BK,0.0,(0,math.radians(-28),math.radians(14))); B("ant",(-0.95,0.5,1.55),(0.012,0.012,0.35),BK)
    B("stripeH",(0.1,0,0.945),(2.2,1.62,0.004),pm("carS",tuple(min(1,v*1.25) for v in col),0.2,spec=1.0))
    PLT=pm("plateY",(0.95,0.8,0.05),0.35)
    for nx,xx in (("F",2.175),("R",-2.175)):
        B("pl"+nx,(xx,0,0.43 if nx=="F" else 0.5),(0.012,0.52,0.12),PLT,0.004)
        etext("12-345-67",at(xx+(0.012 if nx=="F" else -0.012),0,0.43 if nx=="F" else 0.5),0.085*s,0.004,BK,rot=(math.radians(90),0,rz+(math.radians(90) if nx=="F" else math.radians(-90))))
def pole_sign(x,y,col=(0.1,0.25,0.65)):
    cyl((x,y,1.6),0.035,3.2,pm("poleM",(0.45,0.45,0.47),0.5),seg=12)
    cyl((x,y-0.06,2.9),0.28,0.02,pm("signB",col,0.4),rot=(math.radians(90),0,0),seg=40); cyl((x,y-0.07,2.9),0.22,0.02,pm("signW",(0.9,0.9,0.9),0.4),rot=(math.radians(90),0,0),seg=40)
    cyl((x,y-0.08,2.9),0.17,0.02,pm("signB",col,0.4),rot=(math.radians(90),0,0),seg=40)
def tree_f(x,y,h=5.0,seed=1):
    """broadleaf street tree: flared trunk, 5 limbs, ~140 leaf clusters in 4 greens, small twigs"""
    rr=random.Random(seed); B_=pm("barkT",(0.17,0.13,0.09),0.95,bumps=(('noise',300,0.7,None),('noise',60,0.5,None)))
    cyl((x,y,h*0.22),0.15,h*0.44,B_,seg=12); cyl((x,y,0.12),0.24,0.24,B_,seg=12)
    for q in range(5):
        a_=q*2*math.pi/5+rr.uniform(-0.3,0.3); L=rr.uniform(1.1,1.7); tilt=math.radians(rr.uniform(28,45))
        zc=h*0.46+rr.uniform(0,0.4)
        cyl((x+0.5*L*math.sin(tilt)*math.cos(a_),y+0.5*L*math.sin(tilt)*math.sin(a_),zc+0.5*L*math.cos(tilt)),0.06,L,B_,rot=(math.sin(a_)*tilt*-1,math.cos(a_)*tilt,0),seg=8)
    G=[pm("leafF%d"%i_,c,0.75,bumps=(('noise',35,0.8,None),('noise',300,0.5,None))) for i_,c in enumerate(((0.045,0.15,0.035),(0.07,0.20,0.045),(0.035,0.11,0.03),(0.11,0.24,0.05),(0.16,0.28,0.05),(0.06,0.17,0.07)))]
    for i in range(260):
        a=rr.uniform(0,6.28); rad=rr.uniform(0,1.9)**0.85; z=h*0.74+rr.uniform(-1.0,1.7)*(1-rad/2.6)
        sph((x+rad*math.cos(a),y+rad*math.sin(a)*0.85,z),(rr.uniform(0.13,0.30),rr.uniform(0.13,0.30),rr.uniform(0.11,0.24)),G[i%6],8)
def palm(x,y,h=6.0,seed=1):
    """date palm: ringed trunk + 14 arching fronds"""
    rr=random.Random(seed); T=pm("palmT",(0.34,0.27,0.19),0.9,bumps=(('noise',60,0.8,None),)); F=pm("frondG",(0.09,0.24,0.06),0.7,bumps=(('noise',80,0.4,None),))
    for i in range(int(h/0.22)): cyl((x,y,0.11+i*0.22),0.15-0.0015*i,0.2,T,seg=10); tor((x,y,0.2+i*0.22),0.152,0.02,T,seg=10,rs=5)
    for i in range(14):
        a_=i*2*math.pi/14+rr.uniform(-0.15,0.15); L=rr.uniform(2.0,2.6)
        for j in range(6):
            t=(j+0.5)/6; px=x+math.cos(a_)*L*t*0.9; py=y+math.sin(a_)*L*t*0.9; pz=h+0.1+L*0.45*math.sin(t*2.2)-L*0.35*t*t
            box("frond",(px,py,pz),(L/6*1.05,0.14*(1-0.4*t),0.02),F,0.0,rot=(0,math.radians(-18+40*t),a_))
def bin_(x,y,col=(0.1,0.35,0.15),s=1.0):
    M=pm("binM%d"%int(col[1]*100),col,0.5); cyl((x,y,0.5*s),0.27*s,1.0*s,M,seg=24); cyl((x,y,1.03*s),0.29*s,0.06*s,M,seg=24)
    for sx in (-1,1): cyl((x+sx*0.3*s,y-0.1,0.18*s),0.08*s,0.05*s,pm("binW",(0.02,0.02,0.02),0.8),rot=(0,math.radians(90),0),seg=12)
def bollard(x,y):
    M=pm("bolM",(0.55,0.55,0.55),0.6,bumps=(('noise',300,0.3,None),)); cyl((x,y,0.45),0.07,0.9,M,seg=16); sph((x,y,0.9),(0.07,0.07,0.07),M,12)
def lamp(x,y):
    M=MET("lampM",(0.3,0.32,0.34),0.5); cyl((x,y,2.6),0.05,5.2,M,seg=10); box("arm",(x,y-0.6,5.15),(0.08,1.4,0.07),M,0.0); box("lh",(x,y-1.2,5.1),(0.3,0.6,0.1),M,0.04)
def bicycle(x,y,rz=0.0):
    c,sn=math.cos(rz),math.sin(rz); M=pm("bikeM",(0.05,0.05,0.06),0.5); T=pm("bikeT",(0.01,0.01,0.01),0.8)
    for dx in (-0.55,0.55): tor((x+dx*c,y+dx*sn,0.33),0.32,0.025,T,rot=(math.radians(90),0,rz),seg=36,rs=8); tor((x+dx*c,y+dx*sn,0.33),0.28,0.006,MET("spoke",(0.7,0.7,0.7),0.3),rot=(math.radians(90),0,rz),seg=36,rs=4)
    box("fr",(x,y,0.6),(1.0,0.03,0.03),M,0.0,rot=(0,math.radians(-8),rz)); box("fr2",(x+0.2*c,y+0.2*sn,0.5),(0.03,0.03,0.5),M,0.0,rot=(0,0,rz)); box("bar",(x+0.5*c,y+0.5*sn,0.95),(0.03,0.5,0.03),M,0.0,rot=(0,0,rz)); box("seat",(x-0.2*c,y-0.2*sn,0.92),(0.2,0.08,0.04),T,0.01,rot=(0,0,rz))
def street_bg(xs=0.0,sw_y=2.6,with_cars=True):
    road(80,-9.0,sw_y-0.1); sidewalk(sw_y,4.0,80); road_extra(sw_y,xs)
    # painted curb + yellow line, crossing stripes
    box("paintC",(0,sw_y-0.12,0.15),(80,0.01,0.1),pm("paintR",(0.7,0.08,0.06),0.6),0.0)
    for i in range(7): box("zebra",(xs-6+i*0.9,-3.2,0.003),(0.5,3.0,0.004),pm("zebraW",(0.8,0.8,0.78),0.8,bumps=(('noise',500,0.4,None),)),0.0)
    facade(xs-6,sw_y+5.2,22,5,seed=3); facade(xs+14,sw_y+5.2,18,5,col=(0.88,0.84,0.76),seed=5); facade(xs-26,sw_y+5.2,20,4,col=(0.78,0.7,0.58),seed=7)
    tree_f(xs-2.5,sw_y+1.2,5.5,2); tree_f(xs+7,sw_y+1.2,5.0,3); palm(xs-12,sw_y+1.2,6.0,4); palm(xs+12,sw_y+1.2,6.5,5); pole_sign(xs+3.2,sw_y+0.6); asset('street_lamp_02',(xs+5.0,sw_y+0.35,0),5.2,math.pi)
    asset('metal_trash_can',(xs+4.1,sw_y+0.8,0),0.95); asset('metal_trash_can',(xs+4.7,sw_y+0.8,0),0.95); asset('fire_hydrant',(xs+2.0,sw_y+0.45,0),0.85); asset('painted_wooden_bench',(xs-2.0,sw_y+3.4,0),0.9,math.pi); asset('shrub_03',(xs-0.3,sw_y+3.2,0),0.9); asset('shrub_01',(xs+6.4,sw_y+3.2,0),1.0); asset('concrete_road_barrier',(xs-9.0,-1.5,0),0.8,0.1); bicycle(xs-4,sw_y+1.7,0.3)
    if with_cars: pcar(xs-5.5,sw_y-1.35,0.0,(0.72,0.72,0.74)); pcar(xs+1.0,sw_y-1.35,0.0,(0.12,0.2,0.4)); pcar(xs+8.5,sw_y-1.35,0.0,(0.6,0.12,0.1))
def lite4():
    S2=light('SUN',(0,0,10),6.5,(1.0,0.66,0.36)); S2.rotation_euler=(math.radians(38),0,math.radians(-48))
def worldW(hdr=None,rot=0.0,es=1.0):
    hdr=hdr or os.environ.get("HDRI","aarfontein_dusk")
    p=os.path.join(MD,"..","library","assets","street","hdri",hdr+"_1k.hdr")
    if not os.path.exists(p): return wenv((0.32,0.52,0.92),(1.0,0.80,0.58),(0.25,0.22,0.2),1.15)
    w=S.world; w.use_nodes=True; nt=w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,rot)
    ev=nt.nodes.new("ShaderNodeTexEnvironment"); ev.image=bpy.data.images.load(p,check_existing=True)
    bg=nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value=es; out=nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"],mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"],ev.inputs["Vector"]); nt.links.new(ev.outputs["Color"],bg.inputs["Color"]); nt.links.new(bg.outputs["Background"],out.inputs["Surface"])

# ---------------- library assets (Poly Haven CC0, fetched on the runner into library/assets/street)
LIBA=os.path.join(MD,"..","library","assets","street")
def imgtex(name,tex,scale=2.0,rough=0.9,bump=0.6,gain=1.0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/scale,1/scale,1/scale)
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"])
    d=nt.nodes.new("ShaderNodeTexImage"); d.image=bpy.data.images.load(os.path.join(LIBA,"textures",tex,"Diffuse.jpg"),check_existing=True); d.projection='BOX'; d.projection_blend=0.2
    n=nt.nodes.new("ShaderNodeTexImage"); n.image=bpy.data.images.load(os.path.join(LIBA,"textures",tex,"nor_gl.jpg"),check_existing=True); n.image.colorspace_settings.name='Non-Color'; n.projection='BOX'
    for t in (d,n): nt.links.new(mp.outputs["Vector"],t.inputs["Vector"])
    nm=nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value=bump; nt.links.new(n.outputs["Color"],nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"],b.inputs["Normal"])
    if gain!=1.0:
        hv=nt.nodes.new('ShaderNodeHueSaturation'); hv.inputs['Value'].default_value=gain; nt.links.new(d.outputs['Color'],hv.inputs['Color']); nt.links.new(hv.outputs['Color'],b.inputs['Base Color'])
    else: nt.links.new(d.outputs['Color'],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; return m
def asset(name,loc,height,yaw=0.0,model=None):
    """import a library glTF, scale so its height = `height` m, stand it on z=loc.z"""
    import glob
    path=glob.glob(os.path.join(LIBA,"models",model or name,"*.gltf"))[0]
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new=[o for o in bpy.data.objects if o not in before]
    roots=[o for o in new if o.parent is None]
    pts=[o.matrix_world@Vector(c) for o in new if o.type=='MESH' for c in o.bound_box]
    z0=min(p.z for p in pts); z1=max(p.z for p in pts); cx=(min(p.x for p in pts)+max(p.x for p in pts))/2; cy=(min(p.y for p in pts)+max(p.y for p in pts))/2
    sc=height/max(1e-6,z1-z0); piv=bpy.data.objects.new("pv_"+name,None); S.collection.objects.link(piv)
    for r in roots: r.parent=piv
    piv.scale=(sc,sc,sc); piv.rotation_euler=(0,0,yaw); piv.location=(loc[0]-cx*sc,loc[1]-cy*sc,loc[2]-z0*sc)
    for o in new:
        o.hide_render=False
    return piv

def frame_sq(x,y,r):
    """square cast frame (Israeli style) with diagonal hatching in the corners; the round lid sits inside"""
    th=0.045; s=r*1.34; M=ironW("ironF",(0.05,0.047,0.044))
    box("fr_pl",(x,y,th/2),(2*s,2*s,th),M,0.004)
    for sx in (-1,1):
        for sy in (-1,1):
            for i in range(5):
                d=(i-2)*r*0.17; L=r*0.5-abs(d)*0.5
                box("hat",(x+sx*(s-r*0.36)+sx*d*0.0,y+sy*(s-r*0.36)+d*sy*0.0,th),(0.012,L,0.012),M,0.0,rot=(0,0,math.radians(45*sx*sy)+0)) if False else None
            for i in range(4):
                o=(i-1.5)*r*0.14
                box("hat",(x+sx*(s-r*0.30)+o*sx,y+sy*(s-r*0.30)-o*sy,th+0.004),(0.022,r*0.42,0.012),M,0.0,rot=(0,0,math.radians(-45)*sx*sy))
