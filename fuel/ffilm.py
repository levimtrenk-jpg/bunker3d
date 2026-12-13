# How the fuel nozzle knows to stop. Everything sits tiny on the signature giant table (common/stage.py).
# SCN picks the shot, CT (0..1) its time. 1 unit ~ 8 cm real (nozzle ~38 cm ~ 4.6 units).
# MOTION LAW: every shot has an object that moves (fuel level, flow, bubbles, membrane, latch, spring, lever, drops), not only the camera.
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, noise
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
exec(_o.split("# ============================ materials ============================")[0])
for _n in ("simple","post"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0).replace("p*0.42","p*0.72"))
T=CT
exec(open(os.path.join(here,"..","common","stage.py")).read())
TMP=os.environ.get("TMPD","/tmp"); os.makedirs(TMP,exist_ok=True)
R=random.Random(5)

# ============================ materials ============================
def cast_alu(name,col=(0.78,0.78,0.80),rough=0.34):
    """sand-cast aluminium: satin, fine pitted bump, slight colour mottling"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=90.0,Detail=10.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=260.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    mo=N(nt,"ShaderNodeTexNoise",Scale=4.0,Detail=4.0); L(nt,tc.outputs["Object"],mo.inputs["Vector"])
    cr=ramp(nt,[(0.3,tuple(c*0.86 for c in col)),(0.7,col)]); L(nt,mo.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Metallic"].default_value=1.0
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=rough*0.8; rr.inputs["To Max"].default_value=rough*1.25; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.6),math_(nt,'MULTIPLY',v.outputs["Distance"],vb=0.4))
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def cut_face(name,col=(0.34,0.022,0.008)):
    """cut-away section face, painted like a museum cutaway model: satin red-orange, faint brush marks"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexNoise",Scale=140.0,Detail=6.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    cr=ramp(nt,[(0.3,tuple(c*0.88 for c in col)),(0.7,col)]); L(nt,w.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.38; b.inputs["Coat Weight"].default_value=0.35; b.inputs["Coat Roughness"].default_value=0.2
    bm=N(nt,"ShaderNodeBump",Strength=0.05,Distance=0.002); L(nt,w.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def brushed(name,col=(0.74,0.75,0.77),rough=0.16):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,60.0,60.0)
    L(nt,tc.outputs["Object"],mp.inputs["Vector"]); n=N(nt,"ShaderNodeTexNoise",Scale=8.0,Detail=6.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=1.0
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=rough*0.6; rr.inputs["To Max"].default_value=rough*1.5; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    bm=N(nt,"ShaderNodeBump",Strength=0.06,Distance=0.002); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def rubber(name,col=(0.035,0.035,0.04)):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise",Scale=220.0,Detail=8.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=0.62; b.inputs["Coat Weight"].default_value=0.15
    bm=N(nt,"ShaderNodeBump",Strength=0.3,Distance=0.003); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def fuel_mat(name,ph=0.0):
    """petrol: pale golden, clear, a faint moving shimmer"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Location"].default_value=(0.0,0.0,-ph); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=4.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    b.inputs["Base Color"].default_value=(1.0,0.80,0.42,1); b.inputs["Transmission Weight"].default_value=1.0; b.inputs["IOR"].default_value=1.40; b.inputs["Roughness"].default_value=0.02
    bm=N(nt,"ShaderNodeBump",Strength=0.015,Distance=0.004); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    va=N(nt,"ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value=(1.0,0.66,0.22,1); va.inputs["Density"].default_value=float(os.environ.get("FDEN","1.4"))
    L(nt,va.outputs[0],nt.nodes["Material Output"].inputs["Volume"])
    b.inputs["Emission Color"].default_value=(1.0,0.50,0.10,1); b.inputs["Emission Strength"].default_value=float(os.environ.get("FEM","0.2"))
    return m
def cut_metal(name,col=(0.62,0.62,0.64)):
    """cut-away face of a real section model: machined aluminium with fine tool marks, not a flat slab"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexWave",Scale=float(os.environ.get("CMW","70.0")),Distortion=1.5,Detail=3.0); w.wave_type='RINGS'; L(nt,tc.outputs["Object"],w.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=30.0,Detail=8.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.25,tuple(c*0.78 for c in col)),(0.75,col)]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Metallic"].default_value=1.0
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.26; rr.inputs["To Max"].default_value=0.40; L(nt,w.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',w.outputs["Fac"],vb=0.5),math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.5))
    bm=N(nt,"ShaderNodeBump",Strength=0.12,Distance=0.002); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
ALU=cast_alu("alu"); ALUC=cut_metal("aluc",(0.66,0.66,0.68)); STEEL=brushed("steel"); STEELC=cut_metal("steelc",(0.52,0.53,0.56)); RUB=rubber("rub")
HOSE=rubber("hose",(0.02,0.02,0.022)); GREEN=rubber("grip",(0.04,0.20,0.08))
FUEL=fuel_mat("fuel",T*0.6)
def _thin_in_tank(m,zcut=5.45,thin=0.22):
    """the tank holds a lot of petrol: thin the absorption there so it stays golden instead of turning red"""
    nt=m.node_tree; va=nt.nodes["Volume Absorption"]; d0=va.inputs["Density"].default_value
    g=N(nt,"ShaderNodeNewGeometry"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,g.outputs["Position"],sp.inputs[0])
    gt=math_(nt,'GREATER_THAN',sp.outputs["Z"],vb=zcut); mr=N(nt,"ShaderNodeMapRange"); L(nt,gt,mr.inputs["Value"])
    mr.inputs["To Min"].default_value=d0*thin; mr.inputs["To Max"].default_value=d0; L(nt,mr.outputs["Result"],va.inputs["Density"])
_thin_in_tank(FUEL)
def surf_mat(name):
    """the petrol surface: a warm glowing skin so the level reads clearly as it climbs (Levi: 'show that it rises')"""
    m,nt,b=NM(name); b.inputs["Base Color"].default_value=(0.30,0.12,0.02,1); b.inputs["Roughness"].default_value=0.05
    b.inputs["Emission Color"].default_value=(1.0,0.42,0.05,1); b.inputs["Emission Strength"].default_value=float(os.environ.get("SURFE","1.6"))
    b.inputs["Specular IOR Level"].default_value=0.15; b.inputs["Roughness"].default_value=0.35
    return m
SURF=surf_mat("surf")
JET=fuel_mat("jet",T*3.0); JET.node_tree.nodes["Volume Absorption"].inputs["Density"].default_value=16.0; _jb=JET.node_tree.nodes["Principled BSDF"]; _jb.inputs["Base Color"].default_value=(1.0,0.80,0.45,1); JET.node_tree.nodes["Volume Absorption"].inputs["Density"].default_value=10.0; JET.node_tree.nodes["Volume Absorption"].inputs["Color"].default_value=(1.0,0.62,0.18,1)
TANKM=rubber("tankm",(0.007,0.0075,0.008)); TANKM.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=0.0; TANKM.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.82; TANKM.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=0.25
ACRYL=simple("acryl",(0.97,0.99,1.0),0.07,0.0,trans=1.0,ior=1.30,coat=0.0)
STRK=simple("strk",(1.0,0.55,0.15),0.1,0.0,emit=(1.0,0.50,0.12),es=1.2)
DROP=simple("drop",(1.0,0.72,0.28),0.03,0.0,trans=0.85,ior=1.40,coat=1.0,emit=(1.0,0.62,0.18),es=0.35)
BUBG=simple("bubg",(1.0,1.0,1.0),0.0,0.0,trans=1.0,ior=0.75,coat=0.0)
BUB=simple("bub",(0.95,0.97,1.0),0.04,0.0,trans=0.6,ior=1.1,coat=1.0,emit=(0.85,0.92,1.0),es=0.55)
MEMB=rubber("memb",(0.02,0.07,0.42)); MEMBC=rubber("membc",(0.03,0.10,0.50))
PULSE=simple("pulse",(0.2,0.8,1.0),0.2,0.0,emit=(0.25,0.85,1.0),es=6.0)
DARK=simple("dark",(0.008,0.008,0.01),0.6,0.0)
SPR=brushed("spr",(0.90,0.62,0.22),0.18)
BALL=simple("ball",(0.85,0.86,0.9),0.08,0.0,metal=1.0,coat=0.5)
BRASS=simple("brass",(0.85,0.62,0.25),0.22,0.05,metal=1.0)
RED=simple("redm",(0.65,0.04,0.03),0.3,0.1,coat=0.6)
CHROME=brushed("chrome",(0.93,0.93,0.95),0.05); SATIN=brushed("satin",(0.80,0.80,0.82),0.32)
def plastic(name,col=(0.0065,0.0068,0.0078),rough=0.42):
    """moulded hand-insulator plastic: satin, fine stipple, faint mottling"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=520.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    mo=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=3.0); L(nt,tc.outputs["Object"],mo.inputs["Vector"])
    cr=ramp(nt,[(0.35,tuple(c*0.9 for c in col)),(0.65,tuple(c*1.1 for c in col))]); L(nt,mo.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=float(os.environ.get("PSPEC","0.25"))
    bm=N(nt,"ShaderNodeBump",Strength=0.12,Distance=0.002); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
INS=plastic("ins"); INSC=rubber("insc",(0.075,0.075,0.08)); LEVM=plastic("lev",(0.012,0.012,0.014),0.35)
def car_paint(name,col=(0.010,0.045,0.20)):
    """metallic car paint: base + tiny flakes under a glossy clear coat"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=900.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    cr=ramp(nt,[(0.0,col),(1.0,tuple(min(1,c*2.2+0.03) for c in col))]); L(nt,v.outputs["Color"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Metallic"].default_value=0.75; b.inputs["Roughness"].default_value=0.32
    b.inputs["Coat Weight"].default_value=0.45; b.inputs["Coat Roughness"].default_value=0.12
    return m
