import os
import bpy, bmesh, math, sys, random
from mathutils import Vector
FRAME=int(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]); random.seed(7)
T=FRAME/30.0
LOCS=[(0,9.2,"studio"),(9.2,15.5,"cellar"),(15.5,22.9,"micro"),(22.9,31.2,"locker"),(31.2,35.0,"lab"),(35.0,39.2,"stage"),(39.2,48.8,"class"),(48.8,999,"studio")]
if os.environ.get('INS'): LOCS=[(0,999,'cellar')]
LOC=[n for a,b,n in LOCS if a<=T<b][0]
LS=[a for a,b,n in LOCS if a<=T<b][0]; LE=[min(b,53.0) for a,b,n in LOCS if a<=T<b][0]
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
if LOC=="studio":
    bpy.ops.mesh.primitive_cylinder_add(location=(0,0.2,0.012),radius=1.7,depth=0.025,vertices=96); rg=bpy.context.object
    rm=mat("rg",(0.30,0.55,0.70),0.95); tex(rm,"n",700,1.2,0.006); fin(rg,rm,1)
w=S.world=bpy.data.worlds.new("w"); w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; bg=n["Background"]
tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); rp=n.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color=(0.98,0.82,0.62,1); rp.color_ramp.elements[1].color=(0.40,0.62,0.86,1)
l.new(tc.outputs["Generated"],sp.inputs[0]); l.new(sp.outputs["Z"],rp.inputs["Fac"]); l.new(rp.outputs["Color"],bg.inputs[0]); bg.inputs[1].default_value={'studio':0.35,'micro':0.02,'stage':0.03}.get(LOC,0.22)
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
def person(pre,X,Y,sc,sw,pn,hr,sk,glasses=False,detail=1,coat=False):
    cx=0.0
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
    root=bpy.data.objects.new(pre+"root",None); S.collection.objects.link(root); root.location=(0,0,0)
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
    root.scale=(sc,sc,sc); root.location=(X,Y,0)
    return dict(root=root,head=headE,arm=armE,cx=cx)
# ================================================================ locations
def slab(n,loc,sz,m,bev=0.01):
    return box(n,loc,sz,m,bev,2,sub=0)
def room(wall,floor,wtex="n",wsc=40,ws=0.3,ftex="n",fsc=40,fs=0.3,W=3.6,back=2.4):
    wm=cmat("wall_"+LOC,wall,wtex,0.85,wsc,ws); fm=cmat("floor_"+LOC,floor,ftex,0.6,fsc,fs)
    slab("fl",(0,-2.2,-0.046),(2*W,10.5,0.1),fm); slab("bw",(0,back+0.05,1.7),(2*W,0.1,3.6),wm)
    slab("lw",(-W,-2.2,1.7),(0.1,10.5,3.6),wm); slab("rw",(W,-2.2,1.7),(0.1,10.5,3.6),wm)
def darkdome(col,em):
    m=bpy.data.materials.new("dome"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=em
    bpy.ops.mesh.primitive_uv_sphere_add(location=(0,0.5,1),radius=11,segments=32,ring_count=16); o=bpy.context.object; o.name="dome"; o.data.materials.append(m)
glow=lambda n,col,em,al=1.0: _glow(n,col,em,al)
_gm={}
def _glow(n,col,em,al):
    if n not in _gm:
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value=(*col,1); b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=em; b.inputs["Alpha"].default_value=al; b.inputs["Roughness"].default_value=0.4
        _gm[n]=m
    return _gm[n]
wood=cmat("wood",(0.50,0.30,0.14),"knit",0.7,40,0.5); steel=mat("steel",(0.75,0.78,0.80),0.25,0,0.0); steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=0.9
light_extra=[]
def addlight(kind,loc,tgt,e,col,size=1.0,spot=0.8):
    L=bpy.data.lights.new("x%d"%len(light_extra),kind); L.energy=e; L.color=col
    if kind=='AREA': L.size=size
    if kind=='SPOT': L.spot_size=spot; L.spot_blend=0.5
    if kind=='POINT': L.shadow_soft_size=0.15
    o=bpy.data.objects.new("x%d"%len(light_extra),L); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); light_extra.append(o)
