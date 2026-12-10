# Five monkeys and the ladder: a diorama room on the signature giant table. SCN picks the scene, CT (0..1) its time.
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, noise
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
exec(_o.split("# ============================ materials ============================")[0])
for _n in ("simple","wood_mat","smooth","post"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0).replace("p*0.42","p*0.72"))
_s=open(os.path.join(here,'..','sew','sfilm.py')).read()
for _n in ("rope_mat","cyl"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_s,re.S|re.M).group(0))
T=CT
exec(open(os.path.join(here,"..","common","stage.py")).read())
K=3.2; SLAB=0.3; OFF=Vector((0.0,5.0,SLAB*K+0.02))
def Wp(p): return Vector(p)*K+OFF
def cam(p,t,lens=35,fstop=5.6): camera(Wp(p),Wp(t),lens=lens,fstop=fstop)
before=set(bpy.data.objects)
R=random.Random(3)
# ---------------- materials ----------------
WOOD=wood_mat("wood"); WOODD=wood_mat("woodd",(0.05,0.02,0.01),(0.16,0.07,0.03),(0.30,0.15,0.07)); PLY=wood_mat("ply",(0.22,0.12,0.05),(0.5,0.3,0.14),(0.7,0.48,0.25))
WALL=simple("wall",(0.115,0.035,0.03),0.75,0.9,9.0); WALL2=simple("wall2",(0.045,0.02,0.02),0.5,0.5,30.0,coat=0.3)
TILES=[simple("tile%d"%i,c,0.35,0.5,40.0,coat=0.25) for i,c in enumerate(((0.07,0.055,0.05),(0.095,0.07,0.06),(0.055,0.045,0.045)))]
GROUT=simple("grout",(0.02,0.018,0.016),0.9,0.5,200)
STEEL=simple("steel",(0.6,0.61,0.63),0.28,0.3,300,metal=1.0); IRON=simple("iron",(0.05,0.05,0.055),0.45,0.6,200,metal=0.9)
BRASS=simple("brass",(0.85,0.6,0.2),0.22,0.25,260,metal=1.0)
REDP=simple("redp",(0.62,0.04,0.03),0.3,0.3,60,coat=0.6); REDD=simple("redd",(0.30,0.02,0.02),0.5,0.5,90)
HOSE=rope_mat("hose",(0.50,0.34,0.16)); ROPE=rope_mat("rope",(0.45,0.33,0.18))
PAPER=simple("paper",(0.75,0.72,0.62),0.7,0.2,200); INK=simple("ink",(0.03,0.03,0.05),0.6,0.0)
EYE=simple("eye",(0.004,0.004,0.006),0.03,0.0,coat=1.0); NOSE=simple("nose",(0.03,0.012,0.01),0.35,0.3,300)
WATERM=simple("waterm",(0.8,0.93,1.0),0.02,0.0,trans=1.0,ior=1.33)
NIGHT=simple("night",(0.01,0.02,0.08),0.4,0.0,emit=(0.03,0.07,0.30),es=1.2); MOON=simple("moon",(1,1,0.9),0.5,0.0,emit=(1.0,0.95,0.8),es=6.0)
BULB=simple("bulb",(1,0.9,0.6),0.3,0.0,emit=(1.0,0.78,0.42),es=40.0)
def banana_mat():
    m,nt,b=NM("banana"); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    sp=N(nt,"ShaderNodeTexVoronoi",Scale=70.0); L(nt,tc.outputs["Object"],sp.inputs["Vector"])
    spk=N(nt,"ShaderNodeMapRange"); spk.inputs["From Min"].default_value=0.0; spk.inputs["From Max"].default_value=0.10; spk.inputs["To Min"].default_value=1.0; spk.inputs["To Max"].default_value=0.0; spk.clamp=True; L(nt,sp.outputs["Distance"],spk.inputs["Value"])
    cr=ramp(nt,[(0.2,(0.80,0.50,0.02)),(0.5,(1.0,0.70,0.04)),(0.8,(1.0,0.84,0.12))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,math_(nt,'MULTIPLY',spk.outputs["Result"],vb=0.55),mx.inputs[0]); L(nt,cr.outputs["Color"],mx.inputs[6]); mx.inputs[7].default_value=(0.30,0.14,0.02,1); L(nt,mx.outputs[2],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.01); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.38; b.inputs["Coat Weight"].default_value=0.25; b.inputs["Subsurface Weight"].default_value=0.15; b.inputs["Subsurface Radius"].default_value=(0.05,0.04,0.01); return m
BAN=banana_mat(); STEM=simple("stem",(0.10,0.13,0.02),0.6,0.6,120)
def felt(name,col): return simple(name,col,0.95,0.9,420.0)
def fur_mat(name,col):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    h=nt.nodes.new("ShaderNodeBsdfHairPrincipled"); h.parametrization='COLOR'; h.inputs["Color"].default_value=(*col,1); h.inputs["Roughness"].default_value=0.45; h.inputs["Radial Roughness"].default_value=0.6
    for _k,_v in (("Random Color",0.25),("Random Roughness",0.3)):
        if _k in h.inputs: h.inputs[_k].default_value=_v
    nt.links.new(h.outputs[0],nt.nodes["Material Output"].inputs["Surface"]); return m
# ---------------- bmesh helpers ----------------
def bm_sphere(bm,c,r,u=28,v=16,M=None):
    mt=Matrix.Translation(c)@Matrix.Diagonal((r[0],r[1],r[2],1.0))
    if M is not None: mt=M@mt
    bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=1.0,matrix=mt)
