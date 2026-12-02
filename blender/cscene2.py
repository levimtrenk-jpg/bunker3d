import os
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
import cvo as CV
ease=lambda u: u*u*(3-2*u)
clamp=lambda v,a=0.0,b=1.0: max(a,min(b,v))
def seg(t0,t1): return clamp((T-t0)/max(1e-6,t1-t0))
belt=mat("bt",(0.35,0.20,0.10),0.4,0,0.3); gold=mat("gd",(0.9,0.75,0.3),0.25,0,0.5)
earm=mat("er",(0.90,0.52,0.40),0.5,0.0,0.05)
_mc={}
def cmat(name,col,kind="n",rough=0.9,sc=300,st=0.4):
    if name not in _mc:
        m=mat(name,col,rough,0.0,0.0,spec=0.2); tex(m,kind,sc,st,0.003); _mc[name]=m
    return _mc[name]
def belly_alpha(m,center,g,r0=0.05,r1=0.20):
    t=m.node_tree; b=t.nodes["Principled BSDF"]
    geo=t.nodes.new("ShaderNodeNewGeometry"); vm=t.nodes.new("ShaderNodeVectorMath"); vm.operation='DISTANCE'; vm.inputs[1].default_value=center
    mr=t.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=r0; mr.inputs["From Max"].default_value=r1
    ma=t.nodes.new("ShaderNodeMath"); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=g; ma.inputs[2].default_value=1-g
    t.links.new(geo.outputs["Position"],vm.inputs[0]); t.links.new(vm.outputs["Value"],mr.inputs[0]); t.links.new(mr.outputs[0],ma.inputs[0]); t.links.new(ma.outputs[0],b.inputs["Alpha"])