KX={"studio":0.0,"cellar":-0.40,"micro":0.0,"locker":-0.75,"lab":-0.75,"stage":-1.0,"class":0.0}[LOC]
CHP={"studio":(0.46,0.05,0.025),"cellar":(0.95,0.15,0.455),"micro":(0.95,0.1,0.03),"locker":(0.95,0.5,0.43)}
if LOC=="cellar":
    room((0.36,0.32,0.28),(0.30,0.22,0.15),"n",25,0.9,"n",30,0.4)
    for zz in (0.55,1.15,1.75):
        slab("shelf%d"%int(zz*10),(0,2.1,zz),(6.8,0.55,0.07),wood)
        rs=random.Random(int(zz*10)); x=-3.0
        while x<3.0:
            r=rs.uniform(0.17,0.25); h=rs.uniform(0.10,0.17)
            cyl("w%d_%d"%(int(zz*10),int(x*10)),(x,2.05,zz+0.035),(x,2.05,zz+0.035+h),r,rind)
            cyl("wt%d_%d"%(int(zz*10),int(x*10)),(x,2.05,zz+0.035),(x,2.05,zz+0.037+h),r*0.93,cheesem)
            x+=2*r+0.05
    slab("tbl",(0.95,0.15,0.40),(0.95,0.7,0.06),wood)
    for dx in (-0.4,0.4):
        for dy in (-0.25,0.25): slab("tl%d%d"%(dx*10,dy*10),(0.95+dx,0.15+dy,0.2),(0.07,0.07,0.4),wood)
    for k in range(3): cyl("bar%d"%k,(-2.3+k*0.0,1.7,0.0),(-2.3,1.7,0.8),0.26,wood) if k==0 else None
    addlight('POINT',(0.6,-0.6,1.7),(0.9,0.15,0.8),160,(1.0,0.62,0.30))
if LOC=="micro":
    darkdome((0.02,0.18,0.20),0.30)
    dm=bpy.data.materials.new("dish"); dm.use_nodes=True; db=dm.node_tree.nodes["Principled BSDF"]; db.inputs["Base Color"].default_value=(0.20,0.45,0.50,1); db.inputs["Roughness"].default_value=0.08; db.inputs["Transmission Weight"].default_value=0.7
    bpy.ops.mesh.primitive_cylinder_add(location=(0,0.2,0.02),radius=1.8,depth=0.04,vertices=96); d=bpy.context.object; d.name="dish"; fin(d,dm,0)
    addlight('POINT',(-1.5,-2.5,2.2),(0,0.3,0.8),90,(0.35,1.0,0.55))
    k=ease(seg(LS,LS+1.0)); rs=random.Random(11); gm=glow("bac",(0.50,1.0,0.20),2.2)
    for i in range(170):
        x=rs.uniform(-2.2,2.2); y=rs.uniform(-1.5,2.2); z=rs.uniform(0.1,2.6); ph=rs.uniform(0,6.28); rr=rs.uniform(0.010,0.026)*(1.7 if i<12 else 1)
        o=sph("bm%d"%i,(x+0.10*math.sin(T*0.9+ph),y+0.08*math.cos(T*0.7+ph),z+0.12*math.sin(T*0.6+ph*2)),rr*k,gm,(1,1,2.4),rot=(rs.random()*3,rs.random()*3,rs.random()*3))