def bez(a,m,b,n=12):
    a,m,b=Vector(a),Vector(m),Vector(b); c=2*m-(a+b)/2
    return [(1-t)**2*a+2*(1-t)*t*c+t*t*b for t in [i/n for i in range(n+1)]]
def bm_tube(bm,pts,rad,seg=12):
    """swept tube with rounded ends; rad is a number or a function of u in 0..1"""
    rf=rad if callable(rad) else (lambda u:rad); rings=[]; n=len(pts); up=Vector((0.31,0.22,0.92)).normalized()
    for i,p in enumerate(pts):
        d=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized(); x=d.cross(up).normalized(); y=d.cross(x).normalized(); r=rf(i/(n-1))
        rings.append([bm.verts.new(p+(x*math.cos(a)+y*math.sin(a))*r) for a in [2*math.pi*k/seg for k in range(seg)]])
    for A,B in zip(rings,rings[1:]):
        for k in range(seg): bm.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k]))
    bm_sphere(bm,pts[0],(rf(0)*1.02,)*3,12,8); bm_sphere(bm,pts[-1],(rf(1)*1.02,)*3,12,8)
def bm_obj(bm,name,m,parent=None,sub=0):
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if sub: s=o.modifiers.new("s","SUBSURF"); s.levels=sub; s.render_levels=sub
    if parent: o.parent=parent
    return o
def ell(name,c,r,m,parent=None,M=None,u=28,v=16):
    bm=bmesh.new(); bm_sphere(bm,c,r,u,v,M); return bm_obj(bm,name,m,parent)
def tubeo(name,pts,rad,m,parent=None,seg=12):
    bm=bmesh.new(); bm_tube(bm,[Vector(p) for p in pts],rad,seg); return bm_obj(bm,name,m,parent)
