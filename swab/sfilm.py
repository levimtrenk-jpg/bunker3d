# Cotton swabs and earwax (Levi chose the translated original script, 14.12).
# SCN picks the shot, CT (0..1) its time. 1 unit = 1 cm. Pine-green studio backdrop (body topic).
# MOTION LAW (Levi 14.12): every shot has an object that moves (swab, wax, germs, sound rings, drum), not only the camera.
#  1 hook: side of the head, swab spins into the ear          2 dive: swab pushes wax inside (cut-away)
#  3 the wax in the canal, glistening, camera glides in        4 germs/dust fly in and stick to the wax
#  5 too much wax builds up                                    6 swab packs the wax deeper
#  7 sound rings stop at the plug, the drum stays still        8 swab tip tears the eardrum (close)
#  9 the elbow joke: an elbow next to the ear
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, noise
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
exec(_o.split("# ============================ materials ============================")[0])
for _n in ("simple","post"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0).replace("p*0.42","p*0.72"))
_f=open(os.path.join(here,'..','fuel','ffilm.py')).read()
exec(_f[_f.index("def link(o):"):_f.index("def drop_along")])
T=CT; R=random.Random(7)
SC=SCN
W.node_tree.nodes["Background"].inputs[0].default_value=(0.02,0.06,0.04,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.35

# ============================ materials ============================
def skin(name,col=(0.82,0.48,0.36),sss=0.45,pores=55.0,rough=0.40,cells=0.0):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    mo=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=4.0); L(nt,tc.outputs["Object"],mo.inputs["Vector"])
    cr=ramp(nt,[(0.3,(col[0]*0.92,col[1]*0.80,col[2]*0.78)),(0.75,col)]); L(nt,mo.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough
    try:
        b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2); b.inputs["Subsurface Scale"].default_value=0.15
    except Exception as e: print("sss",e)
    n=N(nt,"ShaderNodeTexNoise",Scale=pores,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=pores*0.35); v.feature='DISTANCE_TO_EDGE'; L(nt,tc.outputs["Object"],v.inputs["Vector"])
    h=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',v.outputs["Distance"],vb=0.8))
    un=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=5.0); L(nt,tc.outputs["Object"],un.inputs["Vector"])
    h=math_(nt,'ADD',h,math_(nt,'MULTIPLY',un.outputs["Fac"],vb=3.0))
    bm=N(nt,"ShaderNodeBump",Strength=0.35,Distance=0.006); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def tissue(name,col,cell=60.0,rough=0.5,coat=0.3,sss=0.0,bump=0.25):
    """cut-face tissue, painted like a museum section: cells + faint fibres"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=cell); v.feature='DISTANCE_TO_EDGE'; L(nt,tc.outputs["Object"],v.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=cell*0.2,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.0,tuple(c*0.62 for c in col)),(0.08,col),(1.0,tuple(min(1,c*1.08) for c in col))]); L(nt,v.outputs["Distance"],cr.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs["Factor"].default_value=0.25
    L(nt,cr.outputs["Color"],mx.inputs["A"]); L(nt,n.outputs["Color"],mx.inputs["B"]); L(nt,mx.outputs[2],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=0.25
    if sss:
        b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(1.0,0.4,0.25); b.inputs["Subsurface Scale"].default_value=0.05
    hh=math_(nt,'ADD',math_(nt,'POWER',v.outputs["Distance"],vb=0.45),math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.6))
    bm=N(nt,"ShaderNodeBump",Strength=min(1.0,bump*2.6),Distance=0.02); L(nt,hh,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def bone(name,col=(0.86,0.78,0.62)):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=34.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    cr=ramp(nt,[(0.08,(col[0]*0.55,col[1]*0.45,col[2]*0.35)),(0.22,col)]); L(nt,v.outputs["Distance"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.62
    bm=N(nt,"ShaderNodeBump",Strength=0.45,Distance=0.004); L(nt,v.outputs["Distance"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def wax_mat(name,col=(0.62,0.36,0.06),gl=0.0):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=18.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.3,(col[0]*0.55,col[1]*0.45,col[2]*0.5)),(0.7,col)]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.16; b.inputs["Coat Weight"].default_value=0.8; b.inputs["Coat Roughness"].default_value=0.08
    b.inputs["Subsurface Weight"].default_value=0.5; b.inputs["Subsurface Radius"].default_value=(1.0,0.6,0.2); b.inputs["Subsurface Scale"].default_value=0.06
    b.inputs["Emission Color"].default_value=(1.0,0.62,0.12,1); b.inputs["Emission Strength"].default_value=gl
    bm=N(nt,"ShaderNodeBump",Strength=0.35,Distance=0.006); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def cotton():
    m,nt,b=NM("cotton"); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=140.0,Detail=14.0,Distortion=2.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    b.inputs["Base Color"].default_value=(0.97,0.96,0.94,1); b.inputs["Roughness"].default_value=0.95; b.inputs["Sheen Weight"].default_value=1.0
    b.inputs["Subsurface Weight"].default_value=0.4; b.inputs["Subsurface Radius"].default_value=(1,1,1); b.inputs["Subsurface Scale"].default_value=0.05
    bm=N(nt,"ShaderNodeBump",Strength=0.9,Distance=0.02); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
SKIN=skin("skin"); LINING=skin("lining",(0.80,0.40,0.34),0.25,70.0,0.42)
CART=tissue("cart",(0.95,0.72,0.66),14.0,0.45,0.35,0.2); FLESH=tissue("flesh",(0.62,0.16,0.12),70.0,0.4,0.4,0.0,0.15)
FAT=tissue("fat",(0.92,0.70,0.32),9.0,0.35,0.5,0.0,0.4); BONE=bone("bone",(0.93,0.84,0.66)); BONE.node_tree.nodes["Voronoi Texture"].inputs["Scale"].default_value=7.0
WAX=wax_mat("wax",gl=float(os.environ.get("WAXG","0.0"))); WAXH=wax_mat("waxh",gl=0.6*max(0.0,math.sin(math.pi*min(1.0,T*1.6))))
COT=cotton(); STICK=simple("stick",(0.92,0.93,0.95),0.25,0.05,coat=0.6)
DRUM=simple("drum",(0.86,0.66,0.60),0.22,0.25,300.0,coat=0.7,trans=0.25,ior=1.4); DRUM.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.6
HAIR=simple("hair",(0.03,0.018,0.012),0.55,0.6,400.0)
GERM=simple("germ",(0.12,0.55,0.18),0.3,0.3,60.0,coat=0.6,emit=(0.2,0.9,0.3),es=0.25)
VIR=simple("vir",(0.55,0.15,0.62),0.3,0.3,60.0,coat=0.4,emit=(0.7,0.2,0.9),es=0.25)
DUST=simple("dust",(0.36,0.33,0.30),0.85,0.8,40.0)
RING=simple("ring",(0.2,0.7,1.0),0.2,0.0,emit=(0.15,0.65,1.0),es=1.6)
JAW=bone("jaw",(1.0,0.98,0.95)); JAW.node_tree.nodes["Voronoi Texture"].inputs["Scale"].default_value=14.0
SPONGE=tissue("sponge",(0.86,0.42,0.38),26.0,0.45,0.35,0.0,0.6)    # cut jaw: spongy bone with red marrow inside a white cortical rim
OIL=simple("oil",(0.95,0.78,0.30),0.02,0.0,trans=1.0,ior=1.47); WATER=simple("water",(0.90,0.95,1.0),0.0,0.0,trans=1.0,ior=1.33)
GLASS=simple("glass",(0.95,0.97,1.0),0.02,0.0,trans=1.0,ior=1.5); RUBBER=simple("rubber",(0.35,0.06,0.05),0.6,0.4,80.0)
REDF=simple("redf",(0.75,0.04,0.03),0.3,0.1,emit=(1.0,0.05,0.02),es=0.0)
TISS=[]

# ============================ shared pieces ============================
def backdrop(dark=(0.004,0.035,0.022),lite=(0.03,0.16,0.10)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=400,location=(0,0,0)); o=bpy.context.object
    m,nt,b=NM("bd"); tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
    mr=N(nt,"ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-200; mr.inputs["From Max"].default_value=200; L(nt,sp.outputs["Z"],mr.inputs["Value"])
    cr=ramp(nt,[(0.0,dark),(1.0,lite)]); L(nt,mr.outputs["Result"],cr.inputs["Fac"])
    em=N(nt,"ShaderNodeEmission"); em.inputs["Strength"].default_value=1.0; L(nt,cr.outputs["Color"],em.inputs["Color"]); L(nt,em.outputs[0],nt.nodes["Material Output"].inputs["Surface"])
    o.data.materials.append(m); o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False; o.visible_transmission=False
    for p in o.data.polygons: p.use_smooth=True
def studio(tgt,d=8.0,key=1.6):
    tg=Vector(tgt)
    aim(light('AREA',tuple(tg+Vector((-0.8,-0.9,1.1))*d),300*key*d*d/64,(1.0,0.88,0.74),d*0.9),tg)
    aim(light('AREA',tuple(tg+Vector((1.0,-0.7,0.2))*d),70*d*d/64,(0.70,0.82,1.0),d*0.8),tg)
    aim(light('AREA',tuple(tg+Vector((0.4,1.0,0.6))*d),200*d*d/64,(1.0,0.78,0.55),d*0.6),tg)
def swab(tip,dirv,spin=0.0,L_=7.0):
    """cotton bud: tip at 'tip', the stick runs back along -dirv"""
    d=Vector(dirv).normalized(); tip=Vector(tip); objs=[]
    hc=tip-d*0.42
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1.0)
    for v in bm.verts:
        p=v.co.copy(); n_=noise.noise(p*3.2+Vector((spin,0,0)))*0.10+noise.noise(p*9.0)*0.04
        v.co=Vector((p.x*0.30,p.y*0.30,p.z*0.50))*(1+n_)
    o=from_bm(bm,"cot",[COT],True,1); o.location=hc; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.rotation_euler.rotate_axis('Z',spin); objs.append(o)
    rr=random.Random(5); bpy.context.view_layer.update(); mw=o.matrix_world.copy()
    for i in range(45):                                               # loose cotton fibres
        th=rr.uniform(0,2*math.pi); ph=rr.uniform(-1.2,1.2)
        a=Vector((math.cos(th)*math.cos(ph)*0.30,math.sin(th)*math.cos(ph)*0.30,math.sin(ph)*0.50))
        b=a*rr.uniform(1.08,1.22)+Vector((rr.uniform(-0.06,0.06),rr.uniform(-0.06,0.06),rr.uniform(-0.06,0.06)))
        sweep([mw@(a*0.97),mw@((a+b)/2+Vector((0,0,0.02))),mw@b],0.0045,0,5,False,"fib",(COT,None))
    st=sweep([hc-d*0.25,hc-d*L_],0.11,0,24,False,"stick",(STICK,None)); objs.append(st)
    return objs
def ring_at(c,dirv,r,th=0.03,m=None):
    bpy.ops.mesh.primitive_torus_add(location=c,major_radius=r,minor_radius=th,major_segments=48,minor_segments=8)
    o=bpy.context.object; o.rotation_euler=Vector(dirv).to_track_quat('Z','Y').to_euler(); o.data.materials.append(m or RING); o.visible_shadow=False; return o

# ============================ the outer ear (heightfield relief) ============================
EA,EB=1.75,3.1                     # half width / half height of the pinna outline
def _dseg(p,a,b):
    ax,az=a; bx,bz=b; px,pz=p; vx,vz=bx-ax,bz-az; wx,wz=px-ax,pz-az
    t=max(0.0,min(1.0,(wx*vx+wz*vz)/max(1e-9,vx*vx+vz*vz))); dx,dz=px-(ax+t*vx),pz-(az+t*vz); return math.sqrt(dx*dx+dz*dz),t
def _dpoly(p,pts):
    best=(9.0,0.0)
    for i in range(len(pts)-1):
        d,t=_dseg(p,pts[i],pts[i+1])
        if d<best[0]: best=(d,(i+t)/(len(pts)-1))
    return best
AH=[(0.10,-1.30),(0.55,-0.65),(0.82,0.15),(0.78,0.85)]
AHS=[(0.78,0.85),(0.62,1.55),(0.30,2.20)]
AHI=[(0.78,0.85),(0.20,1.10),(-0.45,1.20)]
HCR=[(-1.05,0.55),(-0.60,0.18),(-0.15,0.10)]
def ridge2(p,pts,w,h,ctr=(-0.30,-0.45)):
    """fold with a gentle outer slope and a steep wall toward the concha (like real cartilage), not a round sausage"""
    best=(9.0,0,None)
    for i in range(len(pts)-1):
        d,t=_dseg(p,pts[i],pts[i+1])
        if d<best[0]: best=(d,t,(pts[i][0]+t*(pts[i+1][0]-pts[i][0]),pts[i][1]+t*(pts[i+1][1]-pts[i][1])))
    d,t,c=best; dp=math.hypot(p[0]-ctr[0],p[1]-ctr[1]); dc=math.hypot(c[0]-ctr[0],c[1]-ctr[1])
    ww=w*1.7 if dp>dc else w*0.55
    return h*math.exp(-(d/ww)**2.4)
def ridge(p,pts,w,h):
    d,t=_dpoly(p,pts); return h*math.exp(-(d/w)**2)
def bowl(p,c,rx,rz,depth):
    d=math.sqrt(((p[0]-c[0])/rx)**2+((p[1]-c[1])/rz)**2); return -depth*sm(1.0-d) if d<1.0 else 0.0
def bump(p,c,rx,rz,h): return h*math.exp(-(((p[0]-c[0])/rx)**2+((p[1]-c[1])/rz)**2))
def ear_h(x,z):
    """height of the pinna relief toward the viewer (-y). x: front(-)..back(+), z: up"""
    xr=x*math.cos(0.22)+z*math.sin(0.22); zr=-x*math.sin(0.22)+z*math.cos(0.22); p=(xr,zr)
    rho=math.sqrt((xr/EA)**2+(zr/EB)**2)
    if rho>1.04: return None
    edge=sm((1.04-rho)/0.08)
    ang=math.atan2(zr,xr)                                             # front-lower = helix fades into the face
    hw=1.0-0.85*sm((-ang-1.2)/0.9)*sm((-xr)/0.6) if zr<0.6 else 1.0
    base=0.30+0.55*sm((xr+EA)/(2*EA))
    helix=0.50*hw*math.exp(-((rho-0.915)/(0.05 if rho>0.915 else 0.085))**2)          # rim: steep outside, rolls inward
    scapha=-0.34*math.exp(-((rho-0.79)/0.05)**2)*sm((zr+1.2)/0.8)                     # the groove just inside the rim
    darwin=0.08*math.exp(-(((xr-1.55)/0.18)**2+((zr-1.35)/0.22)**2))
    h=base+helix+scapha+darwin
    h+=max(ridge2(p,AH,0.30,0.30),ridge2(p,AHS,0.24,0.22),ridge2(p,AHI,0.18,0.20))
    h+=bowl(p,(0.20,1.45),0.36,0.34,0.25)                             # triangular fossa
    h+=ridge(p,HCR,0.20,0.12)                                         # helix crus
    h=h*edge
    h+=bowl(p,(-0.30,-0.45),0.80,0.95,1.15)+bowl(p,(-0.05,0.55),0.55,0.32,0.60)   # concha + cymba
    h+=bowl(p,(-0.62,-1.15),0.22,0.16,0.35)                           # intertragic notch
    h+=bowl(p,(-0.85,-0.45),0.26,0.30,1.4)                            # ear-canal opening
    h+=bump(p,(-1.35,-0.48),0.30,0.42,0.48)+bump(p,(0.15,-1.50),0.32,0.25,0.32)   # tragus, antitragus
    h+=bump(p,(0.10,-2.55),0.70,0.45,0.10)                            # lobe
    return h
def ear_base(x,z):
    """the ear's plate only: tilt away from the head, the deep bowls, no folds (folds are added as real tubes)"""
    xr=x*math.cos(0.22)+z*math.sin(0.22); zr=-x*math.sin(0.22)+z*math.cos(0.22); p=(xr,zr)
    rho=math.sqrt((xr/EA)**2+(zr/EB)**2)
    if rho>1.0: return None
    edge=sm((1.0-rho)/0.10)
    h=(0.30+0.55*sm((xr+EA)/(2*EA)))*edge
    h+=-0.16*math.exp(-((rho-0.80)/0.07)**2)*sm((zr+1.2)/0.8)
    h+=bowl(p,(0.20,1.45),0.42,0.40,0.16)
    h+=bowl(p,(-0.30,-0.55),0.85,0.90,1.05)+bowl(p,(-0.05,0.55),0.60,0.36,0.32)
    h+=bowl(p,(-0.85,-0.45),0.26,0.30,1.4)
    return h