def person(pre,cx,cy,sc,sw,pn,hr,sk,glasses=False,detail=1,coat=False):
    """one fully built figure; returns dict with root, head, arms"""
    P=[]
    def box_(n,loc,sz,m,bev=0.03,seg_=8,rot=(0,0,0)):
        o=box(pre+n,(loc[0],loc[1],loc[2]),sz,m,bev,seg_,rot,sub=detail); P.append(o); return o
    def sph_(n,loc,r,m,scl=(1,1,1),rot=(0,0,0)):
        o=sph(pre+n,loc,r,m,scl,rot); P.append(o); return o
    arm_parts={-1:[],1:[]}
    for sd in (-1,1):
        x=cx+sd*0.082
        box_("thigh%d"%sd,(x,0,0.43),(0.130,0.130,0.26),pn,0.060); sph_("knee%d"%sd,(x,-0.004,0.30),0.068,pn)
        box_("shin%d"%sd,(x,0,0.17),(0.118,0.118,0.26),pn,0.054); box_("cuff%d"%sd,(x,0,0.060),(0.132,0.132,0.030),pn,0.012,4)
        box_("shoe%d"%sd,(x+sd*0.004,-0.035,0.048),(0.140,0.240,0.085),shoe,0.045); box_("sole%d"%sd,(x+sd*0.004,-0.035,0.014),(0.146,0.245,0.028),soleM,0.012,4)
        ax=cx+sd*0.232
        arm_parts[sd]+=[sph_("shoulder%d"%sd,(cx+sd*0.185,0,1.065),0.082,sw),
          box_("uarm%d"%sd,(ax,0,0.955),(0.118,0.118,0.24),sw,0.055,8,(0,sd*0.03,0)), sph_("elbow%d"%sd,(ax+sd*0.004,0,0.835),0.066,sw),
          box_("farm%d"%sd,(ax+sd*0.008,0,0.725),(0.108,0.108,0.23),sw,0.050,8,(0,sd*0.03,0)), box_("scuff%d"%sd,(ax+sd*0.010,0,0.600),(0.120,0.120,0.040),sw,0.018,4),
          sph_("hand%d"%sd,(ax+sd*0.012,0,0.535),0.062,sk,(1,0.92,1.2)), sph_("thumb%d"%sd,(ax+sd*0.012-sd*0.046,-0.034,0.545),0.022,sk,(1,1,1.5))]
    box_("torso",(cx,0,0.88),(0.37,0.22,0.52),sw,0.10,10); box_("hem",(cx,0,0.635),(0.375,0.225,0.035),sw,0.018,4)
    box_("belt",(cx,0,0.605),(0.355,0.215,0.040),belt,0.012,4); box_("buckle",(cx,-0.110,0.605),(0.045,0.010,0.034),gold,0.004,3)
    if not coat:
        box_("pocket",(cx+0.07,-0.112,0.75),(0.09,0.012,0.07),sw,0.010,4)
        for k in range(3): P.append(cyl(pre+"btn%d"%k,(cx,-0.112,0.84-0.06*k),(cx,-0.116,0.84-0.06*k),0.009,white))
    P.append(cyl(pre+"neck",(cx,0,1.12),(cx,0,1.22),0.050,sk)); box_("collar",(cx,0,1.14),(0.17,0.12,0.05),sw,0.022,5)
    H=[]
    def hb(n,loc,sz,m,bev,seg_): H.append(box(pre+n,loc,sz,m,bev,seg_,sub=detail))
    def hs(n,loc,r,m,scl=(1,1,1),rot=(0,0,0)): H.append(sph(pre+n,loc,r,m,scl,rot))
    hb("head",(cx,0,1.37),(0.31,0.285,0.30),sk,0.085,12)
    for sd in (-1,1):
        hs("ear%d"%sd,(cx+sd*0.152,0.012,1.36),0.032,earm,(0.40,0.8,1.05))
        hs("eye%d"%sd,(cx+sd*0.068,-0.1415,1.385),0.036,white,(1,0.07,1.15)); hs("pup%d"%sd,(cx+sd*0.066,-0.1445,1.385),0.016,pup,(1,0.05,1.1))
    hs("nose",(cx,-0.1445,1.335),0.017,pup,(1,0.07,0.8))
    hb("hair",(cx,0.012,1.495),(0.325,0.30,0.12),hr,0.05,8)
    rs=random.Random(sum(map(ord,pre))*7)
    for i in range(30 if detail else 14):
        th=rs.uniform(-math.pi*0.95,math.pi*0.95); ph=rs.uniform(0.2,1.1)
        x=cx+0.155*math.sin(th)*math.sin(ph); y=0.01-0.15*math.cos(th)*math.sin(ph)*0.9; z=1.37+0.15*math.cos(ph)+0.05
        if y<-0.07 and z<1.50: continue
        hs("tuft%d"%i,(x,y,z),rs.uniform(0.020,0.032),hr,(1,1,rs.uniform(1.2,2.2)),rot=(rs.random()*3,rs.random()*3,rs.random()*3))
    for i in range(7):
        u=-1+2*i/6; hs("fr%d"%i,(cx+0.105*u,-0.130+0.02*abs(u),1.505-0.012*abs(u)),0.030,hr,(1.3,0.8,1.0),rot=(0.4,0.3*u,0))
    if glasses:
        gm=mat(pre+"gl",(0.1,0.1,0.12),0.3,0,0.4)
        for sd in (-1,1):
            bpy.ops.mesh.primitive_torus_add(location=(cx+sd*0.068,-0.150,1.385),rotation=(math.pi/2,0,0),major_radius=0.043,minor_radius=0.005,major_segments=32,minor_segments=8)
            o=bpy.context.object; o.name=pre+"gls%d"%sd; fin(o,gm,0); H.append(o)
        H.append(cyl(pre+"bridge",(cx-0.03,-0.150,1.39),(cx+0.03,-0.150,1.39),0.004,gm))
    bpy.context.view_layer.update()
    root=bpy.data.objects.new(pre+"root",None); S.collection.objects.link(root); root.location=(cx,cy,0)
    headE=bpy.data.objects.new(pre+"headE",None); S.collection.objects.link(headE); headE.location=(cx,0,1.22)
    armE={}
    for sd in (-1,1):
        e=bpy.data.objects.new(pre+"armE%d"%sd,None); S.collection.objects.link(e); e.location=(cx+sd*0.185,0,1.065); armE[sd]=e
    bpy.context.view_layer.update()
    def par(o,p): o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted()
    for sd in (-1,1):
        for o in arm_parts[sd]: par(o,armE[sd])
        par(armE[sd],root)
    for o in H: par(o,headE)
    par(headE,root)
    for o in P:
        if o.parent is None: par(o,root)
    # shift the whole figure by (0,cy) via root and scale
    root.scale=(sc,sc,sc); root.location=(cx*(1-sc)+0,cy,0)
    return dict(root=root,head=headE,arm=armE,cx=cx)
# ---------------------------------------------------------------- cheese
BLEND=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cheese.blend')
with bpy.data.libraries.load(BLEND) as (df,dt): dt.objects=["cheeseB"]
ch=dt.objects[0]; ch.name="cheese"; S.collection.objects.link(ch)
cxm=0.46; ang=math.radians(196)
ch.location=(cxm,0.05,0.025); ch.rotation_euler=(0,0,ang+0.10*math.sin(T*0.8))
for i in range(9):
    box("crumb%d"%i,(random.uniform(0.0,1.0),random.uniform(-0.45,0.25),0.03),(0.04,0.04,0.035),cheesem,0.012,3,rot=(0,0,random.random()*3),sub=0)
