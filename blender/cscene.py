import bpy, bmesh, math, sys, random
from mathutils import Vector
FRAME=int(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]); random.seed(7)
T=FRAME/30.0
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def tex(m,kind,scale,strength,dist=0.003,mix=None):
    t=m.node_tree; b=t.nodes["Principled BSDF"]; tc=t.nodes.new("ShaderNodeTexCoord")
    if kind=="knit":
        w=t.nodes.new("ShaderNodeTexWave"); w.wave_type='BANDS'; w.bands_direction='Z'; w.inputs["Scale"].default_value=scale; w.inputs["Distortion"].default_value=2.5; w.inputs["Detail"].default_value=2
        w2=t.nodes.new("ShaderNodeTexWave"); w2.wave_type='BANDS'; w2.bands_direction='X'; w2.inputs["Scale"].default_value=scale*0.8
        mx=t.nodes.new("ShaderNodeMath"); mx.operation='MULTIPLY'
        t.links.new(tc.outputs["Object"],w.inputs["Vector"]); t.links.new(tc.outputs["Object"],w2.inputs["Vector"])
        t.links.new(w.outputs["Fac"],mx.inputs[0]); t.links.new(w2.outputs["Fac"],mx.inputs[1]); h=mx.outputs[0]
    else:
        n=t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=10
        t.links.new(tc.outputs["Object"],n.inputs["Vector"]); h=n.outputs["Fac"]
    bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=dist
    t.links.new(h,bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"]); return h
def mat(n,c,r=0.5,sss=0.0,coat=0.0,sc=(0.6,0.3,0.2),spec=0.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r
    b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=sc; b.inputs["Subsurface Scale"].default_value=0.03
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=0.1; b.inputs["Specular IOR Level"].default_value=spec
    return m
def fin(o,m,sub=2):
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    if sub: s=o.modifiers.new("s",'SUBSURF'); s.levels=1; s.render_levels=sub
    return o
def box(n,loc,sz,m,bev=0.03,seg=8,rot=(0,0,0),sub=1):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=n; o.scale=(sz[0]/2,sz[1]/2,sz[2]/2); o.rotation_euler=rot
    bpy.ops.object.transform_apply(scale=True); bv=o.modifiers.new("b",'BEVEL'); bv.width=bev; bv.segments=seg; bv.limit_method='NONE'
    return fin(o,m,sub)
def sph(n,loc,r,m,sc=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,radius=r,segments=64,ring_count=40); o=bpy.context.object; o.name=n; o.scale=sc; o.rotation_euler=rot
    return fin(o,m,0)
def cyl(n,a,b_,r,m):
    a=Vector(a); b_=Vector(b_); d=b_-a; bpy.ops.mesh.primitive_cylinder_add(location=(a+b_)/2,radius=r,depth=d.length,vertices=32)
    o=bpy.context.object; o.name=n; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return fin(o,m,1)
# ---------- materials
skin=mat("skin",(0.93,0.62,0.46),0.42,0.5,0.12,(1.0,0.35,0.2)); tex(skin,"n",300,0.12,0.0004)
sweater=mat("sw",(0.86,0.24,0.26),0.95,0.0,0.0,spec=0.2); tex(sweater,"knit",260,0.9,0.004)
pants=mat("pn",(0.20,0.30,0.27),0.85,0,0,spec=0.2); tex(pants,"n",900,0.5,0.002)
shoe=mat("sh",(0.09,0.09,0.11),0.3,0,0.7); soleM=mat("so",(0.96,0.95,0.92),0.6)
hair=mat("hr",(0.20,0.10,0.05),0.5,0,0.15); tex(hair,"n",700,0.6,0.003)
white=mat("wh",(0.98,0.98,0.96),0.2,0.2,0.8); iris=mat("ir",(0.25,0.14,0.07),0.15,0,1.0); pup=mat("pp",(0.01,0.01,0.015),0.1)
glint=bpy.data.materials.new("gl"); glint.use_nodes=True; ge=glint.node_tree.nodes["Principled BSDF"]; ge.inputs["Emission Color"].default_value=(1,1,1,1); ge.inputs["Emission Strength"].default_value=6
cheesem=mat("ch",(0.95,0.62,0.07),0.32,0.5,0.4,(1.0,0.6,0.15),0.8); tex(cheesem,"n",70,0.55,0.006)
_t=cheesem.node_tree; _b=_t.nodes["Principled BSDF"]; _tc=_t.nodes.new("ShaderNodeTexCoord")
_v=_t.nodes.new("ShaderNodeTexVoronoi"); _v.inputs["Scale"].default_value=16; _v.inputs["Randomness"].default_value=1.0
_t.links.new(_tc.outputs["Object"],_v.inputs["Vector"])
_cr=_t.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].position=0.12; _cr.color_ramp.elements[0].color=(0.62,0.34,0.03,1); _cr.color_ramp.elements[1].position=0.22; _cr.color_ramp.elements[1].color=(0.95,0.62,0.07,1)
_t.links.new(_v.outputs["Distance"],_cr.inputs["Fac"]); _t.links.new(_cr.outputs["Color"],_b.inputs["Base Color"])
_m2=_t.nodes.new("ShaderNodeMapRange"); _m2.inputs["From Min"].default_value=0.0; _m2.inputs["From Max"].default_value=0.25
_t.links.new(_v.outputs["Distance"],_m2.inputs[0]); _bp=_t.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=1.0; _bp.inputs["Distance"].default_value=0.012
_t.links.new(_m2.outputs[0],_bp.inputs["Height"]); _t.links.new(_bp.outputs["Normal"],_b.inputs["Normal"])
rind=mat("rd",(0.92,0.50,0.10),0.55,0.2,0.15); tex(rind,"n",90,0.5,0.004)
inner=mat("in",(0.95,0.62,0.06),0.4,0.6,0.5)
cap=mat("cp",(0.97,0.30,0.25),0.4,0,0.4); earm=mat("er",(0.90,0.52,0.40),0.5,0.0,0.05); blush=mat("bl",(0.98,0.45,0.42),0.6,0.4)
# ---------- environment: curved cyclorama
bpy.ops.mesh.primitive_plane_add(size=1); cy=bpy.context.object; cy.name="cyc"
bm=bmesh.new(); N=48; W=14
rows=[]
for i in range(N+1):
    u=i/N
    if u<0.5: y=-6+u*2*8; z=0
    else:
        a=(u-0.5)*2*math.pi/2; R=3.0; y=2+R*math.sin(a); z=R*(1-math.cos(a))
        if u>0.85: y=2+R; z=R+(u-0.85)*10*3
    rows.append([bm.verts.new((x,y,z)) for x in (-W,W)])
for i in range(N): bm.faces.new((rows[i][0],rows[i][1],rows[i+1][1],rows[i+1][0]))
me=bpy.data.meshes.new("cyc"); bm.to_mesh(me); bm.free(); cy.data=me
fl=mat("fl",(0.80,0.62,0.46),0.6,0,0.1); tex(fl,"n",30,0.45,0.01)
_t=fl.node_tree; _tc=_t.nodes.new("ShaderNodeTexCoord"); _sp=_t.nodes.new("ShaderNodeSeparateXYZ"); _mr=_t.nodes.new("ShaderNodeMapRange"); _mr.inputs["From Min"].default_value=0.2; _mr.inputs["From Max"].default_value=2.6
_cr=_t.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color=(0.80,0.62,0.46,1); _cr.color_ramp.elements[1].color=(0.16,0.36,0.52,1)
_t.links.new(_tc.outputs["Object"],_sp.inputs[0]); _t.links.new(_sp.outputs["Z"],_mr.inputs[0]); _t.links.new(_mr.outputs[0],_cr.inputs[0]); _t.links.new(_cr.outputs[0],_t.nodes["Principled BSDF"].inputs["Base Color"])
fin(cy,fl,0)
# soft rug circle under the scene
bpy.ops.mesh.primitive_cylinder_add(location=(0,0.2,0.012),radius=1.7,depth=0.025,vertices=96); rg=bpy.context.object
rm=mat("rg",(0.30,0.55,0.70),0.95); tex(rm,"n",700,1.2,0.006); fin(rg,rm,1)
w=S.world=bpy.data.worlds.new("w"); w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; bg=n["Background"]
tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); rp=n.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color=(0.98,0.82,0.62,1); rp.color_ramp.elements[1].color=(0.40,0.62,0.86,1)
l.new(tc.outputs["Generated"],sp.inputs[0]); l.new(sp.outputs["Z"],rp.inputs["Fac"]); l.new(rp.outputs["Color"],bg.inputs[0]); bg.inputs[1].default_value=0.35
# ---------- kid
cx=-0.42
belt=mat("bt",(0.35,0.20,0.10),0.4,0,0.3); gold=mat("gd",(0.9,0.75,0.3),0.25,0,0.5)
for sd in (-1,1):
    x=cx+sd*0.082
    box("thigh%d"%sd,(x,0,0.43),(0.130,0.130,0.26),pants,0.060,8)
    sph("knee%d"%sd,(x,-0.004,0.30),0.068,pants)
    box("shin%d"%sd,(x,0,0.17),(0.118,0.118,0.26),pants,0.054,8)
    box("cuff%d"%sd,(x,0,0.060),(0.132,0.132,0.030),pants,0.012,4)
    box("shoe%d"%sd,(x+sd*0.004,-0.035,0.048),(0.140,0.240,0.085),shoe,0.045,8)
    box("sole%d"%sd,(x+sd*0.004,-0.035,0.014),(0.146,0.245,0.028),soleM,0.012,4)
    for k in range(3): cyl("lace%d%d"%(sd,k),(x-0.04,-0.085-0.025*k,0.098),(x+0.04,-0.085-0.025*k,0.098),0.004,soleM)
    ax=cx+sd*0.232
    sph("shoulder%d"%sd,(cx+sd*0.185,0,1.065),0.082,sweater)
    box("uarm%d"%sd,(ax,0,0.955),(0.118,0.118,0.24),sweater,0.055,8,rot=(0,sd*0.03,0))
    sph("elbow%d"%sd,(ax+sd*0.004,0,0.835),0.066,sweater)
    box("farm%d"%sd,(ax+sd*0.008,0,0.725),(0.108,0.108,0.23),sweater,0.050,8,rot=(0,sd*0.03,0))
    box("scuff%d"%sd,(ax+sd*0.010,0,0.600),(0.120,0.120,0.040),sweater,0.018,4)
    sph("hand%d"%sd,(ax+sd*0.012,0,0.535),0.062,skin,(1,0.92,1.2))
    sph("thumb%d"%sd,(ax+sd*0.012-sd*0.046,-0.034,0.545),0.022,skin,(1,1,1.5))