# ---------------- plush monkey ----------------
FURC=[(0.20,0.085,0.03),(0.26,0.12,0.045),(0.15,0.06,0.025),(0.23,0.10,0.04),(0.17,0.075,0.035),(0.42,0.17,0.04)]
FELTC=[(0.62,0.42,0.24),(0.68,0.47,0.28),(0.58,0.38,0.22),(0.65,0.45,0.26),(0.60,0.41,0.25),(0.74,0.55,0.34)]
_fm={}
def monkey(i,loc,yaw=0.0,pose=None,s=1.0,mood=0.0):
    """toy plush monkey facing -Y at yaw 0. pose: bz, hl/hr (hand targets), fl/fr (feet), hp/hy (head pitch/yaw deg), el/er elbow lift."""
    P=dict(bz=0.62,hl=(-0.40,-0.04,0.36),hr=(0.40,-0.04,0.36),fl=(-0.17,-0.05,0.07),fr=(0.17,-0.05,0.07),hp=0,hy=0,lean=0,tail=1)
    P.update(pose or {})
    if i not in _fm: _fm[i]=(simple("skin%d"%i,tuple(c*0.8 for c in FURC[i]),0.9,0.9,300),fur_mat("fur%d"%i,FURC[i]),felt("felt%d"%i,FELTC[i]))
    SK,FUR,FE=_fm[i]
    emp=bpy.data.objects.new("monkey%d"%i,None); bpy.context.collection.objects.link(emp); emp.location=loc; emp.rotation_euler=(0,0,yaw); emp.scale=(s,s,s)
    bz=P['bz']; Bm=Matrix.Translation((0,0,bz))@Matrix.Rotation(math.radians(P['lean']),4,'X')
    neck=Bm@Vector((0,0,0.33)); Hm=Matrix.Translation(neck)@Matrix.Rotation(math.radians(P['hy']),4,'Z')@Matrix.Rotation(math.radians(-P['hp']),4,'X')@Matrix.Translation((0,-0.02,0.20))
    bm=bmesh.new()
    bm_sphere(bm,(0,0,0),(0.30,0.25,0.36),32,20,Bm); bm_sphere(bm,(0,0,0),(0.30,0.27,0.265),32,20,Hm)
    for sx in (-1,1): bm_sphere(bm,(sx*0.31,0.02,0.06),(0.13,0.05,0.13),20,12,Hm)
    sh=[Bm@Vector((sx*0.25,0,0.20)) for sx in (-1,1)]; hp_=[Bm@Vector((sx*0.15,0,-0.27)) for sx in (-1,1)]
    hands=[Vector(P['hl']),Vector(P['hr'])]; feet=[Vector(P['fl']),Vector(P['fr'])]
    for k in (0,1):
        sx=(-1,1)[k]; a,b=sh[k],hands[k]; mid=(a+b)/2+Vector((sx*0.10,0.06,-0.06 if b.z<a.z else -0.12)); bm_tube(bm,bez(a,mid,b),0.078)
        a,b=hp_[k],feet[k]; mid=(a+b)/2+Vector((sx*0.05,-0.10,0.05)); bm_tube(bm,bez(a,mid,b),0.085)
    if P['tail']:
        t0=Bm@Vector((0,0.22,-0.24)); tp=[t0,t0+Vector((0.05,0.25,-0.10)),t0+Vector((0.22,0.42,0.12)),t0+Vector((0.30,0.38,0.42)),t0+Vector((0.18,0.30,0.55)),t0+Vector((0.10,0.34,0.44))]
        cu=[]
        for a,b,c in zip(tp,tp[1:],tp[2:]): cu+=bez((a+b)/2,b,(b+c)/2,6)[:-1]
        bm_tube(bm,cu,lambda u:0.045-0.012*u,10)
    fur=bm_obj(bm,"furm%d"%i,SK,emp); fur.data.materials.append(FUR)
    # hairless zones (face, belly) get zero density
    vg=fur.vertex_groups.new(name="d"); Hi=Hm.inverted(); Bi=Bm.inverted()
    for v in fur.data.vertices:
        h=Hi@v.co; b=Bi@v.co
        face=((h.x/0.23)**2+((h.z+0.03)/0.21)**2<1 and h.y<-0.12); belly=((b.x/0.21)**2+((b.z+0.03)/0.27)**2<1 and b.y<-0.12)
        vg.add([v.index],0.0 if (face or belly) else 1.0,'REPLACE')
    md=fur.modifiers.new("fur",'PARTICLE_SYSTEM'); ps=md.particle_system; st=ps.settings; st.type='HAIR'; st.count=int(5200*FURK); st.hair_length=0.085; st.hair_step=3
    st.child_type='INTERPOLATED'; st.rendered_child_count=int(10*FURK2); st.child_percent=2; st.roughness_1=0.02; st.roughness_endpoint=0.035; st.roughness_2=0.03; st.clump_factor=0.25
    st.root_radius=0.9; st.tip_radius=0.15; st.radius_scale=0.012; st.material=2; st.use_hair_bspline=True; st.render_step=3
    st.brownian_factor=0.004; ps.vertex_group_density="d"; st.normal_factor=0.02; st.factor_random=0.01
    # felt parts
    ell("face",(0,-0.215,-0.03),(0.205,0.075,0.185),FE,emp,Hm); ell("muz",(0,-0.275,-0.105),(0.165,0.10,0.105),FE,emp,Hm)
    for sx in (-1,1):
        ell("earin",(sx*0.325,-0.025,0.06),(0.085,0.02,0.085),FE,emp,Hm,16,10)
        ell("eye",(sx*0.088,-0.287,0.035),(0.05,0.038,0.054),EYE,emp,Hm,20,12)
        ell("glint",(sx*0.088-0.016,-0.322,0.055),(0.011,0.006,0.011),BULB,emp,Hm,8,6)
        # brows: slanted when angry
        a=Vector((sx*0.035,-0.292,0.105-0.03*mood)); b=Vector((sx*0.15,-0.262,0.115+0.03*mood)); o=tubeo("brow",[Hm@a,Hm@((a+b)/2+Vector((0,-0.01,0.008))),Hm@b],0.013,NOSE,emp,8)
    ell("nose",(0,-0.372,-0.07),(0.045,0.022,0.028),NOSE,emp,Hm,14,8)
    sm_=0.035*(1-2*mood)     # smile (+) or frown (-)
    tubeo("mouth",[Hm@Vector(p) for p in ((-0.085,-0.352,-0.125+sm_*0.6),(-0.045,-0.372,-0.138-sm_*0.2),(0,-0.378,-0.142-sm_),(0.045,-0.372,-0.138-sm_*0.2),(0.085,-0.352,-0.125+sm_*0.6))],0.0075,NOSE,emp,8)
    ell("belly",(0,-0.175,-0.03),(0.20,0.09,0.26),FE,emp,Bm)
    for h in hands: ell("hand",h,(0.085,0.075,0.07),FE,emp)
    for f in feet: ell("foot",f+Vector((0,-0.05,0)),(0.10,0.15,0.065),FE,emp)
    # sewn tag + seam stitches down the belly: it is a toy
    tg=box("tag",(0,0,0),(0.012,0.09,0.06),REDP,0.003); tg.parent=emp; tg.matrix_local=Bm@Matrix.Translation((0.295,0.02,-0.12))@Matrix.Rotation(0.3,4,'Y')
    for k in range(6):
        z=0.17-0.075*k; y=-0.268+0.022*abs(k-2.5)**1.3*0.35; tubeo("st",[Bm@Vector((-0.022,y,z)),Bm@Vector((0,y-0.004,z-0.012)),Bm@Vector((0.022,y,z-0.024))],0.0045,NOSE,emp,6)
    return emp