if LOC=="locker":
    room((0.40,0.58,0.60),(0.42,0.42,0.40),"n",60,0.3,"n",50,0.2)
    lc=[cmat("lk0",(0.20,0.48,0.62),"n",0.4,60,0.2),cmat("lk1",(0.85,0.45,0.18),"n",0.4,60,0.2)]
    for i in range(9):
        x=-2.2+i*0.55; slab("lk%d"%i,(x,2.1,1.0),(0.5,0.45,2.0),lc[i%2],0.012)
        for j in range(4): slab("vt%d_%d"%(i,j),(x,1.88,1.72+j*0.06),(0.28,0.01,0.02),pup)
        slab("hd%d"%i,(x+0.15,1.88,1.1),(0.03,0.02,0.14),steel)
    slab("bench",(0.95,0.5,0.40),(1.5,0.42,0.06),wood)
    for dx in (-0.65,0.65): slab("bl%d"%dx,(0.95+dx,0.5,0.2),(0.06,0.36,0.4),steel)
    sm=cmat("sock",(0.92,0.92,0.85),"knit",0.9,200,0.6)
    for i,(sx,sy) in enumerate(((0.3,-0.9),(1.5,-0.5),(-1.7,0.6))): sph("sock%d"%i,(sx,sy,0.04),0.07,sm,(1.6,0.7,0.55),rot=(0,0,i))
    addlight('AREA',(0,-2,3.2),(0,0.5,0.5),170,(0.9,1.0,0.95),3.0)
if LOC=="lab":
    room((0.70,0.78,0.80),(0.42,0.46,0.48),"n",80,0.12,"n",40,0.12)
    slab("bench",(0.6,1.8,0.45),(4.2,0.8,0.9),cmat("benchm",(0.85,0.87,0.88),"n",0.4,30,0.1)); slab("btop",(0.6,1.8,0.915),(4.3,0.85,0.04),pants)
    gl=mat("agar",(0.95,0.85,0.50),0.2,0,0.6); gr=glow("colony",(0.4,0.9,0.2),1.5)
    for i in range(6):
        x=-1.0+i*0.5; cyl("pd%d"%i,(x,1.7,0.935),(x,1.7,0.95),0.11,gl)
        rs=random.Random(i)
        for j in range(5): sph("col%d_%d"%(i,j),(x+rs.uniform(-0.06,0.06),1.7+rs.uniform(-0.06,0.06),0.953),0.012,gr,(1,1,0.4))
    for i in range(5): cyl("tt%d"%i,(1.7+i*0.07,1.7,0.94),(1.7+i*0.07,1.7,1.12),0.025,mat("tb%d"%i,(0.8,0.9,1.0),0.1,0,0.5))
    slab("mic1",(2.3,1.8,0.98),(0.2,0.22,0.1),steel); cyl("mic2",(2.3,1.8,0.98),(2.3,1.72,1.3),0.04,steel)
    addlight('AREA',(0,-2,3.4),(0,0.5,0.8),130,(1.0,1.0,1.0),3.0)
if LOC=="stage":
    darkdome((0.04,0.03,0.08),0.5)
    sf=mat("stagef",(0.10,0.08,0.14),0.18,0,0.8); bpy.ops.mesh.primitive_cylinder_add(location=(0,0.3,0.0),radius=3.4,depth=0.06,vertices=96); st=bpy.context.object; st.name="stage"; fin(st,sf,0)
    pm=mat("podium",(0.10,0.12,0.30),0.35,0,0.5); cyl("pod",(0.6,0.3,0.0),(0.6,0.3,0.46),0.27,pm)
    cyl("whr",(0.6,0.3,0.46),(0.6,0.3,0.68),0.30,rind); cyl("wht",(0.6,0.3,0.46),(0.6,0.3,0.6825),0.28,cheesem)
    addlight('SPOT',(0.6,-1.0,4.0),(0.2,0.3,0.6),2400,(1.0,0.95,0.85),1,0.65); addlight('SPOT',(-1.4,-1.5,4.0),(-0.9,0,0.9),1200,(0.6,0.7,1.0),1,0.6)
    rs=random.Random(4); cols=[(0.95,0.2,0.3),(0.2,0.6,0.95),(0.95,0.8,0.2),(0.3,0.85,0.4),(0.8,0.3,0.9)]
    tt=T-35.4
    if tt>0:
        for i in range(60):
            x=rs.uniform(-1.8,1.8); y=rs.uniform(-0.8,1.2); sp=rs.uniform(0.6,1.1); z0=rs.uniform(2.6,4.0)
            z=(z0-sp*tt)%3.2+0.02; o=slab("cf%d"%i,(x+0.1*math.sin(tt*3+i),y,z),(0.05,0.03,0.008),glow("cf%d"%(i%5),cols[i%5],0.7)); o.rotation_euler=(tt*4+i,tt*3,i)