box("torso",(cx,0,0.88),(0.37,0.22,0.52),sweater,0.10,10)
box("hem",(cx,0,0.635),(0.375,0.225,0.035),sweater,0.018,4)
box("belt",(cx,0,0.605),(0.355,0.215,0.040),belt,0.012,4)
box("buckle",(cx,-0.110,0.605),(0.045,0.010,0.034),gold,0.004,3,sub=0)
box("pocket",(cx+0.07,-0.112,0.75),(0.09,0.012,0.07),sweater,0.010,4)
for k in range(3): cyl("btn%d"%k,(cx,-0.112,0.84-0.06*k),(cx,-0.116,0.84-0.06*k),0.009,white)
cyl("neck",(cx,0,1.12),(cx,0,1.22),0.050,skin)
box("collar",(cx,0,1.14),(0.17,0.12,0.05),sweater,0.022,5)
box("head",(cx,0,1.37),(0.31,0.285,0.30),skin,0.085,12)
for sd in (-1,1):
    sph("ear%d"%sd,(cx+sd*0.152,0.012,1.36),0.032,earm,(0.40,0.8,1.05))
    # flat 2D eyes
    sph("eye%d"%sd,(cx+sd*0.068,-0.1415,1.385),0.036,white,(1,0.07,1.15))
    sph("pup%d"%sd,(cx+sd*0.066,-0.1445,1.385),0.016,pup,(1,0.05,1.1))