FURK=float(os.environ.get("FURK","1")); FURK2=float(os.environ.get("FURK2","1"))
# ---------------- props ----------------
def room(W_=4.8,D=4.4,Hh=6.0):
    x0,x1,y0,y1=-W_/2,W_/2,-D/2,D/2
    box("slab",(0,0,-SLAB/2),(W_+0.3,D+0.3,SLAB),PLY,0.03)
    nx,ny=7,6; tw=W_/nx; td=D/ny
    box("grout",(0,0,-0.002),(W_,D,0.02),GROUT,0)
    for ix in range(nx):
        for iy in range(ny):
            b=box("t",(x0+tw*(ix+0.5),y0+td*(iy+0.5),0.012+R.uniform(0,0.004)),(tw-0.035,td-0.035,0.04),TILES[(ix*7+iy*3+R.randint(0,1))%3],0.012)
    # walls (back + left) as thick diorama boards with a light plywood core showing on the cut edges
    box("back",(0,y1+0.09,Hh/2),(W_+0.36,0.18,Hh),WALL,0.02); box("left",(x0-0.09,0,Hh/2),(0.18,D,Hh),WALL,0.02)
    box("backe",(0,y1+0.09,Hh+0.03),(W_+0.36,0.19,0.06),PLY,0.01); box("lefte",(x0-0.09,0,Hh+0.03),(0.19,D,0.06),PLY,0.01)
    box("lefte2",(x0-0.09,y0-0.03,Hh/2),(0.19,0.06,Hh),PLY,0.01); box("backe2",(x1+0.21,y1+0.09,Hh/2),(0.06,0.19,Hh),PLY,0.01)
    # dark tiled wainscot + skirting
    box("wain",(0,y1-0.02,0.75),(W_,0.05,1.5),WALL2,0.01); box("wainl",(x0+0.02,0,0.75),(0.05,D,1.5),WALL2,0.01)
    box("rail",(0,y1-0.04,1.53),(W_,0.09,0.07),WOODD,0.015); box("raill",(x0+0.04,0,1.53),(0.09,D,0.07),WOODD,0.015)
    for k in range(1,9): box("wj",(x0+W_*k/9,y1-0.047,0.75),(0.012,0.012,1.5),GROUT,0)
    for k in range(1,8): box("wjl",(x0+0.047,y0+D*k/8,0.75),(0.012,0.012,1.5),GROUT,0)
    # ceiling beam across the room on a post at the open side
    box("beam",(0.1,0.35,Hh-0.16),(W_+0.2,0.28,0.3),WOODD,0.03); box("post",(x1-0.05,0.35,(Hh-0.3)/2),(0.26,0.26,Hh-0.3),WOODD,0.03)
    box("brace",(x1-0.55,0.35,Hh-0.75),(1.3,0.14,0.14),WOODD,0.02,rot=(0,math.radians(45),0))
    # barred night window, back wall
    wx,wz=-1.45,4.3
    box("wfr",(wx,y1-0.02,wz),(1.3,0.12,1.25),WOODD,0.02); box("wgl",(wx,y1-0.06,wz),(1.1,0.06,1.05),NIGHT,0)
    ell("moon",(wx+0.32,y1-0.10,wz+0.2),(0.16,0.01,0.16),MOON)
    for k in range(5): cyl((wx-0.44+0.22*k,y1-0.13,wz-0.55),(wx-0.44+0.22*k,y1-0.13,wz+0.55),0.022,IRON,12)
    # drain + thin puddle
    dx,dy=0.95,-1.0
    bpy.ops.mesh.primitive_cylinder_add(radius=0.2,depth=0.012,location=(dx,dy,0.036),vertices=32); put(bpy.context.object,IRON)
    bpy.ops.mesh.primitive_torus_add(location=(dx,dy,0.04),major_radius=0.2,minor_radius=0.018); put(smooth(bpy.context.object),STEEL)
    for k in range(-2,3): box("ds",(dx+0.06*k,dy,0.044),(0.02,0.3-0.05*abs(k),0.006),STEEL,0)
    # clipboard with notes on the left wall, wall clock on the back wall
    box("clip",(x0+0.06,-0.6,2.55),(0.04,0.62,0.86),WOOD,0.01); box("pap",(x0+0.085,-0.6,2.5),(0.01,0.54,0.7),PAPER,0); box("clp",(x0+0.1,-0.6,2.93),(0.03,0.26,0.08),STEEL,0.01)
    for k in range(7): box("ln",(x0+0.092,-0.6+R.uniform(-0.03,0.03),2.76-0.075*k),(0.004,R.uniform(0.3,0.44),0.014),INK,0)
    lathe("clock",[(0.0,0.0),(0.36,0.0),(0.38,0.03),(0.36,0.07),(0.31,0.07),(0.31,0.04),(0.0,0.04)],IRON,loc=(1.45,y1-0.01,4.75)).rotation_euler=(math.pi/2,0,0)
    ell("cface",(1.45,y1-0.06,4.75),(0.30,0.008,0.30),PAPER,None,None,32,8)
    for a,l in ((0.9,0.2),(2.6,0.26)): cyl((1.45,y1-0.075,4.75),(1.45+l*math.sin(a),y1-0.075,4.75+l*math.cos(a)),0.012,INK,8)
    # wooden stool + tin bucket in the corner
    for sx in (-1,1):
        for sy in (-1,1): cyl((-1.85+sx*0.2,1.6+sy*0.2,0.03),(-1.85+sx*0.14,1.6+sy*0.14,0.62),0.035,WOOD,12)
    lathe("seat",[(0.0,0.62),(0.3,0.62),(0.32,0.66),(0.3,0.70),(0.0,0.70)],WOOD,loc=(-1.85,1.6,0))
    lathe("bucket",[(0.0,0.03),(0.17,0.03),(0.22,0.42),(0.235,0.42),(0.18,0.0),(0.0,0.0)],STEEL,loc=(-1.8,1.55,0.70))
    return x0,x1,y0,y1,Hh