if LOC=="class":
    room((0.93,0.86,0.66),(0.55,0.38,0.22),"n",50,0.2,"knit",30,0.4)
    slab("bb",(0,2.3,1.75),(3.4,0.05,1.2),cmat("board",(0.12,0.30,0.22),"n",0.8,100,0.1),0.02); slab("bbf",(0,2.33,1.75),(3.55,0.03,1.35),wood)
    for i,(txt) in enumerate((-0.9,-0.3,0.3,0.9)): slab("ch%d"%i,(txt,2.25,1.75),(0.35,0.01,0.03),white)
    addlight('AREA',(0,-2.5,3.4),(0,0.6,0.8),520,(1.0,0.97,0.9),3.5)
if LOC=="studio" and T>=48.8: pass
# ================================================================ cheese
BLEND=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cheese.blend')
with bpy.data.libraries.load(BLEND) as (df,dt): dt.objects=["cheeseB"]
ch=dt.objects[0]; ch.name="cheese"; S.collection.objects.link(ch)
def pulse(t0):
    d=T-t0; return 0.05*math.sin(math.pi*d/0.35)*(1-d/0.35) if 0<=d<0.35 else 0
if LOC in CHP and not (LOC=="studio" and T>=48.8):
    ch.location=CHP[LOC]; ch.rotation_euler=(0,0,math.radians(196)+0.10*math.sin(T*0.8))
    cs=1+max(pulse(12.61),pulse(13.13),pulse(13.65)); ch.scale=(cs,cs,cs)
    if LOC=="studio":
        for i in range(9): box("crumb%d"%i,(random.uniform(0.0,1.0),random.uniform(-0.45,0.25),0.03),(0.04,0.04,0.035),cheesem,0.012,3,rot=(0,0,random.random()*3),sub=0)
else:
    ch.location=(0,0,-5); ch.scale=(0.001,0.001,0.001)
# ================================================================ figures
vis=(LOC!="class")
kid=person("k_",KX,0,1.0 if vis else 0.001,sweater,pants,hair,skin)
bodyE=kid["root"]; headE=kid["head"]
if vis: bodyE.location.z=0.006*math.sin(T*2.4); bodyE.scale=(1,1,1+0.006*math.sin(T*2.4))
tilt=0.20*ease(seg(3.0,3.6))*(1-ease(seg(5.9,6.4))) if LOC=="studio" and T<9.2 else 0
headE.rotation_euler=(0.04*math.sin(T*1.7),tilt+0.03*math.sin(T*1.3),0.05*tilt/0.2)
def obj(n): return bpy.data.objects[n]
for sd in (-1,1): obj("k_pup%d"%sd).location.x+=0.012*(1-ease(seg(2.4,2.9)))
def blink(t0): d=abs(T-t0); return clamp(1-d/0.07) if d<0.07 else 0
bl=max(blink(2.1),blink(5.0),blink(10.6),blink(13.9),blink(24.0),blink(33.0),blink(41.0),blink(49.5))
for sd in (-1,1):
    for n in ("eye","pup"): obj("k_%s%d"%(n,sd)).scale.z*=(1-0.92*bl)
if LOC=="lab": kid["arm"][-1].rotation_euler.y=0.0
g=ease(seg(6.0,6.7))*(1-ease(seg(8.6,9.2))) if LOC=="studio" and T<9.2 else (ease(seg(17.0,17.7))*(1-ease(seg(21.9,22.7))) if LOC=="micro" else 0.0)
BC=(KX,0.0,0.86)
if LOC=="studio": 
    for m in (sweater,belt): belly_alpha(m,(KX,0.0,0.84),1.0*g,0.16,0.34)
else:
    for m in (sweater,belt): belly_alpha(m,BC,0.95*g,0.05,0.22)
