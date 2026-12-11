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
T=CT; TC=0.5
exec(open(os.path.join(here,"..","common","stage.py")).read())
K=3.2; SLAB=0.3; OFF=Vector((0.0,5.0,SLAB*K+0.02))
def Wp(p): return Vector(p)*K+OFF
def cam(p,t,lens=35,fstop=5.6): camera(Wp(p),Wp(t),lens=lens,fstop=fstop)
before=set(bpy.data.objects)
R=random.Random(3)
# ---------------- materials ----------------
WOOD=wood_mat("wood"); WOODD=wood_mat("woodd",(0.05,0.02,0.01),(0.16,0.07,0.03),(0.30,0.15,0.07)); PLY=wood_mat("ply",(0.22,0.12,0.05),(0.5,0.3,0.14),(0.7,0.48,0.25))
def wall_mat():
    m,nt,b=NM("wall"); tc=N(nt,"ShaderNodeTexCoord")
    n1=N(nt,"ShaderNodeTexNoise",Scale=0.9,Detail=8.0); L(nt,tc.outputs["Object"],n1.inputs["Vector"])
    n2=N(nt,"ShaderNodeTexNoise",Scale=14.0,Detail=10.0); L(nt,tc.outputs["Object"],n2.inputs["Vector"])
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(6.0,6.0,0.5); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n3=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=6.0); L(nt,mp.outputs[0],n3.inputs["Vector"])     # vertical drip streaks
    f=math_(nt,'ADD',math_(nt,'MULTIPLY',n1.outputs["Fac"],vb=0.6),math_(nt,'ADD',math_(nt,'MULTIPLY',n2.outputs["Fac"],vb=0.25),math_(nt,'MULTIPLY',n3.outputs["Fac"],vb=0.35)))
    cr=ramp(nt,[(0.35,(0.045,0.014,0.012)),(0.6,(0.12,0.036,0.03)),(0.82,(0.17,0.06,0.045))]); L(nt,f,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.5,Distance=0.02); L(nt,n2.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.8; return m
WALL=wall_mat(); WALL2=simple("wall2",(0.045,0.02,0.02),0.5,0.5,30.0,coat=0.3)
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
    cr=ramp(nt,[(0.2,(0.80,0.36,0.0)),(0.5,(1.0,0.50,0.0)),(0.8,(1.0,0.62,0.0))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,math_(nt,'MULTIPLY',spk.outputs["Result"],vb=0.55),mx.inputs[0]); L(nt,cr.outputs["Color"],mx.inputs[6]); mx.inputs[7].default_value=(0.30,0.14,0.02,1); L(nt,mx.outputs[2],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.01); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.38; b.inputs["Coat Weight"].default_value=0.25; b.inputs["Subsurface Weight"].default_value=0.04; b.inputs["Subsurface Radius"].default_value=(0.05,0.04,0.01); return m
BAN=banana_mat(); GLOVE=simple("glove",(0.004,0.035,0.17),0.5,0.5,160.0,coat=0.1); COAT=simple("coat",(0.62,0.62,0.60),0.9,0.8,260.0); WEB=simple("web",(0.8,0.8,0.8),0.6,0.0,emit=(0.6,0.6,0.6),es=0.25); CHALK=simple("chalk",(0.7,0.68,0.62),0.9,0.5,300); STEM=simple("stem",(0.10,0.13,0.02),0.6,0.6,120)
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
def bm_tube(bm,pts,rad,seg=12,cap=1.02):
    """swept tube with rounded ends; rad is a number or a function of u in 0..1"""
    rf=rad if callable(rad) else (lambda u:rad); rings=[]; n=len(pts); up=Vector((0.31,0.22,0.92)).normalized()
    for i,p in enumerate(pts):
        d=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized(); x=d.cross(up).normalized(); y=d.cross(x).normalized(); r=rf(i/(n-1))
        rings.append([bm.verts.new(p+(x*math.cos(a)+y*math.sin(a))*r) for a in [2*math.pi*k/seg for k in range(seg)]])
    for A,B in zip(rings,rings[1:]):
        for k in range(seg): bm.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k]))
    bm_sphere(bm,pts[0],(rf(0)*cap,)*3,max(12,seg),8); bm_sphere(bm,pts[-1],(rf(1)*cap,)*3,max(12,seg),8)
def bm_obj(bm,name,m,parent=None,sub=0):
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if sub: s=o.modifiers.new("s","SUBSURF"); s.levels=sub; s.render_levels=sub
    if parent: o.parent=parent
    return o
def mkprof(ctrl):
    """smooth half-width / half-depth profiles a(z), b(z) from control rows (z,a,b)"""
    z=np.array([c[0] for c in ctrl]); zf=np.linspace(z[0],z[-1],240); k=np.ones(17)/17; out=[]
    for j in (1,2):
        v=np.interp(zf,z,[c[j] for c in ctrl]); vp=np.pad(v,16,mode='edge'); vp=np.convolve(np.convolve(vp,k,'same'),k,'same'); out.append(vp[16:-16])
    return (lambda q:float(np.interp(q,zf,out[0]))),(lambda q:float(np.interp(q,zf,out[1]))),float(z[0]),float(z[-1])
def loft(bm,A,B,z0,z1,rings=30,seg=48,ex=2.25):
    """closed body from elliptical (slightly boxy) cross-sections; ends are rounded off"""
    R_=[]; zs=[z0+(z1-z0)*i/rings for i in range(rings+1)]; rows=[(zs[0]-0.012,0.55)]+[(q,1.0) for q in zs]+[(zs[-1]+0.012,0.55)]
    for q,f in rows:
        a=A(min(max(q,z0),z1))*f; b=B(min(max(q,z0),z1))*f; ring=[]
        for k in range(seg):
            t=2*math.pi*k/seg; c,s_=math.cos(t),math.sin(t); ring.append(bm.verts.new((a*math.copysign(abs(c)**(2/ex),c),b*math.copysign(abs(s_)**(2/ex),s_),q)))
        R_.append(ring)
    for P_,Q_ in zip(R_,R_[1:]):
        for k in range(seg): bm.faces.new((P_[k],P_[(k+1)%seg],Q_[(k+1)%seg],Q_[k]))
    bm.faces.new(list(reversed(R_[0]))); bm.faces.new(R_[-1])
def snapper(o):
    """returns f(x,z,side,off): the point on the real (remeshed+smoothed) surface of o hit by a ray along y, pushed out by off"""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(dg).to_mesh()
    bv=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p_.vertices) for p_ in me.polygons])
    def f(x,z,side=-1,off=0.0015):
        hit,n,_i,_d=bv.ray_cast(Vector((x,side*2.0,z)),Vector((0,-side,0)))
        if hit is None: return Vector((x,side*0.15,z))
        return hit+n*off
    return f
def seg_L(a,b):
    """limb frame with a fixed roll reference (so thigh and shin share the same cloth direction)"""
    z=(b-a).normalized(); x_=Vector((0,1,0)).cross(z)
    if x_.length<0.15: x_=Vector((0,0,1)).cross(z)
    x_.normalize(); y_=z.cross(x_); M=Matrix((x_,y_,z)).transposed().to_4x4(); M.translation=a; return M
def fuse(o,vox=0.0055,it=10):
    r=o.modifiers.new("r","REMESH"); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True
    sm_=o.modifiers.new("sm","SMOOTH"); sm_.factor=0.5; sm_.iterations=it; return o
def ell(name,c,r,m,parent=None,M=None,u=28,v=16):
    bm=bmesh.new(); bm_sphere(bm,c,r,u,v,M); return bm_obj(bm,name,m,parent)
def tubeo(name,pts,rad,m,parent=None,seg=12,sub=0):
    bm=bmesh.new(); bm_tube(bm,[Vector(p) for p in pts],rad,seg); return bm_obj(bm,name,m,parent,sub)
# ---------------- plush monkey ----------------
FURC=[(0.13,0.05,0.018),(0.17,0.07,0.026),(0.10,0.038,0.015),(0.15,0.06,0.022),(0.115,0.046,0.02),(0.55,0.30,0.05),(0.20,0.21,0.24),(0.62,0.52,0.38),(0.035,0.03,0.035),(0.36,0.08,0.025)]
FELTC=[(0.55,0.36,0.20),(0.60,0.40,0.23),(0.50,0.32,0.18),(0.57,0.38,0.21),(0.52,0.35,0.20),(0.80,0.62,0.36),(0.62,0.60,0.58),(0.80,0.66,0.50),(0.45,0.36,0.30),(0.70,0.48,0.30)]
_fm={}
import numpy as np
def fur_part(bm,name,emp,M,SK,FUR,seed,count,wet,bald=None,hl=0.078,rk=1.0,comb=None,leanv=0.30,droopk=1.0,normk=1.0,tuck=0.0):
    """one RIGID furry piece. The fur is explicit hair curves grown by my own seeded numpy code (Blender's particle hair came out
    different on every run, so fur boiled between frames). Same seed + same mesh = the same hairs in every frame and on every machine."""
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.verts.ensure_lookup_table(); bm.normal_update()
    V=np.array([v.co[:] for v in bm.verts]); Nv=np.array([v.normal[:] for v in bm.verts]); Tr=np.array([[v.index for v in f.verts] for f in bm.faces])
    o=bm_obj(bm,name,SK,emp); o.matrix_local=M
    rng=np.random.default_rng(seed); n=int(count*7*FURK)
    A=V[Tr[:,0]];B=V[Tr[:,1]];C_=V[Tr[:,2]]; area=np.linalg.norm(np.cross(B-A,C_-A),axis=1); f=rng.choice(len(Tr),size=n,p=area/area.sum())
    u=rng.random(n); v=rng.random(n); m_=u+v>1; u[m_]=1-u[m_]; v[m_]=1-v[m_]; w=1-u-v
    P0=A[f]*w[:,None]+B[f]*u[:,None]+C_[f]*v[:,None]; Nn=Nv[Tr[f,0]]*w[:,None]+Nv[Tr[f,1]]*u[:,None]+Nv[Tr[f,2]]*v[:,None]; Nn/=np.linalg.norm(Nn,axis=1)[:,None]+1e-9
    if bald is not None:
        keep=~bald(P0[:,0],P0[:,1],P0[:,2]); P0=P0[keep]; Nn=Nn[keep]; n=len(P0)
    L_=hl*rng.uniform(0.75,1.2,n); lean=rng.normal(0,leanv,(n,3)); lean-=Nn*(lean*Nn).sum(1)[:,None]            # random lean across the surface
    cl=rng.normal(0,0.22+0.6*wet,(n,3)); droop=np.array([0,0,-0.35-0.9*wet])*droopk
    if comb is not None: lean=lean+(comb(P0) if callable(comb) else np.array(comb)[None,:])
    pts=np.zeros((n,4,3))
    for k,t in enumerate((0.0,0.34,0.68,1.0)):
        pts[:,k]=P0+(Nn*t*normk+lean*t*t*0.55+(cl*0.25+droop*0.3)*t*t*t)*L_[:,None]
    if tuck:
        cdir=-P0/(np.linalg.norm(P0,axis=1)[:,None]+1e-9)
        for k,t in enumerate((0.0,0.34,0.68,1.0)): pts[:,k]+=cdir*(tuck*t*t*t)*L_[:,None]
    rad=np.tile(np.array([0.0085,0.0075,0.005,0.0015])*rk,n)
    hc=bpy.data.hair_curves.new(name+"h"); hc.add_curves([4]*n); hc.attributes["position"].data.foreach_set("vector",pts.reshape(-1))
    ra=hc.attributes.get("radius") or hc.attributes.new("radius",'FLOAT','POINT'); ra.data.foreach_set("value",rad)
    ho=bpy.data.objects.new(name+"h",hc); bpy.context.collection.objects.link(ho); hc.materials.append(FUR); ho.parent=emp; ho.matrix_local=M
    return o