LX,LY0,LY1,LZ=0.36,-0.6,0.22,5.45
def ladder():
    """tall wooden ladder leaning on the ceiling beam; returns rung positions (y,z)"""
    for sx in (-1,1): cyl((sx*LX,LY0,0.03),(sx*LX,LY1,LZ),0.055,WOOD,16)
    rungs=[]
    for k in range(1,10):
        u=k/10.4; y=LY0+(LY1-LY0)*u; z=LZ*u; cyl((-LX-0.07,y,z),(LX+0.07,y,z),0.036,WOOD,14); rungs.append((y,z))
        for sx in (-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=0.017,location=(sx*LX,y-0.055,z),segments=10,ring_count=6); put(bpy.context.object,BRASS)
    for sx in (-1,1): lathe("lfoot",[(0.0,0.0),(0.085,0.0),(0.085,0.06),(0.06,0.09),(0.0,0.09)],IRON,loc=(sx*LX,LY0,0.03))
    return rungs
def bananas(c=(0,-0.05,4.55),sway=0.0,g=1.35):
    """hanging bunch on a rope from the beam"""
    top=Vector((c[0],0.35,5.72)); c=Vector(c)+Vector((sway,0,0))
    tubeo("rope",[top,(top+c)/2+Vector((sway*0.3,0,0)),c+Vector((0,0,0.42*g))],0.022,ROPE,None,10)
    tubeo("knot",[c+Vector((-0.03,0,0.42*g)),c+Vector((0,0.03,0.46*g)),c+Vector((0.03,0,0.42*g))],0.03,ROPE,None,8)
    tubeo("stem",[c+Vector((0,0,0.45*g)),c+Vector((0.01,0,0.32*g)),c+Vector((0,0,0.20*g))],lambda u:(0.05-0.012*u)*g,STEM,None,10)
    n=9
    for k in range(n):
        a=2*math.pi*k/n+0.3; r=(0.30+0.05*math.sin(k*2.1))*g; d=Vector((math.cos(a),math.sin(a)*0.8,0))
        p0=c+Vector((0,0,0.22*g))+d*0.03; p1=c+d*r*1.2+Vector((0,0,-0.02*g)); p2=c+d*r*0.85+Vector((0,0,(-0.62-0.06*math.cos(k*1.7))*g))
        pts=bez(p0,p1,p2,14)
        tubeo("ban",pts,lambda u:(0.03+0.062*math.sin(math.pi*min(1,u*1.12))**0.6*(1-0.35*u))*g,BAN,None,10)
        ell("btip",pts[-1]+(pts[-1]-pts[-2]).normalized()*0.02,(0.022,0.022,0.022),NOSE,None,None,8,6)
    return c