if g>0.02:
    def org(n,c,em):
        m=mat(n,c,0.3,0.4,0.6); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=em*g; return m
    p_=lambda o: (setattr(o,"parent",bodyE),setattr(o,"matrix_parent_inverse",bodyE.matrix_world.inverted()))
    o1=sph("o_st",(KX+0.04,-0.012,0.93),0.065,org("ost",(0.98,0.50,0.45),3.0),(1.0,0.7,1.2),rot=(0,0.5,0)); p_(o1)
    bpy.ops.mesh.primitive_torus_add(location=(KX,-0.012,0.79),major_radius=0.060,minor_radius=0.026,major_segments=36,minor_segments=12)
    o2=bpy.context.object; o2.name="o_si"; o2.scale=(1,0.5,0.6); fin(o2,org("osi",(1.0,0.78,0.22),3.0),0); p_(o2)
    o3=sph("o_li",(KX-0.06,-0.012,0.90),0.055,org("oli",(0.70,0.22,0.15),2.2),(1.2,0.7,0.8)); p_(o3)
    o4=sph("o_ht",(KX+0.02,-0.015,1.0),0.032,org("oht",(1.0,0.2,0.3),3.5),(1,0.8,1.1)); p_(o4)
if LOC=="micro" and 17.4<=T<=22.8:
    rs=random.Random(5); bm_=glow("bbel",(0.50,1.0,0.20),3.0); k=clamp(min(T-17.4,22.8-T)/0.5)
    for i in range(110):
        x=KX+rs.uniform(-1,1)*0.10; y=-0.02+rs.uniform(-1,1)*0.045; z=0.86+rs.uniform(-1,1)*0.17; ph=rs.random()
        o=sph("bd%d"%i,(x+0.010*math.sin(T*3+i),y,z+0.008*math.cos(T*2.5+i)),0.012*(0.7+0.6*ph)*k,bm_,(1,1,1.8),rot=(rs.random()*3,rs.random()*3,0)); o.parent=bodyE; o.matrix_parent_inverse=bodyE.matrix_world.inverted()
if LOC=="locker":
    fm=glow("fume",(0.55,0.85,0.2),0.35,0.28); rs=random.Random(8); k=clamp(min(T-23.2,31.0-T)/0.6)
    for i in range(90):
        src=(KX+rs.choice((-1,1))*0.082,-0.05,0.08) if i%2==0 else (0.95+rs.uniform(-0.15,0.15),0.5,0.5)
        ph=rs.random(); u=(T*0.26+ph)%1.0; r=(0.012+0.045*u)*k
        sph("fm%d"%i,(src[0]+0.06*math.sin(u*9+i),src[1]+0.03*math.cos(u*7+i),src[2]+0.9*u),r,fm)
sci=None
if LOC in ("lab","stage"):
    wc=cmat("labcoat",(0.94,0.95,0.96),"n",0.7,600,0.2); sp=cmat("sci_pants",(0.22,0.24,0.30),"n",0.85,900,0.4)
    scihair=mat("scihr",(0.62,0.62,0.66),0.5,0,0.1); sk2=mat("sci_skin",(0.62,0.40,0.28),0.45,0.4,0.1,(1.0,0.35,0.2))
    SX=0.45 if LOC=="lab" else -0.25
    k=1.0 if LOC=="stage" else ease(seg(LS,LS+0.5))
    sci=person("s_",SX,0,max(k,0.001),wc,sp,scihair,sk2,glasses=True,coat=True)
    sci["head"].rotation_euler=(0,0.05*math.sin(T*2),0)
    if LOC=="lab":
        a=ease(seg(LS+0.5,LS+1.4))*(1-ease(seg(LE-1.0,LE-0.2)))
        sci["arm"][-1].rotation_euler.y=1.25*a
        if a>0.05:
            sm=mat("swab",(0.9,0.85,0.7),0.6); cm=mat("cot",(1,1,1),0.9); wob=0.012*math.sin(T*6)
            hx=SX-0.185-0.58*math.sin(1.25*a); hz=1.065-0.58*math.cos(1.25*a)
            cyl("swabstick",(hx+0.12,-0.06,hz-0.02),(hx+wob,-0.07,hz+0.02),0.004,sm); sph("swabtip",(hx+wob-0.01,-0.07,hz+0.025),0.013,cm)
    else:
        sci["arm"][-1].rotation_euler.y=0.9+0.12*math.sin(T*5)
        sci["arm"][1].rotation_euler.y=-0.9-0.12*math.sin(T*5+1)