sph("nose",(cx,-0.1445,1.335),0.017,pup,(1,0.07,0.8))
hbase=box("hair",(cx,0.012,1.495),(0.325,0.30,0.12),hair,0.05,8)
for i in range(46):
    th=random.uniform(-math.pi*0.95,math.pi*0.95); ph=random.uniform(0.2,1.1)
    x=cx+0.155*math.sin(th)*math.sin(ph); y=0.01-0.15*math.cos(th)*math.sin(ph)*0.9; z=1.37+0.15*math.cos(ph)+0.05
    if y<-0.07 and z<1.50: continue
    sph("tuft%d"%i,(x,y,z),random.uniform(0.020,0.032),hair,(1,1,random.uniform(1.2,2.2)),rot=(random.random()*3,random.random()*3,random.random()*3))
for i in range(7):
    u=-1+2*i/6; sph("fr%d"%i,(cx+0.105*u,-0.130+0.02*abs(u),1.505-0.012*abs(u)),0.030,hair,(1.3,0.8,1.0),rot=(0.4,0.3*u,0))
# ---------- cheese
BAKE=os.environ.get('BAKE')=='1' if (os:=__import__('os')) else False
USEB=os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cheese.blend')) and not BAKE
cxm=0.46; HOLES=[]
ang=math.radians(196)
def build_cheese():
    global HOLES
    bm=bmesh.new(); v=[bm.verts.new((x,y,0)) for x,y in [(-0.34,-0.30),(0.34,-0.30),(0.34,0.30)]]; f=bm.faces.new(v)
    r=bmesh.ops.extrude_face_region(bm,geom=[f]); vs=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]; bmesh.ops.translate(bm,vec=(0,0,0.66),verts=vs)
    me=bpy.data.meshes.new("cw"); bm.to_mesh(me); bm.free(); ch=bpy.data.objects.new("cheese",me); S.collection.objects.link(ch)
    ch.location=(cxm,0.05,0.025); ch.rotation_euler=(0,0,ang); ch.data.materials.append(cheesem); ch.data.materials.append(rind); ch.data.materials.append(inner)
    for p in ch.data.polygons: p.use_smooth=False
    bv=ch.modifiers.new("b",'BEVEL'); bv.width=0.03; bv.segments=8
    for i in range(34):
        x=random.uniform(-0.27,0.30); y=random.uniform(-0.25,0.22); z=random.uniform(0.08,0.58); rr=random.uniform(0.022,0.075)
        c,s_=math.cos(ang),math.sin(ang)
        ho=sph("hole%d"%i,(cxm+x*c-y*s_,0.05+x*s_+y*c,z),rr,inner,(1,1,0.95)); ho.hide_render=True
        HOLES.append(ho)
        bo=ch.modifiers.new("h%d"%i,'BOOLEAN'); bo.operation='DIFFERENCE'; bo.solver='EXACT'; bo.object=ho
    return ch