def lamp(x=1.2):
    cyl((x,0.35,5.72),(x,0.35,5.2),0.012,IRON,8)
    lathe("shade",[(0.04,0.22),(0.07,0.2),(0.34,0.0),(0.36,0.0),(0.09,0.23),(0.04,0.25)],IRON,loc=(x,0.35,4.95)); ell("bulb",(x,0.35,4.97),(0.075,0.075,0.10),BULB)
    return (x,0.35,4.9)
def hose_rig(y1,spray=0.0):
    """red valve wheel on a standpipe, hose reel on the wall, canvas hose across the floor to a brass nozzle on a tripod aimed at the ladder"""
    px=1.95
    cyl((px,y1-0.16,0.03),(px,y1-0.16,3.2),0.075,REDP,20); cyl((px,y1-0.16,3.2),(px,y1-0.45,3.2),0.075,REDP,20)
    for z in (0.5,1.9): box("clampp",(px,y1-0.1,z),(0.3,0.12,0.09),IRON,0.02)
    bpy.ops.mesh.primitive_torus_add(location=(px,y1-0.5,3.2),rotation=(math.pi/2,0,0),major_radius=0.3,minor_radius=0.035,major_segments=40); put(smooth(bpy.context.object),REDP)
    for a in range(4): cyl((px,y1-0.5,3.2),(px+0.3*math.cos(a*math.pi/2+0.4),y1-0.5,3.2+0.3*math.sin(a*math.pi/2+0.4)),0.022,REDP,10)
    ell("hub",(px,y1-0.52,3.2),(0.07,0.05,0.07),BRASS)
    # reel
    rx,rz=1.05,2.55
    lathe("reel",[(0.0,0.0),(0.66,0.0),(0.68,0.03),(0.66,0.06),(0.16,0.06),(0.16,0.42),(0.22,0.44),(0.22,0.48),(0.0,0.48)],REDP,loc=(rx,y1-0.02,rz)).rotation_euler=(math.pi/2,0,0)
    for k in range(4):
        for j in range(4):
            bpy.ops.mesh.primitive_torus_add(location=(rx,y1-0.13-0.092*k,rz),rotation=(math.pi/2,0,0),major_radius=0.25+0.105*j,minor_radius=0.05,major_segments=48,minor_segments=10); put(smooth(bpy.context.object),HOSE)
    # hose: reel -> floor -> tripod nozzle
    nz=Vector((1.75,-1.55,1.1)); tgt=Vector((0.0,-0.2,1.3)); d=(tgt-nz).normalized()
    pts=[(rx+0.45,y1-0.3,rz-0.25),(rx+0.75,y1-0.5,1.2),(rx+0.9,y1-0.9,0.12),(2.0,0.5,0.07),(2.5,-0.4,0.07),(2.45,-1.3,0.2),(2.2,-1.75,0.8)]
    pts.append(tuple(nz-d*0.55))
    cu=bpy.data.curves.new("hose",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for p,c in zip(sp.points,pts): p.co=(*c,1)
    sp.use_endpoint_u=True; sp.order_u=4; cu.bevel_depth=0.055; cu.bevel_resolution=6; cu.resolution_u=16; cu.use_fill_caps=True
    o=bpy.data.objects.new("hose",cu); bpy.context.collection.objects.link(o); cu.materials.append(HOSE)
    cyl(nz-d*0.6,nz-d*0.38,0.075,BRASS,20); cyl(nz-d*0.38,nz-d*0.1,0.06,BRASS,20)
    bpy.ops.mesh.primitive_cone_add(radius1=0.06,radius2=0.03,depth=0.3,location=nz+d*0.05,vertices=24); o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); put(smooth(o),BRASS)
    bpy.ops.mesh.primitive_torus_add(location=nz-d*0.38,major_radius=0.07,minor_radius=0.02); o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); put(smooth(o),STEEL)
    hd=nz-d*0.3
    for a in (0.5,2.6,4.7): cyl(hd+Vector((0,0,-0.07)),(hd.x+0.42*math.cos(a),hd.y+0.42*math.sin(a),0.03),0.022,IRON,10)
    ell("head",hd+Vector((0,0,-0.07)),(0.06,0.06,0.06),IRON)
    return nz,d