def ik2(S,Hd,L1,L2,hint):
    d=Hd-S; dl=max(abs(L1-L2)+0.02,min(L1+L2-0.004,d.length)); al=d.normalized(); a=(L1*L1-L2*L2+dl*dl)/(2*dl); h=math.sqrt(max(0,L1*L1-a*a))
    pd=hint-al*hint.dot(al); pd=pd.normalized() if pd.length>1e-4 else Vector((0,0,-1)); E=S+al*a+pd*h; return E,E+(S+al*dl-E).normalized()*L2
def seg_M(a,b): return Matrix.Translation(a)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
def monkey(i,loc,yaw=0.0,pose=None,s=1.0,mood=0.0,wet=0.0):
    """toy plush monkey facing -Y at yaw 0. pose: bz, hl/hr (hand targets), fl/fr (feet), hp/hy (head pitch/yaw deg), lean, brow"""
    P=dict(bz=0.62,hl=(-0.40,-0.04,0.36),hr=(0.40,-0.04,0.36),fl=(-0.17,-0.05,0.07),fr=(0.17,-0.05,0.07),hp=0,hy=0,lean=0,tail=1)
    P.update(pose or {})
    key=(i,wet>0)
    if key not in _fm:
        k_=0.55 if wet else 1.0; _fm[key]=(simple("skin%d%d"%(i,wet>0),tuple(c*0.8*k_ for c in FURC[i]),0.9,0.9,300),fur_mat("fur%d%d"%(i,wet>0),tuple(c*k_ for c in FURC[i])),felt("felt%d%d"%(i,wet>0),tuple(c*(0.75 if wet else 1) for c in FELTC[i])))
        if wet: _fm[key][1].node_tree.nodes["Principled Hair BSDF"].inputs["Roughness"].default_value=0.18
    SK,FUR,FE=_fm[key]
    emp=bpy.data.objects.new("monkey%d"%i,None); bpy.context.collection.objects.link(emp); emp.location=loc; emp.rotation_euler=(0,0,yaw); emp.scale=(s,s,s)
    bz=P['bz']; Bm=Matrix.Translation((0,0,bz))@Matrix.Rotation(math.radians(P['lean']),4,'X')
    neck=Bm@Vector((0,0,0.33)); Hm=Matrix.Translation(neck)@Matrix.Rotation(math.radians(P['hy']),4,'Z')@Matrix.Rotation(math.radians(-P['hp']),4,'X')@Matrix.Translation((0,-0.02,0.20))
    sd=i*31
    bm=bmesh.new(); bm_sphere(bm,(0,0,0),(0.30,0.25,0.36),32,20)
    if P['tail']:
        t0=Vector((0,0.22,-0.24)); tp=[t0,t0+Vector((0.05,0.25,-0.10)),t0+Vector((0.22,0.42,0.12)),t0+Vector((0.30,0.38,0.42)),t0+Vector((0.18,0.30,0.55)),t0+Vector((0.10,0.34,0.44))]; cu=[]
        for a_,b_,c_ in zip(tp,tp[1:],tp[2:]): cu+=bez((a_+b_)/2,b_,(b_+c_)/2,6)[:-1]
        bm_tube(bm,cu,lambda u:0.045-0.012*u,10)
    fur_part(bm,"body",emp,Bm,SK,FUR,sd+1,2300,wet,lambda x,y,z:(((x/0.21)**2+((z+0.03)/0.27)**2<1)&(y<-0.12)))
    bm=bmesh.new(); bm_sphere(bm,(0,0,0),(0.30,0.27,0.265),32,20)
    for sx in (-1,1): bm_sphere(bm,(sx*0.31,0.02,0.06),(0.13,0.05,0.13),20,12)
    fur_part(bm,"head",emp,Hm,SK,FUR,sd+2,1700,wet,lambda x,y,z:(((x/0.23)**2+((z+0.03)/0.21)**2<1)&(y<-0.12)))
    hands=[];feet=[]
    for k in (0,1):
        sx=(-1,1)[k]; S_=Bm@Vector((sx*0.25,0,0.20)); E,Hn=ik2(S_,Vector(P[('hl','hr')[k]]),0.31,0.31,Vector((sx*0.7,0.5,-0.6)))
        for n_,(p,q,L_) in enumerate(((S_,E,0.31),(E,Hn,0.31))):
            bm=bmesh.new(); bm_tube(bm,[Vector((0,0,0)),Vector((0,0,L_/2)),Vector((0,0,L_))],0.078); fur_part(bm,"arm",emp,seg_M(p,q),SK,FUR,sd+3+k*2+n_,260,wet)
        hands.append(Hn)
        S_=Bm@Vector((sx*0.15,0,-0.27)); E,Fn=ik2(S_,Vector(P[('fl','fr')[k]]),0.19,0.19,Vector((sx*0.35,-1.0,0.3)))
        for n_,(p,q,L_) in enumerate(((S_,E,0.19),(E,Fn,0.19))):
            bm=bmesh.new(); bm_tube(bm,[Vector((0,0,0)),Vector((0,0,L_/2)),Vector((0,0,L_))],0.085); fur_part(bm,"leg",emp,seg_M(p,q),SK,FUR,sd+7+k*2+n_,200,wet)
        feet.append(Fn)
    # felt parts
    ell("face",(0,-0.215,-0.03),(0.205,0.075,0.185),FE,emp,Hm); ell("muz",(0,-0.275,-0.105),(0.165,0.10,0.105),FE,emp,Hm)
    for sx in (-1,1):
        ell("earin",(sx*0.325,-0.025,0.06),(0.085,0.02,0.085),FE,emp,Hm,16,10)
        ell("eye",(sx*0.088,-0.287,0.035),(0.05,0.038,0.054),EYE,emp,Hm,20,12)
        ell("glint",(sx*0.088-0.016,-0.322,0.055),(0.011,0.006,0.011),BULB,emp,Hm,8,6)
        # brows: slanted when angry
        br=P.get('brow',mood); a=Vector((sx*0.035,-0.292,0.105-0.03*br)); b=Vector((sx*0.15,-0.262,0.115+0.03*br)); o=tubeo("brow",[Hm@a,Hm@((a+b)/2+Vector((0,-0.01,0.008))),Hm@b],0.009,NOSE,emp,8)
    ell("nose",(0,-0.372,-0.07),(0.045,0.022,0.028),NOSE,emp,Hm,14,8)
    sm_=0.035*(1-2*mood)     # smile (+) or frown (-)
    ml=Vector((-0.085,-0.350,-0.122+sm_*0.7)); mr=Vector((0.085,-0.350,-0.122+sm_*0.7)); mc=Vector((0,-0.380,-0.140-sm_))
    tubeo("mouth",[Hm@p for p in bez(ml,mc,mr,12)],0.0075,NOSE,emp,8)
    ell("belly",(0,-0.175,-0.03),(0.20,0.09,0.26),FE,emp,Bm)
    for h in hands: ell("hand",h,(0.085,0.075,0.07),FE,emp)
    for f in feet: ell("foot",f+Vector((0,-0.05,0)),(0.10,0.15,0.065),FE,emp)
    # sewn tag + seam stitches down the belly: it is a toy
    tg=box("tag",(0,0,0),(0.012,0.09,0.06),REDP,0.003); tg.parent=emp; tg.matrix_local=Bm@Matrix.Translation((0.295,0.02,-0.12))@Matrix.Rotation(0.3,4,'Y')
    for k in range(6):
        z=0.17-0.075*k; y=-0.268+0.022*abs(k-2.5)**1.3*0.35; tubeo("st",[Bm@Vector((-0.022,y,z)),Bm@Vector((0,y-0.004,z-0.012)),Bm@Vector((0.022,y,z-0.024))],0.0045,NOSE,emp,6)
    return emp
def tl(loc,yaw,world,s=1.0):
    v=(Vector(world)-Vector(loc))/s; c,sn=math.cos(-yaw),math.sin(-yaw); return (v.x*c-v.y*sn,v.x*sn+v.y*c,v.z)
def hand(wrist,toward,s=1.0,curl=1.0,roll=0.0):
    """the scientist: only a blue-gloved hand and a white coat sleeve ever enter the frame. +Z of the hand points at 'toward'"""
    bm=bmesh.new(); bm_sphere(bm,(0,0,0.02),(0.18,0.085,0.21),24,14)
    for k,x in enumerate((-0.12,-0.04,0.04,0.12)):
        l=0.9+0.1*(1.5-abs(k-1.5)); c=curl
        bm_tube(bm,[Vector(p) for p in bez((x,0,0.16),(x,-0.03*c,0.16+0.2*l),(x,-0.13*c,0.16+0.30*l),6)[:-1]+bez((x,-0.13*c,0.16+0.30*l),(x,-0.24*c,0.16+0.30*l),(x,-0.26*c,0.16+0.16*l),6)],lambda u:0.046-0.012*u,10)
    bm_tube(bm,[Vector(p) for p in bez((0.15,0,-0.02),(0.27,-0.05,0.10),(0.22,-0.2*curl,0.2),8)],0.045,10)
    o=bm_obj(bm,"hand",GLOVE,None,1)
    bm=bmesh.new(); bm_tube(bm,[Vector((0,0,-0.1)),Vector((0,0.02,-1.5)),Vector((0,0.1,-6.0))],lambda u:0.19+0.05*u,20); sl=bm_obj(bm,"sleeve",COAT,o)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=24,radius1=0.2,radius2=0.2,depth=0.12,cap_ends=False,matrix=Matrix.Translation((0,0,-0.14))); bm_obj(bm,"cuff",GLOVE,o)
    q=(Vector(toward)-Vector(wrist)).to_track_quat('Z','Y'); o.matrix_world=Matrix.Translation(wrist)@q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')@Matrix.Diagonal((s,s,s,1)); return o
def water_jet(nz,d,Lj=3.4,amt=1.0):
    """freezing blast: an expanding core jet, a cloud of droplets around it, splash at the impact, mist"""
    if amt<=0.01: return
    rr=random.Random(11); side=d.cross(Vector((0,0,1))).normalized(); up=side.cross(d).normalized(); Lj*=amt
    core=[nz+d*(Lj*u)+Vector((0,0,-0.5*u*u*amt)) for u in [i/14 for i in range(15)]]
    tubeo("jet",core,lambda u:0.035+0.30*u**1.3,JETM,None,14)
    bm=bmesh.new(); Rq=d.to_track_quat('Z','Y').to_matrix().to_4x4()
    for k in range(int(2600*amt)):
        u=rr.random()**0.7; c=nz+d*(Lj*u)+Vector((0,0,-0.5*u*u)); sp=0.04+0.5*u; r=rr.uniform(0.005,0.016)
        p=c+side*rr.gauss(0,sp*0.55)+up*rr.gauss(0,sp*0.55); bm_sphere(bm,(0,0,0),(r,r,r*rr.uniform(4,9)),5,3,Matrix.Translation(p)@Rq)
    hit=core[-1]
    for k in range(int(1400*amt)):
        a=rr.uniform(0,6.283); el=rr.uniform(-0.2,1.4); r_=rr.uniform(0.2,2.0)*amt; r=rr.uniform(0.005,0.018)
        dv=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el)*0.9,math.sin(el)*0.8)); p=hit+dv*r_
        if p.z>0.05: bm_sphere(bm,(0,0,0),(r,r,r*rr.uniform(2,5)),5,3,Matrix.Translation(p)@dv.to_track_quat('Z','Y').to_matrix().to_4x4())
    bm_obj(bm,"drops",DROPM)
def wet_floor(x0,x1,y0,y1,a=1.0):
    box("film",(0,0,0.045),(x1-x0-0.05,y1-y0-0.05,0.02),WATERM,0.005)
    rr=random.Random(5)
    for k in range(int(26*a)): ell("pud",(rr.uniform(x0+0.3,x1-0.3),rr.uniform(y0+0.3,y1-0.3),0.055),(rr.uniform(0.1,0.3),rr.uniform(0.1,0.3),0.012),WATERM,None,None,16,6)
