import os
import bpy, bmesh, math, sys, random
from mathutils import Vector
ANG=float(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]); random.seed(7)
LOC="avatar"
STYLE=sys.argv[6] if len(sys.argv)>6 else "strands"
ANIME=(STYLE=="anime"); MASS=(STYLE=="mass" or STYLE.startswith("s"))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
clamp=lambda v,a=0.0,b=1.0: max(a,min(b,v))
def tex(m,kind,scale,strength,dist=0.003,mix=None):
    t=m.node_tree; b=t.nodes["Principled BSDF"]; tc=t.nodes.new("ShaderNodeTexCoord")
    if kind=="knit":
        w=t.nodes.new("ShaderNodeTexWave"); w.wave_type='BANDS'; w.bands_direction='Z'; w.inputs["Scale"].default_value=scale; w.inputs["Distortion"].default_value=2.5; w.inputs["Detail"].default_value=2
        w2=t.nodes.new("ShaderNodeTexWave"); w2.wave_type='BANDS'; w2.bands_direction='X'; w2.inputs["Scale"].default_value=scale*0.8
        mx=t.nodes.new("ShaderNodeMath"); mx.operation='MULTIPLY'
        t.links.new(tc.outputs["Object"],w.inputs["Vector"]); t.links.new(tc.outputs["Object"],w2.inputs["Vector"])
        t.links.new(w.outputs["Fac"],mx.inputs[0]); t.links.new(w2.outputs["Fac"],mx.inputs[1]); h=mx.outputs[0]
    elif kind=="fold":
        w=t.nodes.new("ShaderNodeTexWave"); w.wave_type='BANDS'; w.bands_direction='Z'; w.inputs["Scale"].default_value=scale; w.inputs["Distortion"].default_value=6.0; w.inputs["Detail"].default_value=3; w.inputs["Detail Scale"].default_value=2.0
        t.links.new(tc.outputs["Object"],w.inputs["Vector"]); h=w.outputs["Fac"]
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
skin=mat("skin",(0.85,0.54,0.38),0.42,0.5,0.12,(1.0,0.35,0.2)); tex(skin,"n",300,0.12,0.0004)
sweater=mat("sw",(0.86,0.24,0.26),0.95,0.0,0.0,spec=0.2); tex(sweater,"knit",260,0.9,0.004); tex(sweater,"fold",7,0.18,0.006)
pants=mat("pn",(0.20,0.30,0.27),0.85,0,0,spec=0.2); tex(pants,"n",900,0.5,0.002); tex(pants,"fold",6,0.15,0.005)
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
cap=mat("cp",(0.97,0.30,0.25),0.4,0,0.4); earm=mat("er",(0.82,0.47,0.34),0.5,0.0,0.05); 
HAIR_TONES=[(0.40,0.25,0.11)]*5
hrd=mat("hrd",(0.40,0.25,0.11),0.5,0,0.15)
_t=hrd.node_tree; _b=_t.nodes["Principled BSDF"]; _tc=_t.nodes.new("ShaderNodeTexCoord"); _mp=_t.nodes.new("ShaderNodeMapping"); _mp.inputs["Scale"].default_value=(1,1,0.04)
_n=_t.nodes.new("ShaderNodeTexNoise"); _n.inputs["Scale"].default_value=1100; _n.inputs["Detail"].default_value=5
_bp=_t.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=0.9; _bp.inputs["Distance"].default_value=0.004
_t.links.new(_tc.outputs["Object"],_mp.inputs["Vector"]); _t.links.new(_mp.outputs["Vector"],_n.inputs["Vector"]); _t.links.new(_n.outputs["Fac"],_bp.inputs["Height"]); _t.links.new(_bp.outputs["Normal"],_b.inputs["Normal"])
_cr=_t.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color=(0.40,0.25,0.11,1); _cr.color_ramp.elements[1].color=(0.40,0.25,0.11,1)
_t.links.new(_n.outputs["Fac"],_cr.inputs["Fac"]); _t.links.new(_cr.outputs["Color"],_b.inputs["Base Color"])
def hlf(x,y):
    if y>=0:
        sv=min(1.0,y/0.14); return 1.425-0.095*sv*(1.0-0.55*min(1.0,abs(x)/0.15)**2)
    t=min(1.0,-y/0.10); top=1.42+0.07*max(0.0,min(1.0,(0.14-abs(x))/0.06))
    return 1.425+(top-1.425)*t