CARP=car_paint("carp")
JET.node_tree.nodes["Volume Absorption"].inputs["Density"].default_value=1.4; JET.node_tree.nodes["Volume Absorption"].inputs["Color"].default_value=(1.0,0.78,0.40,1); JET.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(1.0,0.96,0.86,1)
SM=lambda x: sm(x)

# ============================ geometry helpers ============================
def link(o): bpy.context.collection.objects.link(o); return o
def from_bm(bm,name,mats,smooth_=True,sub=0):
    if smooth_:
        for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me))
    for m_ in mats: me.materials.append(m_)
    if sub: s=o.modifiers.new("s","SUBSURF"); s.levels=sub; s.render_levels=sub
    return o
CUTY={"body":0.0,"pfuel":0.0012,"bfuel":0.0012}
def cutbm(bm,cut,mi=1,name=""):
    """remove y<0 and cap the opening with material index mi (inner parts sit a hair in front so their caps win over the body's)"""
    if not cut: return
    g=bm.verts[:]+bm.edges[:]+bm.faces[:]
    sg=-1.0 if cut=="back" else 1.0
    r=bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,sg*CUTY.get(name,-0.0015),0),plane_no=(0,sg,0),clear_inner=True)
    edges=[e for e in bm.edges if e.is_boundary]
    if edges:
        res=bmesh.ops.holes_fill(bm,edges=edges,sides=0)
        for f in res["faces"]:
            f.material_index=mi; f.smooth=False
            if f.normal.y*sg>0: f.normal_flip()          # cap faces look toward the camera
        for f in res["faces"]: f.normal_update()
def revolve_x(loop,seg=64,cut=False,name="rv",mats=(None,None)):
    """closed (x,r) loop revolved round the X axis -> watertight solid; cut removes y<0 (front half)"""
    bm=bmesh.new(); rings=[]
    for i in range(seg):
        a=2*math.pi*i/seg; rings.append([bm.verts.new((x,r*math.sin(a),r*math.cos(a))) for (x,r) in loop])
    n=len(loop)
    for i in range(seg):
        A=rings[i]; B=rings[(i+1)%seg]
        for k in range(n):
            q=(A[k],B[k],B[(k+1)%n],A[(k+1)%n])
            if len(set(q))==4: bm.faces.new(q)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5)
    cutbm(bm,cut,1,name)
    return from_bm(bm,name,[m for m in mats if m])
def revolve_z(loop,seg=64,cut=False,name="rz",mats=(None,None)):
    bm=bmesh.new(); rings=[]
    for i in range(seg):
        a=2*math.pi*i/seg; rings.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for (r,z) in loop])
    n=len(loop)
    for i in range(seg):
        A=rings[i]; B=rings[(i+1)%seg]
        for k in range(n):
            q=(A[k],B[k],B[(k+1)%n],A[(k+1)%n])
            if len(set(q))==4: bm.faces.new(q)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5)
    cutbm(bm,cut,1,name)
    return from_bm(bm,name,[m for m in mats if m])
def frames_along(pts):
    """parallel-transport frames along a polyline"""
    out=[]; up=Vector((0,1,0))
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        nrm=up-t*up.dot(t)
        if nrm.length<1e-4: nrm=Vector((0,0,1))-t*t.z
        nrm.normalize(); bi=t.cross(nrm); out.append((p,t,nrm,bi))
    return out
def sweep(pts,ro,ri=0.0,seg=40,cut=False,name="sw",mats=(None,None),caps=True,rfun=None):
    """tube along a polyline; ri>0 makes it hollow (wall), cut removes y<0; rfun(j,k) scales the outer radius"""
    pts=[Vector(p) for p in pts]; F=frames_along(pts); bm=bmesh.new(); O=[];I=[]
    for j,(p,t,nrm,bi) in enumerate(F):
        O.append([bm.verts.new(p+(nrm*math.cos(2*math.pi*k/seg)+bi*math.sin(2*math.pi*k/seg))*ro*(rfun(j,k) if rfun else 1.0)) for k in range(seg)])
        if ri>0: I.append([bm.verts.new(p+(nrm*math.cos(2*math.pi*k/seg)+bi*math.sin(2*math.pi*k/seg))*ri) for k in range(seg)])
    for j in range(len(pts)-1):
        for k in range(seg):
            k2=(k+1)%seg; bm.faces.new((O[j][k],O[j][k2],O[j+1][k2],O[j+1][k]))
            if ri>0: bm.faces.new((I[j][k],I[j+1][k],I[j+1][k2],I[j][k2]))
    if caps:
        for j,flip in ((0,True),(len(pts)-1,False)):
            if ri>0:
                for k in range(seg):
                    k2=(k+1)%seg; q=(O[j][k],I[j][k],I[j][k2],O[j][k2]); bm.faces.new(q if flip else q[::-1])
            else:
                f=bm.faces.new(O[j][::-1] if flip else O[j])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    cutbm(bm,cut,1,name)
    return from_bm(bm,name,[m for m in mats if m])
def catmull(ctrl,n=10):
    P=[Vector(c) for c in ctrl]; P=[P[0]]+P+[P[-1]]; out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(P[-2]); return out
def along(pts,s):
    """point and tangent at arc-length fraction s (0..1)"""
    L_=[0.0]
    for i in range(1,len(pts)): L_.append(L_[-1]+(pts[i]-pts[i-1]).length)
    d=max(0.0,min(1.0,s))*L_[-1]
    for i in range(1,len(pts)):
        if L_[i]>=d:
            u=(d-L_[i-1])/max(1e-9,L_[i]-L_[i-1]); return pts[i-1].lerp(pts[i],u),(pts[i]-pts[i-1]).normalized()
    return pts[-1],(pts[-1]-pts[-2]).normalized()