def drops_on(emp_loc,n=40,seed=1,s=1.0):
    rr=random.Random(seed); bm=bmesh.new()
    for k in range(n):
        a=rr.uniform(0,6.283); z=rr.uniform(0.2,1.2)*s; r_=rr.uniform(0.27,0.36)*s; r=rr.uniform(0.007,0.016)
        bm_sphere(bm,Vector(emp_loc)+Vector((math.cos(a)*r_,math.sin(a)*r_,z)),(r,r,r*1.6),6,4)
    bm_obj(bm,"mdrops",DROPM)
def mist(x0,x1,y0,y1,Hh,dens=0.02,col=(0.7,0.85,1.0)):
    return
    o=box("mist",(0,0,Hh*0.42),(x1-x0-0.1,y1-y0-0.1,Hh*0.8),WATERM,0); m=bpy.data.materials.new("mistm"); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    v=nt.nodes.new("ShaderNodeVolumeScatter"); v.inputs["Density"].default_value=dens; v.inputs["Color"].default_value=(*col,1); v.inputs["Anisotropy"].default_value=0.3
    nt.links.new(v.outputs[0],nt.nodes["Material Output"].inputs["Volume"]); o.data.materials.clear(); o.data.materials.append(m)
def cobweb(a,b,c,n=7):
    a,b,c=Vector(a),Vector(b),Vector(c)
    for k in range(n+1):
        u=k/n; p=b+(c-b)*u; tubeo("web",[a,(a+p)/2+Vector((0,0,-0.03)),p],0.0035,WEB,None,5)
    for j in (0.35,0.6,0.85):
        pts=[a+((b+(c-b)*(k/n))-a)*j+Vector((0,0,-0.02*math.sin(k*1.9))) for k in range(n+1)]
        for p,q in zip(pts,pts[1:]): tubeo("web",[p,(p+q)/2+(a-(p+q)/2)*0.06,q],0.003,WEB,None,5)