if LOC=="class":
    cols=[(0.30,0.65,0.45),(0.35,0.45,0.85),(0.95,0.75,0.25),(0.75,0.40,0.75),(0.95,0.55,0.25),(0.25,0.7,0.8),(0.85,0.35,0.5),(0.5,0.6,0.3),(0.4,0.4,0.75)]
    hcols=[(0.1,0.06,0.04),(0.55,0.38,0.15),(0.8,0.6,0.25),(0.18,0.1,0.06),(0.62,0.62,0.66),(0.08,0.05,0.04)]
    scols=[(0.93,0.62,0.46),(0.75,0.5,0.36),(0.55,0.36,0.26),(0.97,0.72,0.58)]
    pos=[(-1.05,0.3),(-0.35,0.3),(0.35,0.3),(1.05,0.3),(-1.3,1.3),(-0.65,1.3),(0.0,1.3),(0.65,1.3),(1.3,1.3)]
    for i,(px,py) in enumerate(pos):
        kk=clamp(ease(seg(LS,LS+0.4+0.04*i)))
        sw_=cmat("cw%d"%i,cols[i],"knit",0.9,260,0.8); pn_=cmat("cp%d"%i,(0.25,0.28,0.4),"n",0.85,900,0.4)
        hr_=mat("ch%d"%i,hcols[i%6],0.5); sk_=mat("cs%d"%i,scols[i%4],0.45,0.3,0.1,(1.0,0.35,0.2))
        pr=person("c%d_"%i,px,py,0.9*max(kk,0.001),sw_,pn_,hr_,sk_,glasses=(i==2),detail=0)
        pr["head"].rotation_euler=(0,0.10*math.sin(T*1.6+i),0)
if LOC=="studio" and T>=48.8:
    k=ease(seg(49.2,49.8))
    bm_=bmesh.new(); w_,d_,h_=0.17,0.11,0.26
    v=[bm_.verts.new(p) for p in ((-w_,-d_,0),(w_,-d_,0),(w_,d_,0),(-w_,d_,0),(0.0,-d_,h_),(0.0,d_,h_))]
    for f in ((0,1,4),(3,5,2),(0,4,5,3),(1,2,5,4),(0,3,2,1)): bm_.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces[:]); me=bpy.data.meshes.new("hat"); bm_.to_mesh(me); bm_.free(); hat=bpy.data.objects.new("hat",me); S.collection.objects.link(hat)
    bv=hat.modifiers.new("b",'BEVEL'); bv.width=0.02; bv.segments=4; fin(hat,cheesem,1)
    hat.location=(0,0,1.53+0.02*math.sin(T*3)); hat.rotation_euler=(0,0,0.15); hat.scale=(max(k,0.001),)*3
    hat.parent=headE; hat.matrix_parent_inverse=headE.matrix_world.inverted()
    for hx_,hz_ in ((-0.05,0.07),(0.06,0.12),(0.0,0.05)): sph("hh%d"%int(hx_*100),(hx_,-d_-0.002,1.53+hz_),0.022*k+0.0005,inner,(1,0.3,1))