# ---------------- scenes ----------------
LOOK=dict(bz=0.62,hp=28)
def scene():
    global C
    x0,x1,y0,y1,Hh=room(); rungs=ladder(); bc=bananas(); lp=lamp(); nz,d=hose_rig(y1)
    if SCN==1:   # the setup: bananas above the ladder, the hose aimed at five hungry monkeys
        sit=dict(bz=0.40,fl=(-0.26,-0.40,0.08),fr=(0.26,-0.40,0.08))
        monkey(0,(-1.25,-0.55,0.03),math.radians(50),dict(bz=0.62,hp=42,hy=-10,hl=(-0.42,-0.05,0.40),hr=(0.30,-0.30,1.22)),1.0)
        monkey(1,(-0.55,-1.45,0.03),math.radians(20),dict(sit,hp=48,hy=-4,hl=(-0.30,-0.28,0.16),hr=(0.30,-0.28,0.16)),1.0)
        monkey(4,(-1.75,0.55,0.03),math.radians(64),dict(bz=0.62,hp=40,hy=-16,hl=(-0.2,-0.25,0.62),hr=(0.2,-0.25,0.62)),1.0)
        monkey(2,(0.85,-1.3,0.03),math.radians(-26),dict(bz=0.62,hp=46,hy=6,hl=(-0.30,-0.30,1.25),hr=(0.42,-0.04,0.38)),1.0)
        monkey(3,(1.25,0.0,0.03),math.radians(-60),dict(sit,hp=42,hy=16,hl=(-0.28,-0.3,0.6),hr=(0.3,-0.26,0.2)),1.0)
        C=((0.9-0.7*T,-9.3+0.5*T,2.9),(0.0,0.2,2.72),35)