def plen(pts): return sum((pts[i]-pts[i-1]).length for i in range(1,len(pts)))
def sph(loc,r,m,scale=(1,1,1),seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,radius=r,segments=seg,ring_count=max(6,seg//2)); o=bpy.context.object; o.scale=scale
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
def drop_along(loc,dirv,r,stretch,m):
    o=sph(loc,r,m,(1,1,stretch),16); o.rotation_euler=Vector(dirv).to_track_quat('Z','Y').to_euler(); return o
def helix(c,axis_x0,axis_x1,r,wire,turns,m,cut=False):
    pts=[Vector((axis_x0+(axis_x1-axis_x0)*i/(turns*24),c[1]+r*math.sin(2*math.pi*i/24),c[2]+r*math.cos(2*math.pi*i/24))) for i in range(int(turns*24)+1)]
    return sweep(pts,wire,0,10,cut,"spring",(SPR,STEELC),True)
def apply_mat(objs,Mx):
    for o in objs: o.matrix_world=Mx@o.matrix_world

# ============================ the nozzle ============================
# local frame: X runs from the hose swivel (-) to the spout tip (+); Z up; the cut plane is y=0, camera on -y.
SP_CTRL=[(0.52,0,0.0),(1.05,0,-0.04),(1.55,0,-0.17),(2.05,0,-0.40),(2.45,0,-0.62)]
SPOUT=catmull(SP_CTRL,10)
SRO,SRI=0.112,0.090                  # spout outer / bore radius (~19 mm real)
HOLE_S=0.93                          # sensing hole position along the spout
VX=-0.12                             # venturi throat / diaphragm chamber x
CHZ=0.30                             # diaphragm level
PX_=-0.52                            # poppet seat x
def body_loop():
    outer=[(-1.32,0.13),(-1.20,0.15),(-1.05,0.16),(-0.95,0.24),(-0.70,0.27),(-0.40,0.27),(-0.20,0.25),(0.05,0.23),(0.30,0.20),(0.46,0.16),(0.56,0.125)]
    inner=[(0.56,SRI),(0.40,0.10),(0.20,0.10),(0.02,0.085),(VX,0.062),(-0.26,0.095),(-0.36,0.13),(PX_+0.04,0.17),(PX_-0.06,0.17),(-0.80,0.19),(-0.98,0.10),(-1.32,0.095)]
    return outer+inner
def nozzle(cut=False,open_=1.0,memb=0.0,latch=1.0,lever=1.0,fill=True):
    """open_: poppet open 0..1; memb: membrane pull 0..1; latch: 1 = balls hold the pin; lever: 1 = lever up"""
    parts=[]
    mats=(ALU,ALUC)
    parts.append(revolve_x(body_loop(),72,cut,"body",mats))
    # diaphragm chamber on top: housing (alu) + cap (alu) ; cavity below the membrane joins the throat by a drilled channel
    hous=[(0.0,CHZ-0.06),(0.21,CHZ-0.06),(0.23,CHZ+0.02),(0.21,CHZ+0.03),(0.17,CHZ+0.03),(0.17,CHZ-0.02),(0.0,CHZ-0.02)]
    h=revolve_z(hous,64,cut,"chh",mats); h.location=(VX,0,0); parts.append(h)
    cap=[(0.0,CHZ+0.03),(0.22,CHZ+0.03),(0.225,CHZ+0.08),(0.19,CHZ+0.13),(0.10,CHZ+0.155),(0.0,CHZ+0.16),(0.0,CHZ+0.13),(0.09,CHZ+0.125),(0.16,CHZ+0.10),(0.18,CHZ+0.05),(0.0,CHZ+0.05)]
    c_=revolve_z(cap,64,cut,"cap",mats); c_.location=(VX,0,0); parts.append(c_)
    # rubber membrane: a disc pulled down in the middle by the vacuum
    d=0.12*sm(memb)
    mloop=[(0.0,CHZ+0.008-d),(0.08,CHZ+0.010-d*0.7),(0.15,CHZ+0.014-d*0.15),(0.205,CHZ+0.010),(0.205,CHZ+0.048),(0.15,CHZ+0.053-d*0.15),(0.08,CHZ+0.050-d*0.7),(0.0,CHZ+0.048-d)]
    mb=revolve_z(mloop,64,cut,"memb",(MEMB,MEMBC)); mb.location=(VX,0,0); parts.append(mb)
    # drilled channel: throat -> chamber
    parts.append(sweep([(VX+0.10,0,0.06),(VX+0.10,0,CHZ-0.02)],0.016,0.010,16,cut,"drill",(ALU,ALUC)))
    # plunger from the membrane down through a sealed sleeve to the latch under the body
    pz=-d*1.0
    parts.append(sweep([(VX,0,CHZ+0.03+pz),(VX,0,-0.40+pz)],0.022,0,20,cut,"plunger",(STEEL,STEELC)))
    parts.append(sweep([(VX,0,0.065),(VX,0,-0.07)],0.04,0.024,24,cut,"sleeve",(ALU,ALUC)))
    # latch housing under the body with three balls; balls hold the lever pin while the plunger's wide part sits behind them
    lh=[(0.0,-0.30),(0.075,-0.30),(0.075,-0.46),(0.05,-0.46),(0.05,-0.32),(0.0,-0.32)]
    l_=revolve_z(lh,48,cut,"latch",mats); l_.location=(VX,0,0); parts.append(l_)
    bo=0.0 if latch>0.5 else 0.025
    for k in range(3):
        a=math.radians(90+120*k); bx=VX+(0.052+bo)*math.cos(a); by=(0.052+bo)*math.sin(a)
        if cut and by<-0.01: continue
        parts.append(sph((bx,by,-0.41),0.018,BALL))
    # lever pin + lever (pivots at the rear end held up by the hold-open clip; the front drops when the latch lets go)
    drop=0.20*(1-lever)
    pin=(VX,0,-0.43-drop)
    parts.append(sweep([(pin[0],-0.07,pin[2]),(pin[0],0.07,pin[2])],0.022,0,20,False,"pin",(STEEL,)))
    rear=Vector((-1.10,0,-0.52)); front=Vector(pin)+Vector((0.05,0,-0.02))
    ang=math.atan2(front.z-rear.z,front.x-rear.x)
    lv=sweep([rear,front],0.035,0,6,False,"lever",(STEEL,)); lv.scale=(1,1.6,0.55);
    # flatten around its own axis: rebuild as a box-like bar
    bpy.data.objects.remove(lv)
    bpy.ops.mesh.primitive_cube_add(location=((rear+front)/2)); lb=bpy.context.object; lb.name="lever"; lb.scale=((front-rear).length/2,0.11,0.03); lb.rotation_euler=(0,-ang,0)
    bevel(lb,0.022,3); lb.data.materials.append(LEVM); parts.append(lb)
    pad=sweep(catmull([rear+Vector((0.10,0,0)),rear,rear+Vector((-0.07,0,-0.05)),rear+Vector((-0.08,0,-0.13))],5),0.03,0,16,False,"lpad",(LEVM,)); pad.scale=(1,3.4,1); pad.location.y=0; parts.append(pad)
    # hold-open clip on the guard bar keeps the rear of the lever up
    parts.append(sweep([(-1.24,0,-0.80),(-1.20,0,-0.66),(-1.12,0,-0.58)],0.018,0,12,False,"clip",(STEEL,)))
    # finger on the lever that holds the poppet back while the lever is up
    fx=PX_-0.08; fz_base=rear.z+(front.z-rear.z)*((fx-rear.x)/(front.x-rear.x))
    parts.append(sweep([(fx,0.0,fz_base),(fx,0.0,fz_base+0.38+0.0*lever)],0.018,0,16,cut,"finger",(STEEL,STEELC)))
    # trigger guard loop
    parts+=insulator(cut)
    # poppet valve: disc on a stem, spring behind it pushes it onto the seat; while open the finger holds it back
    px=PX_-0.26*open_
    parts.append(revolve_x([(px-0.02,0.0),(px-0.02,0.15),(px+0.01,0.155),(px+0.03,0.13),(px+0.03,0.0)],48,cut,"poppet",(BRASS,STEELC)))
    parts.append(sweep([(px-0.02,0,0),(-0.95,0,0)],0.02,0,16,cut,"stem",(STEEL,STEELC)))
    parts.append(helix((0,0,0),-0.94,px-0.03,0.085,0.022,6,SPR,False))     # the whole spring is shown, even in the cut view, so it reads as a spring
    # seat ring
    parts.append(revolve_x([(PX_+0.03,0.13),(PX_+0.07,0.13),(PX_+0.07,0.175),(PX_+0.03,0.175)],48,cut,"seat",(BRASS,STEELC)))
    # rubber grip on the upper rear body, hose swivel at the back
    # hose swivel: smooth swivel body, a hex nut, a collar, then the crimped hose ferrule (no thread-like rings)
    parts.append(revolve_x([(-1.42,0.0),(-1.42,0.150),(-1.34,0.150),(-1.31,0.135),(-1.31,0.0)],64,False,"swivel",(SATIN,)))
    hx=revolve_x([(-1.54,0.0),(-1.54,0.205),(-1.42,0.205),(-1.42,0.0)],6,False,"hexnut",(STEEL,))
    for f in hx.data.polygons: f.use_smooth=False
    hb=hx.modifiers.new("b","BEVEL"); hb.width=0.012; hb.segments=2; hb.limit_method='ANGLE'; parts.append(hx)
    parts.append(revolve_x([(-1.62,0.0),(-1.62,0.140),(-1.60,0.155),(-1.54,0.155),(-1.54,0.0)],64,False,"collar",(SATIN,)))
    parts.append(revolve_x([(-1.98,0.0),(-1.98,0.150),(-1.95,0.172),(-1.80,0.172),(-1.78,0.164),(-1.76,0.172),(-1.65,0.172),(-1.62,0.150),(-1.62,0.0)],64,False,"ferrule",(SATIN,)))
    # spout: hollow steel tube; a ring where it meets the body
    spo=sweep(SPOUT,SRO,SRI,48,cut,"spout",(CHROME,STEELC)); parts.append(spo)
    parts.append(spout_spring(cut))
    _,hp_,nd_=sense_path()
    bpy.ops.mesh.primitive_cylinder_add(location=hp_+nd_*SRO,radius=float(os.environ.get("HOLER","0.034")),depth=0.08,vertices=32); hc=bpy.context.object; hc.rotation_euler=nd_.to_track_quat('Z','Y').to_euler()
    bd=spo.modifiers.new("h","BOOLEAN"); bd.operation='DIFFERENCE'; bd.object=hc; bd.solver='EXACT'
    bpy.context.view_layer.objects.active=spo; bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(hc)
    parts.append(revolve_x([(0.46,0.0),(0.46,0.145),(0.60,0.145),(0.63,0.125),(0.63,0.0)],48,cut,"ring",(CHROME,STEELC)))
    # the tiny sensing hole on the spout underside, near the tip
    _,hp,nd=sense_path()
    if not cut:   # dark inside of the bore seen through the hole
        bpy.ops.mesh.primitive_cylinder_add(location=hp+nd*(SRI-0.004),radius=0.05,depth=0.006,vertices=32); ho=bpy.context.object
        ho.rotation_euler=nd.to_track_quat('Z','Y').to_euler(); ho.data.materials.append(DARK); parts.append(ho)

    if cut and fill:   # fuel standing in the passage and the bore
        inner=body_loop()[11:]
        loop=[(0.555,0.0)]+[(x,max(0.0,r-0.006)) for (x,r) in inner]+[(-1.32,0.0)]
        loop=[(x,r) for (x,r) in loop]
        f1=revolve_x(loop[::-1],64,True,"pfuel",(FUEL,FUEL)); parts.append(f1)
        parts.append(sweep(SPOUT,SRI-0.006,0,40,True,"bfuel",(FUEL,FUEL)))
    return parts
INS_OUT=[(0.50,0.22),(0.36,0.44),(0.12,0.56),(-0.20,0.57),(-0.55,0.50),(-0.95,0.42),(-1.28,0.38),(-1.47,0.30),
         (-1.49,0.05),(-1.49,-0.40),(-1.51,-0.78),(-1.47,-0.95),(-1.28,-1.00),(-0.92,-0.94),(-0.52,-0.82),(-0.20,-0.68),(0.14,-0.58),(0.40,-0.42),(0.50,-0.22)]
INS_HOLE=[(-0.40,-0.34),(-1.30,-0.34),(-1.32,-0.80),(-0.95,-0.77),(-0.56,-0.63)]
def prism(poly,hw,name,mat=None):
    bm=bmesh.new(); v0=[bm.verts.new((x,-hw,z)) for x,z in poly]; v1=[bm.verts.new((x,hw,z)) for x,z in poly]
    bm.faces.new(v0); bm.faces.new(v1[::-1]); n=len(poly)
    for i in range(n):
        j=(i+1)%n; bm.faces.new((v0[i],v0[j],v1[j],v1[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return from_bm(bm,name,[mat] if mat else [],smooth_=False)
def bdiff(o,cutter,mode='INDEX'):
    d=o.modifiers.new("d","BOOLEAN"); d.operation='DIFFERENCE'; d.object=cutter; d.solver='EXACT'; d.material_mode=mode
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="d"); bpy.data.objects.remove(cutter)
def insulator(cut=False,hw=0.34,wall=0.045):
    """the moulded hand insulator that makes it read as a pump nozzle: fat rounded top, a big hand opening with the guard bar under it"""
    o=prism(INS_OUT,hw,"insul",INS); bdiff(o,prism(INS_HOLE,hw+0.3,"ih"))
    bv=o.modifiers.new("b","BEVEL"); bv.width=0.10; bv.segments=6; bv.limit_method='ANGLE'; bv.angle_limit=math.radians(40)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="b")
    so=o.modifiers.new("s","SOLIDIFY"); so.thickness=wall; so.offset=-1.0; so.use_even_offset=True
    bpy.ops.object.modifier_apply(modifier="s")
    for loc,r in (((0.46,0,0),0.150),((-1.48,0,0),0.185)):
        bpy.ops.mesh.primitive_cylinder_add(location=loc,radius=r,depth=0.3,vertices=48,rotation=(0,math.pi/2,0)); bdiff(o,bpy.context.object)
    if cut:
        bpy.ops.mesh.primitive_cube_add(location=(0,-3.0+(0.0 if cut is True else 6.0),0),size=6.0); cb=bpy.context.object; cb.data.materials.append(INSC); bdiff(o,cb,'TRANSFER')
    for p_ in o.data.polygons: p_.use_smooth=True
    try:
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    except Exception as e: print("smooth",e)
    # moulded grip panels on both sides (green rubber over-mould with a soft rim), so the handle reads as a pump nozzle, not a box
    out=[o]
    for sy in ((1,) if cut else (1,-1)):
        bpy.ops.mesh.primitive_cylinder_add(location=(-0.52,sy*(hw+0.012),0.13),radius=1.0,depth=0.05,vertices=64,rotation=(math.pi/2,0,0)); g=bpy.context.object
        g.scale=(0.46,0.24,1.0); bpy.ops.object.transform_apply(scale=True); bevel(g,0.03,4); g.data.materials.append(GREEN); g.name="grip"
        for k in range(5):
            bpy.ops.mesh.primitive_cylinder_add(location=(-0.86+0.17*k,sy*(hw+0.04),0.13),radius=0.022,depth=0.30,vertices=16); r_=bpy.context.object
            r_.rotation_euler=(0,0,0); r_.data.materials.append(GREEN); r_.name="gripr"; out.append(r_)
        out.append(g)
    return out
def spout_spring(cut=False,s0=0.03,s1=0.20,turns=8,r=SRO+0.016,wire=0.011):
    """the coil spring wound round the spout near the body"""
    pts=[]; n=int(turns*24)
    base=[along(SPOUT,s0+(s1-s0)*i/n) for i in range(n+1)]
    for i,(p,t) in enumerate(base):
        a=2*math.pi*i/24; nrm=Vector((0,1,0)); bi=t.cross(nrm).normalized()
        pts.append(p+(nrm*math.cos(a)+bi*math.sin(a))*r)
    return sweep(pts,wire,0,10,cut,"sspring",(CHROME,STEELC))
def sense_path():
    """the hole on the back of the spout near the tip -> bends to the top of the bore -> along it -> up into the chamber"""
    hp,t=along(SPOUT,HOLE_S); nd=Vector((0,1,0))
    p0,t0=along(SPOUT,HOLE_S-0.02); up0=-t0.cross(Vector((0,1,0))).normalized()
    if up0.z<0: up0=-up0
    pts=[hp+nd*(SRI-0.016),p0+nd*(SRI*0.55)+up0*(SRI*0.35)]
    for s in (0.86,0.78,0.62,0.45,0.28,0.12,0.02):
        p,t2=along(SPOUT,s); up=-t2.cross(Vector((0,1,0))).normalized()
        if up.z<0: up=-up
        pts.append(p+up*(SRI-0.022))
    pts+= [Vector((0.40,0,0.075)),Vector((0.18,0,0.075)),Vector((VX+0.06,0,0.11)),Vector((VX+0.06,0,CHZ-0.03))]
    return catmull(pts,6),hp,nd
AIRM=None
def airm():
    global AIRM
    if AIRM is None: AIRM=simple("airm",(0.6,0.85,1.0),0.2,0.0,emit=(0.45,0.82,1.0),es=float(os.environ.get("AIRE","1.6")))
    return AIRM
def arrow(p,d,L,r,m=None,head=0.35):
    """a clean glowing arrow from p along d (length L): shows which way something moves"""
    m=m or airm(); d=Vector(d).normalized(); p=Vector(p); q=d.to_track_quat('Z','Y').to_euler()
    bpy.ops.mesh.primitive_cylinder_add(location=p+d*L*(1-head)/2,radius=r,depth=L*(1-head),vertices=24,rotation=q); a=bpy.context.object; a.data.materials.append(m); a.visible_shadow=False
    bpy.ops.mesh.primitive_cone_add(location=p+d*L*(1-head/2),radius1=r*2.6,radius2=0.0,depth=L*head,vertices=24,rotation=q); c=bpy.context.object; c.data.materials.append(m); c.visible_shadow=False
    return [a,c]
def air_specks(hpW,ndW,T,amount=1.0,n=16,seed=4):
    """air drawn into the hole: light-blue streaks flowing in from all round; amount 0 = nothing goes in"""
    rr=random.Random(seed)
    if amount<=0.02: return
    for k in range(n):
        s=(k/n+T*1.6*amount+rr.random()*0.1)%1.0; a=rr.uniform(0,2*math.pi); r0=0.16*(1-s)
        side=Vector((math.cos(a),0,math.sin(a))); side-=ndW*side.dot(ndW)
        p=hpW+ndW*(0.03+0.30*(1-s))+side*r0
        drop_along(p,(hpW-p).normalized(),(0.0028+0.0025*(1-s))*min(1,amount*1.5),4.0+6.0*s,airm())
def sense_tube(cut):
    pts,hp,nd=sense_path()
    o=sweep(pts,0.026,0.016,20,cut,"sense",(STEEL,STEELC))
    return [o],pts
def bubbles(pts,phase,n=9,r=0.011,flow=1.0,cut=True):
    out=[]
    if flow<=0.0: return out
    for k in range(n):
        s=(k/n+phase)%1.0
        if s>flow: continue
        p,t=along(pts,s); out.append(drop_along(p,t,r,1.8,airm()))
    return out
def flow_streaks(phase,n=60,speed=1.0,seed=3,open_=1.0):
    """amber droplets riding the fuel through the body: slow in the wide chamber, fast through the seat and the throat"""
    rr=random.Random(seed); out=[]
    if open_<=0.02: return out
    path=[Vector((-1.30,0,0)),Vector((-0.95,0,0)),Vector((PX_-0.05,0,0)),Vector((PX_+0.10,0,0)),Vector((VX,0,0)),Vector((0.40,0,0))]+[Vector(p) for p in SPOUT[1:]]
    def rad_at(x):
        if x<-0.98: return 0.09
        if x<PX_-0.05: return 0.16
        if x<-0.26: return 0.11
        if x<VX+0.08: return 0.055
        if x<0.5: return 0.085
        return SRI-0.01
    for k in range(n):
        s=(rr.random()+phase*speed)%1.0
        p,t=along(path,s)
        rad=rad_at(p.x); off=Vector((0,rr.uniform(0.0,1.0)*rad*0.9,rr.uniform(-1,1)*rad*0.85))
        if off.y<0: off.y=-off.y
        st=1.6+4.0*(0.09/max(rad,0.05))**1.2*open_
        out.append(drop_along(p+off,t,0.0035+0.002*rr.random(),st*1.8,STRK))
    return out
def pulse(pts,s,length=0.10):
    if s<0 or s>1+length: return []
    a=max(0.0,s-length); b=min(1.0,s)
    if b-a<0.01: return []
    seg=[along(pts,a+(b-a)*i/8)[0] for i in range(9)]
    return [sweep(seg,0.011,0,12,False,"pulse",(PULSE,))]

# ============================ the car, its filler pipe and tank (x-ray) ============================
# real proportions to the nozzle (1 unit ~ 8 cm): filler door ~84 cm up, rear wheel ~58 cm across, tank under the floor.
# The car side is the plane x~0 (outside at x<0, the nozzle hangs outside); +y is toward the rear of the car.
XR=1.0                                   # 0 = painted car, 1 = x-ray (see-through shell with glowing edges)
def xray_mat(name,base_fn,tint=(0.55,0.85,1.0),rim=0.9,keep=0.0,glass=None):
    """wrap a material: mix(original, ghost) by XR. ghost = clear body whose edges glow (fresnel), like an x-ray"""
    m=base_fn(name); nt=m.node_tree; out=nt.nodes["Material Output"]; b=nt.nodes["Principled BSDF"]
    tr=N(nt,"ShaderNodeBsdfTransparent")
    if glass: tr.inputs["Color"].default_value=(*glass,1)       # tinted see-through body, so it reads as a solid car shape
    em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(*tint,1); em.inputs["Strength"].default_value=rim
    lw=N(nt,"ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.5
    pw=math_(nt,'POWER',lw.outputs["Facing"],vb=float(os.environ.get("XPOW","5.0")))
    gm=N(nt,"ShaderNodeMixShader"); L(nt,pw,gm.inputs[0]); L(nt,tr.outputs[0],gm.inputs[1]); L(nt,em.outputs[0],gm.inputs[2])
    if keep>0:
        g2=N(nt,"ShaderNodeMixShader"); g2.inputs[0].default_value=keep; L(nt,gm.outputs[0],g2.inputs[1]); L(nt,b.outputs[0],g2.inputs[2]); gm=g2
    mx=N(nt,"ShaderNodeMixShader"); mx.inputs[0].default_value=XR; L(nt,b.outputs[0],mx.inputs[1]); L(nt,gm.outputs[0],mx.inputs[2])
    L(nt,mx.outputs[0],out.inputs["Surface"]); m.blend_method='HASHED' if hasattr(m,'blend_method') else None
    return m
M0=Vector((0.30,0,10.5)); MOUTH=M0
NDIR=Vector((-math.sin(math.radians(40)),0,math.cos(math.radians(40)))); NLEN=2.6; NRI,NRO=0.20,0.214
NECK0=MOUTH-NDIR*NLEN
DEP=0.95
PIPE=catmull([NECK0+NDIR*0.05,NECK0-NDIR*0.55,Vector((2.50,0,7.35)),Vector((2.62,0,6.40)),Vector((2.62,0,5.05))],8)
TX0,TX1,TY0,TY1,TZ0,TZ1=0.8,7.6,-4.2,2.0,2.5,5.3
WC=Vector((1.55,6.4,3.8)); WR=3.55
def car_mats():
    global CARX,TANKX,GLASSX,TRIMX
    CARX=xray_mat("carx",lambda n: car_paint(n),(0.45,0.75,1.0),float(os.environ.get("XRIM","0.55")),keep=0.0)
    TANKX=xray_mat("tankx",lambda n: rubber(n,(0.007,0.0075,0.008)),(0.65,0.75,0.85),0.18,keep=float(os.environ.get("TKEEP","0.10")))
    GLASSX=xray_mat("glassx",lambda n: simple(n,(0.01,0.012,0.015),0.05,0.0,coat=1.0),(0.55,0.85,1.0),0.22)
    TRIMX=xray_mat("trimx",lambda n: plastic(n),(0.55,0.85,1.0),0.25)
def grid_surface(name,f,u0,u1,v0,v1,nu,nv,mat,thick=0.05):
    """surface p=f(u,v) on a grid, solidified"""
    bm=bmesh.new(); G=[[bm.verts.new(f(u0+(u1-u0)*i/nu,v0+(v1-v0)*j/nv)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv): bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    o=from_bm(bm,name,[mat])
    so=o.modifiers.new("s","SOLIDIFY"); so.thickness=thick; so.offset=0.0
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="s")
    return o
def side_x(y,z):
    """outer skin: a gentle bulge at shoulder height, tucking in at the rear corner"""
    x=-0.32*math.sin(math.pi*max(0.0,min(1.0,(z-1.4)/10.2)))**0.7+0.06*math.exp(-((z-8.2)/0.10)**2)*-1.0
    if y>8.4: x+=0.9*((y-8.4)/1.8)**2
    return x
def car(door=True):
    car_mats(); objs=[]
    sk=grid_surface("carside",lambda y,z:Vector((side_x(y,z),y,z)),-24.0,10.2,1.4,11.6,170,60,CARX)
    for loc,r,d in (((0,WC.y,WC.z),4.25,3.0),((0,0,MOUTH.z),0.78,3.0)):
        bpy.ops.mesh.primitive_cylinder_add(location=loc,radius=r,depth=d,vertices=96,rotation=(0,math.pi/2,0)); bdiff(sk,bpy.context.object)
    objs.append(sk)
    # wheel-arch lip, sill, door seam, rear bumper corner, tail light
    objs.append(sweep([Vector((side_x(0,1.4)-0.05,WC.y+4.25*math.sin(a),WC.z+4.25*math.cos(a))) for a in [math.radians(t) for t in range(-100,101,5)]],0.07,0,12,False,"lip",(TRIMX,)))
    objs.append(sweep([Vector((-0.05,-24.0,1.45)),Vector((-0.05,WC.y-4.4,1.45))],0.16,0,16,False,"sill",(TRIMX,)))
    objs.append(sweep([Vector((side_x(-6.5,z)-0.012,-6.5,z)) for z in [1.6+0.4*k for k in range(25)]],0.012,0,8,False,"seam",(DARK,)))
    if door:
        bpy.ops.mesh.primitive_cube_add(location=(0.9,9.7,9.4)); tl=bpy.context.object; tl.scale=(0.85,0.35,0.85); bevel(tl,0.15,4)
        tl.data.materials.append(xray_mat("taill",lambda n: simple(n,(0.55,0.02,0.02),0.05,0.0,trans=0.3,coat=1.0,emit=(1.0,0.05,0.03),es=0.6),(1.0,0.35,0.3),0.3)); objs.append(tl)
    bpy.ops.mesh.primitive_cube_add(location=(1.2,9.9,2.8)); bp=bpy.context.object; bp.scale=(1.3,0.5,0.9); bevel(bp,0.25,4); bp.data.materials.append(TRIMX); objs.append(bp)
    # window (dark glass) leaning in, roof
    objs.append(grid_surface("window",lambda y,z:Vector((side_x(y,11.6)+0.42*(z-11.6),y,z)),-22.0,8.6,11.75,14.6,60,10,GLASSX,0.03))
    objs.append(grid_surface("pillar",lambda y,z:Vector((side_x(y,11.6)+0.42*(z-11.6),y,z)),8.6,10.0,11.6,14.6,8,10,CARX,0.05))
    objs.append(grid_surface("roof",lambda x,y:Vector((x,y,14.75-0.04*x*x/6)),1.25,9.0,-22.0,10.0,20,40,CARX,0.06))
    # fuel-door pocket (black plastic cup) and the door itself, swung open toward the front
    cup=revolve_z([(0.80,0.0),(0.78,-0.05),(0.70,-0.35),(0.62,-0.42),(0.0,-0.42),(0.0,-0.38),(0.58,-0.38),(0.66,-0.32),(0.74,-0.04),(0.76,0.0)],64,False,"cup",(TRIMX,))
    cup.matrix_world=Matrix.Translation((side_x(0,MOUTH.z)+0.02,0,MOUTH.z))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(math.pi,4,'X'); objs.append(cup)
    if door:
        hinge=Vector((side_x(-0.8,MOUTH.z)-0.02,-0.80,MOUTH.z))
        bpy.ops.mesh.primitive_cylinder_add(location=(0,0,0),radius=0.74,depth=0.05,vertices=64,rotation=(0,math.pi/2,0)); dr=bpy.context.object
        dr.data.materials.append(CARP); dr.data.materials.append(INS)      # the door stays solid paint even in x-ray
        for f in dr.data.polygons: f.material_index=0 if f.normal.x<-0.5 else 1
        dr.matrix_world=Matrix.Translation(hinge)@Matrix.Rotation(math.radians(105),4,"Z")@Matrix.Translation(Vector((side_x(0,MOUTH.z)-0.04,0.0,MOUTH.z))-hinge)
        objs.append(dr)
    # rear wheel: tyre with tread, five-spoke rim
    TYX=xray_mat("tyrex",lambda n: rubber(n,(0.02,0.02,0.022)),(0.5,0.6,0.7),0.15,keep=0.35)
    RIMX=xray_mat("rimx",lambda n: brushed(n,(0.80,0.80,0.82),0.32),(0.6,0.7,0.8),0.15,keep=0.30)
    tyre=revolve_x([(-1.10,2.30),(-1.12,3.20),(-0.95,3.52),(-0.6,3.58),(0.6,3.58),(0.95,3.52),(1.12,3.20),(1.10,2.30)],96,False,"tyre",(TYX,))
    tyre.location=WC; objs.append(tyre)
    rim=revolve_x([(-1.14,0.0),(-1.14,2.32),(-0.9,2.36),(-0.6,2.1),(-0.6,0.5),(-0.75,0.3),(-0.75,0.0)],64,False,"rim",(RIMX,)); rim.location=WC; objs.append(rim)
    for k in range(5):
        a=2*math.pi*k/5
        objs.append(sweep([WC+Vector((-0.95,0.45*math.sin(a),0.45*math.cos(a))),WC+Vector((-1.0,2.15*math.sin(a),2.15*math.cos(a)))],0.20,0,12,False,"spoke",(RIMX,)))
    # floor pan above the tank (x-ray)
    for o in objs: o["carbody"]=1
    return objs

def station(cam,tgt):
    """the petrol station behind the shot, on the table: a pump island with two dispensers, a canopy post and the canopy lights.
    It is placed behind the subject along the view, and only ever seen blurred, so the background reads as a real place."""
    objs=[]
    conc=simple("conc",(0.42,0.41,0.39),0.8,0.5,40); white=simple("pwhite",(0.55,0.56,0.55),0.35,0.1,coat=0.4)
    green=simple("pgreen",(0.02,0.24,0.12),0.35,0.1,coat=0.5); black=simple("pblack",(0.02,0.02,0.022),0.5,0.1)
    scr=simple("pscr",(0.02,0.04,0.05),0.1,0.0,emit=(0.55,0.95,1.0),es=2.5); sign=simple("psign",(0.9,0.9,0.85),0.3,0.0,emit=(1.0,0.92,0.75),es=3.0)
    red=simple("pred",(0.55,0.03,0.02),0.3,0.1,coat=0.6); lampm=simple("lamp",(1,1,1),0.3,0.0,emit=(1.0,0.90,0.72),es=float(os.environ.get("LAMPE","12.0")))
    cam=Vector(cam); tgt=Vector(tgt); f=tgt-cam; f.z=0; f.normalize(); r=f.cross(Vector((0,0,1))).normalized()
    D=float(os.environ.get("STD","34.0")); o0=Vector((tgt.x,tgt.y,0))+f*D
    def put_box(c,sx,sy,sz,m,bw=0.3):
        bpy.ops.mesh.primitive_cube_add(location=c); o=bpy.context.object; o.scale=(sx,sy,sz)
        o.rotation_euler=(0,0,math.atan2(r.y,r.x)); bevel(o,bw,3); o.data.materials.append(m); objs.append(o); return o
    put_box(o0+Vector((0,0,0.9)),32,2.6,0.9,conc,0.35)                       # island kerb, across the view
    put_box(o0+Vector((0,0,1.85))-f*0.05,32.1,2.7,0.08,simple("stripe",(0.8,0.62,0.05),0.5,0.1),0.0)
    for lat in (float(os.environ.get("PL1","-6.5")),float(os.environ.get("PL2","9.0"))):
        c=o0+r*lat
        put_box(c+Vector((0,0,12.5)),6.5,2.2,10.5,white,0.5)
        put_box(c+Vector((0,0,8.5))-f*2.15,6.2,0.12,3.6,green,0.15)
        put_box(c+Vector((0,0,24.6)),6.7,2.4,1.6,red,0.4)
        put_box(c+Vector((0,0,24.6))-f*2.35,5.6,0.06,0.9,sign,0.0)
        for dy in (-3.2,3.2):
            put_box(c+r*dy+Vector((0,0,17.0))-f*2.25,2.2,0.06,1.4,scr,0.1)
            put_box(c+r*dy+Vector((0,0,12.6))-f*2.6,0.6,0.5,1.2,black,0.2)
    bpy.ops.mesh.primitive_cylinder_add(location=o0+r*22+Vector((0,0,30)),radius=1.4,depth=60,vertices=32); o=bpy.context.object; o.data.materials.append(white); objs.append(o)
    rr=random.Random(9)
    for k in range(26):     # canopy and street lights far behind: soft round bokeh
        p=o0+f*rr.uniform(18,45)+r*rr.uniform(-30,30)+Vector((0,0,rr.uniform(6,42)))
        sph(p,rr.uniform(0.5,1.1),lampm)
    for o in objs:
        for p in o.data.polygons: p.use_smooth=True
    return objs

def hide_occluders(cam,tgt,lens,objs,frac=1.0):
    """hide any car-body panel that crosses the middle of the frame between the lens and the subject"""
    cam=Vector(cam); tgt=Vector(tgt); fwd=(tgt-cam).normalized(); d=(tgt-cam).length
    rt=fwd.cross(Vector((0,0,1))).normalized(); up=rt.cross(fwd).normalized()
    hw=d*(36.0*9/16/2)/lens*frac; hh=d*(36.0/2)/lens*frac
    dg=bpy.context.evaluated_depsgraph_get(); hid=[]
    for o in objs:
        if o.name not in bpy.data.objects or o.hide_render: continue
        inv=o.matrix_world.inverted(); hit=False
        for i in range(7):
            for j in range(9):
                q=tgt+rt*hw*(i/3-1)+up*hh*(j/4-1)
                a=inv@cam; b=inv@q; v=b-a
                h,loc,n,idx=o.ray_cast(a,v.normalized(),distance=v.length*0.92,depsgraph=dg)
                if h: hit=True; break
            if hit: break
        if hit: o.hide_render=True; hid.append(o.name)
    print("HIDDEN",hid)

def tank(level,cut_neck=False):
    """the tank under the floor, the filler pipe from it up to the mouth, and the petrol filled up to 'level'"""
    objs=[]
    bpy.ops.mesh.primitive_cube_add(location=((TX0+TX1)/2,(TY0+TY1)/2,(TZ0+TZ1)/2)); t=bpy.context.object; t.scale=((TX1-TX0)/2,(TY1-TY0)/2,(TZ1-TZ0)/2)
    bpy.ops.object.transform_apply(scale=True); bevel(t,0.45,6)
    s_=t.modifiers.new("s","SOLIDIFY"); s_.thickness=0.06
    t.data.materials.append(TANKX); objs.append(t)
    # dark underbody behind and under the tank, so the backdrop never shows through the x-rayed tank
    UB=simple("underb",(0.035,0.036,0.04),0.6,0.2,300)
    for loc,sc in (((TX1+0.6,(TY0+TY1)/2,3.6),(0.05,4.6,2.6)),(((TX0+TX1)/2+0.5,(TY0+TY1)/2,1.0),(4.2,4.6,0.05))):
        bpy.ops.mesh.primitive_cube_add(location=loc); ub=bpy.context.object; ub.scale=sc; ub.data.materials.append(UB); objs.append(ub)
    for sx in (TX0+0.6,TX1-0.6): objs.append(sweep([Vector((sx,TY0-0.3,TZ0-0.05)),Vector((sx,TY1+0.3,TZ0-0.05))],0.07,0,12,False,"strap",(STEEL,)))
    # neck (clear, as if x-rayed) + the pipe down to the tank, mouth ring and seal
    objs.append(sweep([NECK0-NDIR*0.06,MOUTH],NRO,NRI,48,cut_neck,"neck",(ACRYL,STEELC)))
    objs.append(sweep(PIPE,NRO,NRI,48,cut_neck,"pipe",(ACRYL,STEELC)))
    objs.append(sweep([MOUTH-NDIR*0.02,MOUTH+NDIR*0.08],NRO+0.05,NRI,48,cut_neck,"mouth",(STEEL,STEELC)))
    objs.append(sweep([MOUTH+NDIR*0.08,MOUTH+NDIR*0.11],NRO+0.03,NRI-0.01,48,cut_neck,"seal",(RUB,RUB)))
    if level>TZ0+0.05:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
        for v in bm.verts: v.co=Vector(((TX0+TX1)/2+v.co.x*(TX1-TX0-0.12),(TY0+TY1)/2+v.co.y*(TY1-TY0-0.12),(TZ0+TZ1)/2+v.co.z*(TZ1-TZ0-0.12)))
        me=bpy.data.meshes.new("liq"); bm.to_mesh(me); bm.free(); lq=link(bpy.data.objects.new("liq",me))
        for nm,pts in (("lqn",[NECK0-NDIR*0.10,MOUTH-NDIR*0.03]),("lqp",[p.copy() for p in PIPE[:-1]]+[PIPE[-1]-Vector((0,0,0.3))])):
            nk=sweep(pts,NRI-0.008,0,40,False,nm,(FUEL,))
            u=lq.modifiers.new("u","BOOLEAN"); u.operation='UNION'; u.object=nk; u.solver='EXACT'
            bpy.context.view_layer.objects.active=lq; bpy.ops.object.modifier_apply(modifier="u"); bpy.data.objects.remove(nk)
        bm=bmesh.new(); bm.from_mesh(lq.data)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,level),plane_no=(0,0,1),clear_outer=True)
        edges=[e for e in bm.edges if e.is_boundary]
        if edges: bmesh.ops.holes_fill(bm,edges=edges,sides=0)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.normal_update()
        bm.to_mesh(lq.data); bm.free(); lq.data.materials.clear(); lq.data.materials.append(FUEL); lq.data.materials.append(SURF)
        SURF.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=float(os.environ.get("SURFE","1.6"))*(0.28 if level<TZ1+0.1 else 1.0)  # wide tank surface: soft glow, no white-out
        for p in lq.data.polygons:      # the flat top of the petrol gets the glowing surface (set after the slots: clearing slots resets indices)
            p.material_index=1 if (abs(p.normal.z)>0.9 and all(abs(lq.data.vertices[v].co.z-level)<2e-3 for v in p.vertices)) else 0
        print('CAPFACES',sum(1 for p in lq.data.polygons if p.material_index==1),'level',round(level,2))
        for p in lq.data.polygons: p.use_smooth=False
        objs.append(lq)
    return objs

def nozzle_in_neck(depth=0.45,cut=False,**kw):
    """place the nozzle so its spout runs down the neck axis, tip 'depth' below the mouth"""
    parts=nozzle(cut,**kw)
    tipL,tL=along(SPOUT,1.0)
    want=-NDIR
    a0=math.atan2(tL.z,tL.x); a1=math.atan2(want.z,want.x)
    Mx=Matrix.Translation(MOUTH-NDIR*depth)@Matrix.Rotation(-(a1-a0),4,'Y')@Matrix.Translation(-tipL)
    apply_mat(parts,Mx)
    return parts,Mx

def hose(Mx,n=22):
    pts=[Mx@Vector((-1.96,0,0)),Mx@Vector((-2.4,0,0.05)),Mx@Vector((-2.9,-0.5,0.7)),Mx@Vector((-3.2,-1.4,2.6)),Mx@Vector((-3.0,-2.0,7.0))]
    pts=catmull(pts,8); o=sweep(pts,0.15,0,32,False,"hose",(HOSE,))
    return [o]

def stream(tip,tdir,level,on=1.0,ph=0.0,splash=True):
    """petrol leaving the tip inside the neck: it falls, lands on the lower wall of the neck, runs down it and drops down the pipe onto the surface"""
    out=[]
    if on<=0.02: return out
    a=Vector(tip); pts=[a]; v=Vector(tdir)*1.2; p=Vector(a); dt=0.012
    axis=-NDIR
    def off_axis(q):
        d=q-NECK0; s=d.dot(-axis*-1)
        c=NECK0+(-axis)*((q-NECK0).dot(-axis)) if False else None
        rel=q-MOUTH; along_=rel.dot(axis); radial=rel-axis*along_
        return radial.length,along_
    hit=None
    while p.z>level and len(pts)<200:
        v+=Vector((0,0,-9.0))*dt; p=p+v*dt
        r_,al=off_axis(p)
        if al<NLEN and r_>NRI-0.05: hit=p.copy(); break
        pts.append(p.copy())
    if hit is not None:
        # film along the lower wall of the neck, then a free fall down the vertical pipe
        dn=Vector((0,0,-1))-axis*Vector((0,0,-1)).dot(axis); dn.normalize()
        al0=(hit-MOUTH).dot(axis)
        for k in range(1,12):
            al=al0+(NLEN-al0)*k/11; q=MOUTH+axis*al+dn*(NRI-0.05)
            if q.z<level: break
            pts.append(q)
        for p_ in PIPE[1:]:
            q=Vector((p_.x,0,p_.z))
            if q.z<level: pts.append(Vector((q.x,0,level))); break
            pts.append(q)
    if len(pts)>2:
        pts=catmull(pts,2); n_=len(pts)
        def rf(j,k):
            f=j/max(1,n_-1); a_=2*math.pi*k/24
            return (1.0-0.30*f)*(1.0+0.05*math.sin(60*f-ph*40+2*a_)+0.05*noise.noise(Vector((f*14-ph*9,math.cos(a_),math.sin(a_)))))
        out.append(sweep(pts,0.040*on,0,24,False,"jet",(JET,),True,rf))
        if splash:
            rr=random.Random(int(ph*40))
            for k in range(10):
                q=pts[-1]+Vector((rr.uniform(-0.10,0.10),rr.uniform(-0.08,0.08),rr.uniform(0.0,0.03)))
                out.append(sph(q,rr.uniform(0.004,0.010),BUB))
    return out

# ============================ SCENES ============================
def glow_parts(prefixes,k,col=(1.0,0.55,0.12)):
    """highlight the part the narrator names: its surfaces glow warm for a moment (k 0..1)"""
    if k<=0.01: return
    for o in list(bpy.data.objects):
        if o.type!='MESH' or not o.name.split('.')[0] in prefixes: continue
        for i,m in enumerate(o.data.materials):
            if m is None: continue
            m2=m.copy(); b=m2.node_tree.nodes.get("Principled BSDF") if m2.use_nodes else None
            if b:
                b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=float(os.environ.get("GLOWE","2.2"))*k
            o.data.materials[i]=m2
def win(T,a,b,r=0.06):
    """0..1 window: rises at a, falls at b"""
    return sm((T-a)/r)*(1-sm((T-b)/r))
def hole_ring(hpW,ndW,k,r=0.068):
    if k<=0.01: return
    bpy.ops.mesh.primitive_torus_add(location=hpW+ndW*0.004,major_radius=r*(1.0+0.25*(1-k)),minor_radius=0.011,major_segments=48,minor_segments=8)
    o=bpy.context.object; o.rotation_euler=ndW.to_track_quat('Z','Y').to_euler()
    o.data.materials.append(simple("hring",(1.0,0.6,0.15),0.3,0.0,emit=(1.0,0.55,0.12),es=4.0*k)); o.visible_shadow=False
SC=SCN; B={12:7,13:9,14:7,15:2}.get(SCN,SCN); C=None; ROLL=0.0; PUSH=0.10; ORB=3.0; EXPO=0.0; FSTOP=float(os.environ.get("FST","8.0")); CARDK=1.0
def meshes(): return [o for o in bpy.data.objects if o.type in ('MESH','CURVE')]
TIPZ=(MOUTH-NDIR*DEP).z
def lerpC(A,Bc,u):
    return (tuple(Vector(A[0]).lerp(Vector(Bc[0]),u)),tuple(Vector(A[1]).lerp(Vector(Bc[1]),u)),A[2]+(Bc[2]-A[2])*u)
if B in (1,10):   # HOOK + loop end: a real car, the nozzle in its filler; the car turns see-through; petrol climbs the pipe to the tip; click
    if B==1:
        XR=sm((T-float(os.environ.get("XR0","-0.15")))/0.12); lv_=1.0 if T<0.88 else 0.0; FSTOP=float(os.environ.get("FSTH","0.6"))            # x-ray almost at once: the rising petrol is the hook
        f_=sm((T-0.0)/0.84)
        level=6.4+(TIPZ+0.06-6.4)*f_
    else:
        XR=1.0; lv_=1.0 if T<0.70 else 0.0
        level=6.2+(TIPZ+0.06-6.2)*sm(T/0.70)
    car(); tank(level)
    parts,Mx=nozzle_in_neck(DEP,False,open_=lv_,memb=0.0 if lv_ else 1.0,latch=1.0 if lv_ else 0.0,lever=lv_)
    hose(Mx)
    tip,td=along(SPOUT,1.0); tipW=Mx@tip; tdW=(Mx.to_3x3()@td).normalized()
    stream(tipW,tdW,level,1.0 if lv_ else 0.0,T)
    if not lv_:
        for k in range(3): sph(tipW+Vector((0,0,-0.06-0.10*k*(T%0.3)/0.3)),0.016,DROP)
    near=((MOUTH.x-3.2,MOUTH.y-4.6,MOUTH.z+0.9),(MOUTH.x-0.6,0,MOUTH.z-0.4),38)
    wide=((MOUTH.x-8.5,MOUTH.y-11.5,MOUTH.z+0.2),(0.6,0,8.2),36)
    if B==1:
        # follow the top of the petrol up the pipe and the neck, ending close on the spout tip (centred)
        path=[p.copy() for p in PIPE]+[NECK0,MOUTH]
        tgL=path[-1]
        for i in range(1,len(path)):
            a_,b_=path[i-1],path[i]
            if (a_.z-level)*(b_.z-level)<=0 and abs(b_.z-a_.z)>1e-6: tgL=a_.lerp(b_,(level-a_.z)/(b_.z-a_.z)); break
        tgL=tgL.lerp(tipW,sm((T-0.55)/0.30))
        d_=4.6-2.2*sm((T-0.45)/0.40)
        C=(tuple(tgL+Vector((-0.30,-1.0,0.12)).normalized()*d_),tuple(tgL),40); PUSH=0.0; ORB=3.0
        # wide opening (Levi 13.12): the whole tank, full, and the pipe rising from it; then glide in after the petrol
        _wt=Vector(tuple(float(v) for v in os.environ.get("WT","2.2,-0.8,7.8").split(",")))
        _wv=Vector(tuple(float(v) for v in os.environ.get("WV","-1.0,-0.45,0.15").split(","))).normalized(); Cw=(tuple(_wt+_wv*float(os.environ.get("WD","19.0"))),tuple(_wt),40)
        uw=sm((T-float(os.environ.get("W0","0.14")))/float(os.environ.get("WL","0.28")))
        C=lerpC(Cw,C,uw); FSTOP=float(os.environ.get("FSW","2.0"))+(FSTOP-float(os.environ.get("FSW","2.0")))*uw
    else:    C=lerpC(wide,near,0.55+0.25*T); PUSH=0.0; ORB=3.0
else:
    XR=1.0; FSTOP=float(os.environ.get("FSTC","0.35"))
    def frm(t0,t1,d0,d1,u,dirv):
        """camera on a line from the subject: target and distance move together, so the subject stays centred while we push in"""
        t=Vector(t0).lerp(Vector(t1),u); d=d0+(d1-d0)*u; return t+Vector(dirv).normalized()*d,t
    if B in (6,7,2):   # 2: petrol pours down the neck while air is drawn into the hole; 6: it climbs to the hole; 7: it swallows the hole
        parts,Mx=nozzle_in_neck(DEP,False)
        _,hpL,ndL=sense_path(); hpW=Mx@(hpL+ndL*SRO); ndW=(Mx.to_3x3()@ndL).normalized()
        gunW=Mx@Vector((-0.70,0,-0.20))
        if B==2:   level=hpW.z-1.6; air=1.0
        elif B==6: level=hpW.z-1.3+(1.18)*sm(T); air=1.0
        else:      level=hpW.z-0.10+0.22*sm(T/0.6); air=max(0.0,min(1.0,(hpW.z-level)/0.03))
        if SC==14: level=hpW.z+0.16+0.01*T; air=0.0
        CB=car(door=False); tank(level,"back")
        tip,td=along(SPOUT,1.0); tipW=Mx@tip; tdW=(Mx.to_3x3()@td).normalized()
        if level<tipW.z-0.02: stream(tipW,tdW,level,1.0,T)
        air_specks(hpW,ndW,T,air)
        hose(Mx)
        VIN=(-0.30,1.0,0.16)            # from the hole's side (it faces +y), a little from outside the car
        if B==2:      # whole gun in the filler first, then straight in to the little hole at its tip
            u=sm((T-0.10)/0.45); p_,tg=frm(gunW,hpW,6.0,1.35,u,VIN); C=(tuple(p_),tuple(tg),40+8*u); PUSH=0.0
        elif B==6:    # medium: spout tip, hole and the petrol climbing toward it
            p_,tg=frm(hpW+Vector((-0.15,0,-0.35)),hpW+Vector((0,0,-0.18)),3.0,2.2,sm(T),VIN); C=(tuple(p_),tuple(tg),42); PUSH=0.0
        else:         # the petrol reaches the hole and covers it
            p_,tg=frm(hpW+Vector((0,0,-0.12)),hpW+Vector((0,0,-0.04)),2.3,1.6,sm(T),VIN); C=(tuple(p_),tuple(tg),45); PUSH=0.0
        if SC==12: p_,tg=frm(hpW,hpW,1.45,1.2,T,VIN); C=(tuple(p_),tuple(tg),48)
        if SC==15:
            p_,tg=frm(hpW+Vector((0,0,-0.05)),hpW,1.9,1.6,sm(T),VIN); C=(tuple(p_),tuple(tg),45)
            air_specks(hpW,ndW,T+0.37,1.0,14,7)
        if air>0.5 and SC in (15,6,7):
            _pa=hpW+ndW*0.22+Vector((-0.34,0,0.16)); arrow(_pa,hpW+ndW*0.03-_pa,(hpW+ndW*0.03-_pa).length,0.011)
        CARDK=0.25
        if SC==14:
            wb=0.004*math.sin(T*40); sph(hpW+ndW*(0.022+wb)+Vector((0,0,0.004*math.cos(T*31))),0.016+0.002*math.sin(T*27),BUBG,(1.0,0.85+0.1*math.sin(T*35),1.0))
            p_,tg=frm(hpW,hpW,1.9,1.4,T,VIN); C=(tuple(p_),tuple(tg),48)
        tg=Vector(C[1])
        aim(light('AREA',tuple(tg+Vector((0.3,1.2,1.0))),float(os.environ.get('LOC','40')),(1.0,0.95,0.88),1.5),tg)
        if B==2: hole_ring(hpW,ndW,win(T,float(os.environ.get("RING0","0.56")),0.98))
        if SC==7: hole_ring(hpW,ndW,win(T,0.28,0.62))
    elif B in (3,4,5,8,9,11):   # the cut-away nozzle, still in the car's filler; the station blurred behind
        level=7.2; kw={}; cutn=True
        if B==3:   kw={}
        elif B==8: kw=dict(memb=sm((T-0.15)/0.6))
        elif B==9:
            rel=sm((T-0.20)/0.12); cl=sm((T-0.52)/0.10)
            kw=dict(open_=1.0-cl,memb=1.0,latch=0.0 if rel>0.5 else 1.0,lever=1.0-rel)
        elif B==11: kw=dict(open_=0.0,memb=1.0,latch=0.0,lever=0.0); level=TIPZ-0.5
        parts,Mx=nozzle_in_neck(DEP,True,**kw)
        st,pts=sense_tube(True); apply_mat(st,Mx)
        DISP=Mx
        CB=car(door=False); tank(level,True); hose(Mx)
        tip,td=along(SPOUT,1.0); tipW=Mx@tip; tdW=(Mx.to_3x3()@td).normalized()
        on=kw.get("open_",1.0)
        def tw(objs):
            for o in objs: o.matrix_world=Mx@o.matrix_world
        VC=(0.06,-1.0,0.10)              # straight at the cut face
        if B==3:
            sv=sm(T/0.35)
            if sv<1.0:
                fr=nozzle(False); apply_mat(fr,Mx)
                for o in fr: o.location.y-=2.2*sv; o.location.x-=0.3*sv*Mx[0][0]
            tw(pulse(pts,(T-0.30)/0.65*1.1,0.16))
            u=sm((T-0.25)/0.60)
            _tg=Vector((-0.10,0,-0.20)).lerp(Vector((2.2,0,-0.52)).lerp(Vector((0.0,0,0.10)),u),sm(T/0.30)); _d=6.0-3.0*sm(T/0.30)
            Cl=(tuple(_tg+Vector(VC).normalized()*_d),tuple(_tg),40)       # the whole cut gun, then follow the thin tube from the hole up to the handle
        elif B in (4,5):
            tw(flow_streaks(T*0.9,130,1.0,3)); tw(bubbles(pts,T*1.3,12,0.011))
            if B==4:
                p_,_tg=frm((-0.35,0,-0.05),(VX,0,-0.02),4.2,2.2,sm(T/0.8),VC); Cl=(tuple(p_),tuple(_tg),45)
                k=win(T,0.35,1.2)
                if k>0.01:
                    am=simple("throat",(1,0.6,0.15),0.3,0.0,emit=(1.0,0.55,0.12),es=2.5*k)
                    tw(arrow((VX,-0.14,-0.20),(0,0,1),0.12,0.008,am)); tw(arrow((VX,-0.14,-0.20+0.40),(0,0,-1),0.0001,0.008,am)[:0])
                    tw(arrow((VX+0.10,-0.03,CHZ-0.06),(0,0,-1),0.22,0.009))
            else:
                p_,_tg=frm((2.15,0,-0.50),(0.85,0,-0.08),2.4,2.3,sm(T),VC); Cl=(tuple(p_),tuple(_tg),45)
                pa,ta=along(pts,0.06+0.5*sm(T)); tw(arrow(pa+Vector((0,-0.04,0)),ta,0.26,0.010))
        elif B==8:
            tw(flow_streaks(T*0.9,60,1.0,3)); p_,_tg=frm((VX,0,0.02),(VX,0,CHZ-0.06),3.2,1.35,sm(T/0.7),VC); Cl=(tuple(p_),tuple(_tg),50)
            if T>0.25: tw(arrow((VX,-0.08,CHZ+0.02),(0,0,-1),0.20,0.012))
        elif B==9:
            tw(flow_streaks(T*0.9,70,1.0,3,open_=on))
            _tg=Vector((VX,0,-0.28)).lerp(Vector((PX_-0.05,0,0.0)),sm((T-0.40)/0.14)); _d=2.6-0.6*sm(T/0.4)-0.5*sm((T-0.45)/0.2); Cl=(tuple(_tg+Vector(VC).normalized()*_d),tuple(_tg),46)   # rod and latch first, then lever, spring and valve
            if 0.05<T<0.40: tw(arrow((VX+0.07,-0.06,0.02),(0,0,-1),0.24,0.011))
            if 0.50<T<0.85: tw(arrow((PX_-0.40,-0.18,0.0),(1,0,0),0.22,0.011))
        else:
            for k in range(3):
                f=((T*1.7+k/3)%1.0); sph(tipW+tdW*0.03+Vector((0,0,-0.9*f*f)),0.018+0.006*(1-f),DROP,(1,1,1.3))
            Cl=((0.2,-7.0,0.3),(0.2,0,-0.3),40); ORB=6.0
        if on>0.02 and B!=11: stream(tipW,tdW,level,on,T)
        if B==3: glow_parts(("sense",),max(0.35,win(T,0.28,0.95)),(0.45,0.82,1.0))
        if B==5: glow_parts(("sense",),0.6,(0.45,0.82,1.0))
        if B==8: glow_parts(("memb",),0.5*win(T,0.36,0.72),(0.2,0.45,1.0))
        if B==9:
            glow_parts(("plunger",),win(T,0.02,0.30)); glow_parts(("latch","Sphere","pin"),win(T,0.18,0.46)); None
            glow_parts(("spring",),win(T,0.44,0.60)); glow_parts(("poppet","seat"),win(T,0.56,1.2))
        C=(tuple(Mx@Vector(Cl[0])),tuple(Mx@Vector(Cl[1])),Cl[2]); PUSH=0.0
        _dx=Mx.to_3x3()@Vector((1,0,0))
        ROLL=float(os.environ.get("ROLL",str(math.degrees(math.atan2(_dx.z,_dx.x))*float(os.environ.get("ROLLK","0.8")))))   # level the gun body in frame
    else:
        raise SystemExit("no scene %d"%SC)
# slow push-in + slight orbit (camera always moves)
_p=Vector(C[0]); _t=Vector(C[1]); _v=(_p-_t)*(1-PUSH*T); _v.rotate(Matrix.Rotation(math.radians(ORB*(T-0.5)),3,'Z')); C=(tuple(_t+_v),C[1],C[2])

# ---------------- stage, light, camera ----------------
_l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
build_stage(W,S,mat,put,light)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.45'))
FC=Vector(C[1])
_kx,_ky,_kz=(float(v) for v in os.environ.get("KEY","-7.5,-2.5,6.5").split(","))
aim(light('AREA',(FC.x+_kx,FC.y+_ky,FC.z+_kz),1500,(1.0,0.84,0.62),5.0),FC)          # warm key, high and to the left (side-top, so flat faces facing the lens do not mirror it)
aim(light('AREA',(FC.x+6.0,FC.y+5.0,FC.z+3.0),float(os.environ.get("RIM","900")),(0.55,0.75,1.0),9.0),FC)           # cool rim, back-right
aim(light('AREA',(FC.x+2.0,FC.y-4.0,FC.z-1.0),160,(1.0,0.95,0.9),3.0),FC)            # soft fill under the body
_cp=Vector(C[0]); _cd=(_cp-FC).length
aim(light('AREA',tuple(_cp+Vector((0.4,0,0.6))),18*_cd*_cd,(1.0,0.97,0.92),max(0.5,_cd*0.4)),FC) if False else None
_up=Vector((0,0,1)); _sd0=_up.cross((_cp-FC).normalized()).normalized()
aim(light('AREA',tuple(FC+(_cp-FC)*0.9+_up*_cd*0.55-_sd0*_cd*0.55),float(os.environ.get("LF","2.2"))*_cd*_cd,(1.0,0.96,0.90),max(0.5,_cd*0.5)),FC)   # soft fill from above-left of the lens (off axis, so black plastic is not glazed by a highlight)
def card(pos,tgt,sx,sy,strength,col=(1,1,1)):
    """studio reflector: an emissive panel seen only in reflections, so chrome and paint get clean bright highlights instead of mirroring the wooden table"""
    bpy.ops.mesh.primitive_plane_add(location=pos); o=bpy.context.object; o.scale=(sx,sy,1); aim(o,tgt); o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('Z','Y').to_euler()
    m=simple("card%d"%len(bpy.data.materials),(0,0,0),1.0,0.0,emit=col,es=strength); o.data.materials.append(m)
    o.visible_camera=False; o.visible_diffuse=False; o.visible_shadow=False; o.visible_volume_scatter=False
    return o
_cv=(_cp-FC).normalized(); _cd2=_cd; _sd=Vector((0,0,1)).cross(_cv).normalized()
card(tuple(FC+_cv*_cd*0.8+Vector((0,0,_cd*0.9))-_sd*_cd*0.4),FC,_cd*0.45,_cd*0.16,1.1*CARDK)          # long softbox above the lens
card(tuple(FC-_cv*_cd*0.3+_sd*_cd*1.0+Vector((0,0,_cd*0.3))),FC,_cd*0.08,_cd*0.8,1.6*CARDK)           # tall strip, right
card(tuple(FC+_cv*_cd*0.2-_sd*_cd*1.1+Vector((0,0,_cd*0.1))),FC,_cd*0.06,_cd*0.6,0.8*CARDK,(0.85,0.92,1.0))   # cool strip, left
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False; o.visible_transmission=False
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FSTOP)
if ROLL:
    bpy.context.view_layer.update(); _cam.matrix_world=_cam.matrix_world@Matrix.Rotation(math.radians(ROLL),4,'Z')
S.camera.data.clip_start=0.005
if B not in (1,10) and not os.environ.get("NOHIDE"):
    if os.environ.get("CARKEEP"): hide_occluders(C[0],C[1],C[2],CB)
    else:
        for o in CB: o.hide_render=True        # close shots: no see-through car panels at all, the neck and pipe carry the "in the car" idea
if not os.environ.get("NOSTATION"): station(C[0],C[1])
S.cycles.transparent_max_bounces=32; S.cycles.transmission_bounces=16; S.cycles.max_bounces=16
S.view_settings.exposure=float(os.environ.get("EXP","-0.4"))+EXPO
if os.environ.get("LOOK","Medium High Contrast")!="none":
    try: S.view_settings.look="AgX - "+os.environ.get("LOOK","Medium High Contrast")
    except Exception as e: print("look",e)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o.name.startswith('pool'): o.visible_glossy=False
for o in bpy.data.objects:
    if os.environ.get("HIDE") and o.name.startswith(os.environ["HIDE"]): o.hide_render=True
if os.environ.get("CHK"): exec(open(os.environ["CHK"]).read())
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    bpy.ops.render.render(write_still=True); post()