def keep(p):
    return p[2]>=hlf(p[0],p[1])
def _sm(t): t=min(1.0,max(0.0,t)); return t*t*(3-2*t)
def hlm(x,y):
    ax=abs(x); st=STYLE
    if st=="s1": fr=1.484-0.030*_sm((ax-0.07)/0.08); sd=1.425; bk=1.355
    elif st=="s2": fr=1.482-0.030*_sm((ax-0.07)/0.08)-0.022*_sm((-x+0.02)/0.10)+0.012*_sm((x-0.02)/0.06); sd=1.43; bk=1.36
    elif st=="s3": fr=1.500-0.020*_sm((ax-0.08)/0.07); sd=1.455; bk=1.405
    elif st=="s4": fr=1.476-0.026*_sm((ax-0.06)/0.09)+0.016*math.exp(-(x/0.03)**2); sd=1.385; bk=1.335
    else: fr=1.490-0.034*_sm((ax-0.08)/0.07); sd=1.405; bk=1.32
    if y<0.0:
        t=_sm((y+0.11)/0.11); return fr+(sd-fr)*t
    sv=min(1.0,y/0.15); return sd-(sd-bk)*sv*(1.0-0.5*min(1.0,ax/0.15)**2)
def style_off(d,x,y,z):
    st=STYLE
    if st=="s1": return 0.018+0.008*max(0.0,z)**2
    if st=="s2": return 0.018+0.010*max(0.0,z)**2+0.012*_sm((-d.x*5+0.5))*_sm(-d.y*6)*max(0.0,z)
    if st=="s3": return 0.014+0.014*max(0.0,z)**2+0.026*_sm((-d.y-0.1)*4)*_sm((d.z-0.55)*5)
    if st=="s4": return 0.022+0.006*max(0.0,z)**2
    return 0.011+0.007*max(0.0,z)**2
def make_cap_mass(pre,cx):
    import bmesh
    C=Vector((cx,0.0,1.37)); HF=(0.155,0.1425,0.15); RR=0.085
    def sdf(p):
        q=[abs(p[i])-(HF[i]-RR) for i in range(3)]
        return math.sqrt(sum(max(c,0)**2 for c in q))+min(max(q),0)-RR
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=160,ring_count=110,location=(0,0,0))
    o=bpy.context.object; o.name=pre+"cap"
    for v in o.data.vertices:
        d=Vector(v.co); d.normalize(); lo,hi=0.0,0.5
        for _ in range(26):
            m=(lo+hi)/2
            if sdf((d.x*m,d.y*m,d.z*m))>0: hi=m
            else: lo=m
        off=style_off(d,d.x,d.y,d.z)
        r=lo+off
        v.co=Vector((cx+d.x*r,d.y*r,1.37+d.z*r))
    bm=bmesh.new(); bm.from_mesh(o.data)
    cl=set()
    for v in bm.verts:
        h=hlm(v.co.x-cx,v.co.y)
        if v.co.z<h: v.co.z=h; cl.add(v.index)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(v.index in cl for v in f.verts)],context='FACES')
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth=True
    sl=o.modifiers.new("sol","SOLIDIFY"); sl.thickness=0.014; sl.offset=-1
    ss=o.modifiers.new("ss","SUBSURF"); ss.levels=2; ss.render_levels=2
    o.data.materials.append(hrd)
    hrd.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.5; hrd.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=0.15
    for n_ in hrd.node_tree.nodes:
        if n_.bl_idname=="ShaderNodeBump": n_.inputs["Strength"].default_value=0.0
    return o
def make_cap(pre,cx):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=128,ring_count=96,location=(cx,0.02,1.385))
    o=bpy.context.object; o.name=pre+"cap"; o.scale=(0.200,0.192,0.170); bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:
        h=hlf(v.co.x-cx,v.co.y)
        if v.co.z<h:
            v.co.x=cx+(v.co.x-cx)*0.50; v.co.y=0.02+(v.co.y-0.02)*0.50; v.co.z=h-0.004
    for p in o.data.polygons: p.use_smooth=True
    sl=o.modifiers.new("sol","SOLIDIFY"); sl.thickness=0.012; sl.offset=-1
    o.data.materials.append(hrd)
    if ANIME:
        for n_ in hrd.node_tree.nodes:
            if n_.bl_idname=="ShaderNodeBump": n_.inputs["Strength"].default_value=0.08
        hrd.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.3
    return o
