import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','maglev','scenes_t.py')).read().split("\nZF0,ZF1=5.4,6.4")[0])
S.view_settings.exposure=-0.85
S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.03; S.cycles.sample_clamp_indirect=4.0
SC=int(os.environ.get("SCN","1"))
from mathutils import Matrix
R=random.Random(4)
# ---------------- materials ----------------
def crumb_mat(name,scale=2.6,base=(0.80,0.63,0.36)):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord")
    wn=nt.nodes.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value=scale*1.7; wn.inputs["Detail"].default_value=3; nt.links.new(tc.outputs["Object"],wn.inputs["Vector"])
    ws=nt.nodes.new("ShaderNodeVectorMath"); ws.operation='SCALE'; ws.inputs[3].default_value=0.55/scale; nt.links.new(wn.outputs["Color"],ws.inputs[0])
    wa=nt.nodes.new("ShaderNodeVectorMath"); wa.operation='ADD'; nt.links.new(tc.outputs["Object"],wa.inputs[0]); nt.links.new(ws.outputs[0],wa.inputs[1])
    v=nt.nodes.new("ShaderNodeTexVoronoi"); v.feature='SMOOTH_F1'; v.inputs["Smoothness"].default_value=0.5; v.inputs["Scale"].default_value=scale; nt.links.new(wa.outputs[0],v.inputs["Vector"])
    v2=nt.nodes.new("ShaderNodeTexVoronoi"); v2.feature='SMOOTH_F1'; v2.inputs["Smoothness"].default_value=0.4; v2.inputs["Scale"].default_value=scale*3.1; nt.links.new(wa.outputs[0],v2.inputs["Vector"])
    gn=nt.nodes.new("ShaderNodeTexNoise"); gn.inputs["Scale"].default_value=scale*40; gn.inputs["Detail"].default_value=4; nt.links.new(tc.outputs["Object"],gn.inputs["Vector"])
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale*6; n.inputs["Detail"].default_value=8; nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
    mn=nt.nodes.new("ShaderNodeMath"); mn.operation='MINIMUM'; nt.links.new(v.outputs["Distance"],mn.inputs[0])
    ml=nt.nodes.new("ShaderNodeMath"); ml.operation='MULTIPLY'; ml.inputs[1].default_value=2.2; nt.links.new(v2.outputs["Distance"],ml.inputs[0]); nt.links.new(ml.outputs[0],mn.inputs[1])
    cr=nt.nodes.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements
    e[0].position=0.10; e[0].color=(base[0]*0.30,base[1]*0.24,base[2]*0.18,1); e[1].position=0.34; e[1].color=(*base,1)
    nt.links.new(mn.outputs[0],cr.inputs["Fac"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=0.35
    nt.links.new(cr.outputs["Color"],mx.inputs[6]); nt.links.new(n.outputs["Color"],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=1.0; bm_.inputs["Distance"].default_value=0.25; nt.links.new(mn.outputs[0],bm_.inputs["Height"])
    bm2=nt.nodes.new("ShaderNodeBump"); bm2.inputs["Strength"].default_value=0.3; bm2.inputs["Distance"].default_value=0.05; nt.links.new(n.outputs["Fac"],bm2.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],bm2.inputs["Normal"])
    bm3=nt.nodes.new("ShaderNodeBump"); bm3.inputs["Strength"].default_value=0.35; bm3.inputs["Distance"].default_value=0.02; nt.links.new(gn.outputs["Fac"],bm3.inputs["Height"]); nt.links.new(bm2.outputs["Normal"],bm3.inputs["Normal"])
    nt.links.new(bm3.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.9
    try: b.inputs["Subsurface Weight"].default_value=0.15; b.inputs["Subsurface Radius"].default_value=(0.6,0.35,0.15)
    except Exception: pass
    return m
crumb=crumb_mat("crumb"); crumbF=crumb_mat("crumbF",5.5)
crust=mat("crust",(0.42,0.20,0.06),0.55,coat=0.15,noise=0.5,nscale=18)
board=mat("board",(0.15,0.085,0.04),0.5,coat=0.2,noise=0.35,nscale=9)
blade=mat("blade",(0.75,0.77,0.80),0.18,metal=1.0,noise=0.04,nscale=60)
handle=mat("handle",(0.05,0.05,0.06),0.45,coat=0.3)
moldG=mat("moldG",(0.03,0.36,0.30),0.7,noise=0.3,nscale=80); moldG2=mat("moldG2",(0.10,0.50,0.38),0.7,noise=0.3,nscale=80)
moldW=mat("moldW",(0.55,0.66,0.60),0.95,noise=0.3,nscale=60)
hyph=mat("hyph",(0.85,0.88,0.84),0.6,emit=(0.9,0.95,0.92),es=0.18)
tox=mat("tox",(0.6,0.8,0.05),0.2,coat=1.0,emit=(0.6,0.9,0.05),es=0.9)
chrome=mat("chrome",(0.5,0.51,0.54),0.3,metal=1.0,noise=0.08,nscale=40)
hot=mat("hot",(1.0,0.35,0.05),0.4,emit=(1.0,0.3,0.03),es=5)
binM=mat("bin",(0.30,0.31,0.33),0.55,metal=1.0,noise=0.25,nscale=60); binD=mat("binD",(0.03,0.03,0.035),0.6)
bagM=mat("bag",(0.9,0.95,1.0),0.08,coat=0.5)
try:
    bb=bagM.node_tree.nodes["Principled BSDF"]; bb.inputs["Transmission Weight"].default_value=0.92; bb.inputs["IOR"].default_value=1.15; bb.inputs["Alpha"].default_value=0.35
except Exception: pass
# ---------------- bread ----------------
def outline(w=12.0,h=13.0,n=10):
    """slice outline in XY, centred on x, bottom at y=0: square body + wider rounded 'muffin top'"""
    pts=[]; hw=w/2; r=1.0; tw=hw+0.9; ty=h*0.62; tr=3.4
    def arc(cx,cy,rad,a0,a1):
        for i in range(n+1):
            an=math.radians(a0+(a1-a0)*i/n); pts.append((cx+rad*math.cos(an),cy+rad*math.sin(an)))
    arc(-hw+r,r,r,180,270); arc(hw-r,r,r,270,360)
    pts.append((hw,ty-0.9)); arc(tw-0.9,ty,0.9,270,360) if False else None
    pts.append((hw+0.05,ty-0.5)); pts.append((tw,ty+0.4))
    arc(tw-tr,h-tr,tr,0,90); arc(-tw+tr,h-tr,tr,90,180)
    pts.append((-tw,ty+0.4)); pts.append((-hw-0.05,ty-0.5))
    return [p for p in pts if p]
def slice_obj(name,loc=(0,0,0),th=1.3,rot=(0,0,0),cuts=(),w=12.0,h=13.0,cm=None):
    pts=outline(w,h); me=bpy.data.meshes.new(name); bm=bmesh.new()
    vs=[bm.verts.new((x,y,0)) for x,y in pts]; f=bm.faces.new(vs)
    ex=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,0,th),verts=[e for e in ex["geom"] if isinstance(e,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.normal_update()
    for fc in bm.faces: fc.material_index=1 if abs(fc.normal.z)<0.5 else 0
    bm.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    me.materials.append(cm or crumb); me.materials.append(crust)
    for c in cuts: apply_bool(o,c)
    bv=o.modifiers.new("bv","BEVEL"); bv.width=0.07; bv.segments=2; bv.limit_method='ANGLE'
    o.location=loc; o.rotation_euler=rot
    return o
def apply_bool(o,c):
    md=o.modifiers.new("b","BOOLEAN"); md.operation='DIFFERENCE'; md.object=c; md.solver='EXACT'
    try: md.use_self=True
    except Exception: pass
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(c,do_unlink=True)
def cutter_box(loc,size,rz):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=(0,0,rz)); o=bpy.context.object; o.scale=(size[0]/2,size[1]/2,size[2]/2); o.data.materials.append(crumb); return o
def cutter_bite(cx,cy,z=0.6):
    """scalloped bite: 4 overlapping cylinders joined"""
    obs=[]
    for dx,dy,r in ((0,0,2.3),(1.9,0.9,1.5),(-1.9,0.9,1.5),(0.2,1.9,1.6)):
        bpy.ops.mesh.primitive_cylinder_add(location=(cx-dy,cy+dx,z),radius=r,depth=4,vertices=28); obs.append(bpy.context.object)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; o.data.materials.append(crumb); return o
_ICO={}
def _ico(sub):
    if sub not in _ICO:
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0); bm.verts.ensure_lookup_table()
        _ICO[sub]=(np.array([v.co[:] for v in bm.verts],dtype=np.float32),np.array([[v.index for v in f.verts] for f in bm.faces],dtype=np.int32)); bm.free()
    return _ICO[sub]
import numpy as np
def mold_patch(cx,cy,z,rad=2.0,n=420,seed=1,sc=1.0,ax='z',sub=1,hs=1.0,hairs=0):
    """fuzzy colony built with numpy (fast): felt base, thin stalks, teal spore heads, white hairs"""
    rr=np.random.default_rng(seed); V,F=_ico(max(sub,2)); V0,F0=_ico(2)
    a=rr.random(n)*6.283; d=rad*(rr.random(n)**0.6)*(0.75+0.35*np.sin(a*3+seed)); x=cx+d*np.cos(a); y=cy+d*np.sin(a); edge=d/rad
    hgt=(0.18+0.32*rr.random(n))*sc*hs*(1.1-0.5*edge)
    verts=[]; faces=[]; mats=[]; off=0
    def add_balls(P,Rad,MI,VV,FF):
        nonlocal off
        k=len(P)
        if k==0: return
        vv=(VV[None,:,:]*Rad[:,None,None]+P[:,None,:]).reshape(-1,3); ff=(FF[None,:,:]+(np.arange(k)*len(VV))[:,None,None]+off).reshape(-1,3)
        verts.append(vv); faces.append(ff); mats.append(np.repeat(MI,len(FF))); off+=len(vv)
    # felt base
    sel=np.arange(n)%2==0
    add_balls(np.stack([x[sel],y[sel],np.full(sel.sum(),z)],1).astype(np.float32),(0.12*sc*(0.7+rr.random(sel.sum())*0.6)).astype(np.float32),np.full(sel.sum(),2),V0,F0)
    # heads
    hd=rr.random(n)<0.85; u=rr.random(n); mi=np.where((edge>0.82)&(u<0.7),2,np.where(rr.random(n)<0.6,0,1))
    P=np.stack([x+rr.uniform(-.04,.04,n),y+rr.uniform(-.04,.04,n),z+hgt],1).astype(np.float32)
    add_balls(P[hd],((0.085+0.05*rr.random(n))*sc).astype(np.float32)[hd],mi[hd],V,F)
    # stalks + hairs as 3-sided prisms
    def add_sticks(B,T,r_):
        nonlocal off
        k=len(B)
        if k==0: return
        ang=np.array([0,2.094,4.189],dtype=np.float32); ring=np.stack([np.cos(ang),np.sin(ang),np.zeros(3)],1).astype(np.float32)*r_
        vv=np.concatenate([B[:,None,:]+ring[None],T[:,None,:]+ring[None]*0.5],1).reshape(-1,3)
        base=np.array([[0,1,4],[0,4,3],[1,2,5],[1,5,4],[2,0,3],[2,3,5]],dtype=np.int32)
        ff=(base[None]+(np.arange(k)*6)[:,None,None]+off).reshape(-1,3)
        verts.append(vv); faces.append(ff); mats.append(np.full(len(ff),2)); off+=len(vv)
    B=np.stack([x,y,np.full(n,z)],1).astype(np.float32); add_sticks(B[hd],P[hd],0.012*sc)
    if hairs:
        a2=rr.random(hairs)*6.283; d2=rad*1.12*(rr.random(hairs)**0.5); hx=cx+d2*np.cos(a2); hy=cy+d2*np.sin(a2); hh=(0.35+0.75*rr.random(hairs))*sc*hs
        Bh=np.stack([hx,hy,np.full(hairs,z)],1).astype(np.float32); Th=Bh+np.stack([rr.uniform(-.35,.35,hairs)*hh,rr.uniform(-.35,.35,hairs)*hh,hh],1).astype(np.float32)
        add_sticks(Bh,Th,0.007*sc)
    vv=np.concatenate(verts); ff=np.concatenate(faces); mm=np.concatenate(mats).astype(np.int32)
    me=bpy.data.meshes.new("mold"); me.vertices.add(len(vv)); me.vertices.foreach_set("co",vv.ravel())
    me.loops.add(len(ff)*3); me.loops.foreach_set("vertex_index",ff.ravel()); me.polygons.add(len(ff))
    me.polygons.foreach_set("loop_start",np.arange(0,len(ff)*3,3,dtype=np.int32)); me.polygons.foreach_set("loop_total",np.full(len(ff),3,dtype=np.int32))
    me.polygons.foreach_set("material_index",mm); me.polygons.foreach_set("use_smooth",np.ones(len(ff),dtype=bool)); me.update(calc_edges=True)
    o=bpy.data.objects.new("mold",me); bpy.context.collection.objects.link(o)
    for m in (moldG,moldG2,moldW): me.materials.append(m)
    return o
def hyphae(starts,depth,spread,n_br=3,seed=2,rad=0.03,plane_y=None,steps=16,toward=None):
    rr=random.Random(seed)
    def walk(p,dirv,st,lvl):
        pts=[tuple(p)]; p=Vector(p); d=Vector(dirv)
        for i in range(st):
            d=(d+Vector((rr.uniform(-1,1),rr.uniform(-.3,.3) if plane_y is None else 0,rr.uniform(-.9,.5)))*0.85).normalized()
            if toward is not None: d=(d+ (Vector(toward)-p).normalized()*0.25).normalized()
            p=p+d*(depth/steps)*rr.uniform(0.7,1.3)
            if plane_y is not None: p.y=plane_y+rr.uniform(-0.03,0.03)
            pts.append(tuple(p))
            if lvl<2 and rr.random()<0.3: walk(p,Vector((rr.choice((-1,1))*rr.uniform(0.5,1),0,-rr.uniform(0.1,0.8))),max(3,st-i-1),lvl+1)
        if len(pts)>2: tubeP(pts,rad*(1.0 if lvl==0 else 0.7),hyph)
    for s in starts:
        for k in range(n_br): walk(s,Vector((rr.uniform(-spread,spread),0,-1)),steps,0)
def crumb_block(x0,x1,y0,y1,z0,z1,nc=150,seed=3,bite=None):
    """real porous cut face: cavities boolean-cut into the front (y0) face"""
    rr=random.Random(seed); o=box("cblock",((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),crumbF,0.0)
    me=bpy.data.meshes.new("cav"); bm=bmesh.new()
    for i in range(nc):
        r_=rr.choice((0.12,0.16,0.2,0.26,0.34,0.45))*(1.0 if rr.random()<0.9 else 1.6)
        p=Vector((rr.uniform(x0+0.1,x1-0.1),y0+rr.uniform(-0.1,0.25)*r_*2,rr.uniform(z0+0.15,z1-0.2)))
        g=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r_)
        for v in g["verts"]: v.co=Vector((v.co.x*rr.uniform(0.9,1.5),v.co.y,v.co.z*rr.uniform(0.8,1.2)))+p
    if bite:
        g=bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=bite[2],radius2=bite[2],depth=(y1-y0)*3)
        bmesh.ops.rotate(bm,verts=g["verts"],cent=(0,0,0),matrix=Matrix.Rotation(math.pi/2,3,'X'))
        for v in g["verts"]: v.co+=Vector((bite[0],(y0+y1)/2,bite[1]))
    for f in bm.faces: f.smooth=True
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me); c=bpy.data.objects.new("cav",me); bpy.context.collection.objects.link(c); me.materials.append(crumbF)
    for m_ in list(o.modifiers): o.modifiers.remove(m_)
    apply_bool(o,c)
    for p in o.data.polygons: p.use_smooth=False
    return o