def pulse(t0):
    d=T-t0; return 0.05*math.sin(math.pi*d/0.35)*(1-d/0.35) if 0<=d<0.35 else 0
cs=1+max(pulse(12.61),pulse(13.13),pulse(13.65))
ch.scale=(cs,cs,cs)
# ---------------------------------------------------------------- figures
cx=-0.42
kid=person("k_",cx,0,1.0,sweater,pants,hair,skin)
bodyE=kid["root"]; headE=kid["head"]
bodyE.location.z=0.006*math.sin(T*2.4); bodyE.scale=(1,1,1+0.006*math.sin(T*2.4))
tilt=0.20*ease(seg(3.0,3.6))*(1-ease(seg(5.9,6.4)))
headE.rotation_euler=(0.04*math.sin(T*1.7),tilt+0.03*math.sin(T*1.3),0.05*ease(seg(3.0,3.6))*(1-ease(seg(5.9,6.4))))
def obj(n): return bpy.data.objects[n]
for sd in (-1,1): obj("k_pup%d"%sd).location.x+=0.012*(1-ease(seg(2.4,2.9)))
def blink(t0): d=abs(T-t0); return clamp(1-d/0.07) if d<0.07 else 0
bl=max(blink(2.1),blink(5.0),blink(10.6),blink(13.9),blink(24.0),blink(33.0),blink(41.0),blink(49.5))
for sd in (-1,1):
    for n in ("eye","pup"): obj("k_%s%d"%(n,sd)).scale.z*=(1-0.92*bl)
# belly ghost: only the middle of the body turns see-through (6.0-9.4 and again 17.2-22.2)
g=max(ease(seg(6.0,6.7))*(1-ease(seg(9.2,9.8))),ease(seg(17.0,17.7))*(1-ease(seg(21.8,22.6))))
BC=(cx,0.0,0.86)
for m in (sweater,belt): belly_alpha(m,BC,0.93*g,0.05,0.21)
if g>0.02:
    def org(n,c,em):
        m=mat(n,c,0.3,0.4,0.6); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=em*g; return m
    p_=lambda o: (setattr(o,"parent",bodyE),setattr(o,"matrix_parent_inverse",bodyE.matrix_world.inverted()))
    o1=sph("o_st",(cx+0.035,-0.012,0.935),0.055,org("ost",(0.98,0.50,0.45),1.4),(1.0,0.7,1.2),rot=(0,0.5,0)); p_(o1)
    bpy.ops.mesh.primitive_torus_add(location=(cx,-0.012,0.80),major_radius=0.052,minor_radius=0.022,major_segments=36,minor_segments=12)
    o2=bpy.context.object; o2.name="o_si"; o2.scale=(1,0.5,0.6); fin(o2,org("osi",(1.0,0.78,0.22),1.4),0); p_(o2)
    o3=sph("o_li",(cx-0.05,-0.012,0.90),0.045,org("oli",(0.65,0.22,0.15),1.0),(1.2,0.7,0.8)); p_(o3)
# bacteria dots inside the belly (17.4-22.3) and drifting around the cheese (15.2-18.5)
def dots(n,center,spread,col,sz,t0,t1,drift=0.0,parent=None):
    if not (t0<=T<=t1): return
    rs=random.Random(5); m=mat("bact%s"%n,col,0.4); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=3.0
    k=clamp(min(T-t0,t1-T)/0.5)
    for i in range(n):
        ph=rs.random(); x=center[0]+rs.uniform(-1,1)*spread[0]+0.012*math.sin(T*3+i); y=center[1]+rs.uniform(-1,1)*spread[1]
        z=center[2]+rs.uniform(-1,1)*spread[2]+drift*((T*0.35+ph)%1.0)
        o=sph("bd%s_%d"%(n,i),(x,y,z),sz*(0.7+0.6*rs.random())*k,m)
        if parent: o.parent=parent; o.matrix_parent_inverse=parent.matrix_world.inverted()