# ================================================================ lights
def area(n,loc,tgt,e,size,col):
    L=bpy.data.lights.new(n,'AREA'); L.energy=e; L.size=size; L.color=col; o=bpy.data.objects.new(n,L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sc_=1.0 if LOC in("studio",) else (0.55 if LOC in("cellar","locker","lab","class") else 0.35)
area("key",(-2.6,-3.2,3.0),(0,0,0.8),330*sc_,2.2,(1.0,0.90,0.76)); area("rim",(2.8,2.6,2.4),(0,0,0.9),260*sc_,2.0,(0.62,0.80,1.0)); area("fill",(1.6,-3.6,1.0),(0,0,0.7),70*sc_,4.0,(0.85,0.90,1.0))
# ================================================================ camera (each location has its own path; hard cut between them)
CAMK={"studio":[(0.0,(-0.5,-5.3,1.05),(-0.05,0,0.80)),(3.0,(0.2,-4.8,0.95),(0.0,0,0.80)),(6.0,(0.6,-4.9,0.85),(-0.1,0,0.85)),(9.2,(-0.1,-4.8,1.10),(-0.05,0,0.85))],
 "cellar":[(9.2,(-0.9,-4.6,1.15),(0.2,0.3,0.95)),(12.3,(-0.1,-4.4,1.10),(0.25,0.3,0.95)),(15.5,(0.4,-4.2,1.15),(0.35,0.3,0.95)),(17.8,(-0.1,-3.9,1.25),(-0.2,0.3,1.0)),(20.0,(-0.45,-3.6,1.30),(-0.4,0.3,1.05))],
 "micro":[(15.5,(0.0,-4.5,0.80),(0.0,0.3,0.75)),(19.0,(0.3,-4.2,0.90),(0.0,0.3,0.85)),(22.9,(-0.2,-3.8,0.95),(0.0,0.3,0.85))],
 "locker":[(22.9,(-1.0,-4.8,0.90),(-0.1,0.5,0.80)),(27.0,(0.0,-4.6,0.80),(0.1,0.5,0.75)),(31.2,(0.8,-4.7,0.90),(0.2,0.5,0.80))],
 "lab":[(31.2,(-0.6,-4.6,1.10),(-0.1,0.4,0.85)),(35.0,(0.0,-4.4,1.00),(0.0,0.4,0.85))],
 "stage":[(35.0,(0.5,-4.8,0.60),(-0.2,0.3,0.75)),(39.2,(0.0,-4.4,0.90),(-0.2,0.3,0.85))],
 "class":[(39.2,(0.0,-6.0,1.20),(0,0.8,0.90)),(44.0,(0.4,-5.6,1.00),(0,0.8,0.90)),(48.8,(0.0,-5.0,1.10),(0,0.8,0.90))]}
KEYS=CAMK["studio"] if LOC=="studio" and T<9.2 else (CAMK[LOC] if LOC!="studio" else [(48.8,(-0.4,-5.0,1.10),(0,0,0.95)),(53.0,(0.0,-4.4,1.20),(0,0,1.00))])
def cr(p0,p1,p2,p3,u): return tuple(0.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3) for a,b,c,d in zip(p0,p1,p2,p3))
def sample(T):
    T=clamp(T,KEYS[0][0],KEYS[-1][0]); i=0
    while i<len(KEYS)-2 and T>KEYS[i+1][0]: i+=1
    u=(T-KEYS[i][0])/(KEYS[i+1][0]-KEYS[i][0]); gg=lambda j:KEYS[max(0,min(len(KEYS)-1,j))]
    return [cr(gg(i-1)[k],gg(i)[k],gg(i+1)[k],gg(i+2)[k],u) for k in (1,2)]
loc,tgt=sample(T)
bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; S.camera=cam
cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=40
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; cam.data.dof.aperture_fstop=4.5
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.denoiser="OPENIMAGEDENOISE"; S.cycles.denoising_prefilter="ACCURATE"; S.cycles.max_bounces=6
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=-0.35 if LOC=="studio" else -0.15
S.render.filepath=OUT
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
bpy.context.view_layer.update()
def scr(v):
    p=w2c(S,cam,Vector(v)); return [p.x,1-p.y]
chp=ch.location
meta={"loc":LOC,"head":scr((KX,0,1.62)),"cheese":scr((chp[0],chp[1],chp[2]+0.35)),"belly":scr(BC),
      "crowd":([scr((px,py,1.62*0.9+0.12)) for px,py in [(-1.05,0.3),(-0.35,0.3),(0.35,0.3),(1.05,0.3),(-1.3,1.3),(-0.65,1.3),(0.0,1.3),(0.65,1.3),(1.3,1.3)]] if LOC=="class" else [])}
json.dump(meta,open(OUT.replace(".png",".json"),"w"))
bpy.ops.render.render(write_still=True)
