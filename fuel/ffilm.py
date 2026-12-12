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
    va=N(nt,"ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value=(1.0,0.66,0.22,1); va.inputs["Density"].default_value=6.0
    L(nt,va.outputs[0],nt.nodes["Material Output"].inputs["Volume"])
    return m
ALU=cast_alu("alu"); ALUC=cut_face("aluc",(0.20,0.15,0.13)); STEEL=brushed("steel"); STEELC=cut_face("steelc",(0.16,0.13,0.12)); RUB=rubber("rub")
HOSE=rubber("hose",(0.02,0.02,0.022)); GREEN=rubber("grip",(0.04,0.20,0.08))
FUEL=fuel_mat("fuel",T*0.6)
JET=fuel_mat("jet",T*3.0); JET.node_tree.nodes["Volume Absorption"].inputs["Density"].default_value=16.0; _jb=JET.node_tree.nodes["Principled BSDF"]; _jb.inputs["Base Color"].default_value=(1.0,0.80,0.45,1); JET.node_tree.nodes["Volume Absorption"].inputs["Density"].default_value=10.0; JET.node_tree.nodes["Volume Absorption"].inputs["Color"].default_value=(1.0,0.62,0.18,1)
TANKM=rubber("tankm",(0.007,0.0075,0.008)); TANKM.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=0.0; TANKM.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.82; TANKM.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=0.25
ACRYL=simple("acryl",(0.97,0.99,1.0),0.07,0.0,trans=1.0,ior=1.30,coat=0.0)
STRK=simple("strk",(1.0,0.78,0.35),0.1,0.0,emit=(1.0,0.70,0.25),es=2.2)
DROP=simple("drop",(1.0,0.72,0.28),0.03,0.0,trans=0.85,ior=1.40,coat=1.0,emit=(1.0,0.62,0.18),es=0.35)
BUBG=simple("bubg",(1.0,1.0,1.0),0.0,0.0,trans=1.0,ior=0.75,coat=0.0)
BUB=simple("bub",(0.95,0.97,1.0),0.04,0.0,trans=0.6,ior=1.1,coat=1.0,emit=(0.85,0.92,1.0),es=0.55)
MEMB=rubber("memb",(0.05,0.09,0.16)); MEMBC=rubber("membc",(0.06,0.12,0.22))
PULSE=simple("pulse",(0.2,0.8,1.0),0.2,0.0,emit=(0.25,0.85,1.0),es=6.0)
DARK=simple("dark",(0.008,0.008,0.01),0.6,0.0)
SPR=brushed("spr",(0.62,0.64,0.68),0.22)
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
    d=0.085*sm(memb)
    mloop=[(0.0,CHZ+0.026-d),(0.08,CHZ+0.028-d*0.7),(0.15,CHZ+0.031-d*0.15),(0.205,CHZ+0.026),(0.205,CHZ+0.048),(0.15,CHZ+0.053-d*0.15),(0.08,CHZ+0.050-d*0.7),(0.0,CHZ+0.048-d)]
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
    bpy.ops.mesh.primitive_cube_add(location=((rear+front)/2)); lb=bpy.context.object; lb.scale=((front-rear).length/2,0.11,0.03); lb.rotation_euler=(0,-ang,0)
    bevel(lb,0.022,3); lb.data.materials.append(LEVM); parts.append(lb)
    pad=sweep(catmull([rear+Vector((0.10,0,0)),rear,rear+Vector((-0.07,0,-0.05)),rear+Vector((-0.08,0,-0.13))],5),0.03,0,16,False,"lpad",(LEVM,)); pad.scale=(1,3.4,1); pad.location.y=0; parts.append(pad)
    # hold-open clip on the guard bar keeps the rear of the lever up
    parts.append(sweep([(-1.24,0,-0.80),(-1.20,0,-0.66),(-1.12,0,-0.58)],0.018,0,12,False,"clip",(STEEL,)))
    # finger on the lever that holds the poppet back while the lever is up
    fx=PX_-0.08; fz_base=rear.z+(front.z-rear.z)*((fx-rear.x)/(front.x-rear.x))
    parts.append(sweep([(fx,0.0,fz_base),(fx,0.0,fz_base+0.38+0.0*lever)],0.018,0,16,cut,"finger",(STEEL,STEELC)))
    # trigger guard loop
    parts.append(insulator(cut))
    # poppet valve: disc on a stem, spring behind it pushes it onto the seat; while open the finger holds it back
    px=PX_-0.15*open_
    parts.append(revolve_x([(px-0.02,0.0),(px-0.02,0.15),(px+0.01,0.155),(px+0.03,0.13),(px+0.03,0.0)],48,cut,"poppet",(BRASS,STEELC)))
    parts.append(sweep([(px-0.02,0,0),(-0.95,0,0)],0.02,0,16,cut,"stem",(STEEL,STEELC)))
    parts.append(helix((0,0,0),-0.94,px-0.03,0.06,0.012,6,SPR,cut))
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
    bpy.ops.mesh.primitive_cylinder_add(location=hp_+nd_*SRO,radius=0.020,depth=0.08,vertices=32); hc=bpy.context.object; hc.rotation_euler=nd_.to_track_quat('Z','Y').to_euler()
    bd=spo.modifiers.new("h","BOOLEAN"); bd.operation='DIFFERENCE'; bd.object=hc; bd.solver='EXACT'
    bpy.context.view_layer.objects.active=spo; bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(hc)
    parts.append(revolve_x([(0.46,0.0),(0.46,0.145),(0.60,0.145),(0.63,0.125),(0.63,0.0)],48,cut,"ring",(CHROME,STEELC)))
    # the tiny sensing hole on the spout underside, near the tip
    _,hp,nd=sense_path()
    if not cut:   # dark inside of the bore seen through the hole
        bpy.ops.mesh.primitive_cylinder_add(location=hp+nd*(SRI-0.004),radius=0.03,depth=0.006,vertices=32); ho=bpy.context.object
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
    return o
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
def air_specks(hpW,ndW,T,amount=1.0,n=8,seed=4):
    """air drawn into the hole: fine specks streaking in; amount 0 = nothing goes in"""
    rr=random.Random(seed)
    if amount<=0.02: return
    for k in range(n):
        s=(k/n+T*1.6*amount+rr.random()*0.1)%1.0; a=rr.uniform(0,2*math.pi); r0=0.09*(1-s)
        side=Vector((math.cos(a),0,math.sin(a))); side-=ndW*side.dot(ndW)
        p=hpW+ndW*(0.02+0.20*(1-s))+side*r0
        drop_along(p,(hpW-p).normalized(),(0.0016+0.0012*(1-s))*min(1,amount*1.5),3.0+5.0*s,BUB)
def sense_tube(cut):
    pts,hp,nd=sense_path()
    o=sweep(pts,0.020,0.013,20,cut,"sense",(STEEL,STEELC))
    return [o],pts
def bubbles(pts,phase,n=9,r=0.011,flow=1.0,cut=True):
    out=[]
    if flow<=0.0: return out
    for k in range(n):
        s=(k/n+phase)%1.0
        if s>flow: continue
        p,t=along(pts,s); out.append(drop_along(p,t,r,1.5,BUB))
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

# ============================ the tank model (clear acrylic) ============================
TX0,TX1,TY,TZ0,TZ1=-2.6,0.4,0.70,0.22,1.30
NECK0=Vector((0.05,0,TZ1-0.05)); NDIR=Vector((-math.sin(math.radians(40)),0,math.cos(math.radians(40)))); NLEN=2.6; NRI,NRO=0.20,0.214
MOUTH=NECK0+NDIR*NLEN
DEP=0.95                 # how deep the spout sits in the neck
def tank(level,cut_neck=False):
    objs=[]
    bpy.ops.mesh.primitive_cube_add(location=((TX0+TX1)/2,0,(TZ0+TZ1)/2)); t=bpy.context.object; t.scale=((TX1-TX0)/2,TY,(TZ1-TZ0)/2)
    bpy.ops.object.transform_apply(scale=True); bevel(t,0.22,5); t.data.materials.append(TANKM); objs.append(t)   # real car tanks are black HDPE; only the neck is clear here
    for sx in (TX0+0.3,TX1-0.3):
        for sy in (-TY+0.2,TY-0.2): objs.append(sph((sx,sy,TZ0-0.05),0.09,RUB,(1,1,0.6)))
    # neck: clear tube, metal mouth ring with rubber seal
    a=NECK0-NDIR*0.10; b=MOUTH
    objs.append(sweep([a,b],NRO,NRI,48,cut_neck,"neck",(ACRYL,STEELC)))
    r=sweep([MOUTH-NDIR*0.02,MOUTH+NDIR*0.08],NRO+0.05,NRI,48,cut_neck,"mouth",(STEEL,STEELC)); objs.append(r)
    objs.append(sweep([MOUTH+NDIR*0.08,MOUTH+NDIR*0.11],NRO+0.03,NRI-0.01,48,cut_neck,"seal",(RUB,RUB)))
    # fuel: tank interior + neck interior, filled up to 'level'
    if level>TZ0+0.05:
        bm=bmesh.new()
        bmesh.ops.create_cube(bm,size=1.0)
        for v in bm.verts: v.co=Vector(((TX0+TX1)/2+v.co.x*(TX1-TX0-0.10),v.co.y*(2*TY-0.10),(TZ0+TZ1)/2+v.co.z*(TZ1-TZ0-0.10)))
        me=bpy.data.meshes.new("liq"); bm.to_mesh(me); bm.free(); lq=link(bpy.data.objects.new("liq",me))
        nk=sweep([NECK0-NDIR*0.20,MOUTH-NDIR*0.03],NRI-0.008,0,40,False,"lqn",(FUEL,))
        u=lq.modifiers.new("u","BOOLEAN"); u.operation='UNION'; u.object=nk; u.solver='EXACT'
        bpy.context.view_layer.objects.active=lq; bpy.ops.object.modifier_apply(modifier="u"); bpy.data.objects.remove(nk)
        bm=bmesh.new(); bm.from_mesh(lq.data)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,level),plane_no=(0,0,1),clear_outer=True)
        edges=[e for e in bm.edges if e.is_boundary]
        if edges: bmesh.ops.holes_fill(bm,edges=edges,sides=0)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        for f in bm.faces: f.material_index=0
        bm.to_mesh(lq.data); bm.free(); lq.data.materials.clear(); lq.data.materials.append(FUEL)
        for p in lq.data.polygons: p.use_smooth=False
        objs.append(lq)
    return objs