dots(90,(cx,-0.02,0.86),(0.11,0.05,0.20),(0.45,1.0,0.25),0.0075,17.4,22.5,0.0,bodyE)
dots(70,(0.46,0.0,0.30),(0.25,0.18,0.15),(0.45,1.0,0.25),0.011,15.2,19.0,0.55)
# stink fumes (23.2-30.4): rise from the shoes and from the cheese
if 23.2<=T<=30.6:
    fm=mat("fume",(0.55,0.85,0.15),0.6); fb=fm.node_tree.nodes["Principled BSDF"]; fb.inputs["Emission Color"].default_value=(0.55,0.9,0.15,1); fb.inputs["Emission Strength"].default_value=1.2; fb.inputs["Alpha"].default_value=0.55
    rs=random.Random(8); k=clamp(min(T-23.2,30.6-T)/0.6)
    for i in range(46):
        src=(cx+rs.choice((-1,1))*0.082,-0.05,0.08) if i%2==0 else (0.46+rs.uniform(-0.15,0.15),0.0,0.12)
        ph=rs.random(); u=(T*0.28+ph)%1.0
        r=(0.018+0.05*u)*k; o=sph("fm%d"%i,(src[0]+0.05*math.sin(u*9+i),src[1],src[2]+0.85*u),r,fm)
# scientist (30.7 - 38.5)
sci=None
if 31.2<=T<=38.9:
    wc=cmat("labcoat",(0.94,0.95,0.96),"n",0.7,600,0.2); sp=cmat("sci_pants",(0.22,0.24,0.30),"n",0.85,900,0.4)
    scihair=mat("scihr",(0.62,0.62,0.66),0.5,0,0.1); sk2=mat("sci_skin",(0.62,0.40,0.28),0.45,0.4,0.1,(1.0,0.35,0.2))
    sci=person("s_",0.28,0,1.0,wc,sp,scihair,sk2,glasses=True,coat=True)
    k=ease(seg(31.2,31.7))*(1-ease(seg(38.2,38.9)))
    sci["root"].scale=(k,k,k)
    sci["arm"][-1].rotation_euler.y=-(-1)*1.0*ease(seg(31.7,32.5))*(1-ease(seg(36.5,37.2)))
    sci["head"].rotation_euler=(0,0.05*math.sin(T*2),0)
    # cotton swab held toward the kid
    sw_a=ease(seg(31.7,32.5))*(1-ease(seg(36.5,37.2)))
    if sw_a>0.05:
        sm=mat("swab",(0.9,0.85,0.7),0.6); cm=mat("cot",(1,1,1),0.9)
        wob=0.012*math.sin(T*6)
        o=cyl("swabstick",(-0.28,-0.06,0.72),(-0.22+wob,-0.07,0.95),0.004,sm); sph("swabtip",(-0.22+wob,-0.07,0.96),0.012,cm)
# podium with the human cheese (35.0 - 38.6)
if 35.0<=T<=38.7:
    k=ease(seg(35.0,35.5))*(1-ease(seg(38.0,38.6)))
    pm=cmat("podium",(0.92,0.92,0.95),"n",0.5,300,0.2); pd=cyl("podium",(0.62,0.1,0.0),(0.62,0.1,0.45*k+0.001),0.25,pm)
    wheel=cyl("wheel",(0.62,0.1,0.46*k),(0.62,0.1,0.46*k+0.16*k+0.001),0.2*k+0.001,cheesem)
    sph("w_top",(0.62,0.1,0.46*k+0.16*k),0.2*k+0.001,cheesem,(1,1,0.0001))
# crowd (38.5 - 47.6)
if 39.3<=T<=48.8:
    cols=[(0.30,0.65,0.45),(0.35,0.45,0.85),(0.95,0.75,0.25),(0.75,0.40,0.75),(0.95,0.55,0.25),(0.25,0.7,0.8),(0.85,0.35,0.5),(0.5,0.6,0.3),(0.4,0.4,0.75)]
    hcols=[(0.1,0.06,0.04),(0.55,0.38,0.15),(0.8,0.6,0.25),(0.18,0.1,0.06),(0.62,0.62,0.66),(0.08,0.05,0.04)]
    scols=[(0.93,0.62,0.46),(0.75,0.5,0.36),(0.55,0.36,0.26),(0.97,0.72,0.58)]
    rs=random.Random(3); pos=[(-1.3,1.2),(-0.65,1.2),(0.0,1.35),(0.65,1.2),(1.3,1.2),(-1.0,2.4),(-0.35,2.5),(0.35,2.5),(1.0,2.4)]
    k_all=ease(seg(39.3,39.9))*(1-ease(seg(48.0,48.8)))
    for i,(px,py) in enumerate(pos):
        kk=clamp(k_all*1.4-i*0.05)
        sw_=cmat("cw%d"%i,cols[i],"knit",0.9,260,0.8); pn_=cmat("cp%d"%i,(0.25,0.28,0.4),"n",0.85,900,0.4)
        hr_=mat("ch%d"%i,hcols[i%6],0.5); sk_=mat("cs%d"%i,scols[i%4],0.45,0.3,0.1,(1.0,0.35,0.2))
        pr=person("c%d_"%i,px,py,0.95,sw_,pn_,hr_,sk_,glasses=(i==2),detail=0)
        pr["root"].scale=(0.95*kk,0.95*kk,0.95*kk); pr["head"].rotation_euler=(0,0.06*math.sin(T*1.6+i),0)