JETM=simple("jetm",(0.85,0.95,1.0),0.12,0.0,trans=0.7,ior=1.33,emit=(0.55,0.8,1.0),es=0.6); DROPM=simple("dropm",(0.9,0.97,1.0),0.03,0.0,trans=0.95,ior=1.33,emit=(0.6,0.85,1.0),es=0.22)
def cloth_m(name,c1,c2,scale=95.0):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    u=math_(nt,'MULTIPLY',sx.outputs["X"],vb=scale); v=math_(nt,'MULTIPLY',sx.outputs["Z"],vb=scale)
    su=math_(nt,'ABSOLUTE',math_(nt,'SINE',math_(nt,'MULTIPLY',u,vb=math.pi))); sv=math_(nt,'ABSOLUTE',math_(nt,'SINE',math_(nt,'MULTIPLY',v,vb=math.pi)))
    fz=N(nt,"ShaderNodeTexNoise",Scale=420.0,Detail=5.0); L(nt,tc.outputs["Object"],fz.inputs["Vector"]); wr=N(nt,"ShaderNodeTexNoise",Scale=4.0,Detail=6.0); L(nt,tc.outputs["Object"],wr.inputs["Vector"])
    hh=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',su,sv),vb=0.45),math_(nt,'ADD',math_(nt,'MULTIPLY',fz.outputs["Fac"],vb=0.35),math_(nt,'ADD',math_(nt,'MULTIPLY',wr.outputs["Fac"],vb=0.08),vb=0.21)))
    wb=N(nt,"ShaderNodeTexNoise",Scale=13.0,Detail=3.0); L(nt,tc.outputs["Object"],wb.inputs["Vector"]); bw=N(nt,"ShaderNodeBump",Strength=0.22,Distance=0.008); L(nt,wb.outputs["Fac"],bw.inputs["Height"])
    cr=ramp(nt,[(0.25,c1),(0.95,c2)]); L(nt,hh,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.7,Distance=0.004); L(nt,hh,bm.inputs["Height"]); L(nt,bw.outputs["Normal"],bm.inputs["Normal"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.9
    if "Sheen Weight" in b.inputs: b.inputs["Sheen Weight"].default_value=0.15
    return m
def denim_m(name,scale=105.0):
    """indigo denim: diagonal twill ribs, white weft specks, soft worn fading"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    d=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'ARCTAN2',sx.outputs["Y"],sx.outputs["X"]),vb=72.0/(scale*2*math.pi)),math_(nt,'MULTIPLY',sx.outputs["Z"],vb=0.62))
    tw=math_(nt,'ABSOLUTE',math_(nt,'SINE',math_(nt,'MULTIPLY',d,vb=scale*math.pi)))
    fz=N(nt,"ShaderNodeTexNoise",Scale=700.0,Detail=4.0); L(nt,tc.outputs["Object"],fz.inputs["Vector"]); wr=N(nt,"ShaderNodeTexNoise",Scale=5.0,Detail=5.0); L(nt,tc.outputs["Object"],wr.inputs["Vector"])
    hh=math_(nt,'ADD',math_(nt,'MULTIPLY',tw,vb=0.16),math_(nt,'ADD',math_(nt,'MULTIPLY',fz.outputs["Fac"],vb=0.50),math_(nt,'MULTIPLY',wr.outputs["Fac"],vb=0.06)))
    cr=ramp(nt,[(0.25,(0.010,0.026,0.085)),(0.62,(0.035,0.08,0.21)),(0.86,(0.13,0.21,0.40))]); L(nt,hh,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.8,Distance=0.004); L(nt,hh,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.92
    if "Sheen Weight" in b.inputs: b.inputs["Sheen Weight"].default_value=0.1
    return m
def felt2(name,col):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n1=N(nt,"ShaderNodeTexNoise",Scale=520.0,Detail=8.0); L(nt,tc.outputs["Object"],n1.inputs["Vector"])
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(60.0,900.0,300.0); mp.inputs["Rotation"].default_value=(0.4,0.9,0.3); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n2=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=4.0); L(nt,mp.outputs[0],n2.inputs["Vector"]); n3=N(nt,"ShaderNodeTexNoise",Scale=9.0,Detail=3.0); L(nt,tc.outputs["Object"],n3.inputs["Vector"])
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',n1.outputs["Fac"],vb=0.5),math_(nt,'MULTIPLY',n2.outputs["Fac"],vb=0.6))
    cr=ramp(nt,[(0.25,tuple(c*0.78 for c in col)),(0.55,col),(0.85,tuple(min(1,c*1.18) for c in col))]); L(nt,math_(nt,'ADD',math_(nt,'MULTIPLY',h,vb=0.7),math_(nt,'MULTIPLY',n3.outputs["Fac"],vb=0.35)),cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.55,Distance=0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.97
    if "Sheen Weight" in b.inputs: b.inputs["Sheen Weight"].default_value=0.35; b.inputs["Sheen Roughness"].default_value=0.6
    return m
_dm={}
def doll(loc,yaw=0.0,pose=None,s=1.5,mood=0.0):
    """the channel scientist as a FELT-AND-FABRIC DOLL: felt skin with a soft fuzz halo, black yarn hair with a side parting, wire glasses,
    white cotton coat with lapels, placket and buttons over a teal shirt, navy trousers, felt shoes. Same rigid skeleton + seeded hair grower as the monkeys."""
    P=dict(bz=1.123,hl=(-0.40,-0.06,0.76),hr=(0.40,-0.06,0.76),fl=(-0.14,-0.03,0.06),fr=(0.14,-0.03,0.06),hp=0,hy=0,lean=0); P.update(pose or {})
    if not _dm:
        sk=(0.27,0.135,0.065)
        _dm.update(SKIN=felt2("dskin",sk),FUZZ=fur_mat("dfuzz",tuple(c*0.95 for c in sk)),YARN=fur_mat("dyarn",(0.0015,0.0013,0.0015)),SCALP=felt("dscalp",(0.012,0.010,0.010)),COATM=cloth_m("dcoat",(0.47,0.47,0.44),(0.66,0.66,0.62),170.0),
                   PANT=cloth_m("dpant",(0.006,0.010,0.035),(0.022,0.034,0.10),170.0),SHOE=felt("dshoe",(0.07,0.035,0.02)),SOLE=felt("dsole",(0.015,0.012,0.01)),SHIRT=cloth_m("dshirt",(0.20,0.33,0.46),(0.36,0.52,0.66),230.0),
                   THREAD=simple("dthr",(0.015,0.012,0.012),0.7,0.4,500),SSTITCH=simple("dsst",(0.13,0.23,0.34),0.8,0.4,500),PSTITCH=simple("dpst",(0.05,0.075,0.16),0.8,0.4,500),PENB=simple("penb",(0.02,0.06,0.3),0.3,0.2,90),YARNM=simple("dyarnm",(0.006,0.005,0.006),0.6,0.5,600),STITCH=simple("dst",(0.30,0.30,0.28),0.8,0.4,500),WHITEF=felt("dwf",(0.75,0.74,0.70)),EARIN=felt("dearin",(0.20,0.09,0.045)),LIP=felt("dlip",(0.33,0.10,0.07)))
    _dm['YARN'].node_tree.nodes["Principled Hair BSDF"].inputs["Roughness"].default_value=0.75; _dm['YARN'].node_tree.nodes["Principled Hair BSDF"].inputs["Color"].default_value=(0.0006,0.0005,0.0006,1)
    HS=0.84; D=_dm; D['YARNM'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0.05; D['YARNM'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1.0; D['YARNM'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.003,0.0026,0.003,1); emp=bpy.data.objects.new("doll",None); bpy.context.collection.objects.link(emp); emp.location=loc; emp.rotation_euler=(0,0,yaw); emp.scale=(s,s,s)
    bz=P['bz']; Bm=Matrix.Translation((P.get('sway',0),0,bz))@Matrix.Rotation(math.radians(P.get('twist',0)),4,'Z')@Matrix.Rotation(math.radians(P.get('roll',0)),4,'Y')@Matrix.Rotation(math.radians(P['lean']),4,'X')
    neck=Bm@Vector((0,0,0.31)); Hm=Matrix.Translation(neck)@Matrix.Rotation(math.radians(P['hy']-P.get('twist',0)),4,'Z')@Matrix.Rotation(math.radians(-P['hp']),4,'X')@Matrix.Translation((0,-0.008,0.212))@Matrix.Diagonal((HS,HS,HS,1))
    def part(o,M): o.parent=emp; o.matrix_local=M; return o
    # ---- torso: ONE smooth shirt body from a radius profile (waist -> belly -> chest -> shoulders -> neck) with the shoulder caps in the same mesh;
    # every detail (buttons, pocket, badge, stitches) is placed ON the surface with front(), so nothing floats or pokes out ----
    SH=D['SHIRT']; D['PANT']=D.get('DENIM') or D.setdefault('DENIM',denim_m('ddenim')); D['PSTITCH']=D.get('ORNG') or D.setdefault('ORNG',simple('dorng',(0.80,0.42,0.10),0.7,0.4,500)); PT=D['PANT']; COPR=D.get('COPR') or D.setdefault('COPR',simple('dcopr',(0.55,0.25,0.10),0.35,0.3,200)); SQ=0.80; SM=Bm@Matrix.Diagonal((1,SQ,1,1))
    TA,TB,tz0,tz1=mkprof([(-0.19,.176,.141),(-0.12,.181,.146),(-0.03,.188,.152),(0.07,.200,.152),(0.14,.206,.140),(0.19,.196,.116),(0.225,.160,.096),(0.25,.13,.08),(0.268,.076,.066)])
    def front(x,z,off=0.0): return Vector((x,-TB(z)*math.sqrt(max(1-(x/TA(z))**2,1e-6))-off,z))
    bm=bmesh.new(); loft(bm,TA,TB,tz0,tz1,34,56)
    for sx in (-1,1): bm_sphere(bm,(sx*0.207,0,0.140),(0.0685,0.0685,0.0685),32,20); bm_sphere(bm,(sx*0.145,0.0,0.170),(0.084,0.068,0.044),24,16)
    part(fuse(bm_obj(bm,"shirt",SH,emp,0),0.005,22),Bm)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.177,minor_radius=0.013,major_segments=56,minor_segments=10); g=bpy.context.object; put(smooth(g),SH); part(g,SM@Matrix.Translation((0,0,-0.137)))
    bm=bmesh.new(); NC=40; top=[]; bot=[]
    for i in range(NC+1):
        t_=-1+2*i/NC; a_=math.radians(168)*t_; e_=abs(t_)**5
        rt_=0.0815; rb_=rt_+0.026+0.016*e_
        top.append(bm.verts.new((rt_*math.sin(a_),rt_*0.94*math.cos(a_)+0.002,0.2905))); bot.append(bm.verts.new((rb_*math.sin(a_)*(1+0.10*e_),rb_*0.94*math.cos(a_)+0.002-0.012*e_,0.262-0.034*e_)))
    for i in range(NC): bm.faces.new((top[i],top[i+1],bot[i+1],bot[i]))
    co=bm_obj(bm,"collar",SH,emp,1); sd_=co.modifiers.new("so","SOLIDIFY"); sd_.thickness=0.005; sd_.offset=1.0; part(co,Bm)
    # trousers: waistband under the belt, smooth seat, small rounded crotch (no bulb)
    HA,HB,hz0,hz1=mkprof([(-0.366,.150,.074),(-0.345,.184,.100),(-0.31,.190,.132),(-0.25,.189,.148),(-0.165,.183,.147)])
    bm=bmesh.new(); loft(bm,HA,HB,hz0,hz1,22,56)
    for sx in (-1,1): bm_sphere(bm,(sx*0.098,0,-0.355),(0.0972,0.0972,0.0972),32,20); bm_sphere(bm,(sx*0.078,0.052,-0.285),(0.105,0.082,0.115),28,18)
    ho=fuse(bm_obj(bm,"hips",PT,emp,0),0.005,40); part(ho,Bm); HS_=snapper(ho)
    part(lathe("belt",[(0.184,0.0),(0.194,0.004),(0.194,0.038),(0.184,0.042)],D['SHOE'],loc=(0,0,0)),SM@Matrix.Translation((0,0,-0.186)))
    part(box("buckle",(0,0,0),(0.052,0.010,0.044),BRASS,0.006),Bm@Matrix.Translation((0,-SQ*0.194-0.004,-0.165))); part(box("buckin",(0,0,0),(0.03,0.012,0.022),D['SHOE'],0.003),Bm@Matrix.Translation((0,-SQ*0.194-0.005,-0.165)))
    for x_ in (-0.14,-0.07,0.07,0.14): part(box("loop",(0,0,0),(0.016,0.008,0.05),PT,0.003),Bm@Matrix.Translation((x_,-SQ*math.sqrt(0.194**2-x_*x_)-0.003,-0.165))@Matrix.Rotation(math.atan2(x_,0.16),4,'Z'))
    hipf=lambda x,z,off=0.0015:HS_(x,z,-1,off)
    hipb=lambda x,z,off=0.002:HS_(x,z,1,off)
    def st(name,pts,side=-1,rad=0.0013,closed=False,per=9):
        """a stitch line laid ON the real surface: the 2-D path is sampled densely and every sample is snapped, half sunk into the cloth"""
        P_=[Vector((x_,z_)) for x_,z_ in pts]; out=[]
        for i_ in range(len(P_)-1):
            for j_ in range(per): q_=P_[i_].lerp(P_[i_+1],j_/per); out.append(Bm@HS_(q_.x,q_.y,side,0.0004))
        q_=P_[-1]; out.append(Bm@HS_(q_.x,q_.y,side,0.0004)); bm_=bmesh.new()
        for a_,b_ in zip(out,out[1:]): bm_tube(bm_,[a_,(a_+b_)/2,b_],rad,6,1.0)
        return bm_obj(bm_,name,D['PSTITCH'],emp,0)
    cur=lambda P3,n=10:[(v.x,v.z) for v in bez(Vector((P3[0][0],0,P3[0][1])),Vector((P3[1][0],0,P3[1][1])),Vector((P3[2][0],0,P3[2][1])),n)]
    for dx in (0.0,0.006): st("fly",[(0.022+dx,-0.205),(0.023+dx,-0.262)]+cur([(0.023+dx,-0.262),(0.018+dx*0.6,-0.292),(0.002,-0.305)],8),-1,0.0012,per=4)
    st("flyc",[(0.0,-0.205),(0.0,-0.335)],-1,0.0011,per=14)
    for sx in (-1,1):
        for dz in (0.0,0.007): st("ppocket",cur([(sx*0.050,-0.207-dz),(sx*0.088,-0.268-dz),(sx*0.176,-0.292-dz)],14),-1,0.0012,per=3)
        ell("rivet",Bm@hipf(sx*0.052,-0.211,0.0005),(0.0048,0.003,0.0048),COPR,emp,None,8,6); ell("rivet",Bm@hipf(sx*0.172,-0.292,0.0005),(0.0048,0.003,0.0048),COPR,emp,None,8,6)
        PK=[(0.036,-0.212),(0.128,-0.212),(0.124,-0.282),(0.082,-0.302),(0.040,-0.282),(0.036,-0.212)]
        for k_ in (0.0,0.006): st("bpocket",[(sx*(0.082+(x_-0.082)*(1-k_/0.046)),-0.255+(z_+0.255)*(1-k_/0.046)) for x_,z_ in PK],1,0.0012)
        st("arc",cur([(sx*0.042,-0.238),(sx*0.062,-0.262),(sx*0.082,-0.240)],8)+cur([(sx*0.082,-0.240),(sx*0.102,-0.262),(sx*0.122,-0.238)],8),1,0.0011,per=3)
        st("yoke",[(0.0,-0.203),(sx*0.09,-0.195),(sx*0.176,-0.184)],1,0.0012,per=12)
        st("seat",[(sx*0.0015,-0.205),(sx*0.0015,-0.34)],1,0.0011,per=16)
    ell("rivet",Bm@hipf(0.0,-0.186,0.006),(0.0085,0.004,0.0085),COPR,emp,None,10,6)
    for k_ in (0.0,0.005): st("coin",[(0.098+k_,-0.218),(0.100+k_,-0.262+k_)]+cur([(0.100+k_,-0.262+k_),(0.104+k_,-0.274+k_),(0.160,-0.276+k_)],6),-1,0.0011,per=4)
    part(box("patch",(0,0,0),(0.05,0.003,0.034),D['SHOE'],0.002),Bm@Matrix.Translation(hipb(0.10,-0.168,0.0105))@Matrix.Rotation(-0.5,4,'Z'))
    ell("neck",(0,0,0.295),(0.068,0.064,0.075),D['SKIN'],emp,Bm)
    # collar: a low stand around the neck + two thin pointed wings
    part(lathe("cstand",[(0.070,0.0),(0.080,0.0),(0.078,0.03),(0.070,0.03)],SH,loc=(0,0,0)),Bm@Matrix.Diagonal((1,0.94,1,1))@Matrix.Translation((0,0.002,0.258)))
    # placket + buttons, flush on the surface
    zs=[0.215,0.14,0.06,-0.02,-0.10]
    for x_ in (-0.014,0.014): tubeo("placket",[Bm@front(x_,z,0.001) for z in (0.225,0.15,0.07,-0.01,-0.09,-0.135)],0.0014,D['SSTITCH'],emp,5)
    for z in zs:
        f0=front(0,z,0.002); f1=front(0,z-0.01,0.002); tilt=math.atan2(f1.y-f0.y,0.01)
        part(lathe("btn",[(0.0,0.0),(0.0095,0.0),(0.011,0.003),(0.0095,0.006),(0.0,0.0045)],D['WHITEF'],loc=(0,0,0)),Bm@Matrix.Translation(f0)@Matrix.Rotation(math.pi/2+tilt,4,'X'))
    # chest pocket: a thin patch that follows the chest, stitched on three sides, two pens with clips
    px_,pz_=-0.105,0.085; pc=front(px_,pz_,0.0015); ang=math.atan2(px_,-pc.y/SQ)*0.9
    Mp=Bm@Matrix.Translation(pc)@Matrix.Rotation(ang,4,'Z')
    part(box("pocket",(0,0,0),(0.082,0.004,0.078),SH,0.002),Mp)
    tubeo("pks",[Mp@Vector(p) for p in ((-0.039,-0.003,0.037),(-0.039,-0.003,-0.037),(0.039,-0.003,-0.037),(0.039,-0.003,0.037))],0.0013,D['SSTITCH'],emp,5); tubeo("pkt",[Mp@Vector((-0.039,-0.003,0.03)),Mp@Vector((0,-0.0034,0.03)),Mp@Vector((0.039,-0.003,0.03))],0.0013,D['SSTITCH'],emp,5)
    for x_,m_ in ((-0.016,REDP),(0.012,D['PENB'])):
        part(cyl((0,0,0.0),(0,0,0.062),0.0065,m_,10),Mp@Matrix.Translation((x_,-0.006,0.012))); part(box("pclip",(0,0,0),(0.004,0.003,0.034),STEEL,0.001),Mp@Matrix.Translation((x_,-0.0125,0.048)))
        ell("pcap",(x_,-0.006,0.076),(0.0065,0.0065,0.006),m_,emp,Mp,8,6)
    # ---- head: felt skin + fine fuzz halo, ears, nose, cheeks; hair cap only where hair grows ----
    BUMP=[((0,-0.178,-0.176),0.022,0.050),((-0.118,-0.168,-0.072),0.010,0.052),((0.118,-0.168,-0.072),0.010,0.052)]
    def hdef(co,off=0.0):
        """head shape as one smooth function: ellipsoid -> narrower jaw -> soft chin and cheeks (no separate balls)"""
        q=Vector(co)
        if q.z<0: t_=(-q.z/0.255)**1.6; q.x*=1-0.17*t_; q.y*=1-0.07*t_
        d=sum(a_*math.exp(-(q-Vector(c_)).length_squared/(2*s_*s_)) for c_,a_,s_ in BUMP)
        return q+q.normalized()*(d+off)
    HF=lambda x,z,off=0.0: hdef((x,-0.235*math.sqrt(max(1-(x/0.25)**2-(z/0.255)**2,1e-6)),z),off)
    bm=bmesh.new(); bm_sphere(bm,(0,0,0),(0.25,0.235,0.255),56,36)
    for v in bm.verts: v.co=hdef(v.co)
    bm_sphere(bm,(0,-0.222,-0.032),(0.027,0.036,0.038),16,10)
    for sx in (-1,1): bm_sphere(bm,(sx*0.246,0.01,-0.02),(0.033,0.045,0.068),16,12)
    part(fuse(bm_obj(bm,"dhead",D['SKIN'],emp,0),0.005,16),Hm)
    for sx in (-1,1): ell("earin",(sx*0.262,-0.012,-0.02),(0.016,0.018,0.038),D['EARIN'],emp,Hm,10,8)
    # hair: a scalp cap that ends well above the hairline (so no dark patch shows), then three layers of yarn: under-layer, top layer combed from a side parting, short fringe
    hairline=lambda x,y,z: z < (-0.50*y+0.045)
    bm=bmesh.new(); bm_sphere(bm,(0,0.008,0.012),(0.256,0.243,0.26),44,28)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z < (-0.50*v.co.y+0.085)],context='VERTS')
    part(bm_obj(bm,"dscalp",D['SCALP'],emp),Hm)
    def grow(seed,count,hl,rk,comb,leanv,droopk,normk,mask=hairline):
        bm=bmesh.new(); bm_sphere(bm,(0,0.008,0.012),(0.256,0.243,0.26),44,28); o=fur_part(bm,"dh%d"%seed,emp,Hm,D['SCALP'],D['YARNM'],seed,count,0,mask,hl,rk,comb,leanv,droopk,normk,0.55); o.hide_render=True
    part_x=-0.075
    side=lambda p: np.stack([np.sign(p[:,0]-part_x)*(0.55+0.5*np.clip(np.abs(p[:,0]-part_x)/0.2,0,1)),np.full(len(p),0.55),np.full(len(p),-0.35)],1)
    grow(902,2600,0.10,0.95,side,0.05,2.0,0.14)
    grow(903,1700,0.135,1.05,side,0.045,2.3,0.09,lambda x,y,z:(z<(-0.50*y+0.11)))
    grow(904,520,0.048,0.5,lambda p:np.stack([np.sign(p[:,0]-part_x)*0.9,np.full(len(p),-0.7),np.full(len(p),-0.5)],1),0.06,1.5,0.2,lambda x,y,z:~((y<-0.10)&(z>(-0.50*y+0.045))&(z<(-0.50*y+0.12))))
    for sx in (-1,1):
        ell("eyew",(sx*0.092,-0.212,0.03),(0.054,0.02,0.054),D['WHITEF'],emp,Hm,18,10); ell("eye",(sx*0.092,-0.228,0.027),(0.029,0.018,0.032),EYE,emp,Hm,16,10); ell("glint",(sx*0.092-0.01,-0.247,0.04),(0.007,0.004,0.007),BULB,emp,Hm,8,6)
        a_=Vector((sx*0.04,-0.224,0.112-0.025*mood)); b_=Vector((sx*0.148,-0.19,0.118+0.02*mood)); tubeo("brow",[Hm@HF(p.x,p.z,0.003) for p in bez(a_,(a_+b_)/2+Vector((0,0,0.014)),b_,10)],lambda u:0.006+0.005*math.sin(u*math.pi),D['THREAD'],emp,8)
        bm=bmesh.new(); bm_sphere(bm,(0,0,0),(0.058,0.024,0.058),18,12); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<0.060],context='VERTS'); part(bm_obj(bm,"lid",D['SKIN'],emp),Hm@Matrix.Translation((sx*0.092,-0.213,0.03)))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.072,minor_radius=0.0065,major_segments=40,minor_segments=8); g=bpy.context.object; put(smooth(g),STEEL); part(g,Hm@Matrix.Translation((sx*0.092,-0.247,0.03))@Matrix.Rotation(math.pi/2,4,'X'))
        tubeo("temple",[Hm@Vector((sx*0.163,-0.236,0.035)),Hm@Vector((sx*0.24,-0.1,0.045)),Hm@Vector((sx*0.255,0.02,0.03))],0.0055,STEEL,emp,6)
    tubeo("bridge",[Hm@Vector((-0.022,-0.252,0.04)),Hm@Vector((0,-0.26,0.05)),Hm@Vector((0.022,-0.252,0.04))],0.0055,STEEL,emp,6)
    sm_=0.018*(1-2*mood); ml=Vector((-0.068,-0.203,-0.112+sm_*0.8)); mr=Vector((0.068,-0.203,-0.112+sm_*0.8)); mc=Vector((0,-0.238,-0.120-sm_*0.8)); tubeo("mouth",[Hm@HF(p.x,p.z,0.0015) for p in bez(ml,mc,mr,20)],lambda u:0.0032+0.0026*math.sin(u*math.pi),D['THREAD'],emp,8)
    for sx in (-1,1): tubeo("dimple",[Hm@HF(sx*0.071,-0.100+sm_*0.8,0.0005),Hm@HF(sx*0.075,-0.106+sm_*0.8,0.0005),Hm@HF(sx*0.072,-0.113+sm_*0.8,0.0005)],0.0022,D['THREAD'],emp,5)
    # ---- limbs: rigid sleeves / trouser legs on two-bone IK. Joint balls have the limb's own radius so bends stay seamless (no rings, no pads);
    # sleeves taper to a buttoned cuff; felt hands: rounded palm, four short fingers side by side, thumb ----
    HM=[]; grip=P.get('grip',(0.5,0.5)); SA,SB,_a,_b=mkprof([(0.0,.050,.048),(0.04,.062,.054),(0.11,.072,.052),(0.19,.084,.043),(0.25,.080,.036),(0.29,.062,.031)])
    for k in (0,1):
        sx=(-1,1)[k]; S_=Bm@Vector((sx*0.207,0,0.140)); E,Hn=ik2(S_,Vector(P[('hl','hr')[k]]),0.30,0.30,Vector((sx*0.7,0.5,-0.6)))
        bm=bmesh.new(); bm_tube(bm,[Vector((0,0,0)),Vector((0,0,0.15)),Vector((0,0,0.30))],lambda u:0.056+0.010*(1-u)**1.6,28,0.985); part(bm_obj(bm,"sleeve",SH,emp),seg_M(S_,E))
        bm=bmesh.new(); bm_tube(bm,[Vector((0,0,0)),Vector((0,0,0.15)),Vector((0,0,0.285))],lambda u:0.047+0.009*(1-u)**1.3,28,0.985); part(bm_obj(bm,"sleeve",SH,emp),seg_M(E,Hn))
        ell("elbow",E,(0.0562,0.0562,0.0562),SH,emp,None,32,20)
        Mf=seg_M(E,Hn)
        part(lathe("cuff",[(0.047,0.0),(0.057,0.003),(0.057,0.042),(0.047,0.045)],SH,loc=(0,0,0)),Mf@Matrix.Translation((0,0,0.262)))
        part(lathe("cbtn",[(0.0,0.0),(0.008,0.0),(0.009,0.003),(0.0,0.004)],D['WHITEF'],loc=(0,0,0)),Mf@Matrix.Translation((sx*0.0575,0,0.284))@Matrix.Rotation(sx*math.pi/2,4,'Y'))
        if k==0: part(lathe("watch",[(0.043,0.0),(0.051,0.002),(0.051,0.022),(0.043,0.024)],D['SHOE'],loc=(0,0,0)),Mf@Matrix.Translation((0,0,0.308))); part(lathe("wface",[(0.0,0.0),(0.024,0.0),(0.027,0.005),(0.024,0.01),(0.0,0.01)],STEEL,loc=(0,0,0)),Mf@Matrix.Translation((0,0.047,0.319))@Matrix.Rotation(-math.pi/2,4,'X'))
        Mh=Mf@Matrix.Translation((0,0,0.30)); HM.append(Mh); c=grip[k]
        bm=bmesh.new(); bm_sphere(bm,(0,0,0.0),(0.046,0.038,0.05),16,10); bm_sphere(bm,(0,0,0.062),(0.062,0.033,0.058),20,12)
        for j,fx in enumerate((-0.0435,-0.0145,0.0145,0.0435)):
            l=0.062*(1-0.16*abs(j-1.4)); sp=(fx*0.25)*(1-c)
            bm_tube(bm,bez(Vector((fx,0,0.10)),Vector((fx+sp*0.5,-0.014*c,0.10+l*0.6)),Vector((fx+sp,-0.055*c*1.3,0.10+l*(1-0.5*c))),6),lambda u:0.0158-0.002*u,10)
        bm_tube(bm,bez(Vector((-sx*0.052,-0.006,0.035)),Vector((-sx*0.088,-0.016-0.02*c,0.07)),Vector((-sx*0.084,-0.032-0.03*c,0.108)),6),lambda u:0.0185-0.003*u,10)
        part(fuse(bm_obj(bm,"hand",D['SKIN'],emp,0),0.0032,5),Mh)
        S_=Bm@Vector((sx*0.098,0,-0.355)); E,Fn=ik2(S_,Vector(P[('fl','fr')[k]])+Vector((0,0,0.075)),0.32,0.32,Vector((sx*0.12,-1.0,0.15)))
        bm=bmesh.new(); bm_tube(bm,[Vector((0,0,0)),Vector((0,0,0.16)),Vector((0,0,0.32))],lambda u:0.096-0.016*u,28,0.985); part(bm_obj(bm,"leg",PT,emp),seg_L(S_,E))
        bm=bmesh.new(); bm_tube(bm,[Vector((0,0,0)),Vector((0,0,0.16)),Vector((0,0,0.32))],lambda u:0.080-0.010*u,26,0.985); part(bm_obj(bm,"leg",PT,emp),seg_L(E,Fn))
        ell("knee",E,(0.0802,0.0802,0.0802),PT,emp,None,32,20)
        for (p,q,L_,r0,r1) in ((S_,E,0.32,0.096,0.080),(E,Fn,0.32,0.080,0.070)): [tubeo("seam",[seg_L(p,q)@Vector((e_*((r0+(r1-r0)*z/L_)-0.0002),o_,z)) for z in (0.03,L_/2,L_-0.02)],0.0013,D['PSTITCH'],emp,5) for e_ in (-1,1) for o_ in ((0.0,0.007) if e_==-sx else (0.0,))]
        part(lathe("pcuff",[(0.066,0.0),(0.0745,0.003),(0.0745,0.034),(0.066,0.037)],PT,loc=(0,0,0)),seg_L(E,Fn)@Matrix.Translation((0,0,0.286))); tubeo("hemst",[seg_L(E,Fn)@Vector((0.0752*math.cos(t_),0.0752*math.sin(t_),0.294)) for t_ in [2*math.pi*i/20 for i in range(21)]],0.0013,D['PSTITCH'],emp,3)
        Mft=Matrix.Translation(Fn)@Matrix.Rotation(math.radians(P.get(('tl','tr')[k],0)),4,'X')
        ell("sock",Vector((0,-0.005,0.012)),(0.066,0.07,0.055),D['WHITEF'],emp,Mft)
        Msh=Mft@Matrix.Translation((0,0.092,-0.027))@Matrix.Rotation(math.pi/2,4,'X'); ZB=-0.026; EX=2.25
        bm=bmesh.new(); loft(bm,SA,SB,0.0,0.29,24,36,EX)
        for v in bm.verts:
            if v.co.y<ZB: v.co.y=ZB
        part(bm_obj(bm,"shoe",D['SHOE'],emp,1),Msh)
        ow=lambda q:SA(q)*max(1-(abs(ZB)/SB(q))**EX,0.3)**(1/EX)+0.009
        bm=bmesh.new(); loft(bm,ow,lambda q:0.011,-0.004,0.296,24,36,4.0); part(bm_obj(bm,"sole",D['SOLE'],emp,1),Msh@Matrix.Translation((0,ZB-0.011,0)))
        surf=lambda x,q,off=0.0015: Msh@Vector((x,SB(q)*max(1-(abs(x)/SA(q))**EX,0.0)**(1/EX)+off,q))
        for d_ in (-1,1): tubeo("welt",[Msh@Vector((d_*(ow(q)-0.004),ZB+0.0035,q)) for q in [0.012+0.266*i/14 for i in range(15)]],0.002,D['STITCH'],emp,5)
        for q in (0.246,0.253): tubeo("capst",[surf(SA(q)*0.9*math.sin(a_),q) for a_ in [-1.2+2.4*i/12 for i in range(13)]],0.0016,D['SOLE'],emp,5)
        for i_,q in enumerate((0.128,0.152,0.176,0.200)):
            w_=0.026-0.002*i_
            tubeo("lace",[surf(-w_,q,0.003),surf(0,q+0.006,0.0045),surf(w_,q+0.027,0.003)],0.0030,D['WHITEF'],emp,6); tubeo("lace",[surf(w_,q,0.003),surf(0,q+0.006,0.0045),surf(-w_,q+0.027,0.003)],0.0030,D['WHITEF'],emp,6)
            for d_ in (-1,1): ell("eyelet",surf(d_*w_,q,0.001),(0.0048,0.0048,0.0048),STEEL,emp,None,8,6)
        for d_ in (-1,1): tubeo("bow",[surf(0,0.126,0.004),surf(d_*0.03,0.114,0.012),surf(d_*0.034,0.132,0.006),surf(0,0.126,0.004)],0.0028,D['WHITEF'],emp,6)
        tubeo("tongue",[surf(-0.03,0.07,0.0),surf(0,0.068,0.003),surf(0.03,0.07,0.0)],0.006,D['SHOE'],emp,6)
    # ---- extras: ID badge on a lanyard (lying on the shirt), pencil behind the ear ----
    bx,bz_=0.07,-0.06; bp=front(bx,bz_,0.004)
    tubeo("lany",[Bm@Vector((-0.072,-0.02,0.275)),Bm@front(-0.07,0.21,0.013),Bm@front(-0.02,0.08,0.013),Bm@front(0.045,0.0,0.013),Bm@(bp+Vector((0,-0.002,0.05)))],0.0028,REDD,emp,6)
    tubeo("lany2",[Bm@Vector((0.072,-0.02,0.275)),Bm@front(0.085,0.21,0.013),Bm@front(0.085,0.09,0.013),Bm@front(0.075,0.01,0.013),Bm@(bp+Vector((0,-0.002,0.05)))],0.0028,REDD,emp,6)
    Mb=Bm@Matrix.Translation(bp)@Matrix.Rotation(math.atan2(bx,-bp.y/SQ)*0.9,4,'Z')
    part(box("badge",(0,0,0),(0.066,0.005,0.088),PAPER,0.004),Mb); part(box("bstrip",(0,0,0),(0.067,0.006,0.02),D['PENB'],0.002),Mb@Matrix.Translation((0,-0.0005,0.032)))
    part(box("bphoto",(0,0,0),(0.026,0.006,0.03),D['SKIN'],0.002),Mb@Matrix.Translation((-0.014,-0.0006,-0.008))); part(box("bclip",(0,0,0),(0.02,0.008,0.014),STEEL,0.002),Mb@Matrix.Translation((0,-0.001,0.05)))
    for kk in range(3): part(box("bline",(0,0,0),(0.022,0.006,0.004),INK,0),Mb@Matrix.Translation((0.016,-0.0006,0.002-0.012*kk)))
    pm=Hm@Matrix.Translation((0.262,0.0,0.035))@Matrix.Rotation(math.radians(72),4,'X')
    part(cyl((0,0,-0.1),(0,0,0.1),0.011,simple("pencil",(0.9,0.55,0.02),0.4,0.2,90),6),pm); part(cyl((0,0,0.1),(0,0,0.125),0.0115,STEEL,8),pm); part(cyl((0,0,0.125),(0,0,0.145),0.011,REDD,8),pm)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=8,radius1=0.011,radius2=0.002,depth=0.03,matrix=Matrix.Rotation(math.pi,4,'X')@Matrix.Translation((0,0,0.115))); part(bm_obj(bm,"ptip",WOOD,emp),pm)
    emp["HM"]=0; doll.HM=HM; doll.M=Matrix.Translation(loc)@Matrix.Rotation(yaw,4,'Z')@Matrix.Diagonal((s,s,s,1))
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
    cyl((x0+0.12,y1-0.12,0.03),(x0+0.12,y1-0.12,Hh-0.4),0.06,IRON,14)
    for z in (1.0,2.6,4.2): box("pc",(x0+0.12,y1-0.08,z),(0.2,0.1,0.07),STEEL,0.015)
    cyl((x0+0.3,y1-0.05,Hh-0.75),(x1-0.3,y1-0.05,Hh-0.75),0.025,IRON,10)
    for g in range(3):       # chalk tally marks: days of the experiment
        for k in range(5):
            bx=-0.75+0.5*g+0.07*k
            if k<4: box("tm",(bx,y1-0.012,2.55+R.uniform(-0.01,0.01)),(0.016,0.01,0.26),CHALK,0,rot=(0,R.uniform(-0.08,0.08),0))
            else: box("tm",(bx-0.17,y1-0.014,2.55),(0.016,0.01,0.40),CHALK,0,rot=(0,math.radians(62),0))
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
    for tier,(n,rr_,zz,ph) in enumerate(((6,0.33,0.0,0.2),(3,0.17,-0.05,0.75))):
        for k in range(n):
            a=2*math.pi*k/n+ph; d=Vector((math.cos(a),math.sin(a)*0.85,0)); r=rr_*g*(1+0.08*math.sin(k*2.3))
            p0=c+Vector((0,0,0.22*g))+d*0.025; p1=c+d*r*1.25+Vector((0,0,(0.10+zz)*g)); p2=c+d*r*1.05+Vector((0,0,(-0.50+zz*2-0.05*math.cos(k*1.7))*g))
            pts=bez(p0,p1,p2,16)
            tubeo("ban",pts,lambda u:(0.026+0.074*min(1,u*3.5)*(1-0.6*max(0,u-0.75)/0.25))*g,BAN,None,5,1)
            ell("btip",pts[-1]+(pts[-1]-pts[-2]).normalized()*0.015,(0.02*g,0.02*g,0.02*g),NOSE,None,None,8,6)
    return c
def lamp(x=1.2):
    cyl((x,0.35,5.72),(x,0.35,5.2),0.012,IRON,8)
    lathe("shade",[(0.04,0.22),(0.07,0.2),(0.34,0.0),(0.36,0.0),(0.09,0.23),(0.04,0.25)],IRON,loc=(x,0.35,4.95)); ell("bulb",(x,0.35,4.97),(0.075,0.075,0.10),BULB)
    if SCN in (3,11,12,16,24,25,23): return (x,0.35,4.9)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=40,radius1=2.3,radius2=0.12,depth=4.8,cap_ends=True,matrix=Matrix.Translation((x-0.25,0.1,2.45))); o=bm_obj(bm,"shaft",WATERM)
    m,nt,b_=NM("shaftm"); nt.nodes.remove(b_); tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    hz=N(nt,"ShaderNodeMapRange"); hz.inputs["From Min"].default_value=0.0; hz.inputs["From Max"].default_value=4.9; hz.inputs["To Min"].default_value=0.0; hz.inputs["To Max"].default_value=1.0; L(nt,sx.outputs["Z"],hz.inputs["Value"])
    lw=N(nt,"ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.35
    f=math_(nt,'MULTIPLY',math_(nt,'POWER',hz.outputs["Result"],vb=1.6),math_(nt,'SUBTRACT',va=1.0,b=lw.outputs["Facing"]))
    em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(1.0,0.78,0.45,1); em.inputs["Strength"].default_value=float(os.environ.get("SHAFT","0.5"))
    tr=N(nt,"ShaderNodeBsdfTransparent"); mx=N(nt,"ShaderNodeMixShader"); L(nt,math_(nt,'MULTIPLY',f,vb=0.16),mx.inputs[0]); L(nt,tr.outputs[0],mx.inputs[1]); L(nt,em.outputs[0],mx.inputs[2])
    L(nt,mx.outputs[0],nt.nodes["Material Output"].inputs["Surface"]); o.data.materials.clear(); o.data.materials.append(m); o.visible_shadow=False
    return (x,0.35,4.9)
def hose_rig(y1,wheel=0.4):
    """red valve wheel on a standpipe, hose reel on the wall, canvas hose across the floor to a brass nozzle on a tripod aimed at the ladder"""
    px=1.95
    cyl((px,y1-0.16,0.03),(px,y1-0.16,3.2),0.075,REDP,20); cyl((px,y1-0.16,3.2),(px,y1-0.45,3.2),0.075,REDP,20)
    for z in (0.5,1.9): box("clampp",(px,y1-0.1,z),(0.3,0.12,0.09),IRON,0.02)
    bpy.ops.mesh.primitive_torus_add(location=(px,y1-0.5,3.2),rotation=(math.pi/2,0,0),major_radius=0.3,minor_radius=0.035,major_segments=40); put(smooth(bpy.context.object),REDP)
    for a in range(4): cyl((px,y1-0.5,3.2),(px+0.3*math.cos(a*math.pi/2+wheel),y1-0.5,3.2+0.3*math.sin(a*math.pi/2+wheel)),0.022,REDP,10)
    ell("hub",(px,y1-0.52,3.2),(0.07,0.05,0.07),BRASS)
    # reel
    rx,rz=1.05,2.55
    lathe("reelb",[(0.0,0.0),(0.70,0.0),(0.72,0.03),(0.70,0.06),(0.0,0.06)],REDD,loc=(rx,y1-0.02,rz)).rotation_euler=(math.pi/2,0,0)
    cyl((rx,y1-0.05,rz),(rx,y1-0.62,rz),0.12,REDP,24); ell("rhub",(rx,y1-0.63,rz),(0.15,0.05,0.15),REDP)
    bpy.ops.mesh.primitive_torus_add(location=(rx,y1-0.56,rz),rotation=(math.pi/2,0,0),major_radius=0.70,minor_radius=0.035,major_segments=56); put(smooth(bpy.context.object),REDP)
    for a_ in range(6): cyl((rx,y1-0.56,rz),(rx+0.70*math.cos(a_*math.pi/3+0.3),y1-0.56,rz+0.70*math.sin(a_*math.pi/3+0.3)),0.028,REDP,10)
    for k in range(5):
        for j in range(5):
            bpy.ops.mesh.primitive_torus_add(location=(rx,y1-0.12-0.085*k,rz),rotation=(math.pi/2,0,0),major_radius=0.20+0.095*j,minor_radius=0.046,major_segments=48,minor_segments=10); put(smooth(bpy.context.object),HOSE)
    # hose: reel -> floor -> tripod nozzle
    nz=Vector((1.5,-1.6,1.1)); tgt=Vector((0.0,-0.2,1.3)); d=(tgt-nz).normalized()
    pts=[(rx+0.45,y1-0.3,rz-0.25),(rx+0.75,y1-0.5,1.2),(rx+0.9,y1-0.9,0.12),(2.0,0.5,0.07),(2.45,-0.4,0.07),(2.3,-1.3,0.15),(1.95,-1.85,0.75)]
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
    return nz,d,Vector((px,y1-0.5,3.2))
# ---------------- scenes ----------------
SIT=dict(bz=0.40,fl=(-0.26,-0.40,0.08),fr=(0.26,-0.40,0.08),hl=(-0.30,-0.28,0.16),hr=(0.30,-0.28,0.16))
COW=dict(brow=-0.9,bz=0.36,lean=18,fl=(-0.24,-0.30,0.07),fr=(0.24,-0.30,0.07),hl=(-0.24,-0.22,1.02),hr=(0.24,-0.22,1.02),hp=-28)
RUNG=lambda k:(LY0+(LY1-LY0)*k/10.4,LZ*k/10.4)
EXTRA={}
def floor_gang(ids,look=42,mood=0.0,wet=0.0,skip=()):
    """the default five around the ladder; returns their slots"""
    slots=[((-1.25,-0.55),50,'stand'),((-0.55,-1.5),20,'sit'),((-1.8,0.6),64,'stand'),((0.9,-1.35),-26,'stand'),((1.3,0.0),-60,'sit')]
    for n,i in enumerate(ids):
        if n in skip: continue
        (x,y),yw,kind=slots[n]; p=dict(SIT) if kind=='sit' else dict(bz=0.62,hl=(-0.42,-0.05,0.40),hr=(0.40,-0.05,0.40)); p.update(hp=look+3*n+3*math.sin(T*6.283*2+n*1.7),hy=(-10,-4,-16,6,16)[n]+4*math.sin(T*6.283+n)); p.update(EXTRA.get(n,{}))
        for hk in ('hl','hr'):
            if p[hk][2]>0.9: p[hk]=(p[hk][0]+0.05*math.sin(T*12+n),p[hk][1],p[hk][2]+0.06*math.sin(T*9+n))
        monkey(i,(x,y,0.03),math.radians(yw),p,1.0,mood,wet)
    return slots
def pull_scene(victim,gang,u):
    """the climber is two rungs up; two grab his legs and haul him off, two more close in. u=0 just grabbed, u=1 dragged to the floor"""
    k=2.6-2.1*sm(u); (fy,fz)=RUNG(k); loc=(0.0,fy-0.28-0.5*u,max(0.03,fz-0.12)); yw=math.pi; hk=k+2.2-1.2*u
    monkey(victim,loc,yw,dict(brow=-0.8,bz=0.62,lean=-8-34*u,hp=18,hy=75,hl=tl(loc,yw,(0.24,RUNG(hk)[0],RUNG(hk)[1])),hr=tl(loc,yw,(-0.24,RUNG(hk)[0]-0.05,RUNG(hk)[1]-0.1)),fl=(-0.2,-0.15,0.05),fr=(0.2,-0.05,0.12)),1.0,0.9)
    foot=Vector(loc)+Vector((0,0,0.1))
    for n,(i,(x,y),ywd) in enumerate(zip(gang,((-0.95,-1.25-0.45*u),(0.95,-1.3-0.45*u),(-1.75,-0.35),(1.7,-0.2)),(62,-62,74,-70))):
        l2=(x,y,0.03); ya=math.radians(ywd)
        if n<2: p=dict(bz=0.60,lean=-16,hp=18,hl=tl(l2,ya,foot+Vector((-0.12 if x<0 else 0.12,-0.05,0.05))),hr=tl(l2,ya,foot+Vector((-0.16 if x<0 else 0.16,-0.1,0.3))))
        else: p=dict(bz=0.62,hp=22,hl=(-0.34,-0.2,1.15+0.08*math.sin(u*20+n)),hr=(0.34,-0.2,1.2+0.08*math.cos(u*20+n)))
        monkey(i,l2,ya,p,1.0,1.0)
def scene():
    global C,COOL,EXPO
    COOL=0.0; wheel=0.4; EXPO={3:-0.9,11:-0.9,2:-0.2,16:-0.9,24:-0.9,25:-0.9,32:-0.4}.get(SCN,0.0)
    if SCN==3: wheel=0.4+2.2*T
    if SCN==25: wheel=2.6-2.2*T
    x0,x1,y0,y1,Hh=room(); rungs=ladder(); bc=bananas(sway=0.05*math.sin(T*6.283)); lp=lamp(); nz,d,wc=hose_rig(y1,wheel)
    OLD=[0,1,4,2,3]
    if SCN==1:   # the setup: bananas above the ladder, the hose aimed at five hungry monkeys
        EXTRA[0]=dict(hr=(0.30,-0.30,1.22)); EXTRA[3]=dict(hl=(-0.30,-0.30,1.25)); EXTRA[4]=dict(hl=(-0.28,-0.3,0.6))
        floor_gang(OLD)
        C=((0.9-0.7*TC,-9.3+0.6*TC,2.9),(0.0,0.2,2.72),35)
    elif SCN==2: # one monkey starts to climb
        k=2.0+1.6*T; (fy,fz),(hy_,hz)=RUNG(k),RUNG(k+2.3); loc=(0.0,fy-0.26,fz-0.12); yw=math.pi
        monkey(2,loc,yw,dict(bz=0.62,lean=8,hp=38,hy=62,hl=tl(loc,yw,(0.22,hy_-0.02,hz+0.1*math.sin(T*9))),hr=tl(loc,yw,(-0.22,hy_-0.1,hz-0.45)),fl=tl(loc,yw,(0.17,fy-0.03,fz+0.05)),fr=tl(loc,yw,(-0.17,fy-0.12,fz-0.42))),1.0)
        EXTRA[0]=dict(hr=(0.30,-0.30,1.22)); floor_gang(OLD,36,skip=(3,))
        C=((4.3-0.4*TC,-3.2,2.3+0.5*TC),(0.0,-0.3,2.75+0.5*TC),32)
    elif SCN==3: # the gloved hand opens the red valve
        floor_gang(OLD,30)
        a_=wheel+0.9; rim=wc+Vector((0.3*math.cos(a_),-0.06,0.3*math.sin(a_)))
        hand(rim+Vector((0.55,-0.75,0.1)),rim+Vector((0,0.05,0)),1.35,1.0,0.5)
        C=((0.2+0.3*TC,-2.6,3.6),(1.8,1.6,3.1),42)
    elif SCN==4: # he does not spray the climber: he floods the whole room
        COOL=1.0; amt=sm(T/0.35)
        water_jet(nz,d,3.6,max(0.25,amt)); wet_floor(x0,x1,y0,y1,amt); mist(x0,x1,y0,y1,Hh,0.018)
        (fy,fz)=RUNG(3.4); loc=(0.0,fy-0.3,fz-0.1); yw=math.pi
        monkey(2,loc,yw,dict(bz=0.60,lean=-12,hp=-10,hy=70,hl=tl(loc,yw,(0.24,RUNG(5.6)[0],RUNG(5.6)[1])),hr=(0.30,-0.25,1.05),fl=tl(loc,yw,(0.17,fy,fz+0.05)),fr=tl(loc,yw,(-0.17,RUNG(2.5)[0],RUNG(2.5)[1]))),1.0,0.8,1.0)
        for n,(i,(x,y),yw_) in enumerate(((0,(-1.25,-0.55),50),(1,(-0.55,-1.5),20),(4,(-1.8,0.6),64),(3,(1.3,0.0),-60))):
            p=dict(COW); p['hp']=-28+6*n; monkey(i,(x+0.03*math.sin(T*40+n),y,0.03),math.radians(yw_),p,1.0,0.9,1.0); drops_on((x,y,0.03),50,n)
        C=((-1.9+0.5*TC,-8.6,2.3),(0.1,0.0,2.3),35)
    elif SCN==5: # every time a monkey touches the ladder, everyone gets soaked
        COOL=0.8; wet_floor(x0,x1,y0,y1,1.0); mist(x0,x1,y0,y1,Hh,0.008)
        for n,(i,(x,y),yw_) in enumerate(((0,(-1.0,-1.05),28),(1,(-0.3,-1.35),4),(4,(-1.45,-0.35),50),(3,(0.45,-1.1),-22),(2,(1.05,-0.6),-48))):
            p=dict(COW); p.update(hp=-6+5*n,hl=(-0.2,-0.3,0.42),hr=(0.2,-0.3,0.42),lean=10); monkey(i,(x+0.025*math.sin(T*50+n*2),y,0.03),math.radians(yw_),p,1.0,0.8,1.0); drops_on((x,y,0.03),60,n+7)
        C=((0.5-0.6*TC,-5.0,1.25),(-0.25,-0.9,0.72),45)
    elif SCN==6: # days later: nobody touches the valve. the other four drag the climber down themselves
        pull_scene(2,[0,1,4,3],0.25+0.6*T)
        C=((-3.6+0.6*TC,-5.6,2.3),(0.0,-0.9,1.25),36)
    elif SCN==7: # the water is shut. one monkey out, a newcomer in
        floor_gang(OLD,20,skip=(3,))
        z=3.4-2.2*sm(T/0.8); loc=(0.9,-1.35,z); monkey(5,loc,math.radians(-26),dict(bz=0.62,hp=10,hy=0,hl=(-0.36,-0.05,0.30),hr=(0.36,-0.05,0.30),fl=(-0.16,-0.08,-0.05),fr=(0.16,-0.08,-0.05)),1.0)
        hand((0.9,-1.15,z+2.3),(0.9,-1.25,z+1.3),1.5,1.15,1.57)
        z2=1.2+3.0*sm(T/0.8); loc2=(2.2,0.6,z2); monkey(2,loc2,math.radians(-70),dict(bz=0.62,hp=-10,hl=(-0.36,-0.05,0.30),hr=(0.36,-0.05,0.30),fl=(-0.16,-0.08,-0.05),fr=(0.16,-0.08,-0.05)),1.0,0.6)
        hand((2.2,0.8,z2+2.3),(2.2,0.7,z2+1.3),1.5,1.15,1.57)
        C=((0.4,-8.4+0.5*TC,3.1),(0.5,0.0,2.6),35)
    elif SCN==8: # the newcomer sees bananas and runs: they pull him down before his feet leave the floor
        pull_scene(5,[0,1,4,3],0.1+0.7*T)
        C=((3.6-0.6*TC,-5.6,1.7),(0.0,-0.9,1.3),36)
    elif SCN==9: # one by one all are replaced: nobody left has ever felt a drop
        floor_gang([5,6,7,8,9],14)
        C=((0.3,-6.6+0.5*TC,5.6),(0.0,-0.4,1.2),32)
    elif SCN==10: # still, a newcomer who only looks at the bananas gets it from the whole room
        loc=(0.1,-1.75,0.03); monkey(9,loc,math.pi,dict(bz=0.62,hp=40,hy=0,hl=(-0.40,-0.05,0.38),hr=(0.30,-0.3,1.15)),1.0)
        for n,(i,(x,y),yw_) in enumerate(((5,(-1.05,-0.75),-30),(6,(-0.38,-0.4),-8),(7,(0.4,-0.4),10),(8,(1.05,-0.8),34))):
            monkey(i,(x,y,0.03),math.radians(yw_),dict(bz=0.62,lean=-6,hp=-4,hl=(-0.22,-0.32,0.62),hr=(0.22,-0.32,0.62)),1.0,1.0)
        C=((-3.9+0.4*TC,-4.3,1.3),(0.0,-0.9,1.75),32)
    elif SCN==11: # look at the hose on the wall: the water was shut off long ago
        cobweb(wc+Vector((0.0,-0.02,0.3)),wc+Vector((-0.55,0.3,-0.2)),wc+Vector((-0.75,0.3,0.45)),7); cobweb(wc+Vector((0.28,-0.02,-0.1)),wc+Vector((0.25,0.4,-0.9)),wc+Vector((0.0,0.4,-0.6)),5)
        tg=box("ctag",(wc.x+0.12,wc.y-0.08,wc.z-0.52),(0.3,0.012,0.18),PAPER,0.01,rot=(0,0.12,0)); cyl((wc.x+0.05,wc.y-0.06,wc.z-0.3),(wc.x+0.1,wc.y-0.08,wc.z-0.44),0.006,ROPE,6)
        pull_scene(9,[5,6,7,8],0.35+0.4*T)
        C=((0.75+0.3*TC,-0.9,3.0),(1.85,1.55,3.05),50)
    elif SCN==15: # insert: a hand lands on the rung
        k=2.0+0.9*sm(T); (fy,fz),(hy_,hz)=RUNG(k),RUNG(k+2.3); loc=(0.0,fy-0.26,fz-0.12); yw=math.pi
        monkey(2,loc,yw,dict(bz=0.62,lean=8,hp=38,hy=62,hl=tl(loc,yw,(0.22,hy_-0.02,hz)),hr=tl(loc,yw,(-0.22,hy_-0.1,hz-0.45)),fl=tl(loc,yw,(0.17,fy-0.03,fz+0.05)),fr=tl(loc,yw,(-0.17,fy-0.12,fz-0.42))),1.0)
        floor_gang(OLD,36,skip=(3,)); C=((2.3,-2.6,2.9),(0.0,-0.25,2.75),50)
    elif SCN==16: # days later: the valve is not touched any more
        floor_gang(OLD,14,0.5); C=((0.75,-0.9,3.0),(1.85,1.55,3.05),50)
    elif SCN==17: # the five, from above, watching the ladder and each other
        floor_gang(OLD,12,0.7); C=((0.3,-6.35,5.6),(0.0,-0.4,1.2),32)
    elif SCN==18: # the drag, close
        pull_scene(2,[0,1,4,3],0.15+0.8*T); C=((2.4,-4.6,1.25),(0.0,-1.0,1.25),42)
    elif SCN==19: # the newcomer spots the bananas and runs
        floor_gang(OLD,20,0.4,skip=(3,)); u=sm(T); x=1.9-1.7*u; y=-2.0+1.0*u; loc=(x,y,0.03+0.12*abs(math.sin(u*9))); yw=math.radians(118)
        monkey(5,loc,yw,dict(bz=0.60,lean=20,hp=34,hy=-20,hl=(-0.25,-0.45,0.95+0.1*math.sin(u*18)),hr=(0.25,-0.45,0.85-0.1*math.sin(u*18)),fl=(-0.17,-0.25+0.2*math.sin(u*18),0.1),fr=(0.17,-0.05-0.2*math.sin(u*18),0.1)),1.0)
        C=((-3.2,-5.4,1.7),(0.3,-1.0,1.2),38)
    elif SCN==20: # one by one: another old one out, another new one in
        z=3.4-2.2*sm(T/0.8); floor_gang([0,6,4,5,3],22,skip=(1,)); loc=(-0.55,-1.5,z)
        monkey(6,loc,math.radians(20),dict(bz=0.62,hp=10,hl=(-0.36,-0.05,0.30),hr=(0.36,-0.05,0.30),fl=(-0.16,-0.08,-0.05),fr=(0.16,-0.08,-0.05)),1.0); hand((-0.55,-1.3,z+2.3),(-0.55,-1.4,z+1.3),1.5,1.15,1.57)
        C=((-1.3,-8.2,3.3),(-0.3,0.0,2.5),35)
    elif SCN==21: # the new gang does the same
        pull_scene(9,[5,6,7,8],0.1+0.8*T); C=((-3.6,-5.6,2.3),(0.0,-0.9,1.25),36)
    elif SCN==22: # guards: four in a row before the ladder
        for n,(i,x) in enumerate(((5,-1.2),(6,-0.42),(7,0.42),(8,1.2))):
            monkey(i,(x,-1.1-0.12*abs(n-1.5),0.03),math.radians((-14,-5,5,14)[n]),dict(bz=0.62,lean=-5,hp=-2+2*math.sin(T*6.283+n),hl=(-0.14,-0.33,0.62),hr=(0.14,-0.33,0.55)),1.0,1.0)
        C=((0.5,-6.4,1.15),(0.0,-0.5,1.7),38)
    elif SCN==23: # seen from the top of the ladder: they pull you down
        pull_scene(9,[5,6,7,8],0.15+0.5*T); C=((0.0,-0.75,4.7),(0.0,-1.45,0.3),30)
    elif SCN==24: # the wheel, very close: shut long ago
        cobweb(wc+Vector((0.0,-0.02,0.3)),wc+Vector((-0.55,0.3,-0.2)),wc+Vector((-0.75,0.3,0.45)),7); cobweb(wc+Vector((0.28,-0.02,-0.1)),wc+Vector((0.25,0.4,-0.9)),wc+Vector((0.0,0.4,-0.6)),5)
        box("ctag",(wc.x+0.12,wc.y-0.08,wc.z-0.52+0.01*math.sin(T*6.283)),(0.3,0.012,0.18),PAPER,0.01,rot=(0,0.12+0.06*math.sin(T*6.283),0)); cyl((wc.x+0.05,wc.y-0.06,wc.z-0.3),(wc.x+0.1,wc.y-0.08,wc.z-0.44),0.006,ROPE,6)
        floor_gang([5,6,7,8,9],10); C=((1.25,0.05,3.12),(1.95,1.65,3.2),55)
    elif SCN==25: # the hand shuts the valve
        floor_gang(OLD,24,0.5)
        a_=wheel+0.9; rim=wc+Vector((0.3*math.cos(a_),-0.06,0.3*math.sin(a_))); hand(rim+Vector((0.55,-0.75,0.1)),rim+Vector((0,0.05,0)),1.35,1.0,0.5)
        C=((0.35,-2.6,3.6),(1.8,1.6,3.1),42)
    elif SCN==30: # test: the scientist doll in front of the room
        floor_gang(OLD,20)
        dl=(-0.4,-3.6,-SLAB); dy=math.radians(18); ds=1.5; hl_=(-0.30,-0.30,0.80)
        e=doll(dl,dy,dict(hp=6,hy=-10,hr=(0.36,-0.36,1.28),hl=hl_,grip=(1.0,0.35)),ds); Mh=doll.HM[0]
        Mc=Matrix.Translation(Mh.translation+Vector((0.03,-0.075,0.13)))@Matrix.Rotation(0.28,4,'Z')@Matrix.Rotation(math.radians(-10),4,'X')
        cb=box('cb',(0,0,0),(0.30,0.016,0.40),WOOD,0.008); cb.parent=e; cb.matrix_local=Mc; pp=box('cbp',(0,0,0),(0.25,0.005,0.33),PAPER,0); pp.parent=e; pp.matrix_local=Mc@Matrix.Translation((0,-0.011,-0.01))
        cl=box('cbc',(0,0,0),(0.11,0.02,0.03),STEEL,0.004); cl.parent=e; cl.matrix_local=Mc@Matrix.Translation((0,-0.014,0.175))
        for kk in range(6): ln=box('cbl',(0,0,0),(0.19-0.03*(kk%3),0.002,0.011),INK,0); ln.parent=e; ln.matrix_local=Mc@Matrix.Translation((0.0,-0.015,0.11-0.045*kk))
        C=((1.0,-9.6,1.75),(-0.35,-3.6,1.35),50)
    elif SCN==33: # motion test: the doll walks in, stops, turns to the camera and waves
        floor_gang(OLD,20); u=T; w=min(1.0,u/0.62); ph=w*2*math.pi*3.5; stop=sm((u-0.60)/0.14); k=1-stop
        x=-2.3+2.2*w if w<1 else -0.1; x=x-0.12*stop*(1-stop)*4*0; dl=(x,-3.7,-SLAB); dy=math.radians(78-50*stop); ds=1.5; sn,cs=math.sin(ph),math.cos(ph)
        lift=lambda v: 0.06+0.11*max(0,v)**0.8*k
        po=lambda v:max(0,-v)**2*k; fl=(-0.13,-0.185*sn*k-0.03,lift(cs)+0.075*po(sn)+0.025*po(-sn)); fr=(0.13,0.185*sn*k-0.03,lift(-cs)+0.075*po(-sn)+0.025*po(sn)); tp=lambda v:(-20*max(0,v)**2+34*max(0,-v)**2)*k
        hl=(-0.34+0.03*k,0.24*sn*k-0.07,0.70+0.07*abs(sn)*k+0.05*max(0,sn)*k); wv=sm((u-0.74)/0.1)
        hr=(0.34-0.03*k+0.10*wv+0.11*wv*math.sin(u*44),-0.24*sn*k-0.07-0.22*wv,0.70+0.07*abs(sn)*k+0.05*max(0,-sn)*k+0.84*wv)
        doll(dl,dy,dict(tl=tp(sn),tr=tp(-sn),bz=1.120-0.032*abs(sn)*k-0.02*stop,sway=0.025*cs*k,roll=2.5*cs*k,twist=9*sn*k,lean=4*k,hp=4+3*wv,hy=-20*stop+3*wv*math.sin(u*44),fl=fl,fr=fr,hl=hl,hr=hr,grip=(0.45,0.5-0.45*wv)),ds,-0.3*wv)
        C=((0.5,-10.2,1.7),(-0.5,-3.7,1.35),40)
    elif SCN==34: # doll from behind: jeans back pockets, yoke, seat
        floor_gang(OLD,20); dl=(-0.4,-3.6,-SLAB); dy=math.radians(18+152)
        doll(dl,dy,dict(hp=2,hy=30,hr=(0.40,-0.02,0.78),hl=(-0.40,-0.02,0.78)),1.5)
        C=((0.4,-7.6,1.75),(-0.4,-3.6,1.2),58)
    elif SCN==35: # jeans front close-up
        floor_gang(OLD,20); dl=(-0.4,-3.6,-SLAB); dy=math.radians(18)
        doll(dl,dy,dict(hp=2,hy=0,hr=(0.42,-0.02,0.80),hl=(-0.42,-0.02,0.80)),1.5)
        C=((0.5,-6.6,1.45),(-0.4,-3.6,0.95),62)
    elif SCN==31: # doll close-up
        floor_gang(OLD,20); dl=(-0.4,-3.6,-SLAB); dy=math.radians(18)
        doll(dl,dy,dict(hp=4,hy=-14,hr=(0.36,-0.36,1.28),hl=(-0.40,-0.1,0.78)),1.5)
        C=((0.5,-6.9,2.35),(-0.4,-3.6,2.1),60)
    elif SCN==32: # doll in action: turning the valve wheel inside the room, serious face
        floor_gang(OLD,24,0.4,skip=(4,)); box("crate",(1.4,1.3,0.45),(0.7,0.62,0.9),WOOD,0.03); dl=(1.4,1.3,0.93); dy=math.radians(90); ds=1.35
        doll(dl,dy,dict(hp=8,hy=-32,lean=5,grip=(1.0,1.0),hr=tl(dl,dy,wc+Vector((-0.29,-0.1,-0.06)),ds),hl=tl(dl,dy,wc+Vector((-0.12,-0.1,-0.27)),ds)),ds,0.2)
        C=((0.45,-4.3,2.9),(1.6,1.4,2.75),42)
    elif SCN==12: # insert: the bananas, low angle, hands reaching
        EXTRA[0]=dict(hr=(0.30,-0.30,1.22)); EXTRA[3]=dict(hl=(-0.30,-0.30,1.25)); floor_gang(OLD)
        C=((1.3-0.5*TC,-3.4,2.2),(0.0,-0.1,4.25),40)
    elif SCN==13: # insert: along the brass nozzle toward the five monkeys
        EXTRA[0]=dict(hr=(0.30,-0.30,1.22)); floor_gang(OLD,20,skip=(3,))
        p=nz-d*(1.3-0.25*TC)+Vector((0.55,-0.45,0.4)); C=((p.x,p.y,p.z),(-0.7,-0.6,0.75),42)
    elif SCN==14: # insert: five hungry faces looking up
        EXTRA[0]=dict(hr=(0.30,-0.30,1.22)); EXTRA[3]=dict(hl=(-0.30,-0.30,1.25)); floor_gang(OLD,40)
        C=((0.3,-7.4,1.35),(-0.05,-0.9,1.2),45)
C=None; scene()
root=bpy.data.objects.new("rig",None); bpy.context.collection.objects.link(root)
for o in list(bpy.data.objects):
    if o not in before and o.parent is None and o is not root: o.parent=root
root.scale=(K,K,K); root.location=OFF
_l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
build_stage(W,S,mat,put,light)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.3'))
# practical lamp: warm pool on the ladder and the monkeys
d_=bpy.data.lights.new("lamp",'SPOT'); d_.energy=24000*float(os.environ.get("LAMP","1")); d_.spot_size=math.radians(110); d_.spot_blend=0.6; d_.color=(1.0,0.72,0.38); d_.shadow_soft_size=0.5
lo=bpy.data.objects.new("lamp",d_); bpy.context.collection.objects.link(lo); lo.location=Wp((1.2,0.35,4.86)); aim(lo,Wp((0.7,-0.2,0)))
d2=bpy.data.lights.new('bsp','SPOT'); d2.energy=4500; d2.spot_size=math.radians(22); d2.spot_blend=0.5; d2.color=(1.0,0.8,0.4); d2.shadow_soft_size=0.3
l2=bpy.data.objects.new('bsp',d2); bpy.context.collection.objects.link(l2); l2.location=Wp((0.3,-3.2,7.2)); aim(l2,Wp((0,-0.05,4.4)))
aim(light('AREA',Wp((-6.0,-7.5,6.5)),1100,(1.0,0.84,0.62),7.0),Wp((0.0,-0.2,1.6)))      # warm key from front-left
aim(light('AREA',Wp((6.5,-3.0,3.0)),1500,(0.5,0.75,1.0),6.0),Wp((0.2,0.0,1.5)))           # cool rim from the open right side
if COOL>0: aim(light('AREA',Wp((3.5,-5.0,4.5)),9000*COOL,(0.45,0.72,1.0),6.0),Wp((0,-0.3,1.2)))
cam(C[0],C[1],lens=C[2],fstop=float(os.environ.get("FST","8")) if C[2]<40 else 4.0)
if os.environ.get("NOADAPT"): S.cycles.use_adaptive_sampling=False
if os.environ.get("NODEN"): S.cycles.use_denoising=False
S.view_settings.exposure=float(os.environ.get("EXP","-0.35"))+EXPO; S.render.use_motion_blur=False
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    bpy.ops.render.render(write_still=True); post()