C=None; scene()
root=bpy.data.objects.new("rig",None); bpy.context.collection.objects.link(root)
for o in list(bpy.data.objects):
    if o not in before and o.parent is None and o is not root: o.parent=root
root.scale=(K,K,K); root.location=OFF
_l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
build_stage(W,S,mat,put,light)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.4'))
# practical lamp: warm pool on the ladder and the monkeys
d_=bpy.data.lights.new("lamp",'SPOT'); d_.energy=26000*float(os.environ.get("LAMP","1")); d_.spot_size=math.radians(110); d_.spot_blend=0.6; d_.color=(1.0,0.72,0.38); d_.shadow_soft_size=0.5
lo=bpy.data.objects.new("lamp",d_); bpy.context.collection.objects.link(lo); lo.location=Wp((1.2,0.35,4.86)); aim(lo,Wp((0.5,-0.3,0)))
d2=bpy.data.lights.new('bsp','SPOT'); d2.energy=12000; d2.spot_size=math.radians(22); d2.spot_blend=0.5; d2.color=(1.0,0.8,0.4); d2.shadow_soft_size=0.3
l2=bpy.data.objects.new('bsp',d2); bpy.context.collection.objects.link(l2); l2.location=Wp((0.3,-3.2,7.2)); aim(l2,Wp((0,-0.05,4.4)))
aim(light('AREA',Wp((-6.0,-7.5,6.5)),1500,(1.0,0.84,0.62),7.0),Wp((0.0,-0.2,1.6)))      # warm key from front-left
aim(light('AREA',Wp((6.5,-3.0,3.0)),1500,(0.5,0.75,1.0),6.0),Wp((0.2,0.0,1.5)))           # cool rim from the open right side
cam(C[0],C[1],lens=C[2],fstop=float(os.environ.get("FST","8")))
S.view_settings.exposure=float(os.environ.get("EXP","-0.7")); S.render.use_motion_blur=False
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    bpy.ops.render.render(write_still=True); post()