BLEND=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cheese.blend')
if USEB:
    with bpy.data.libraries.load(BLEND) as (df,dt): dt.objects=["cheeseB"]
    ch=dt.objects[0]; ch.name="cheese"; S.collection.objects.link(ch)
    ch.location=(cxm,0.05,0.025); ch.rotation_euler=(0,0,ang)
else:
    ch=build_cheese()
    if BAKE:
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get(); me2=bpy.data.meshes.new_from_object(ch.evaluated_get(dg))
        for p in me2.polygons: p.use_smooth=False
        o2=bpy.data.objects.new("cheeseB",me2)
        for m in ch.data.materials: o2.data.materials.append(m)
        bpy.data.libraries.write(BLEND,{o2},fake_user=True); print("BAKED"); sys.exit(0)
# loose crumbs / mini cubes
for i in range(9):
    box("crumb%d"%i,(random.uniform(0.0,1.0),random.uniform(-0.45,0.25),0.03),(0.04,0.04,0.035),cheesem,0.012,3,rot=(0,0,random.random()*3),sub=1)
# ---------- lights
def area(n,loc,tgt,e,size,col):
    L=bpy.data.lights.new(n,'AREA'); L.energy=e; L.size=size; L.color=col; o=bpy.data.objects.new(n,L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area("key",(-2.6,-3.2,3.0),(0,0,0.8),330,2.2,(1.0,0.90,0.76))
area("rim",(2.8,2.6,2.4),(0,0,0.9),260,2.0,(0.62,0.80,1.0))
area("fill",(1.6,-3.6,1.0),(0,0,0.7),70,4.0,(0.85,0.90,1.0))

bpy.context.view_layer.update()
for ho in HOLES:
    ho.parent=ch; ho.matrix_parent_inverse=ch.matrix_world.inverted()
# ---------- animation ----------
ease=lambda u: u*u*(3-2*u)
clamp=lambda v,a=0.0,b=1.0: max(a,min(b,v))
def obj(n): return bpy.data.objects[n]
def group(prefixes, name, pivot):
    e=bpy.data.objects.new(name,None); S.collection.objects.link(e); e.location=pivot
    bpy.context.view_layer.update()
    for o in list(S.objects):
        if o.type=='MESH' and o.name.startswith(prefixes) and o.parent is None:
            o.parent=e; o.matrix_parent_inverse=e.matrix_world.inverted()
    return e
headE=group(("head","ear","eye","pup","nose","hair","tuft","fr"),"headE",(cx,0,1.22))
bodyE=bpy.data.objects.new("bodyE",None); S.collection.objects.link(bodyE); bodyE.location=(cx,0,0)
bpy.context.view_layer.update()
for o in list(S.objects):
    if o.type=='MESH' and o.parent is None and o.name not in ("cyc","cheese") and not o.name.startswith(("crumb","hole")) and o.name!="":
        if o.location.x < 0.1 or o.name.startswith("headE"):
            pass
for o in list(S.objects):
    if o.type in ('MESH','EMPTY') and o.parent is None and o is not bodyE and o.name not in ("cyc","cheese","rg") and not o.name.startswith(("crumb","hole")):
        if o.type=='MESH' and (o.name.startswith(("thigh","knee","shin","cuff","shoe","sole","lace","shoulder","uarm","elbow","farm","scuff","hand","thumb","torso","hem","belt","buckle","pocket","btn","neck","collar")) ):
            o.parent=bodyE; o.matrix_parent_inverse=bodyE.matrix_world.inverted()
headE.parent=bodyE; headE.matrix_parent_inverse=bodyE.matrix_world.inverted()
# breathing and bob
bodyE.location.z = 0.006*math.sin(T*2.4)
bodyE.scale=(1,1,1+0.006*math.sin(T*2.4))
# head tilt (the 'thinking' beat 3.0-6.0) and slow look
tilt = 0.20*ease(clamp((T-3.0)/0.6))*(1-ease(clamp((T-5.9)/0.5)))
headE.rotation_euler=(0.04*math.sin(T*1.7), tilt+0.03*math.sin(T*1.3), 0.05*ease(clamp((T-3.0)/0.6))*(1-ease(clamp((T-5.9)/0.5))))
# pupils glance toward the cheese in the first beat
for sd in (-1,1):
    obj("pup%d"%sd).location.x += 0.012*(1-ease(clamp((T-2.4)/0.5)))
# blinks
def blink(t0): 
    d=abs(T-t0); return clamp(1-d/0.07) if d<0.07 else 0
bl=max(blink(2.1),blink(5.0),blink(10.6),blink(13.9))
for sd in (-1,1):
    for n in ("eye","pup"):
        o=obj("%s%d"%(n,sd)); o.scale.z*= (1-0.92*bl)
# ghost body (6.0-9.9): translucent shell + organs inside
g=ease(clamp((T-6.0)/0.7))*(1-ease(clamp((T-9.4)/0.6)))
shellmats=[skin,sweater,pants,belt]
for m in shellmats:
    b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value=1-0.86*g
    m.surface_render_method='BLENDED' if False else m.surface_render_method
if g>0.02:
    cols={"st":(0.98,0.52,0.45),"si":(1.0,0.78,0.22),"lu":(0.95,0.48,0.52),"he":(0.9,0.2,0.25)}
    def org(n,c): 
        m=mat(n,c,0.3,0.4,0.6); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=0.5*g
        return m
    sph("o_st",(cx+0.04,-0.01,0.93),0.075,org("ost",cols["st"]),(1.0,0.7,1.2),rot=(0,0.5,0))
    for sd in (-1,1): sph("o_lu%d"%sd,(cx+sd*0.075,0.01,1.00),0.065,org("olu",cols["lu"]),(0.8,0.7,1.5))
    sph("o_he",(cx-0.015,-0.02,1.00),0.04,org("ohe",cols["he"]),(1,0.9,1))
    sph("o_li",(cx-0.06,0.0,0.86),0.06,org("oli",(0.6,0.22,0.14)),(1.3,0.8,0.7))
    for k in range(5):
        bpy.ops.mesh.primitive_torus_add(location=(cx,-0.01,0.72+0.0*k),major_radius=0.075-0.006*k if False else 0.07,minor_radius=0.026,major_segments=40,minor_segments=14) if k==0 else None
    ob=bpy.context.object; ob.scale=(1.0,0.5,0.55); ob.name="o_si"; fin(ob,org("osi",cols["si"]),0)
# cheese pulses with labels and slow turn
ch.rotation_euler.z=ang+0.10*math.sin(T*0.8)
def pulse(t0): 
    d=T-t0; return 0.05*math.sin(math.pi*d/0.35)*(1-d/0.35) if 0<=d<0.35 else 0
sc=1+max(pulse(12.55),pulse(13.1),pulse(13.65))*1.0
ch.scale=(sc,sc,sc)
# ---------- lights
def area(n,loc,tgt,e,size,col):
    L=bpy.data.lights.new(n,'AREA'); L.energy=e; L.size=size; L.color=col; o=bpy.data.objects.new(n,L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area("key",(-2.6,-3.2,3.0),(0,0,0.8),330,2.2,(1.0,0.90,0.76))
area("rim",(2.8,2.6,2.4),(0,0,0.9),260,2.0,(0.62,0.80,1.0))
area("fill",(1.6,-3.6,1.0),(0,0,0.7),70,4.0,(0.85,0.90,1.0))
# ---------- camera path (Catmull-Rom through keys: it never stops)
KEYS=[(0.0,(-0.5,-5.3,1.05),(-0.05,0,0.80)),(3.0,(0.2,-4.8,0.95),(0.0,0,0.80)),(6.0,(0.6,-4.9,0.85),(-0.1,0,0.85)),
      (9.3,(-0.1,-4.8,1.10),(-0.05,0,0.85)),(12.0,(0.5,-4.7,0.95),(0.3,0,0.70)),(15.2,(0.2,-5.0,1.00),(0.05,0,0.80))]
def cr(p0,p1,p2,p3,u): return tuple(0.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3) for a,b,c,d in zip(p0,p1,p2,p3))
def sample(T):
    T=clamp(T,0,KEYS[-1][0]); i=0
    while i<len(KEYS)-2 and T>KEYS[i+1][0]: i+=1
    u=(T-KEYS[i][0])/(KEYS[i+1][0]-KEYS[i][0]); g=lambda j:KEYS[max(0,min(len(KEYS)-1,j))]
    return [cr(g(i-1)[k],g(i)[k],g(i+1)[k],g(i+2)[k],u) for k in (1,2)]
loc,tgt=sample(T)
bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; S.camera=cam
cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=40
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; cam.data.dof.aperture_fstop=4.5
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.max_bounces=6
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=-0.35
S.render.filepath=OUT
# where the overlays should go (screen space, 0..1)
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
bpy.context.view_layer.update()
def scr(v):
    p=w2c(S,cam,Vector(v)); return [p.x,1-p.y]
json.dump({"head":scr((cx,0,1.62)),"cheese":scr((cxm,0.05,0.75)),"chest":scr((cx,0,0.95))},open(OUT.replace(".png",".json"),"w"))
bpy.ops.render.render(write_still=True)