def car_panel(cut=True):
    """a cut-out piece of the car's body round the filler: blue painted skin, black recess, the fuel door swung open"""
    n=NDIR; u=Vector((0,1,0)); v=n.cross(u).normalized()
    R=Matrix((v,u,n)).transposed().to_4x4()
    c=MOUTH+n*0.06; objs=[]
    y0,y1=(-0.04,1.9) if cut is True else (-1.9,0.04)
    ulen=y1-y0; uc=(y0+y1)/2
    # curved body skin with a styling crease, so it reads as part of a car and not a flat plate
    NV,NU=56,40; V0,V1=-1.45,1.10; bm=bmesh.new(); grid=[]
    def hgt(vv,uu):
        uq=(uu-uc)/(ulen/2)
        return -0.16*(vv/1.3)**2-0.10*uq*uq+0.035*math.exp(-((vv+0.80)/0.05)**2)+0.018*math.exp(-((vv-0.75)/0.06)**2)
    for i in range(NV+1):
        vv=V0+(V1-V0)*i/NV; row=[]
        for j in range(NU+1):
            uu=y0+ulen*j/NU; row.append(bm.verts.new((vv,uu,hgt(vv,uu))))
        grid.append(row)
    for i in range(NV):
        for j in range(NU): bm.faces.new((grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    pn=from_bm(bm,"carbody",[CARP])
    if pn.data.polygons[0].normal.z<0:
        for f in pn.data.polygons: f.flip()
    so=pn.modifiers.new("s","SOLIDIFY"); so.thickness=0.04; so.offset=-1.0
    bpy.context.view_layer.objects.active=pn; bpy.ops.object.modifier_apply(modifier="s")
    pn.matrix_world=Matrix.Translation(c)@R
    bpy.ops.mesh.primitive_cylinder_add(location=(0,0,0),radius=0.40,depth=0.4,vertices=64); hc=bpy.context.object; hc.matrix_world=Matrix.Translation(c)@R; bdiff(pn,hc)
    for p_ in pn.data.polygons: p_.use_smooth=True
    objs.append(pn)
    cup=revolve_z([(0.40,0.04),(0.42,0.0),(0.38,-0.02),(0.33,-0.16),(NRO+0.06,-0.20),(NRO+0.02,-0.22),(NRO+0.02,-0.18),(0.31,-0.15),(0.36,-0.01),(0.38,0.04)],64,cut,"cup",(INS,INSC))
    cup.matrix_world=Matrix.Translation(c)@R; objs.append(cup)
    # the fuel door, hinged on the side away from the nozzle and swung wide open
    hinge=c-v*0.46
    if cut!=True: return objs
    bpy.ops.mesh.primitive_cylinder_add(location=(0,0,0),radius=0.37,depth=0.035,vertices=64); dr=bpy.context.object
    dr.matrix_world=Matrix.Translation(hinge)@Matrix.Rotation(math.radians(-115),4,u)@Matrix.Translation(-hinge)@Matrix.Translation(c+n*0.035)@R
    dr.data.materials.append(CARP); dr.data.materials.append(INS)
    for f in dr.data.polygons: f.material_index=0 if f.normal.z>0.5 else 1      # painted outside, black plastic inside and on the rim
    objs.append(dr)
    arm=sweep([hinge+u*0.10,hinge+u*0.10-v*0.12+n*0.06,hinge+u*0.10+(Matrix.Rotation(math.radians(-115),3,u)@(v*0.30))+n*0.05],0.02,0,12,False,"darm",(INS,)); objs.append(arm)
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
    pts=[Mx@Vector((-1.96,0,0)),Mx@Vector((-2.4,0,0.05)),Mx@Vector((-2.9,0.6,0.6)),Mx@Vector((-3.3,2.0,2.4)),Mx@Vector((-3.0,4.0,6.0))]
    pts=catmull(pts,8); o=sweep(pts,0.15,0,32,False,"hose",(HOSE,))
    return [o]

def stream(tip,tdir,level,on=1.0,ph=0.0,splash=True):
    """fuel leaving the tip and falling to the surface; when off it breaks into drops"""
    out=[]
    if on>0.02:
        a=Vector(tip); pts=[a]
        v=Vector(tdir)*1.2; p=Vector(a); dt=0.03
        while p.z>level and len(pts)<60:
            v+=Vector((0,0,-9.0))*dt; p=p+v*dt; pts.append(p.copy())
        if len(pts)>2:
            # a rope of fuel: thins as it falls, with travelling ripples and a twist
            pts=catmull(pts,3); n_=len(pts)
            def rf(j,k):
                f=j/max(1,n_-1); a=2*math.pi*k/24
                return (1.0-0.38*f)*(1.0+0.04*math.sin(60*f-ph*40+2*a)+0.05*noise.noise(Vector((f*14-ph*9,math.cos(a),math.sin(a)))))
            o=sweep(pts,0.042*on,0,24,False,"jet",(JET,),True,rf); out.append(o)
        if splash:
            rr=random.Random(int(ph*40))
            for k in range(14):
                q=pts[-1]+Vector((rr.uniform(-0.12,0.12),rr.uniform(-0.08,0.08),rr.uniform(0.0,0.03)))
                out.append(sph(q,rr.uniform(0.004,0.010),BUB))
    return out

# ============================ SCENES ============================
SC=SCN; B={12:7,13:9,14:7}.get(SCN,SCN); C=None; PUSH=0.10; ORB=3.0; EXPO=0.0; FSTOP=float(os.environ.get("FST","8.0")); CARDK=1.0
# cut-model shots: the nozzle hangs on a display stand, spout pointing down, so its length fills the tall frame
DISP=Matrix.Translation((0.3,0,3.45))@Matrix.Rotation(math.radians(52),4,'Y')
def meshes(): return [o for o in bpy.data.objects if o.type in ('MESH','CURVE')]
def to_world(Cl):
    return (tuple(DISP@Vector(Cl[0])),tuple(DISP@Vector(Cl[1])),Cl[2])
def stand():
    """brass post with a padded clamp under the grip, round wooden foot"""
    clamp=DISP@Vector((-0.75,0,0.0)); YB=0.55
    sweep([(clamp.x,YB,0.06),(clamp.x,YB,clamp.z)],0.045,0,24,False,"post",(BRASS,))
    sweep([(clamp.x,YB,clamp.z),(clamp.x,0.30,clamp.z)],0.04,0,24,False,"arm",(BRASS,))     # arm reaching to the back of the body
    bpy.ops.mesh.primitive_cylinder_add(location=(clamp.x,YB,0.05),radius=0.55,depth=0.10,vertices=64); fb=bpy.context.object; bevel(fb,0.03,3); fb.data.materials.append(simple("foot",(0.20,0.11,0.05),0.45,0.3,300,coat=0.4))
    sph((clamp.x,0.29,clamp.z),0.07,RUB,(1.0,0.5,1.3))
def disp_hose():
    """the nozzle hangs from its hose, which runs up out of the frame (no stand)"""
    a=DISP@Vector((-1.96,0,0)); d=(DISP.to_3x3()@Vector((-1,0,0))).normalized()
    pts=catmull([a,a+d*0.5,a+d*1.0+Vector((0,0.1,0.6)),a+d*1.2+Vector((0,0.3,2.0)),a+d*1.0+Vector((0,0.5,5.0))],10)
    sweep(pts,0.15,0,32,False,"dhose",(HOSE,))

if B in (1,10):   # HOOK + loop end: fuel climbs the clear neck; it covers the hole; click, the lever drops, the flow stops
    if B==1: u=T; lv_=1.0 if T<0.86 else 0.0
    else: u=0.75+0.25*T; lv_=1.0 if T<0.70 else 0.0
    tipz=(MOUTH-NDIR*DEP).z
    level=1.30+(tipz+0.06-1.30)*sm(u/0.86)
    tank(level,True); car_panel(True)
    parts,Mx=nozzle_in_neck(DEP,False,open_=lv_,memb=0.0 if lv_ else 1.0,latch=1.0 if lv_ else 0.0,lever=lv_)
    hose(Mx)
    tip,td=along(SPOUT,1.0); tipW=Mx@tip; tdW=(Mx.to_3x3()@td).normalized()
    stream(tipW,tdW,level,1.0 if lv_ else 0.0,T)
    if not lv_:
        for k in range(3): sph(tipW+Vector((0,0,-0.06-0.10*k*(T%0.3)/0.3)),0.016,DROP)
    tgt=MOUTH-NDIR*float(os.environ.get("HT","0.3"))+Vector((float(os.environ.get("HTX","-1.15")),0,float(os.environ.get("HTZ","-0.1"))))
    _d=Vector((float(os.environ.get("HX","-0.15")),-1.0,float(os.environ.get("HZ","0.42")))).normalized()*float(os.environ.get("HD","9.4"))
    C=(tuple(tgt+_d),tuple(tgt),36); PUSH=0.12
    aim(light('AREA',(MOUTH.x+0.8,1.6,MOUTH.z-0.5),120,(1.0,0.72,0.40),1.2),(MOUTH.x+0.1,0,MOUTH.z-0.6))
elif B in (6,7):   # 6: the fuel climbs toward the spout tip; 7: the surface swallows the hole, the air stops going in
    tipz=(MOUTH-NDIR*DEP).z
    parts,Mx=nozzle_in_neck(DEP,False)
    _,hpL,ndL=sense_path(); hpW=Mx@(hpL+ndL*SRO); ndW=(Mx.to_3x3()@ndL).normalized()
    if B==6: level=1.45+(hpW.z-0.12-1.45)*sm(T); air=1.0
    else:     level=hpW.z-0.10+0.22*sm(T/0.6); air=max(0.0,min(1.0,(hpW.z-level)/0.03))
    if SC==14: level=hpW.z+0.16+0.01*T; air=0.0
    tank(level,"back"); car_panel("back")
    tip,td=along(SPOUT,1.0); tipW=Mx@tip; tdW=(Mx.to_3x3()@td).normalized()
    if level<tipW.z-0.02: stream(tipW,tdW,level,1.0,T)
    air_specks(hpW,ndW,T,air)
    hose(Mx)
    if B==6: tg=hpW+Vector((0,0,-0.30)); C=(tuple(tg+Vector((-0.45,2.5,0.25))),tuple(tg),45); PUSH=0.12
    else:     tg=hpW+Vector((0,0,-0.10)); C=(tuple(tg+Vector((-0.35,2.2,0.18))),tuple(tg),45); PUSH=0.14
    if SC==12: tg=hpW+Vector((0,0,-0.04)); C=(tuple(tg+Vector((-0.18,1.45,0.08))),tuple(tg),45); PUSH=0.16
    CARDK=0.25
    if SC==14:
        wb=0.004*math.sin(T*40); sph(hpW+ndW*(0.022+wb)+Vector((0,0,0.004*math.cos(T*31))),0.016+0.002*math.sin(T*27),BUBG,(1.0,0.85+0.1*math.sin(T*35),1.0))
        tg=hpW; C=(tuple(tg+Vector((0.18,1.25,0.10))),tuple(tg),50); PUSH=0.15
    aim(light('AREA',tuple(tg+Vector((0.3,1.2,1.0))),float(os.environ.get('LOC','40')),(1.0,0.95,0.88),1.5),tg)
elif B in (2,3,4,5,8,9,11):
    if B==2:     # macro on the spout tip: fuel pours out, air gets sucked into the tiny hole
        parts=nozzle(False)
        Cl=None
    elif B==3:   # the nozzle splits open; a light pulse runs up the thin tube from the hole to the handle
        sv=sm(T/0.35)
        parts=nozzle(True); st,pts=sense_tube(True)
        if sv<1.0:
            fr=nozzle(False)
            for o in fr: o.location.y-=2.2*sv; o.location.x-=0.3*sv
        pulse(pts,(T-0.30)/0.65*1.1,0.16)
        Cl=((0.25,-5.4,0.45),(0.30,0,-0.10),42)
    elif B in (4,5):  # inside: fuel speeds up through the throat; suction pulls air bubbles up the tube and into the stream
        parts=nozzle(True); st,pts=sense_tube(True)
        flow_streaks(T*0.9,130,1.0,3)
        bubbles(pts,T*1.3,12,0.011)
        if B==4: Cl=((VX-0.15,-2.7,0.10),(VX-0.15,0,-0.05),45)
        else:    Cl=((1.15,-2.4,-0.05),(1.05,0,-0.18),45)
    elif B==8:   # the rubber membrane gets sucked down
        m_=sm((T-0.15)/0.6)
        parts=nozzle(True,memb=m_); st,pts=sense_tube(True)
        flow_streaks(T*0.9,60,1.0,3)
        Cl=((VX+0.05,-1.95,CHZ-0.15),(VX,0,CHZ-0.10),50)
    elif B==9:   # the latch lets go, the lever drops, the spring slams the valve shut, the flow stops
        rel=sm((T-0.10)/0.15); cl=sm((T-0.55)/0.15)
        parts=nozzle(True,open_=1.0-cl,memb=1.0,latch=0.0 if rel>0.5 else 1.0,lever=1.0-rel)
        st,pts=sense_tube(True)
        flow_streaks(T*0.9,70,1.0,3,open_=1.0-cl)
        Cl=((-0.55,-3.4,-0.25),(-0.55,0,-0.25),45)
        if SC==13: Cl=((PX_-0.20,-2.0,-0.05),(PX_-0.22,0,-0.08),48)
    else:         # 11 wide: the whole cut nozzle on its stand, flow stopped, drops fall off the tip
        parts=nozzle(True,open_=0.0,memb=1.0,latch=0.0,lever=0.0); st,pts=sense_tube(True)
        Cl=None
    apply_mat(meshes(),DISP)
    disp_hose()
    tip,td=along(SPOUT,1.0); tipW=DISP@tip; tdW=(DISP.to_3x3()@td).normalized()
    # a small glass beaker under the tip catches the fuel
    bx=tipW.x+0.12; bk=sweep([(bx,0,0.02),(bx,0,0.62)],0.36,0.33,64,False,"beaker",(ACRYL,ACRYL)); 
    bpy.ops.mesh.primitive_cylinder_add(location=(bx,0,0.035),radius=0.36,depth=0.03,vertices=64); bb=bpy.context.object; bb.data.materials.append(ACRYL)
    bpy.ops.mesh.primitive_cylinder_add(location=(bx,0,0.05+0.11),radius=0.325,depth=0.22,vertices=64); bl=bpy.context.object; bl.data.materials.append(FUEL)
    if B==2:
        stream(tipW,tdW,0.27,1.0,T,splash=True)
        sp_,hp,nd=sense_path(); hpW=DISP@(hp+nd*SRO); ndW=(DISP.to_3x3()@nd).normalized()
        air_specks(hpW,ndW,T)
        C=(tuple(hpW+Vector((-0.65,1.75,0.30))),tuple(hpW+Vector((0.10,0,-0.30))),45); PUSH=0.14
    elif B==11:
        for k in range(3):
            f=((T*1.7+k/3)%1.0); sph(tipW+tdW*0.03+Vector((0,0,-1.6*f*f)),0.018+0.006*(1-f),DROP,(1,1,1.3))
        C=((0.45,-7.8,2.2),(0.45,0,1.75),42); PUSH=0.08; ORB=8.0
        if SC==14: C=(tuple(tipW+Vector((-0.25,-1.6,-0.35))),tuple(tipW+Vector((0.08,0,-0.55))),55); PUSH=0.12; ORB=3.0
    if Cl: C=to_world(Cl)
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
camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FSTOP)
S.camera.data.clip_start=0.005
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