def cutting_board(cx=0,cy=0,w=30,d=20,th=0.8):
    box("board",(cx,cy,th/2),(w,d,th),board,0.25); cyl((cx+w/2-1.6,cy,th/2),0.6,th+0.02,mat("hole",(0.1,0.06,0.03),0.8),seg=24); return th
def knife(tip,ang_z=0.5,tilt=0.0,L=13,roll=0.0):
    e=bpy.data.objects.new("knife",None); bpy.context.collection.objects.link(e)
    me=bpy.data.meshes.new("blade"); bm=bmesh.new()
    prof=[(0,0),(L*0.9,0),(L,0.7),(L*0.86,2.4),(0,2.7)]
    vs=[bm.verts.new((x,0.0,z)) for x,z in prof]; f=bm.faces.new(vs); ex=bmesh.ops.extrude_face_region(bm,geom=[f])
    bmesh.ops.translate(bm,vec=(0,0.09,0),verts=[g for g in ex["geom"] if isinstance(g,bmesh.types.BMVert)]); bm.to_mesh(me)
    b=bpy.data.objects.new("blade",me); bpy.context.collection.objects.link(b); me.materials.append(blade); b.parent=e; b.location=(-L,0,0)
    h_=box("khandle",(-L-3.2,0.045,1.3),(6.4,0.8,1.9),handle,0.35); h_.parent=e
    for k in range(3):
        r_=cyl((-L-1.4-k*1.8,0.045,1.3),0.2,0.86,chrome,(math.pi/2,0,0),12); r_.parent=e
    e.location=tip; e.rotation_euler=(roll,tilt,ang_z); return e