def make_hair(pre,cx,hr_unused):
    rs=random.Random(5); A=ANIME
    sf=lambda ph: 1.0 if ph<0.9 else max(0.5,1.0-(ph-0.9)*0.55)
    def mk_taper(name,pts):
        tp=bpy.data.curves.new(name,"CURVE"); tp.dimensions='2D'; sp=tp.splines.new('POLY'); sp.points.add(len(pts)-1)
        for p,(x,y) in zip(sp.points,pts): p.co=(x,y,0,1)
        o=bpy.data.objects.new(pre+name,tp); S.collection.objects.link(o); return o
    tl=mk_taper("tpl",[(0,0.55),(0.25,1.0),(0.7,0.8),(1.0,0.04)])   # chunky lock: fat in the middle, pointed tip
    ts=mk_taper("tps",[(0,1.0),(0.8,0.7),(1.0,0.05)])
    mats=[]
    for j,c in enumerate(HAIR_TONES):
        m=mat(pre+"hair%d"%j,c,0.26 if A else 0.30,0,0.5 if A else 0.35); b=m.node_tree.nodes["Principled BSDF"]
        b.inputs["Sheen Weight"].default_value=0.6; b.inputs["Sheen Tint"].default_value=(0.9,0.7,0.5,1)
        b.inputs["Anisotropic"].default_value=0.6; b.inputs["Coat Roughness"].default_value=0.2
        mats.append(m)
    def mkcu(nm,bd,tp):
        cu=bpy.data.curves.new(nm,"CURVE"); cu.dimensions='3D'; cu.bevel_depth=bd; cu.bevel_resolution=3; cu.resolution_u=8; cu.taper_object=tp; return cu
    locks=[mkcu(pre+"lk%d"%j,0.016 if A else 0.0058,tl) for j in range(5)]
    thin=[mkcu(pre+"th%d"%j,0.0015,ts) for j in range(5)]
    def add(cu,pts):
        spl=cu.splines.new('BEZIER'); spl.bezier_points.add(len(pts)-1)
        for bp,p in zip(spl.bezier_points,pts):
            bp.co=(cx+p[0],p[1],p[2]); bp.handle_left_type=bp.handle_right_type='AUTO'
    crown=Vector((0.0,0.02,1.56)); ctr=Vector((0,0.02,1.385)); RAD=(0.200,0.192,0.170)
    def surf(q):
        v=q-ctr; k=math.sqrt((v.x/RAD[0])**2+(v.y/RAD[1])**2+(v.z/RAD[2])**2); return ctr+v/max(k,1e-6)
    def nrm(p):
        v=p-ctr; n=Vector((v.x/RAD[0]**2,v.y/RAD[1]**2,v.z/RAD[2]**2)); n.normalize(); return n
    def tone(): r=rs.random(); return 0 if r<0.2 else 1 if r<0.55 else 2 if r<0.8 else 3 if r<0.93 else 4
    def path(root,L,off,jit=0.0,steps=7):
        p=Vector(root); pts=[tuple(surf(p)-nrm(p)*0.004)]; hang=False; wob=rs.uniform(0,6.28)
        for i in range(steps):
            n=nrm(p); away=p-crown; away.z=0
            if away.length<1e-4: away=Vector((0.01,0,0))
            away.normalize()
            dn=Vector((0,0,-1))-n*(-n.z)
            if dn.length>1e-4: dn.normalize()
            w=max(0.0,min(1.0,(0.95-n.z)/0.5))
            d=away*(1-w)*0.7+dn*w; d.normalize()
            ang=0.55*math.sin(16*p.x+8*p.y+1.3)+0.25*math.sin(31*p.x-12*p.y)
            d=d*math.cos(ang)+n.cross(d)*math.sin(ang)
            d+=Vector((math.sin(wob+i),math.cos(wob+i*0.7),0))*jit
            p=p+d*(L/steps)
            if not hang: p=surf(p)
            if p.z<1.325 or (p.y<-0.06 and p.z<1.468) or (p.y<0.03 and p.z<hlf(p.x,p.y)-0.010): break
            if p.z<1.40 and p.y>0.03 and not hang: hang=True
            pts.append(tuple(p+(nrm(p)*off if not hang else Vector((0,0.012,0)))))
            if hang: p=p+Vector((0,0,-L/steps*0.5))
        return pts
    # chunky locks following the scalp, layered
    for i in range(70 if A else 420):
        th=rs.uniform(0,2*math.pi); ph=math.acos(1-rs.uniform(0,1)*(1-math.cos(2.1)))
        root=ctr+Vector((RAD[0]*math.sin(ph)*math.cos(th),RAD[1]*math.sin(ph)*math.sin(th),RAD[2]*math.cos(ph)))
        if not keep(tuple(root)): continue
        pts=path(root,rs.uniform(0.10,0.21)*sf(ph),(0.007+rs.uniform(0,0.004)) if A else 0.003+rs.uniform(0,0.004),jit=0.03 if A else 0.10)
        if len(pts)>=3: add(locks[tone()],pts)
    # side-swept fringe: smooth overlapping locks (one tone family)
    fr=mkcu(pre+"fringe",0.0150 if A else 0.0072,tl)
    for i in range(8 if A else 26):
        u=-1+2*i/(7 if A else 25)+rs.uniform(-0.03,0.03)
        x0=0.102*u; sw=(0.020+0.014*u)*rs.uniform(0.8,1.25); zt=rs.uniform(1.463,1.488)
        yk=-0.150-0.002*(i%3)
        pts=[(x0,-0.130,1.522),(x0+0.2*sw,-0.145,1.516),(x0+0.6*sw,yk,1.506-0.004*(i%2)),(x0+sw,yk,(1.490+zt)/2),(x0+1.4*sw,yk,zt)]
        add(fr,pts)
    # temple locks: close the bays at the hairline
    for sd in (-1,1):
        for i in range(2 if A else 9):
            y0=-0.10+0.02*i*0.5; x0=sd*(0.140+rs.uniform(-0.004,0.008))
            pts=[(x0,y0,1.492),(x0+sd*0.014,y0-0.01,1.470),(x0+sd*0.018,y0-0.012,1.445),(x0+sd*0.016,y0-0.01,1.418)]
            add(locks[tone()],pts)
    # fine strands (hair-thin) for texture and flyaways, same flow
    for i in range(0 if A else 1000):
        th=rs.uniform(0,2*math.pi); ph=math.acos(1-rs.uniform(0,1)*(1-math.cos(2.1)))
        root=ctr+Vector((RAD[0]*math.sin(ph)*math.cos(th),RAD[1]*math.sin(ph)*math.sin(th),RAD[2]*math.cos(ph)))
        if not keep(tuple(root)): continue
        pts=path(root,rs.uniform(0.11,0.21)*sf(ph),0.002+rs.uniform(0,0.008),jit=0.22)
        if len(pts)>=3: add(thin[tone()],pts)
    # temples/sideburns: strands that close the bay between fringe and ear
    for sd in (-1,1):
        for i in range(6 if A else 260):
            th=rs.uniform(-0.9,0.25); ph=rs.uniform(0.85,1.40)
            if sd<0: th=math.pi-th
            root=ctr+Vector((RAD[0]*math.sin(ph)*math.cos(th),RAD[1]*math.sin(ph)*math.sin(th),RAD[2]*math.cos(ph)))
            if not keep(tuple(root)): continue
            big=(i%4==0)
            pts=path(root,rs.uniform(0.03,0.07),0.004+rs.uniform(0,0.004) if big else 0.003+rs.uniform(0,0.006),jit=0.10,steps=5)
            if len(pts)>=3: add((locks if big else thin)[tone()],pts)
    # a few flyaways so the hair does not look frozen
    for i in range(46):
        th=rs.uniform(0,2*math.pi); ph=rs.uniform(0.1,1.0)
        root=ctr+Vector((RAD[0]*math.sin(ph)*math.cos(th),RAD[1]*math.sin(ph)*math.sin(th),RAD[2]*math.cos(ph)))
        if not keep(tuple(root)): continue
        n=nrm(root); r=Vector((rs.uniform(-1,1),rs.uniform(-1,1),rs.uniform(-0.2,1)))*0.03
        add(thin[0],[tuple(root-n*0.004),tuple(root+n*0.012+r*0.3),tuple(root+n*0.026+r*0.8),tuple(root+n*0.036+r*1.4)])
    # crown: dense short strands around the whorl so no bald spot shows
    for i in range(10 if A else 160):
        th=rs.uniform(0,2*math.pi); ph=rs.uniform(0.0,0.45)
        root=ctr+Vector((RAD[0]*math.sin(ph)*math.cos(th),RAD[1]*math.sin(ph)*math.sin(th),RAD[2]*math.cos(ph)))
        pts=path(root,rs.uniform(0.05,0.10),0.003+rs.uniform(0,0.006),jit=0.2,steps=5)
        if len(pts)>=3: add((locks if i%3==0 else thin)[tone()],pts)
    # lower band (sides/back, around and below the ears): short locks and strands so no bare cap shows
    for i in range(34 if A else 1100):
        th=rs.uniform(0,2*math.pi); ph=rs.uniform(1.1,2.1)
        root=ctr+Vector((RAD[0]*math.sin(ph)*math.cos(th),RAD[1]*math.sin(ph)*math.sin(th),RAD[2]*math.cos(ph)))
        if not keep(tuple(root)): continue
        big=(A or i%4==0)
        pts=path(root,rs.uniform(0.05,0.11),0.004+rs.uniform(0,0.004) if big else 0.003+rs.uniform(0,0.007),jit=0.15,steps=5)
        if len(pts)>=3: add((locks if big else thin)[tone()],pts)
    out=[]
    o=bpy.data.objects.new(pre+"fringeobj",fr); S.collection.objects.link(o); o.data.materials.append(mats[2]); out.append(o)
    for j in range(5):
        for cu,tag in ((locks[j],"lk"),(thin[j],"th")):
            o=bpy.data.objects.new(pre+tag+"obj%d"%j,cu); S.collection.objects.link(o); o.data.materials.append(mats[j]); out.append(o)
    return out