def ear2(loc=(0,0,0),res=150):
    """sculpted ear: plate + helix rim + Y-shaped antihelix + tragus, antitragus, lobe, fused into one skin by voxel remesh"""
    a=0.22
    def W(xr,zr,d): return Vector((xr*math.cos(a)-zr*math.sin(a),-d,xr*math.sin(a)+zr*math.cos(a)))
    def hb(xr,zr):
        h=ear_base(xr*math.cos(a)-zr*math.sin(a),xr*math.sin(a)+zr*math.cos(a)); return 0.3 if h is None else max(h,-0.5)
    bm=bmesh.new(); G={}
    xs=[-2.0+4.0*i/res for i in range(res+1)]; zs=[-3.3+6.6*j/(res*1.6) for j in range(int(res*1.6)+1)]
    for i,x in enumerate(xs):
        for j,z in enumerate(zs):
            h=ear_base(x,z)
            if h is not None: G[(i,j)]=bm.verts.new((x,-max(h,-1.6),z))
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if all(k in G for k in q): bm.faces.new([G[k] for k in q])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    for f in bm.faces:
        if f.normal.y>0: f.normal_flip()
    plate=from_bm(bm,"earplate",[SKIN],True,0); so=plate.modifiers.new("t","SOLIDIFY"); so.thickness=0.35; so.offset=-1.0
    parts=[plate]
    # helix: starts as the crus inside the bowl, climbs out, runs round the top and back, thins toward the lobe
    hp_=[(-0.55,0.12),(-0.95,0.55),(-1.30,1.15)]+[(0.90*EA*math.cos(t),0.90*EB*math.sin(t)) for t in [math.radians(a_) for a_ in range(148,-62,-8)]]
    hpts=[W(x_,z_,hb(x_,z_)+0.02+0.06*min(1,k/3)) for k,(x_,z_) in enumerate(hp_)]
    nh=len(hpts); parts.append(sweep(catmull(hpts,4),0.25,0,24,False,"helix",(SKIN,None),rfun=lambda j_,k_:0.55+0.45*sm(j_/8.0)-0.35*sm((j_-(nh*4-14))/12.0)))
    # antihelix Y: body + upper and lower crura, lower and broader than the rim
    for pts_,r_,dd in (([(0.20,-1.55)]+AH,0.26,-0.06),(AHS,0.20,-0.05),(AHI,0.15,-0.04)):
        pp=[W(x_,z_,hb(x_,z_)+dd) for (x_,z_) in pts_]
        parts.append(sweep(catmull(pp,6),r_,0,24,False,"ah",(SKIN,None)))
    for (x_,z_,r_,sc,dd) in ((-1.35,-0.50,0.34,(0.75,0.55,1.15),-0.02),(0.20,-1.48,0.30,(1.15,0.6,0.85),-0.04),(0.05,-2.50,0.62,(1.15,0.40,0.85),-0.16)):
        parts.append(sph(W(x_,z_,hb(x_,z_)+dd),r_,SKIN,sc,32))       # tragus, antitragus, lobe
    bpy.ops.object.select_all(action='DESELECT')
    for o_ in parts: o_.select_set(True)
    bpy.context.view_layer.objects.active=plate
    for o_ in parts:
        bpy.context.view_layer.objects.active=o_
        for md in list(o_.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.context.view_layer.objects.active=plate; bpy.ops.object.join()
    rm=plate.modifiers.new("r","REMESH"); rm.mode='VOXEL'; rm.voxel_size=0.028
    bpy.ops.object.modifier_apply(modifier="r")
    smd=plate.modifiers.new("s","SMOOTH"); smd.factor=0.8; smd.iterations=22; bpy.ops.object.modifier_apply(modifier="s")
    plate.data.materials.clear(); plate.data.materials.append(earskin())
    for p_ in plate.data.polygons: p_.use_smooth=True
    sd=plate.modifiers.new("ss","SUBSURF"); sd.levels=1; sd.render_levels=1
    plate.name="ear"; plate.location=loc
    return plate
def ear(loc=(0,0,0),res=150):
    bm=bmesh.new(); G={}
    xs=[-2.3+4.6*i/res for i in range(res+1)]; zs=[-3.6+7.2*j/(res*1.6) for j in range(int(res*1.6)+1)]
    for i,x in enumerate(xs):
        for j,z in enumerate(zs):
            h=ear_h(x,z)
            if h is not None: G[(i,j)]=bm.verts.new((x,-max(h,-1.6),z))
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if all(k in G for k in q): bm.faces.new([G[k] for k in q])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    for f in bm.faces:
        if f.normal.y>0: f.normal_flip()
    o=from_bm(bm,"ear",[earskin()],True,1); o.location=loc
    sm_=o.modifiers.new("sm","SMOOTH"); sm_.factor=0.6; sm_.iterations=4      # melts the kinks where ridges meet (they showed as seams)
    s=o.modifiers.new("t","SOLIDIFY"); s.thickness=0.3; s.offset=1.0
    return o
def headmat():
    """skin with the hairline painted on the same mesh: a soft, uneven edge, never a stepped one"""
    m=skin("headskin"); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=[n for n in nt.nodes if n.bl_idname=="ShaderNodeTexCoord"][0]
    cr=[n for n in nt.nodes if n.bl_idname=="ShaderNodeValToRGB"][0]
    sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    f1=math_(nt,'ADD',math_(nt,'SUBTRACT',sx.outputs[2],vb=3.6),math_(nt,'MULTIPLY',sx.outputs[0],vb=0.25))
    f2=math_(nt,'SUBTRACT',math_(nt,'SUBTRACT',sx.outputs[0],vb=4.2),math_(nt,'MULTIPLY',math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',vb=-2.5,b=sx.outputs[2]),vb=0.0),vb=1.6))   # hair behind the ear, the neck below stays skin
    wn=N(nt,"ShaderNodeTexNoise",Scale=0.9,Detail=3.0); L(nt,tc.outputs["Object"],wn.inputs["Vector"])
    f=math_(nt,'ADD',math_(nt,'MAXIMUM',f1,f2),math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',wn.outputs["Fac"],vb=0.5),vb=1.2))
    mr=N(nt,"ShaderNodeMapRange"); mr.inputs[1].default_value=-0.12; mr.inputs[2].default_value=0.12; L(nt,f,mr.inputs[0])
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0.0,0.35,0.0); mp.inputs["Scale"].default_value=(60.0,60.0,4.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    hn=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=8.0); L(nt,mp.outputs[0],hn.inputs["Vector"])
    hc=ramp(nt,[(0.3,(0.045,0.028,0.017)),(0.75,(0.22,0.14,0.08))]); L(nt,hn.outputs["Fac"],hc.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix"); mx.data_type='RGBA'; L(nt,mr.outputs[0],mx.inputs[0]); L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,hc.outputs["Color"],mx.inputs[7]); L(nt,mx.outputs[2],b.inputs["Base Color"])
    L(nt,math_(nt,'ADD',math_(nt,'MULTIPLY',mr.outputs[0],vb=-0.05),vb=0.45),b.inputs["Roughness"])
    hb=N(nt,"ShaderNodeBump",Strength=0.6,Distance=0.05); L(nt,math_(nt,'MULTIPLY',hn.outputs["Fac"],mr.outputs[0]),hb.inputs["Height"]); L(nt,hb.outputs["Normal"],b.inputs["Normal"])
    L(nt,math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',vb=1.0,b=mr.outputs[0]),vb=0.35),b.inputs["Subsurface Weight"])
    return m
def earskin():
    """ear: thin cartilage glows red where light passes, redder rim and bowl, fine pores and a few vellus hairs' sheen"""
    m=skin("earskin",(0.84,0.48,0.37),0.65,70.0,0.36); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Subsurface Scale"].default_value=0.35; b.inputs["Subsurface Radius"].default_value=(1.0,0.3,0.15)
    cr=[n for n in nt.nodes if n.bl_idname=="ShaderNodeValToRGB"][0].color_ramp
    cr.elements[0].color=(0.78,0.34,0.27,1); cr.elements[1].color=(0.86,0.52,0.40,1)
    try: b.inputs["Sheen Weight"].default_value=0.25; b.inputs["Sheen Roughness"].default_value=0.4
    except Exception: pass
    crn=[n for n in nt.nodes if n.bl_idname=="ShaderNodeValToRGB"][0]
    geo=N(nt,"ShaderNodeNewGeometry"); pr=ramp(nt,[(0.44,(0.62,0.30,0.26)),(0.5,(1,1,1)),(0.56,(1.08,1.04,1.0))]); L(nt,geo.outputs["Pointiness"],pr.inputs["Fac"])
    ao=N(nt,"ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=0.6; ar=ramp(nt,[(0.0,(0.45,0.22,0.20)),(1.0,(1,1,1))]); L(nt,ao.outputs["AO"],ar.inputs["Fac"])
    m1=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); m1.inputs["Factor"].default_value=1.0; L(nt,crn.outputs["Color"],m1.inputs["A"]); L(nt,pr.outputs["Color"],m1.inputs["B"])
    m2=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); m2.inputs["Factor"].default_value=0.8; L(nt,m1.outputs[2],m2.inputs["A"]); L(nt,ar.outputs["Color"],m2.inputs["B"]); L(nt,m2.outputs[2],b.inputs["Base Color"])
    return m
def ear_hairs(n=160,seed=6):
    """fine pale vellus hairs on the lobe, rim and in front of the ear, and a few darker ones on the tragus"""
    rr=random.Random(seed); VH=simple("vh",(0.75,0.60,0.48),0.5,0.0,coat=0.2); TH=simple("th",(0.32,0.22,0.14),0.5,0.0,coat=0.2)
    for i in range(n):
        x=rr.uniform(-2.3,2.0); z=rr.uniform(-3.4,3.2); h=ear_h(x,z)
        if h is None or h<0.2: continue
        y=-h
        base=Vector((x,y,z)); d=Vector((rr.uniform(-0.6,0.6),-0.35,rr.uniform(-1.0,-0.2))).normalized()
        sweep([base+Vector((0,0.01,0)),base+d*0.06+Vector((0,0,-0.02)),base+d*0.11+Vector((0.01,0,-0.05))],0.0035,0,4,False,"vh",(VH,None))
    for i in range(6):
        c=Vector((-1.35*math.cos(0.22)+0.48*math.sin(0.22)*0,0,-0.48))
        x=-1.27+rr.uniform(-0.15,0.15); z=-0.42+rr.uniform(-0.2,0.2); h=ear_h(x,z) or 0.4; base=Vector((x,-h,z))
        d=Vector((0.5,-0.6,rr.uniform(-0.2,0.4))).normalized()
        sweep([base,base+d*0.07,base+d*0.13+Vector((0.03,0,-0.02))],0.0025,0,4,False,"th",(TH,None))
def terry(name="towel",col=(0.68,0.80,0.90)):
    """towel: dense terry loops (voronoi bumps), soft sheen, slightly uneven colour"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=55.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.0,tuple(c*0.55 for c in col)),(0.6,col)]); L(nt,v.outputs["Distance"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.95; b.inputs["Sheen Weight"].default_value=1.0; b.inputs["Sheen Tint"].default_value=(1,1,1,1)
    h=math_(nt,'ADD',v.outputs["Distance"],math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.5))
    bm=N(nt,"ShaderNodeBump",Strength=1.0,Distance=0.06); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def dropper(tip,squeeze=0.0):
    """glass dropper pointing down at 'tip', rubber bulb on top"""
    tip=Vector(tip); up=Vector((0.10,-0.25,1.0)).normalized()
    sweep([tip+up*0.05,tip+up*0.6,tip+up*2.4],0.17,0.12,32,False,"pip",(GLASS,None),rfun=lambda j,k:(0.55 if j==0 else 1.0))
    sweep([tip+up*0.35,tip+up*1.5],0.10,0,24,False,"oilin",(OIL,None))
    sph(tip+up*3.0,0.42,RUBBER,(1.0-0.25*squeeze,1.0-0.25*squeeze,1.25+0.2*squeeze),32)
    sweep([tip+up*2.4,tip+up*2.6],0.32,0,32,False,"collar",(RUBBER,None))
def drop(p,r=0.09,stretch=1.6,m=None):
    o=sph(p,r,m or OIL,(1.0,1.0,stretch),24); return o
def hand(origin,ang=0.0):
    """right hand seen from the back, pressing flat: palm, four fingers in three segments with real knuckle bumps, thumb; fused into one skin"""
    O=Vector(origin); ca,sa=math.cos(ang),math.sin(ang)
    def P(x,y,z): return O+Vector((x*ca-z*sa,y,x*sa+z*ca))
    parts=[]
    HS=skin("handsk",(0.80,0.52,0.40),0.40,55.0,0.45); HS.node_tree.nodes["Bump"].inputs["Strength"].default_value=0.12
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=1.0)
    for v in bm.verts:
        q=v.co.copy(); sg=lambda a_,e_: math.copysign(abs(a_)**e_,a_)
        v.co=Vector((sg(q.x,0.6)*3.7*(1+0.09*q.z),q.y*0.95*(1.0-0.30*max(0,q.y)),sg(q.z,0.75)*4.3))
    pa=from_bm(bm,"palm",[HS],True,0); pa.location=P(0,0,0); pa.rotation_euler=(0,-ang,0); parts.append(pa)
    fx=[-2.55,-0.85,0.85,2.45]; fl=[(2.6,2.0,1.6),(2.9,2.2,1.7),(2.8,2.1,1.65),(2.2,1.6,1.4)]; fr=[0.92,0.98,0.94,0.82]
    tips=[]
    for k in range(4):
        x0=fx[k]; z=4.0; r=fr[k]; pts=[P(x0,-0.15,z)]; y=-0.15; cz=z
        for sgi,ln in enumerate(fl[k]):
            y+=0.28*(sgi+1)*0.45; cz+=ln; pts.append(P(x0+0.10*k-0.15,y,cz))
        parts.append(sweep(catmull(pts,6),r,0,32,False,"fng",(HS,None),rfun=lambda j_,k_:1.0-0.28*j_/18))
        for kk in range(1,3): parts.append(sph(pts[kk]+Vector((0,-0.55*r,0)),r*0.62,HS,(1.15,0.7,0.9),24))      # knuckle bumps at the finger joints
        parts.append(sph(P(x0,-0.85,3.8),r*0.75,HS,(1.0,0.75,0.95),24))                                       # the big knuckles where finger meets hand
        parts.append(sph(pts[-1],r*0.72,HS,(1,1,1),24)); tips.append((pts[-1],pts[-2],r*0.72))
    th=[P(-3.4,-0.2,-1.6),P(-5.0,-0.3,0.2),P(-5.9,0.1,2.0),P(-6.3,0.4,3.4)]
    parts.append(sweep(catmull(th,6),1.15,0,32,False,"thumb",(HS,None),rfun=lambda j_,k_:1.0-0.35*j_/18)); parts.append(sph(th[-1],0.78,HS,(1,1,1),24))
    tips.append((th[-1],th[-2],0.78))
    wr=[P(0.2,0.0,-2.8),P(0.5,0.1,-7.5),P(0.9,0.2,-14.0)]
    for kz in range(10):
        zz=-3.0-1.25*kz; parts.append(sph(P(0.25+0.05*kz,0.05,zz),1.0,HS,(2.40+0.05*kz,0.95+0.05*kz,2.6),32))   # flat wrist widening into the forearm
    for o_ in parts:
        bpy.context.view_layer.objects.active=o_
        for md in list(o_.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.select_all(action='DESELECT')
    for o_ in parts: o_.select_set(True)
    bpy.context.view_layer.objects.active=pa; bpy.ops.object.join()
    rm=pa.modifiers.new("r","REMESH"); rm.mode='VOXEL'; rm.voxel_size=0.07; bpy.ops.object.modifier_apply(modifier="r")
    smd=pa.modifiers.new("s","SMOOTH"); smd.factor=0.8; smd.iterations=14; bpy.ops.object.modifier_apply(modifier="s")
    for p_ in pa.data.polygons: p_.use_smooth=True
    sd=pa.modifiers.new("ss","SUBSURF"); sd.levels=1; sd.render_levels=1
    NAIL=simple("nail2",(0.90,0.68,0.62),0.18,0.05,200.0,coat=0.6)
    for (tp,pv,r) in tips:                                             # nails on the back of each fingertip, facing us
        d=(tp-pv).normalized(); nl=sph(tp-d*r*0.35+Vector((0,-r*0.80,0)),r*0.78,NAIL,(0.95,0.22,1.25),32); nl.rotation_euler=(0,-ang,0)
    return pa
def head_side():
    """side of the head behind the ear: skin plane bulging gently, hair at the top/back"""
    bm=bmesh.new(); G={}; n=200
    for i in range(n+1):
        for j in range(n+1):
            x=-45+90*i/n; z=-45+90*j/n
            y=0.02*(x*x+z*z)*0.35+0.15
            G[(i,j)]=bm.verts.new((x,y,z))
    for i in range(n):
        for j in range(n): bm.faces.new((G[(i,j)],G[(i,j+1)],G[(i+1,j+1)],G[(i+1,j)]))
    o=from_bm(bm,"head",[headmat()],True,1)
    return o

# ============================ the cut-away ear canal ============================
CAN=catmull([(-0.6,0,0.02),(0.0,0,0.0),(0.6,0,0.14),(1.3,0,0.06),(1.9,0,-0.08),(2.5,0,-0.02)],10)
CR=0.33
DRX=2.5
def canal_block(cut_drum=True):
    """tissue block cut at y=0: cartilage outer third, bone inner part, skin lining, fat, middle ear cavity, a snail-shell cochlea"""
    objs=[]
    def block(name,x0,x1,m):
        bpy.ops.mesh.primitive_cube_add(location=((x0+x1)/2,1.5,0)); o=bpy.context.object; o.name=name; o.scale=((x1-x0)/2,1.5,7.0); bpy.ops.object.transform_apply(scale=True)
        o.data.materials.append(m); return o
    outer=block("cartb",-0.5,0.85,CART); inner=block("boneb",0.85,9.0,BONE)
    hole=sweep(CAN+[Vector((2.7,0,-0.02))],CR+0.06,0,48,False,"canhole",(FLESH,None))
    bpy.ops.mesh.primitive_uv_sphere_add(location=(2.95,0,0.05),radius=1.0); cav=bpy.context.object; cav.scale=(0.45,0.55,0.85)
    for b_ in (outer,inner):
        for cutter in (hole,cav):
            md=b_.modifiers.new("d","BOOLEAN"); md.operation='DIFFERENCE'; md.object=cutter; md.solver='EXACT'
            bpy.context.view_layer.objects.active=b_; bpy.ops.object.modifier_apply(modifier="d")
        for p in b_.data.polygons: p.use_smooth=False
        objs.append(b_)
    bpy.data.objects.remove(hole); bpy.data.objects.remove(cav)
    # fat + skin layer on the outer face (the head's surface around the opening)
    fat=block("fatb",-0.75,-0.5,FAT); sk=block("skinb",-0.85,-0.75,SKIN)
    for b_ in (fat,sk):
        hc=sweep([Vector((-1.2,0,0.02)),Vector((-0.3,0,0.02))],CR+0.06,0,48,False,"h2",(FLESH,None))
        md=b_.modifiers.new("d","BOOLEAN"); md.operation='DIFFERENCE'; md.object=hc; md.solver='EXACT'
        bpy.context.view_layer.objects.active=b_; bpy.ops.object.modifier_apply(modifier="d"); bpy.data.objects.remove(hc); objs.append(b_)
    # the outer ear funnel (concha + tragus) flaring out of the opening, cut in half like the rest
    bm=bmesh.new(); seg=56; prof=[]
    for k in range(19):
        t_=k/18.0; x=-0.84-1.9*t_; r=CR+0.06+2.0*t_**1.7; prof.append((x,r))
    for k in range(1,9): prof.append((-2.74-0.05*k,2.36+0.7*k))                        # the flat plate of the outer ear running out of frame
    rings=[]
    for (x,r) in prof:
        rings.append(([bm.verts.new((x,r*math.cos(2*math.pi*q/seg),0.02+r*math.sin(2*math.pi*q/seg))) for q in range(seg)],
                      [bm.verts.new((x+0.10,(r+0.24)*math.cos(2*math.pi*q/seg),0.02+(r+0.24)*math.sin(2*math.pi*q/seg))) for q in range(seg)]))
    for a in range(len(rings)-1):
        for q in range(seg):
            q2=(q+1)%seg
            bm.faces.new((rings[a][0][q],rings[a][0][q2],rings[a+1][0][q2],rings[a+1][0][q]))
            bm.faces.new((rings[a][1][q],rings[a+1][1][q],rings[a+1][1][q2],rings[a][1][q2]))
    for q in range(seg):
        q2=(q+1)%seg; bm.faces.new((rings[-1][0][q],rings[-1][1][q],rings[-1][1][q2],rings[-1][0][q2]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); cutbm(bm,True,1,"funnel"); objs.append(from_bm(bm,"funnel",[SKIN,CART],True,1))
    # vessels and a nerve running through the section (their cut ends show on the face)
    VEIN=simple("vein",(0.12,0.10,0.45),0.3,0.1,coat=0.6); ART=simple("art",(0.62,0.03,0.03),0.3,0.1,coat=0.6); NRV=simple("nrv",(0.95,0.80,0.25),0.4,0.2,coat=0.4)
    for nm,m_,off,r_ in (("art",ART,0.80,0.045),("vein",VEIN,-0.85,0.05),("nrv",NRV,1.25,0.035)):
        pts=[Vector((x_, 0.0, off+0.15*math.sin(x_*1.3+off))) for x_ in [ -0.4+0.25*i for i in range(26)]]
        objs.append(sweep(pts,r_,0,16,True,nm,(m_,m_)))
    # skin lining (half tube, back half only)
    lin=sweep(CAN,CR+0.06,CR,48,True,"lining",(LINING,FLESH)); objs.append(lin)
    # the cavity wall (dark red mucosa) + ossicles
    MUC=tissue("muc",(0.45,0.08,0.07),50.0,0.3,0.6)
    bpy.ops.mesh.primitive_uv_sphere_add(location=(2.95,0.02,0.05),radius=1.0,segments=48,ring_count=24); cw=bpy.context.object; cw.scale=(0.44,0.54,0.84)
    bm=bmesh.new(); bm.from_mesh(cw.data); bmesh.ops.transform(bm,matrix=Matrix.Diagonal((0.44,0.54,0.84,1)),verts=bm.verts[:])
    bmesh.ops.translate(bm,vec=Vector((2.95,0.02,0.05)),verts=bm.verts[:]); bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); cutbm(bm,True,0,"cav")
    bpy.data.objects.remove(cw); objs.append(from_bm(bm,"cavw",[MUC],True,0))
    OSS=simple("oss",(0.92,0.86,0.72),0.4,0.3,80.0,coat=0.3)
    objs.append(sweep(catmull([(DRX+0.12,0.05,-0.15),(DRX+0.2,0.05,0.25),(DRX+0.32,0.05,0.48)],6),0.05,0,16,False,"malleus",(OSS,None)))
    objs.append(sph((DRX+0.36,0.06,0.55),0.11,OSS,(1,1,1.2)))
    objs.append(sweep(catmull([(DRX+0.44,0.06,0.5),(DRX+0.56,0.06,0.25),(DRX+0.62,0.06,0.1)],6),0.04,0,16,False,"incus",(OSS,None)))
    # cochlea: a snail shell beyond
    COC=tissue("coc",(0.80,0.62,0.55),60.0,0.35,0.5,0.2)
    pts=[Vector((3.9+0.5*math.exp(-0.18*a)*math.cos(a),0.12,-0.3+0.5*math.exp(-0.18*a)*math.sin(a))) for a in [i*0.2 for i in range(60)]]
    objs.append(sweep(pts,0.12,0,20,True,"coch",(COC,COC),rfun=lambda j,k:1.0-0.6*j/60))
    return objs
def drum(open_=0.0,vib=0.0,full=False):
    """eardrum: a thin cone across the canal end, tilted; open_ tears a hole; vib = small in/out motion"""
    c=Vector((DRX,0,-0.02)); nrm=Vector((-0.75,0,0.45)).normalized()
    bm=bmesh.new(); rings=12; seg=64; V=[]
    up=Vector((0,1,0)); a1=nrm.cross(up).normalized(); a2=nrm.cross(a1).normalized()
    for i in range(rings+1):
        r=(CR+0.05)*i/rings; row=[]
        for k in range(seg):
            ang=2*math.pi*k/seg; jag=1.0
            depth=0.10*(1-(i/rings))**1.5+vib*0.05*math.sin(math.pi*i/rings)
            row.append(bm.verts.new(c+(a1*math.cos(ang)+a2*math.sin(ang))*r*1.25+nrm*(-depth)))
        V.append(row)
    hr=open_*0.65
    for i in range(rings):
        for k in range(seg):
            k2=(k+1)%seg; rr=(i+0.5)/rings
            ang=2*math.pi*(k+0.5)/seg; jag=0.75+0.25*noise.noise(Vector((math.cos(ang)*3,math.sin(ang)*3,0.5)))
            if rr<hr*jag: continue
            bm.faces.new((V[i][k],V[i][k2],V[i+1][k2],V[i+1][k]))
    o=from_bm(bm,"drum",[DRUM],True,0)
    s=o.modifiers.new("t","SOLIDIFY"); s.thickness=0.02
    if not full:
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="t")
        bm=bmesh.new(); bm.from_mesh(o.data); cutbm(bm,True,0,"drum"); bm.to_mesh(o.data); bm.free()
    return o
def wax_blob(p,r,sc=(1,1,1),m=None,half=True,seed=0):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=1.0)
    for v in bm.verts:
        q=v.co.copy(); v.co=Vector((q.x*sc[0],q.y*sc[1],q.z*sc[2]))*r*(1+0.18*noise.noise(q*2.0+Vector((seed,0,0))))+Vector(p)
    if half: cutbm(bm,True,1,"wax")
    return from_bm(bm,"wax",[m or WAX,FLESH if False else (m or WAX)],True,1)
def wax_lining(amount=1.0,seed=3,m=None):
    """flakes of wax stuck to the canal wall in the outer (cartilage) part, back half only"""
    rr=random.Random(seed); out=[]
    for i in range(int(9*amount)):
        s=rr.uniform(0.04,0.55); p,t=along(CAN,s)
        ang=rr.uniform(math.radians(40),math.radians(320)); off=Vector((0,math.sin(ang)*0.0+max(0.02,abs(math.sin(ang))),math.cos(ang)))
        off=Vector((0,abs(math.sin(ang)),math.cos(ang))).normalized()
        out.append(wax_blob(p+off*(CR-0.02),rr.uniform(0.05,0.09)*(0.8+0.5*amount),(1.6,0.55,1.0),m,True,rr.random()*9))
    return out
def hairs(n=40,seed=2):
    rr=random.Random(seed)
    for i in range(n):
        s=rr.uniform(0.0,0.30); p,t=along(CAN,s); ang=rr.uniform(0.3,2.8)
        off=Vector((0,math.sin(ang),math.cos(ang))); base=p+off*(CR+0.01); tipp=base-off*rr.uniform(0.12,0.22)+t*rr.uniform(0.02,0.08)
        sweep([base,(base+tipp)/2+t*0.02,tipp],0.006,0,6,False,"hr",(HAIR,None),True)
def germ(p,rot,kind=0,s=1.0):
    if kind==0:
        o=sweep([Vector(p)-Vector(rot)*0.06*s,Vector(p)+Vector(rot)*0.06*s],0.035*s,0,16,False,"germ",(GERM,None))
        for k in range(6):
            a=k*1.05; q=Vector(p)+Vector((0,0.03*math.cos(a),0.03*math.sin(a)))*s
            sweep([q,q+Vector((0,0.05*math.cos(a),0.05*math.sin(a)))*s],0.004*s,0,5,False,"cil",(GERM,None))
    elif kind==1:
        sph(p,0.05*s,VIR,(1,1,1),16)
        for k in range(10):
            d=Vector((math.sin(k*2.4),math.cos(k*1.7),math.sin(k*0.9))).normalized(); sph(Vector(p)+d*0.06*s,0.012*s,VIR,(1,1,1),8)
    else:
        o=sph(p,0.035*s,DUST,(1.3,0.8,1.0),8); o.rotation_euler=(k_:=R.random()*3,R.random()*3,R.random()*3)

# ============================ SCENES ============================
backdrop()
C=None; FST=float(os.environ.get("FST","2.0")); ROLL=float(os.environ.get("ROLL","-20"))
def frm(t0,t1,d0,d1,u,dirv):
    t=Vector(t0).lerp(Vector(t1),u); d=d0+(d1-d0)*u; return t+Vector(dirv).normalized()*d,t
CANOPEN=Vector((-0.72*math.cos(0.22)-(-0.62)*math.sin(0.22)*0,0,-0.62))   # placeholder, recomputed below
def canal_open_outer():
    # the hole centre in ear_h is given in the rotated frame (xr,zr)=(-0.72,-0.62): rotate back
    xr,zr=-0.85,-0.45; a=0.22
    return Vector((xr*math.cos(a)-zr*math.sin(a),-0.1,xr*math.sin(a)+zr*math.cos(a)))
if SC in (1,10,11,12):  # outside: the side of the head and the ear
    head_side(); E=(ear2() if os.environ.get('EAR','2')=='2' else ear(res=200)); hp=canal_open_outer(); ear_hairs()
    sph(hp+Vector((0.0,0.55,0.0)),0.42,simple("canal",(0.12,0.03,0.02),0.5,0.3,60.0),(1.0,1.6,1.0),32)   # the dark canal going in
    if SC in (11,12):                                                  # wet skin after the shower
        for mn in ("earskin","headskin"):
            bb=bpy.data.materials[mn].node_tree.nodes["Principled BSDF"]; bb.inputs["Coat Weight"].default_value=0.55; bb.inputs["Coat Roughness"].default_value=0.12
    if SC==1:
        # the swab darts in fast, then scrubs hard and twists; two angles: a fast push-in and orbit, then a hard cut to a macro close-up
        u=sm(T/0.40); d=Vector((-0.22,1.0,0.12)).normalized(); rub=0.20*math.sin(T*34.0)*sm((T-0.36)/0.10)
        wob=Vector((0.10*math.sin(T*21.0),0,0.08*math.cos(T*17.0)))*sm((T-0.36)/0.10)
        tip=hp+Vector((0,-0.05,0))-d*(3.2*(1-u))+d*(0.45*u+rub)+wob
        swab(tip,d,spin=T*40.0)
        if T<0.52:
            v=sm(T/0.52); a=math.radians(-38+30*v)
            dv=(math.sin(a)*1.0,-math.cos(a)*1.0,0.30-0.18*v)
            p_,tg=frm((0.0,-0.3,0.2),(hp.x*0.7,-0.3,hp.z*0.8),15.0,8.0,v,dv); C=(tuple(p_),tuple(tg),42)
        else:
            v=sm((T-0.52)/0.48); a=math.radians(-34+16*v)
            dv=(math.sin(a)*1.0,-math.cos(a)*1.0,0.22+0.10*v)
            p_,tg=frm((hp.x+0.1,hp.y-0.3,hp.z+0.1),(hp.x,hp.y-0.3,hp.z),6.4,5.0,v,dv); C=(tuple(p_),tuple(tg),45); FST=max(FST,4.5)
    elif SC==10:   # "a few drops of mineral oil": dropper squeezes, drops fall into the canal opening, a little pool shines
        tp=hp+Vector((0.30,-1.05,2.1)); sq=0.5+0.5*math.sin(T*9.0)
        dropper(tp,sq)
        for k in range(3):
            f=(T*1.8+k/3.0)%1.0; q=tp.lerp(hp+Vector((0.05,-0.25,0.05)),f*f)
            drop(q,0.085,1.0+1.2*f)
        sph(hp+Vector((0.0,-0.18,0.0)),0.28,OIL,(1.0,0.25,0.8),32)      # the oil pooled in the opening
        p_,tg=frm((hp.x+0.3,-0.6,hp.z+1.6),(hp.x+0.1,-0.6,hp.z+1.3),12.0,10.0,sm(T),(-0.30,-1.0,0.25)); C=(tuple(p_),tuple(tg),45)
    elif SC==11:   # "rinse in the shower with warm water": streams pour over the ear, a soft wax crumb slides out
        rr=random.Random(4)
        for k in range(70):                                               # falling water: chains of stretched clear drops
            x0=rr.uniform(-2.6,2.8); y0=rr.uniform(-2.4,-1.0); ph=rr.random(); spd=rr.uniform(0.9,1.3); r0=rr.uniform(0.025,0.05)
            for m_ in range(rr.randint(2,5)):
                f=(T*2.2*spd+ph+m_*0.035)%1.0; z=hp.z+5.0-9.5*f
                sph(Vector((x0+0.01*m_,y0,z)),r0*rr.uniform(0.7,1.1),WATER,(1.0,1.0,rr.uniform(2.5,5.0)),16)
        for k in range(70):                                               # beads sitting on the wet ear
            x=rr.uniform(-2.0,1.9); z=rr.uniform(-3.2,3.0); h=ear_h(x,z)
            if h is None or h<0.1: continue
            sph(Vector((x,-h-0.03,z)),rr.uniform(0.03,0.08),WATER,(1,0.55,1.15),16)
        light('AREA',(hp.x-3.0,-6.0,hp.z+6.0),60.0,(1.0,0.97,0.92),3.0)   # a bright window light so the water catches highlights
        cu=sm((T-0.2)/0.7); wax_blob(hp+Vector((0.1*cu,-0.35-0.9*cu,-0.6*cu)),0.16,(1.3,1.0,0.9),WAX,False,4)
        p_,tg=frm((hp.x+0.6,-0.6,hp.z+0.8),(hp.x+0.4,-0.6,hp.z+0.6),11.0,9.0,sm(T),(-0.35,-1.0,0.30)); C=(tuple(p_),tuple(tg),42)
    elif SC==12:   # "and wipe the outside with a towel": a hand presses an open towel to the ear and wipes across
        TW=terry(); sx=-9.0+12.0*sm(T); bob=0.25*math.sin(T*14)
        bm=bmesh.new(); G={}; nu,nv=46,56
        for i in range(nu+1):
            for j in range(nv+1):
                u_=i/nu; v_=j/nv; x=sx-4.6+9.2*u_; z=hp.z-9.0+13.5*v_
                under=math.exp(-(((x-sx)/4.2)**2+((z-hp.z-0.8)/5.2)**2))          # pressed against the ear under the palm
                y=-1.25-0.9*under-1.6*(1-under)*sm((hp.z-1.5-z)/6.0)+0.18*math.sin(x*1.3+z*0.6)+0.10*math.sin(z*2.2)
                G[(i,j)]=bm.verts.new((x,y,z))
        for i in range(nu):
            for j in range(nv): bm.faces.new((G[(i,j)],G[(i+1,j)],G[(i+1,j+1)],G[(i,j+1)]))
        o=from_bm(bm,"towel",[TW],True,1); sl=o.modifiers.new("t","SOLIDIFY"); sl.thickness=0.35
        ST=terry("stripe",(0.92,0.92,0.90))
        for zz in (-7.6,-7.1):
            sweep([Vector((sx-4.6+9.2*k/24,-1.25-1.6*sm((hp.z-1.5-(hp.z+zz))/6.0)+0.18*math.sin((sx-4.6+9.2*k/24)*1.3+(hp.z+zz)*0.6)-0.2,hp.z+zz)) for k in range(25)],0.10,0,10,False,"strp",(ST,None))
        hand((sx+0.4,-3.5+bob*0.2,hp.z-0.6),-0.15)
        TEE=simple("tee",(0.05,0.09,0.18),0.85,0.5,25.0)
        sweep([Vector((sx+0.95,-3.3,hp.z-8.5)),Vector((sx+1.4,-3.2,hp.z-16.0))],3.45,0,40,False,"sleeve",(TEE,None))
        p_,tg=frm((0.5,-0.8,0.5),(0.5,-0.8,0.7),33.0,31.0,sm(T),(-0.20,-1.0,0.10)); C=(tuple(p_),tuple(tg),42)
    studio(C[1],8.0)
else:                  # the cut-away canal
    canal_block(); hairs()
    VC=(0.12,-1.0,0.32)
    if SC==2:      # line 2: the swab pushes the wax in (quick preview)
        wl=wax_lining(0.8); push=sm((T-0.15)/0.7)
        x=-0.9+2.0*push; wax_blob(Vector((x+0.35,0,0.02)),0.26,(1.3,1.0,1.0),WAX,True,1)
        tip=Vector((x,0,0.02)); swab(tip,(1,0,0),T*10)
        p_,tg=frm((-0.2,0,0.1),(0.8,0,0.05),6.0,4.2,sm(T),VC); C=(tuple(p_),tuple(tg),40)
        drum()
    elif SC==3:    # line 3: "this is the earwax" - glide along the canal, wax glows once
        wax_lining(1.0,3,WAXH); drum(vib=math.sin(T*40)*0.4)
        p_,tg=frm((1.0,0,0.2),(0.6,0,0.05),8.5,5.5,sm(T),VC); C=(tuple(p_),tuple(tg),40); ROLL=-32.0
    elif SC==4:    # line 4: germs, viruses and dust fly in and stick
        wax_lining(1.0); drum()
        rr=random.Random(11)
        for i in range(22):
            k=i%3; s0=rr.uniform(0.0,0.45); start=Vector((-2.2-rr.uniform(0,1.4),rr.uniform(-0.6,0.2),rr.uniform(-0.6,0.6)))
            p,t=along(CAN,s0); end=p+Vector((0,0.18,rr.uniform(-0.2,0.2)))
            u=sm((T-rr.uniform(0,0.4))/0.45); germ(start.lerp(end,u),(1,0,0.2),k,1.0)
        if T<0.5: p_,tg=frm((-0.9,0,0.0),(0.0,0,0.05),5.6,3.4,sm(T/0.5),VC); C=(tuple(p_),tuple(tg),42)
        else:      # a cut to a low close angle near the drum, where the germs get stuck
            p_,tg=frm((0.9,0,-0.05),(0.4,0,0.0),3.2,2.6,sm((T-0.5)/0.5),(-0.25,-1.0,-0.15)); C=(tuple(p_),tuple(tg),38)
    elif SC==5:    # line 5: too much wax builds up
        wax_lining(0.6+1.4*sm(T/0.8)); drum()
        p_,tg=frm((0.4,0,0.05),(0.3,0,0.05),4.6,3.8,sm(T),VC); C=(tuple(p_),tuple(tg),42)
    elif SC==6:    # line 6: the swab packs it deeper
        push=sm((T-0.1)/0.75); x=-0.9+2.6*push
        wax_blob(Vector((x+0.45+0.2*push,0,0.0)),0.30,(1.3-0.4*push,1.0,1.0),WAX,True,2)
        swab(Vector((x,0,0.02)),(1,0,0),T*12); drum()
        p_,tg=frm((0.0,0,0.05),(1.4,0,0.0),5.0,4.0,sm(T),VC); C=(tuple(p_),tuple(tg),42)
    elif SC==7:    # line 7: sound rings arrive and stop at the plug; the drum stays still
        wax_blob(Vector((2.15,0,-0.05)),0.31,(0.9,1.0,1.0),WAX,True,2); drum()
        for k in range(4):
            f=(T*1.6+k/4)%1.0; s=0.05+0.75*f
            if s<0.80:
                p,t=along(CAN,s); ring_at(p,t,CR*0.85,0.014)
        p_,tg=frm((1.2,0,0.0),(2.1,0,-0.02),4.4,3.2,sm(T),VC); C=(tuple(p_),tuple(tg),42)
    elif SC==9:    # line 9: "the ear cleans itself when you chew": the jaw joint pumps, wax flakes walk out of the canal
        chew=0.5-0.5*math.cos(T*2*math.pi*4); step=(math.floor(T*4)+sm((T*4)%1.0))/4.0
        gx,gz=-0.18*chew,-0.22*chew                                      # the joint glides forward and down as the mouth opens
        # the lower jaw seen from the side: round head in its socket, neck, the notch and the pointed coronoid tip, the wide branch below
        arc=[(0.50*math.cos(t),0.32*math.sin(t)) for t in [math.radians(a_) for a_ in range(-15,196,15)]]
        outline=arc+[(-0.30,-0.40),(-0.32,-1.4),(-0.38,-3.0),(-0.45,-6.0),(2.70,-6.0),(2.35,-3.0),(2.10,-1.6),(2.00,-0.95),(1.88,-0.62),
                     (1.70,-0.85),(1.45,-1.25),(1.05,-1.45),(0.65,-1.25),(0.42,-0.75),(0.36,-0.40)]
        def inside(px,pz):
            c=False; n_=len(outline)
            for k in range(n_):
                x1,z1=outline[k]; x2,z2=outline[k-1]
                if (z1>pz)!=(z2>pz) and px<(x2-x1)*(pz-z1)/(z2-z1)+x1: c=not c
            return c
        ox,oz=0.35+gx,-1.05+gz; st_=0.03
        def edged(px,pz):
            return min(_dseg((px,pz),outline[k-1],outline[k])[0] for k in range(len(outline)))
        def grid(mat,yy,inset):
            bm=bmesh.new(); G={}
            xs_=[-0.6+st_*i_ for i_ in range(int(3.5/st_))]; zs_=[-6.1+st_*j_ for j_ in range(int(6.5/st_))]
            for i_,x_ in enumerate(xs_):
                for j_,z_ in enumerate(zs_):
                    if inside(x_,z_) and (inset<=0 or edged(x_,z_)>inset): G[(i_,j_)]=bm.verts.new((ox+x_,yy,oz+z_))
            for (i_,j_) in list(G.keys()):
                q=[(i_,j_),(i_+1,j_),(i_+1,j_+1),(i_,j_+1)]
                if all(k in G for k in q): bm.faces.new([G[k] for k in q])
            for f in bm.faces:
                if f.normal.y>0: f.normal_flip()
            return from_bm(bm,"jawf",[mat],False,0)
        grid(JAW,-0.006,0.0); grid(SPONGE,-0.008,0.13)                     # white cortical rim, spongy marrow inside
        sweep([Vector((ox+x_,0.02,oz+z_)) for (x_,z_) in outline+[outline[0]]],0.06,0,12,False,"jawrim",(FLESH,None))
        # the socket in the skull above it, and the soft disc between them
        sweep([Vector((0.35+0.70*math.cos(a),-0.008,-1.02+0.50*math.sin(a))) for a in [math.pi*(0.02+0.96*k/18) for k in range(19)]],0.06,0,12,False,"fossa",(simple("fos",(0.50,0.26,0.20),0.5,0.3,60.0),None))
        sph(Vector((0.35+gx*0.5,-0.009,-0.62+gz*0.4)),0.55,simple("disc",(0.66,0.22,0.17),0.35,0.3,80.0,coat=0.4),(1.15,0.02,0.18),32)
        rr=random.Random(9)
        for k in range(9):
            s0=rr.uniform(0.12,0.62); sk=max(0.0,s0-0.30*step); pp,tt=along(CAN,sk)
            ang=rr.uniform(math.radians(50),math.radians(310)); off=Vector((0,abs(math.sin(ang)),math.cos(ang))).normalized()
            wax_blob(pp+off*(CR-0.02),rr.uniform(0.06,0.10),(1.6,0.55,1.0),WAX,True,rr.random()*9)
        drum()
        p_,tg=frm((0.3,0,-0.9),(0.2,0,-0.8),7.4,6.4,sm(T),VC); C=(tuple(p_),tuple(tg),40)
    elif SC==8:    # line 8: the swab tip tears the eardrum (close)
        hit=sm((T-0.25)/0.25); op=sm((T-0.42)/0.25)
        drum(open_=op,full=True)
        tip=Vector((DRX-1.6+1.55*hit,0,-0.02)); swab(tip,(1,0,0),T*8)
        REDF.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=3.0*max(0.0,1-abs(T-0.5)/0.12)
        p_,tg=frm((DRX-0.15,0,0.0),(DRX-0.02,0,-0.02),2.4,1.7,sm(T),(-0.30,-1.0,0.30)); C=(tuple(p_),tuple(tg),38); ROLL=0.0
    if SC==8:
        light('POINT',(DRX+0.7,0.2,0.1),18.0,(1.0,0.75,0.6),0.4)
        for o in bpy.data.objects:
            if o.name.startswith(("art","vein","nrv","cavw")): o.hide_render=True
    studio(C[1],6.0)

# ============================ camera, render ============================
ORB=float(os.environ.get("ORB","24"))       # every shot also orbits around its subject while it pushes in (no flat drifts)
if SC!=1 and ORB:
    _t=Vector(C[1]); _v=Vector(C[0])-_t; _k=sm(T)-0.5
    _v=Matrix.Rotation(math.radians(ORB)*_k*(1 if SC%2 else -1),3,'Z')@_v
    _v.z+=_v.length*0.07*_k; C=(tuple(_t+_v),C[1],C[2])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.01
if ROLL and SC not in (1,9):
    bpy.context.view_layer.update(); _cam.matrix_world=_cam.matrix_world@Matrix.Rotation(math.radians(ROLL),4,'Z')
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
S.cycles.max_bounces=12; S.cycles.transparent_max_bounces=16
S.view_settings.exposure=float(os.environ.get("EXP","0.3"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    bpy.ops.render.render(write_still=True); post()