def decor(ps=((-22,-12),(22,-11),(-24,10),(23,12),(-3,15))):
    for i,(x,y) in enumerate(ps):
        if i%3==0:   # crumbs
            for k in range(9): sph((x+R.uniform(-2,2),y+R.uniform(-2,2),0.08),(R.uniform(.08,.2),)*3,crust if k%2 else crumb,6)
        elif i%3==1: # butter dish
            box("dish",(x,y,0.2),(5,3.4,0.4),mat("dishm",(0.85,0.87,0.9),0.2,coat=1.0),0.15); box("butter",(x,y,0.95),(3.4,2.0,1.1),mat("butter",(0.95,0.8,0.3),0.4,coat=0.3),0.2)
        else:        # jam jar
            cyl((x,y,1.6),1.5,3.2,mat("jam",(0.45,0.03,0.06),0.1,coat=1.0),seg=32); cyl((x,y,3.4),1.6,0.5,mat("lid",(0.8,0.1,0.1),0.4,noise=0.1,nscale=40),seg=32)
def towel(x,y,rz=0.3,w=11,d=8):
    m=bpy.data.materials.new("towel"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); ck=nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value=7
    ck.inputs["Color1"].default_value=(0.55,0.05,0.05,1); ck.inputs["Color2"].default_value=(0.8,0.76,0.68,1); nt.links.new(tc.outputs["Object"],ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"],b.inputs["Base Color"])
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=220; bmp=nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value=0.5; nt.links.new(n.outputs["Fac"],bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.95
    o=box("towel",(x,y,0.09),(w,d,0.18),m,0.06,rot=(0,0,rz)); o2=box("towel2",(x+0.6,y+0.4,0.26),(w*0.55,d*0.9,0.16),m,0.06,rot=(0,0,rz+0.25))
def plate(x,y,r=3.4):
    pm_=mat("plate",(0.86,0.87,0.88),0.15,coat=1.0); cyl((x,y,0.12),r,0.24,pm_,seg=48); cyl((x,y,0.27),r*0.72,0.08,mat("plate2",(0.78,0.8,0.82),0.2,coat=1.0),seg=48)
def crumbs(x,y,n=16,sp=2.5):
    for k in range(n): sph((x+R.uniform(-sp,sp),y+R.uniform(-sp,sp),0.07),(R.uniform(.06,.17),)*3,crust if k%3==0 else crumb,6)
def kitchen(side=1):
    towel(-19*side,9,0.35*side); plate(20*side,11); crumbs(20*side,11,10,1.8)
    cyl((-21*side,-9,1.6),1.5,3.2,mat("jam",(0.45,0.03,0.06),0.1,coat=1.0),seg=32); cyl((-21*side,-9,3.4),1.6,0.5,mat("lid",(0.8,0.1,0.1),0.4,noise=0.1,nscale=40),seg=32)
    box("dish",(19*side,-12,0.2),(5,3.4,0.4),mat("dishm",(0.85,0.87,0.9),0.2,coat=1.0),0.15); box("butter",(19*side,-12,0.95),(3.4,2.0,1.1),mat("butter",(0.95,0.8,0.3),0.4,coat=0.3),0.2)
    crumbs(-8*side,-11,12,3); crumbs(6,-13,8,2)
def fill(loc=(-8,-18,2.5),e=750,sz=14,rz=-20): light('AREA',loc,e,(1,0.92,0.8),size=sz,rot=(math.radians(80),0,math.radians(rz)))
TH=1.3
MP=(-3.6,3.2)   # mold patch centre on the slice (slice coords: x in -6..6, y in 0..13) -> placed near lower-left corner

if SC==0:           # signature opening: the whole table, the bread tiny on it
    bt=cutting_board(0,2,22,17)
    slice_obj("slice",(0,-4.5,bt),TH); mold_patch(MP[0],-4.5+MP[1],bt+TH,2.3,500,seed=1,sc=1.15)
    kitchen(); camera(Vector((-52,-58,30)),Vector((0,0,1)),lens=30,fstop=5.6)
elif SC in (1,2):      # 1: cut the fuzzy spot off     2: bite the clean part
    bt=cutting_board(0,2,22,17); sy=-4.5
    if SC==1:
        slice_obj("slice",(0,sy,bt),TH)
        mold_patch(MP[0],sy+MP[1],bt+TH,2.3,2600,seed=1,sc=0.6,hs=1.5,hairs=2200)
        mold_patch(MP[0]+2.6,sy+MP[1]-1.7,bt+TH,0.6,140,seed=5,sc=0.6,hs=1.3,hairs=60)
        knife((0.6,sy-1.9,bt+TH*0.35),ang_z=math.radians(-47),tilt=math.radians(0),L=15,roll=math.radians(0))
        camera(Vector((-17,-25,17)),Vector((-1,0.5,1.0)),lens=32,fstop=4.5)
    else:
        c1=cutter_box((MP[0]-2.0,sy+MP[1]-2.2,bt+0.6),(9,9,6),math.radians(38)); c2=cutter_bite(7.4,sy+5.0)
        slice_obj("slice",(0,sy,bt),TH,cuts=(c1,c2))
        c3=cutter_box((0,0,0),(1,1,1),0); bpy.data.objects.remove(c3,do_unlink=True)
        cp=slice_obj("cornerp",(0,0,0),TH,w=5.2,h=4.6); cp.location=(-9.2,sy-1.2,bt); cp.rotation_euler=(0,0,math.radians(-32))
        mp_=mold_patch(0,2.2,TH,1.9,1200,seed=1,sc=0.75,hs=1.3,hairs=300); mp_.parent=cp
        knife((-3.5,sy-5.2,bt+0.02),ang_z=math.radians(8),tilt=0,L=14,roll=math.radians(84))
        crumbs(8.5,sy+5,16,2.2)
        for k in range(10): sph((7.2+R.uniform(-1.2,2),sy+5+R.uniform(-2.5,2.5),bt+0.08),(R.uniform(.07,.16),)*3,crumb,6)
        camera(Vector((6,-27,17)),Vector((-1,0.5,1.0)),lens=32,fstop=4.5)
    kitchen(); fill()
elif SC==3:          # the fuzzy spot is only the top (macro on the colony)
    bt=cutting_board(0,2,30,22)
    slice_obj("slice",(0,-4.5,bt),TH)
    mold_patch(0,2.4,bt+TH,2.7,5200,seed=1,sc=0.5,sub=2,hs=2.0,hairs=6000)
    fill((-6,-8,3),160,6)
    camera(Vector((-3.0,-3.2,bt+TH+1.25)),Vector((0.2,2.0,bt+TH+0.3)),lens=45,fstop=2.4)
elif SC in (4,5,6):  # cross-section: thin white roots reach down / creep through the air holes / poison
    bt=cutting_board(0,1,24,9,0.6)
    X0,X1,Y0,Y1,Z0,Z1=-9,9,-2,4,bt,bt+5.2
    crumb_block(X0,X1,Y0,Y1,Z0,Z1,170,bite=(X1+0.6,Z1+0.4,2.3))
    box("crustb",(0,(Y0+Y1)/2,Z0+0.09),(X1-X0+0.02,Y1-Y0+0.02,0.18),crust,0.0); box("crustL",(X0-0.09,(Y0+Y1)/2,(Z0+Z1)/2),(0.2,Y1-Y0+0.02,Z1-Z0),crust,0.05)
    mold_patch(-5.2,0.6,Z1,2.5,3200,seed=1,sc=0.55,sub=1,hs=1.7,hairs=2500)
    st=[(-5.2+dx,Y0-0.03,Z1-0.05) for dx in (-1.6,-0.8,0,0.8,1.6)]
    if SC==4:
        hyphae(st,4.6,0.5,2,seed=2,rad=0.011,plane_y=Y0-0.03)
        camera(Vector((-9.5,-17,7.5)),Vector((-3.6,Y0,3.2)),lens=36,fstop=4.0)
    else:
        hyphae(st,4.2,0.5,1,seed=2,rad=0.011,plane_y=Y0-0.03)
        hyphae(st,11.5,0.3,3,seed=7,rad=0.010,plane_y=Y0-0.03,steps=26,toward=(X1-1.0,Y0,Z1-1.6))
        if SC==6:
            rr=random.Random(9)
            for k in range(70):
                x=rr.uniform(2.5,X1-0.6); z=rr.uniform(Z0+1.2,Z1-0.3); r_=rr.uniform(0.04,0.1)
                sph((x,Y0-0.12,z),(r_,r_,r_*1.25),tox,12)
            light('POINT',(6,Y0-1.5,4),50,(0.7,1.0,0.2))
            camera(Vector((8.5,-8.5,5.0)),Vector((5.4,Y0,3.6)),lens=42,fstop=3.0)
        else:
            camera(Vector((4.5,-16,6.2)),Vector((2.4,Y0,3.2)),lens=34,fstop=4.0)
    fill((-10,-14,3),900,10); kitchen(-1)
elif SC==7:          # a toaster does not remove it
    def toaster(x,y):
        box("tbody",(x,y,3.6),(11,6.4,7.2),chrome,1.2); box("tbase",(x,y,0.3),(11.4,6.8,0.6),binD,0.2)
        for sy_ in (-1.3,1.3):
            box("slot",(x,y+sy_,7.19),(8.0,TH*0.85+0.16,0.06),binD,0.02); box("glow",(x,y+sy_,6.6),(8.0,1.1,0.2),hot,0.02)
        box("lever",(x+5.75,y,4.6),(0.5,1.6,0.9),binD,0.15)
        tubeP([(x-5.6,y+1,0.5),(x-9,y+2,0.15),(x-13,y+6,0.15),(x-15,y+12,0.15),(x-20,y+19,0.15)],0.14,binD)
        for k in range(5): box("vent",(x-3+k*1.5,y-3.22,1.6),(0.9,0.05,0.25),binD,0.02); cyl((x+5.56,y,2.0),0.7,0.3,binD,(0,math.pi/2,0),24)
    toaster(0,2)
    for sy_ in (-1.3,1.3):
        o=slice_obj("tsl",(0,0,0),TH*0.85,w=7.4,h=8.2); o.rotation_euler=(math.pi/2,0,0); o.location=(0,2+sy_+TH*0.42,4.2)
    rr=random.Random(5)
    for k in range(34):
        r_=rr.uniform(0.07,0.18); sph((rr.uniform(-3,3),2-1.3-TH*0.45,rr.uniform(8.6,11.6)),(r_,r_,r_),tox,10)
    hyphae([(dx,2-1.3-TH*0.44,12.2) for dx in (-2,0,2)],3.4,0.6,1,seed=4,rad=0.025,plane_y=2-1.3-TH*0.45)
    light('POINT',(0,2,9.5),500,(1.0,0.4,0.1))
    kitchen(); fill()
    camera(Vector((-13,-23,13)),Vector((0,1.5,6.0)),lens=32,fstop=4.0)
elif SC in (8,9):    # 8: spores drift onto the other slices in the bag   9: "we spread fast too" follow shape
    n=9
    for i in range(n):
        o=slice_obj("ls%d"%i,(0,0,0),TH,w=9.5,h=10.5); o.rotation_euler=(math.radians(84),0,0); o.location=(0,-7+i*1.75,0.15)
    box("bag",(0,1.0,5.6),(13.5,17.5,11.6),bagM,1.6)
    box("clip",(0,10.2,9.5),(3.5,0.5,1.6),mat("clip",(0.9,0.75,0.1),0.4,coat=0.5),0.15)
    m=mold_patch(-1.5,6.2,TH,2.2,1500,seed=1,sc=0.8,hs=1.3,hairs=300); m.rotation_euler=(math.radians(84),0,0); m.location=(0,-7,0.15)
    rr=random.Random(6); me=bpy.data.meshes.new("spores"); bm=bmesh.new()
    if SC==8:
        for k in range(800):
            u=rr.random(); p=Vector((-1.5+rr.gauss(0,2.2)*u*1.4,-7.2+u*16+rr.gauss(0,0.8),6.3+math.sin(u*3.1)*3.0+rr.gauss(0,0.9)))
            g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.1,0.2))
            for v in g["verts"]: v.co+=p
        camera(Vector((-17,-20,13)),Vector((0,0.5,5.4)),lens=32,fstop=4.0)
    else:
        W_,H_,rc=13.0,4.4,2.2; cz=16.5
        for k in range(1500):
            x=rr.uniform(-W_/2,W_/2); z=rr.uniform(-H_/2,H_/2)
            dx=max(0,abs(x)-(W_/2-rc)); dz=max(0,abs(z)-(H_/2-rc))
            if dx*dx+dz*dz>rc*rc: continue
            g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.07,0.14))
            for v in g["verts"]: v.co+=Vector((x,-9+rr.gauss(0,0.25),cz+z))
        for k in range(160):
            u=rr.random(); p=Vector((rr.gauss(0,3)*(0.3+u),-7.2+rr.gauss(0,1.0),6+u*8+rr.gauss(0,0.5)))
            g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.05,0.1))
            for v in g["verts"]: v.co+=p
        camera(Vector((-6,-34,12)),Vector((0,-2,10.5)),lens=33,fstop=5.6)
    for f in bm.faces: f.smooth=True
    bm.to_mesh(me); o=bpy.data.objects.new("spores",me); bpy.context.collection.objects.link(o)
    me.materials.append(mat("spore",(0.05,0.55,0.42),0.4,emit=(0.05,0.8,0.55),es=2.5))
    kitchen(); fill()