def make_hair_anime(pre,cx):
    """solid sculpted anime hair: flat pointed blade-locks layered over a smooth cap"""
    rs=random.Random(9)
    ctr=Vector((0,0.02,1.385)); RAD=(0.200,0.192,0.170); crown=Vector((0.0,0.06,1.57))
    TON=[(0.17,0.09,0.04),(0.26,0.145,0.065),(0.35,0.20,0.09),(0.44,0.275,0.12)]
    mats=[]
    for j,c in enumerate(TON):
        m=mat(pre+"ah%d"%j,c,0.27,0,0.55); m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value=0.5; mats.append(m)
    bms=[bmesh.new() for _ in TON]
    def surf(q):
        v=q-ctr; k=math.sqrt((v.x/RAD[0])**2+(v.y/RAD[1])**2+(v.z/RAD[2])**2); return ctr+v/max(k,1e-6)
    def nrm(p):
        v=p-ctr; n=Vector((v.x/RAD[0]**2,v.y/RAD[1]**2,v.z/RAD[2]**2)); n.normalize(); return n
    def sp(root,L,steps=8):
        p=Vector(root); pts=[surf(p)]; ns=[nrm(p)]; free=False
        for i in range(steps):
            n=nrm(p); away=p-crown; away.z=0
            if away.length<1e-4: away=Vector((0.01,0,0))
            away.normalize()
            dn=Vector((0,0,-1))-n*(-n.z)
            if dn.length>1e-4: dn.normalize()
            w=max(0.0,min(1.0,(0.95-n.z)/0.5)); d=away*(1-w)*0.7+dn*w; d.normalize()
            p=p+d*(L/steps)
            if not free: p=surf(p)
            else: p=p+Vector((0,0,-L/steps*0.5))
            if p.z<hlf(p.x,p.y)-0.004:
                if p.y>=0.03: free=True
                else: break
            if p.z<1.27: break
            pts.append(p+(Vector((0,0,0)) if not free else Vector((0,0.0,0)))); ns.append(nrm(p) if not free else Vector((0,1,0)))
        return pts,ns
    def blade(pts,ns,w0,layer,ti,extra=0.0):
        if len(pts)<3: return
        bm=bms[ti]; N=len(pts); rows=[]
        for k in range(N):
            c=Vector(pts[k]); t=Vector(pts[min(k+1,N-1)])-Vector(pts[max(k-1,0)])
            if t.length>1e-6: t.normalize()
            n=ns[k]; sd=t.cross(n)
            if sd.length>1e-6: sd.normalize()
            u=k/(N-1); w=w0*((1-u)**0.8)*(0.6+0.4*min(1.0,u*5)); off=0.003+layer*0.0016+extra
            if k==N-1: rows.append([bm.verts.new(c+n*off)])
            else: rows.append([bm.verts.new(c+n*off-sd*w),bm.verts.new(c+n*(off+0.0026*(w/w0))),bm.verts.new(c+n*off+sd*w)])
        fs=[]
        for k in range(N-2):
            a,b=rows[k],rows[k+1]
            fs+=[bm.faces.new((a[0],a[1],b[1],b[0])),bm.faces.new((a[1],a[2],b[2],b[1]))]
        a=rows[N-2]; tip=rows[N-1][0]
        fs+=[bm.faces.new((a[0],a[1],tip)),bm.faces.new((a[1],a[2],tip))]
        navg=sum(ns,Vector((0,0,0))); 
        for f in fs:
            if f.normal.dot(ns[N//2])<0: f.normal_flip()
    def tone(): r=rs.random(); return 0 if r<0.2 else 1 if r<0.55 else 2 if r<0.85 else 3
    rings=[(0.30,10,0.16,0.055),(0.65,18,0.18,0.055),(1.00,26,0.18,0.052),(1.30,30,0.17,0.050),(1.55,32,0.16,0.050),(1.80,28,0.13,0.046),(2.05,24,0.10,0.042)]
    for ri,(ph,cnt,L,w0) in enumerate(rings):
        for i in range(cnt):
            th=2*math.pi*(i+rs.uniform(-0.3,0.3))/cnt
            root=ctr+Vector((RAD[0]*math.sin(ph)*math.cos(th),RAD[1]*math.sin(ph)*math.sin(th),RAD[2]*math.cos(ph)))
            if not keep(tuple(root)): continue
            pts,ns=sp(root,L*rs.uniform(0.85,1.2)); blade(pts,ns,w0*rs.uniform(0.85,1.15),6-ri,tone(),(i%4)*0.0022)
    # side-swept fringe blades
    def cr(p0,p1,p2,p3,u): return tuple(0.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3) for a,b,c,d in zip(p0,p1,p2,p3))
    for i in range(11):
        u=-1+2*i/10; x0=0.100*u; sw=0.030+0.020*u; zt=rs.uniform(1.462,1.485)
        cp=[(x0-0.01,-0.100,1.535),(x0,-0.118,1.522),(x0+0.4*sw,-0.152,1.508),(x0+sw,-0.162,(1.495+zt)/2),(x0+1.6*sw,-0.160,zt),(x0+2.0*sw,-0.158,zt-0.004)]
        pts=[]
        for seg in range(1,4):
            for q in range(3):
                pts.append(Vector(cr(cp[seg-1],cp[seg],cp[seg+1],cp[min(seg+2,5)],q/3)))
        pts.append(Vector(cp[4]))
        nv=Vector((sw*0.5,-0.93,0.32)); nv.normalize()
        blade(pts,[nv]*len(pts),0.034,6,2 if i%3 else 3,(i%3)*0.0025)
    # temple locks in front of the ears
    for sd in (-1,1):
        for i in range(3):
            th=rs.uniform(-0.6,0.1); ph=rs.uniform(1.0,1.2)
            if sd<0: th=math.pi-th
            root=ctr+Vector((RAD[0]*math.sin(ph)*math.cos(th),RAD[1]*math.sin(ph)*math.sin(th),RAD[2]*math.cos(ph)))
            if not keep(tuple(root)): continue
            pts,ns=sp(root,0.06); blade(pts,ns,0.026,3,tone())
    out=[]
    for j,bm in enumerate(bms):
        me=bpy.data.meshes.new(pre+"ahm%d"%j); bm.to_mesh(me); bm.free()
        o=bpy.data.objects.new(pre+"ahobj%d"%j,me); S.collection.objects.link(o)
        for p in me.polygons: p.use_smooth=True
        sl=o.modifiers.new("sol","SOLIDIFY"); sl.thickness=0.002; sl.offset=-1
        o.data.materials.append(mats[j]); out.append(o)
    return out
blush=mat("bl",(0.98,0.45,0.42),0.6,0.4)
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
bpy.data.objects.remove(cy)
bpy.ops.mesh.primitive_circle_add(vertices=128,radius=60,fill_type="NGON"); fd=bpy.context.object; fin(fd,fl,0)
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
blush=mat("bl",(0.98,0.45,0.42),0.6,0.4)
glint=bpy.data.materials.new("gl"); glint.use_nodes=True; _ge=glint.node_tree.nodes["Principled BSDF"]; _ge.inputs["Emission Color"].default_value=(1,1,1,1); _ge.inputs["Emission Strength"].default_value=6

def fuse(objs,name,vox=0.0045,smooth=6):
    """apply modifiers, join, voxel-remesh and smooth -> one seamless skin"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.convert(target='MESH')
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name
    r=o.modifiers.new("r",'REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier="r")
    sm=o.modifiers.new("sm",'SMOOTH'); sm.factor=0.9; sm.iterations=smooth
    bpy.ops.object.modifier_apply(modifier="sm")
    for q in o.data.polygons: q.use_smooth=True
    return o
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
        arm_parts[sd]+=[sph_("shoulder%d"%sd,(cx+sd*0.205,0,1.012),0.072,sw,(1.10,1.0,0.88)),
          box_("uarm%d"%sd,(ax,0,0.955),(0.118,0.118,0.24),sw,0.055,8,(0,sd*0.03,0)), sph_("elbow%d"%sd,(ax+sd*0.004,0,0.835),0.0585,sw,(1.0,1.0,0.92)),
          box_("farm%d"%sd,(ax+sd*0.008,0,0.725),(0.108,0.108,0.23),sw,0.050,8,(0,sd*0.03,0)), box_("scuff%d"%sd,(ax+sd*0.010,0,0.600),(0.120,0.120,0.040),sw,0.018,4),
          box_("palm%d"%sd,(ax+sd*0.012,-0.004,0.553),(0.074,0.040,0.074),sk,0.020,6)]
        hx=ax+sd*0.012
        arm_parts[sd].append(sph_("wrist%d"%sd,(hx,0,0.598),0.034,sk,(1.0,0.8,0.7)))
        for fi in range(4):
            fx=hx+sd*(-0.027+0.018*fi); ln=[0.052,0.060,0.056,0.044][fi]
            arm_parts[sd].append(cyl(pre+"fing%d_%d"%(sd,fi),(fx,-0.006,0.522),(fx,-0.016,0.522-ln),0.0105,sk))
            arm_parts[sd].append(sph_("ftip%d_%d"%(sd,fi),(fx,-0.016,0.522-ln),0.0105,sk))
        arm_parts[sd].append(cyl(pre+"thumb%d"%sd,(hx-sd*0.036,-0.014,0.545),(hx-sd*0.050,-0.034,0.506),0.0125,sk)); arm_parts[sd].append(sph_("thtip%d"%sd,(hx-sd*0.050,-0.034,0.506),0.0125,sk))
    box_("torso",(cx,0,0.88),(0.37,0.22,0.52),sw,0.10,10); box_("yoke",(cx,0,1.060),(0.37,0.20,0.075),sw,0.034,6)
    for sd in (-1,1): arm_parts[sd].append(box_("seam%d"%sd,(cx+sd*(0.232+0.0595),0,0.90),(0.004,0.012,0.36),belt,0.002,2))
    box_("hem",(cx,0,0.635),(0.375,0.225,0.035),sw,0.018,4)
    box_("belt",(cx,0,0.605),(0.355,0.215,0.040),belt,0.012,4); box_("buckle",(cx,-0.110,0.605),(0.045,0.010,0.034),gold,0.004,3)
    if not coat:
        box_("pocket",(cx+0.07,-0.112,0.75),(0.09,0.012,0.07),sw,0.010,4)
        for k in range(3): P.append(cyl(pre+"btn%d"%k,(cx,-0.112,0.84-0.06*k),(cx,-0.116,0.84-0.06*k),0.009,white))
    P.append(cyl(pre+"neck",(cx,0,1.12),(cx,0,1.22),0.050,sk)); box_("collar",(cx,0,1.14),(0.17,0.12,0.05),sw,0.022,5)
    if coat:
        byn={o.name:o for o in P}
        body=[byn[pre+n] for n in ("torso","yoke","hem","collar","shoulder-1","shoulder1")]
        for o in body: P.remove(o)
        for sd in (-1,1):
            if byn[pre+"shoulder%d"%sd] in arm_parts[sd]: arm_parts[sd].remove(byn[pre+"shoulder%d"%sd])
        P.append(fuse(body,pre+"bodyfused"))
        for sd in (-1,1):
            ar=[byn[pre+n+str(sd)] for n in ("uarm","elbow","farm","scuff")]
            for o in ar:
                P.remove(o); arm_parts[sd].remove(o)
            arm_parts[sd].append(fuse(ar,pre+"armfused%d"%sd,0.0045,6))
    H=[]
    def hb(n,loc,sz,m,bev,seg_): H.append(box(pre+n,loc,sz,m,bev,seg_,sub=detail))
    def hs(n,loc,r,m,scl=(1,1,1),rot=(0,0,0)): H.append(sph(pre+n,loc,r,m,scl,rot))
    hb("head",(cx,0,1.37),(0.31,0.285,0.30),sk,0.085,12)
    for sd in (-1,1):
        hs("ear%d"%sd,(cx+sd*0.152,0.012,1.36),0.032,earm,(0.40,0.8,1.05))
        hs("eye%d"%sd,(cx+sd*0.068,-0.1415,1.385),0.031,white,(1,0.07,1.15)); hs("pup%d"%sd,(cx+sd*0.066,-0.1445,1.385),0.0145,pup,(1,0.05,1.1))
    hs("nose",(cx,-0.150,1.335),0.021,earm,(1,0.55,0.8))
    hs("nostrilL",(cx-0.008,-0.164,1.326),0.005,pup,(1,0.3,0.5)); hs("nostrilR",(cx+0.008,-0.164,1.326),0.005,pup,(1,0.3,0.5))
    brow=mat(pre+"brow",(0.16,0.08,0.04),0.6)
    for sd in (-1,1):
        for k in range(14):
            u=k/13
            hs("brow%d_%d"%(sd,k),(cx+sd*(0.040+0.055*u),-0.1445,1.440+0.010*math.sin(u*math.pi)-0.006*u),0.0072,brow,(1.3,0.5,0.9))
        hs("glintL%d"%sd,(cx+sd*0.062,-0.1478,1.393),0.0075,glint)
    mouthm=mat(pre+"mo",(0.50,0.12,0.14),0.4)
    for k in range(21):
        u=-1+2*k/20
        hs("sm%d"%k,(cx+0.040*u,-0.1445,1.288+0.014*u*u),0.0046,mouthm,(1,0.6,0.9))
    hs("lowlip",(cx,-0.1445,1.272),0.016,mouthm,(1.2,0.5,0.35))
    if MASS: H.append(make_cap_mass(pre,cx))
    else:
        H.append(make_cap(pre,cx))
        H.extend(make_hair_anime(pre,cx) if ANIME else make_hair(pre,cx,hr))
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
def area(n,loc,tgt,e,size,col):
    L=bpy.data.lights.new(n,'AREA'); L.energy=e; L.size=size; L.color=col; o=bpy.data.objects.new(n,L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()

person("k_",0,0,1.0,sweater,pants,hair,skin)
w=S.world=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.62,0.78,0.88,1); w.node_tree.nodes["Background"].inputs[1].default_value=0.45
a=math.radians(ANG); R=2.6
def rot(p): return (p[0]*math.cos(a)-p[1]*math.sin(a), p[0]*math.sin(a)+p[1]*math.cos(a), p[2])
area("key",rot((-2.6,-3.2,3.0)),(0,0,0.8),330,2.2,(1.0,0.90,0.76)); area("rim",rot((2.8,2.6,2.4)),(0,0,0.9),420,2.0,(0.62,0.80,1.0)); area("fill",rot((1.6,-3.6,1.0)),(0,0,0.7),70,4.0,(0.85,0.90,1.0))
CLOSE=len(sys.argv)>5 and sys.argv[5]=="1"
if CLOSE: R=0.95
loc=rot((0,-R,1.42 if CLOSE else 0.80)); tgt=(0,0,1.38 if CLOSE else 0.76)
bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; S.camera=cam
cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=62 if CLOSE else 40
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; cam.data.dof.aperture_fstop=8
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.denoiser="OPENIMAGEDENOISE"; S.cycles.max_bounces=6
S.render.resolution_x=1080; S.render.resolution_y=1080 if CLOSE else 1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=-0.35
S.render.filepath=OUT
bpy.ops.render.render(write_still=True)