# cheese hat on the kid (48.3 -)
if T>=48.9:
    hat=ch.copy(); S.collection.objects.link(hat); hat.parent=headE; hat.matrix_parent_inverse=headE.matrix_world.inverted()
    k=ease(seg(49.2,49.7))
    hat.location=(cx,0.0,1.60); hat.rotation_euler=(0,0,math.radians(20)); hat.scale=(0.30*k,0.30*k,0.30*k)
    ch.scale=(0.001,0.001,0.001)
if T>=30.6 and T<48.9: ch.scale=(0.001,0.001,0.001)
if T>=47.9 and False: pass
# ---------------------------------------------------------------- lights
def area(n,loc,tgt,e,size,col):
    L=bpy.data.lights.new(n,'AREA'); L.energy=e; L.size=size; L.color=col; o=bpy.data.objects.new(n,L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area("key",(-2.6,-3.2,3.0),(0,0,0.8),330,2.2,(1.0,0.90,0.76)); area("rim",(2.8,2.6,2.4),(0,0,0.9),260,2.0,(0.62,0.80,1.0)); area("fill",(1.6,-3.6,1.0),(0,0,0.7),70,4.0,(0.85,0.90,1.0))
# ---------------------------------------------------------------- camera path (never stops)
KEYS=[(0.0,(-0.5,-5.3,1.05),(-0.05,0,0.80)),(3.0,(0.2,-4.8,0.95),(0.0,0,0.80)),(6.0,(0.6,-4.9,0.85),(-0.1,0,0.85)),(9.3,(-0.1,-4.8,1.10),(-0.05,0,0.85)),
 (12.0,(0.5,-4.7,0.95),(0.3,0,0.70)),(15.0,(0.4,-4.8,0.90),(0.35,0,0.70)),(18.5,(0.0,-4.9,1.00),(-0.2,0,0.85)),(22.0,(-0.2,-4.4,0.70),(-0.3,0,0.50)),
 (26.0,(0.2,-4.6,0.80),(0.0,0,0.60)),(30.4,(0.0,-5.0,1.00),(-0.1,0,0.80)),(34.0,(-0.3,-5.0,1.00),(-0.1,0,0.85)),(36.5,(0.3,-4.8,0.90),(0.35,0,0.65)),
 (38.5,(0.0,-6.2,1.30),(0.0,0.5,0.80)),(43.0,(0.6,-6.3,1.20),(0.2,1.0,0.80)),(47.5,(-0.2,-5.3,1.05),(-0.4,0,0.90)),(53.0,(0.0,-4.9,1.00),(-0.3,0,0.95))]
def cr(p0,p1,p2,p3,u): return tuple(0.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3) for a,b,c,d in zip(p0,p1,p2,p3))
def sample(T):
    T=clamp(T,0,KEYS[-1][0]); i=0
    while i<len(KEYS)-2 and T>KEYS[i+1][0]: i+=1
    u=(T-KEYS[i][0])/(KEYS[i+1][0]-KEYS[i][0]); gg=lambda j:KEYS[max(0,min(len(KEYS)-1,j))]
    return [cr(gg(i-1)[k],gg(i)[k],gg(i+1)[k],gg(i+2)[k],u) for k in (1,2)]
loc,tgt=sample(T)
bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; S.camera=cam
cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=40
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; cam.data.dof.aperture_fstop=4.5
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.denoiser="OPENIMAGEDENOISE"; S.cycles.denoising_prefilter="ACCURATE"; S.cycles.max_bounces=6
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=-0.35
S.render.filepath=OUT
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
bpy.context.view_layer.update()
def scr(v):
    p=w2c(S,cam,Vector(v)); return [p.x,1-p.y]
meta={"head":scr((cx,0,1.62)),"cheese":scr((0.46,0.05,0.75)),"belly":scr(BC),"shoe":scr((cx,-0.04,0.08)),"podium":scr((0.62,0.1,0.75)),"sci":scr((0.28,0,1.62)),
      "crowd":[scr((px,py,1.55)) for px,py in [(-1.3,1.2),(-0.65,1.2),(0.0,1.35),(0.65,1.2),(1.3,1.2),(-1.0,2.4),(-0.35,2.5),(0.35,2.5),(1.0,2.4)]]}
json.dump(meta,open(OUT.replace(".png",".json"),"w"))
bpy.ops.render.render(write_still=True)