elif SC==10:         # the whole loaf goes in the trash
    cyl((0,2,5.5),5.0,11.0,binM,seg=64); cyl((0,2,11.05),4.7,0.12,binD,seg=64); cyl((0,2,0.35),5.15,0.7,binD,seg=64); cyl((0,2,10.6),5.12,0.5,binD,seg=64)
    bpy.ops.mesh.primitive_cylinder_add(location=(0,7.2,15.2),radius=5.1,depth=0.5,vertices=64,rotation=(math.radians(-72),0,0)); put(bpy.context.object,binM)
    box("pedal",(0,-3.6,0.35),(2.6,1.8,0.3),binD,0.1)
    grp=bpy.data.objects.new("loaf",None); bpy.context.collection.objects.link(grp)
    for i in range(7):
        o=slice_obj("ls%d"%i,(0,0,0),TH,w=7.5,h=8.4); o.rotation_euler=(math.radians(90),0,0); o.location=(0,-4.5+i*1.5,0); o.parent=grp
    mm=mold_patch(-1.2,5.0,TH,1.8,900,seed=1,sc=0.8,hs=1.3,hairs=200); mm.rotation_euler=(math.radians(90),0,0); mm.location=(0,-4.5,0); mm.parent=grp
    b=box("bag",(0,0,4.2),(10.5,13,9.4),bagM,1.4); b.parent=grp
    grp.location=(-0.5,1.0,17.5); grp.rotation_euler=(math.radians(35),math.radians(62),math.radians(10))
    kitchen(); fill()
    for k in range(40): sph((R.uniform(-3,3),2+R.uniform(-3,3)-1.5,R.uniform(11.5,15)),(R.uniform(.06,.14),)*3,crumb,6)
    camera(Vector((-18,-28,18)),Vector((0,1.5,10)),lens=30,fstop=4.5)
else: raise SystemExit("unknown SCN")
S.cycles.samples=SMP
RP=os.path.splitext(OUT)[0]+'_raw.png'; S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
import numpy as np
x=np.asarray(Image.open(RP).convert('RGB')).astype(np.float32)/255; os.remove(RP)
hh,ww,_=x.shape; yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
x=x*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
k=0.5; x=(x*(1-0.07*k))**(1+0.22*k); x=x+0.05*k*np.sin((x-0.5)*np.pi)
l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True); x=l+(x-l)*(1+0.3*k)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2)).save(OUT)
