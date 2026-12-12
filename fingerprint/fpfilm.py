# How the phone's fingerprint BUTTON reads your finger (capacitive sensor). Everything sits on the signature table (common/stage.py).
# SCN picks the shot (1..12), CT (0..1) its time. 1 unit = 1 cm real (phone 15 cm, button 1 cm, fingertip 1.6 cm), same as the stage props
# (pencil 15, coin 2.3). Magnified things (skin fly-over, cross-section model, the electrical map) are intentional diagram elements.
# MOTION LAW: every shot has something that moves besides the camera (finger, light wave, charge dots, map rows, points, lock, paper).
import bpy, bmesh, math, os, random, re
import numpy as np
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
if os.environ.get("THR"): S.render.threads_mode='FIXED'; S.render.threads=int(os.environ["THR"])

def sm2(a,b,x): return sm((x-a)/max(1e-6,b-a))
def pop(x):
    """0..1 with a small overshoot (things pop in): ease-out-back"""
    x=max(0.0,min(1.0,x)); c1=1.4; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2

# ============================ the fingerprint field (one pattern used everywhere) ============================
FR=random.Random(21); CORE=(0.04,0.12); KD=50.0
def _pick(n=12):
    pts=[]
    while len(pts)<n:
        u=FR.uniform(-0.8,0.8); v=FR.uniform(-1.0,1.0)
        if (u/0.85)**2+(v/1.08)**2>1: continue
        if math.hypot(u-CORE[0],v-CORE[1])<0.28: continue
        if any(math.hypot(u-a,v-b)<0.3 for a,b,_ in pts): continue
        pts.append((u,v,FR.choice((-1,1))))
    return pts
MINU=_pick()                       # each phase singularity is a real minutia: a ridge ends or splits exactly there
def fphase(u,v):
    du=u-CORE[0]; dv=(v-CORE[1])*0.86; d=np.sqrt(du*du+dv*dv)
    w=0.05*np.sin(2.6*u+0.7)*np.cos(1.9*v)+0.035*np.sin(4.1*v-0.3)
    ph=KD*(d+w)
    for (a,b,s) in MINU: ph=ph+s*np.arctan2(v-b,u-a)
    return ph
def fridge(u,v): return 0.5+0.5*np.cos(fphase(u,v))
def fmask(u,v,soft=0.06):
    e=np.sqrt((np.asarray(u)/0.95)**2+(np.asarray(v)/1.2)**2); return np.clip((1-e)/soft,0,1)
def fp_image(name,n=1024,ink=False):
    """the pattern baked into an image (u -1..1 across, v -1.25..1.25 along); ink=True: dark printed ridges on paper"""
    u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1.25,1.25,n))
    r=fridge(u,v)*fmask(u,v)
    if ink:
        c=1.0-0.88*r**1.2; rgb=np.stack([c*0.80,c*0.77,c*0.70],-1)
    else:
        rgb=np.stack([r,r,r],-1)
    a=np.concatenate([rgb,np.ones(r.shape+(1,))],-1).astype(np.float32)
    im=bpy.data.images.new(name,n,n,float_buffer=True); im.pixels.foreach_set(a.ravel()); im.pack(); return im

# ============================ materials ============================
def brushed(name,col=(0.74,0.75,0.77),rough=0.16,axis=(1.0,60.0,60.0)):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=axis
    L(nt,tc.outputs["Object"],mp.inputs["Vector"]); n=N(nt,"ShaderNodeTexNoise",Scale=8.0,Detail=6.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=1.0
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=rough*0.6; rr.inputs["To Max"].default_value=rough*1.5; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    bm=N(nt,"ShaderNodeBump",Strength=0.06,Distance=0.002); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def anodised(name,col=(0.55,0.43,0.33)):
    """anodised aluminium frame: satin metal, fine blasted grain, faint machining lines"""
    m=brushed(name,col,0.30,(1.0,1.0,40.0)); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value=0.25; b.inputs["Coat Roughness"].default_value=0.2
    return m
def front_glass(name):
    """black cover glass: glossy, faint smudges in the roughness"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=1.3,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    b.inputs["Base Color"].default_value=(0.006,0.0065,0.008,1)
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["From Min"].default_value=0.45; rr.inputs["From Max"].default_value=0.7; rr.inputs["To Min"].default_value=0.03; rr.inputs["To Max"].default_value=0.16
    L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value=1.0; b.inputs["Coat Roughness"].default_value=0.02; b.inputs["Specular IOR Level"].default_value=0.6
    return m
def display(name,wake):
    """screen: glossy black glass over a warm wallpaper whose light rises with wake"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Generated"],sp.inputs[0])
    nz=N(nt,"ShaderNodeTexNoise",Scale=2.4,Detail=3.0,Distortion=0.6); L(nt,tc.outputs["Generated"],nz.inputs["Vector"])
    mx=math_(nt,'ADD',sp.outputs["Y"],math_(nt,'MULTIPLY',nz.outputs["Fac"],vb=0.35))
    cr=ramp(nt,[(0.15,(0.06,0.02,0.20)),(0.45,(0.55,0.10,0.22)),(0.70,(0.95,0.40,0.10)),(0.95,(1.0,0.78,0.40))]); L(nt,mx,cr.inputs["Fac"])
    L(nt,cr.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=1.5*wake
    b.inputs["Base Color"].default_value=(0.004,0.004,0.005,1); b.inputs["Roughness"].default_value=0.05; b.inputs["Coat Weight"].default_value=1.0; b.inputs["Coat Roughness"].default_value=0.02
    return m
def skin_mat(name,img=None,pad=None):
    """real skin: subsurface, mottled warm tone, fine creases; img = fingerprint bump on the pad"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    mo=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=6.0); L(nt,tc.outputs["Object"],mo.inputs["Vector"])
    cr=ramp(nt,[(0.30,(0.56,0.29,0.20)),(0.70,(0.64,0.36,0.26))]); L(nt,mo.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value=0.35; b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2); b.inputs["Subsurface Scale"].default_value=0.12
    b.inputs["Roughness"].default_value=0.45; b.inputs["Coat Weight"].default_value=0.12; b.inputs["Coat Roughness"].default_value=0.35; b.inputs["Specular IOR Level"].default_value=0.45
    fn=N(nt,"ShaderNodeTexNoise",Scale=90.0,Detail=8.0,Roughness=0.4); L(nt,tc.outputs["Object"],fn.inputs["Vector"])
    h=fn.outputs["Fac"]
    if img is not None:
        c,side,dv=pad                              # pad centre, across-finger and along-finger directions (object = phone-local coords)
        sb=N(nt,"ShaderNodeVectorMath",operation='SUBTRACT'); L(nt,tc.outputs["Object"],sb.inputs[0]); sb.inputs[1].default_value=tuple(c)
        du=N(nt,"ShaderNodeVectorMath",operation='DOT_PRODUCT'); L(nt,sb.outputs[0],du.inputs[0]); du.inputs[1].default_value=tuple(side/1.6)
        dvv=N(nt,"ShaderNodeVectorMath",operation='DOT_PRODUCT'); L(nt,sb.outputs[0],dvv.inputs[0]); dvv.inputs[1].default_value=tuple(dv/2.0)
        cb=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'ADD',du.outputs["Value"],vb=0.5),cb.inputs[0]); L(nt,math_(nt,'ADD',dvv.outputs["Value"],vb=0.5),cb.inputs[1])
        it=N(nt,"ShaderNodeTexImage"); it.image=img; it.extension='CLIP'; L(nt,cb.outputs[0],it.inputs["Vector"])
        sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
        dn=math_(nt,'LESS_THAN',sp.outputs["Z"],vb=c.z+0.45)
        h=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',it.outputs["Color"],dn),vb=1.0),math_(nt,'MULTIPLY',fn.outputs["Fac"],vb=0.25))
    bm=N(nt,"ShaderNodeBump",Strength=0.22,Distance=0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def glow_mat(name,col,es=3.0,base=(0.02,0.025,0.03),attr="glow",rough=0.25,floor=0.0):
    """dark glossy tile/dot whose light comes from the per-vertex 'glow' attribute (one mesh, thousands of cells)"""
    m,nt,b=NM(name); at=N(nt,"ShaderNodeAttribute"); at.attribute_name=attr
    b.inputs["Base Color"].default_value=(*base,1); b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=0.6
    b.inputs["Emission Color"].default_value=(*col,1)
    s=math_(nt,'ADD',math_(nt,'MULTIPLY',at.outputs["Fac"],vb=es),vb=floor); L(nt,s,b.inputs["Emission Strength"])
    return m
def beam_mat(name,col,k):
    """projection light: additive glow, fades toward the far end (generated z)"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["UV"],sp.inputs[0])
    f=math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=sp.outputs["Y"]),vb=k)
    em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(*col,1); L(nt,f,em.inputs["Strength"])
    tr=N(nt,"ShaderNodeBsdfTransparent"); ad=N(nt,"ShaderNodeAddShader"); L(nt,tr.outputs[0],ad.inputs[0]); L(nt,em.outputs[0],ad.inputs[1])
    o=N(nt,"ShaderNodeOutputMaterial"); L(nt,ad.outputs[0],o.inputs["Surface"])
    return m
def chip_die(name):
    """dark silicon die: fine circuit cells + faint blue-violet sheen"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    br=N(nt,"ShaderNodeTexBrick",Scale=60.0); br.inputs["Mortar Size"].default_value=0.04; L(nt,tc.outputs["Object"],br.inputs["Vector"])
    br.inputs["Color1"].default_value=(0.020,0.022,0.035,1); br.inputs["Color2"].default_value=(0.028,0.026,0.05,1); br.inputs["Mortar"].default_value=(0.06,0.05,0.04,1)
    L(nt,br.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.22; b.inputs["Metallic"].default_value=0.4; b.inputs["Coat Weight"].default_value=0.5
    bm=N(nt,"ShaderNodeBump",Strength=0.15,Distance=0.001); L(nt,br.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def paper_mat(name,img):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); it=N(nt,"ShaderNodeTexImage"); it.image=img; it.extension='EXTEND'
    mp=N(nt,"ShaderNodeMapping"); L(nt,tc.outputs["UV"],mp.inputs["Vector"]); L(nt,mp.outputs[0],it.inputs["Vector"])
    L(nt,it.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.62; b.inputs["Specular IOR Level"].default_value=0.3
    b.inputs["Subsurface Weight"].default_value=0.1; b.inputs["Subsurface Scale"].default_value=0.02
    fb=N(nt,"ShaderNodeTexNoise",Scale=900.0,Detail=6.0); L(nt,tc.outputs["Object"],fb.inputs["Vector"])
    bm=N(nt,"ShaderNodeBump",Strength=0.12,Distance=0.002); L(nt,fb.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def cut_face(name,col):
    """cut-away section face, painted like a museum cutaway model: satin, faint brush marks"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexNoise",Scale=14.0,Detail=6.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    cr=ramp(nt,[(0.3,tuple(c*0.86 for c in col)),(0.7,col)]); L(nt,w.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.42; b.inputs["Coat Weight"].default_value=0.3; b.inputs["Coat Roughness"].default_value=0.25
    bm=N(nt,"ShaderNodeBump",Strength=0.05,Distance=0.01); L(nt,w.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m

FRAME=anodised("frame"); BACK=simple("back",(0.05,0.04,0.035),0.55,0.25,bscale=300.0,coat=0.1)
GLASS=front_glass("glass"); BTNM=simple("btn",(0.012,0.014,0.02),0.12,0.05,bscale=400.0,coat=1.0)
RINGM=brushed("ringm",(0.80,0.66,0.50),0.18,(60.0,60.0,1.0)); GOLD=simple("gold",(0.95,0.66,0.30),0.2,0.05,metal=1.0,coat=0.2)
NAILM=simple("nail",(0.78,0.55,0.48),0.25,0.08,bscale=60.0,coat=0.6); NAILM.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.2
SPK=simple("spk",(0.01,0.01,0.012),0.6,0.0); LENS=simple("lens",(0.004,0.006,0.012),0.05,0.0,coat=1.0)
CHARGE=simple("charge",(0.1,0.35,1.0),0.2,0.0,emit=(0.15,0.45,1.0),es=4.0)
WATER=simple("water",(0.95,0.97,1.0),0.02,0.0,trans=1.0,ior=1.33,coat=0.0)
BEAD=simple("bead",(1.0,0.93,0.86),0.03,0.0,trans=0.85,ior=1.33,coat=1.0)
GLASSC=simple("glassc",(0.86,0.92,0.95),0.04,0.0,trans=1.0,ior=1.5)
TICKM=simple("tick",(0.04,0.55,0.12),0.25,0.0,coat=0.8,emit=(0.06,1.0,0.18),es=1.0)
XM=simple("xm",(0.70,0.02,0.015),0.25,0.0,coat=0.8,emit=(1.0,0.04,0.02),es=0.9)
LOCKB=simple("lockb",(0.92,0.62,0.26),0.22,0.04,metal=1.0,coat=0.3); STEEL=brushed("steel",(0.82,0.82,0.85),0.12)
DARKM=simple("darkm",(0.006,0.006,0.008),0.5,0.0)
PCB=simple("pcb",(0.02,0.12,0.07),0.35,0.15,bscale=200.0,coat=0.5)
FLEX=simple("flex",(0.70,0.38,0.06),0.3,0.05,coat=0.7)
FPIMG=fp_image("fpimg",768); INKIMG=fp_image("inkimg",1024,True)

# ============================ geometry helpers ============================
def link(o): bpy.context.collection.objects.link(o); return o
def mesh_obj(name,V,F,mats,smooth_=True,attrs=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V] if not isinstance(V,np.ndarray) else V.tolist(),[],F)
    for m_ in mats: me.materials.append(m_)
    if smooth_: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    if attrs:
        for k,arr in attrs.items():
            a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set("value",np.asarray(arr,dtype=np.float32))
    me.update(); return link(bpy.data.objects.new(name,me))
def bevel(o,w,seg=3,ang=40):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=seg; md.limit_method='ANGLE'; md.angle_limit=math.radians(ang); md.harden_normals=False; return o
def rrect(w,h,r,n=10):
    """rounded rectangle outline (ccw)"""
    pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
def prism(outline,z0,z1,name,m,bw=0.0,seg=3,loc=(0,0,0)):
    n=len(outline); V=[(x,y,z0) for x,y in outline]+[(x,y,z1) for x,y in outline]
    F=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=mesh_obj(name,V,F,[m],smooth_=False); o.location=loc
    if bw: bevel(o,bw,seg)
    for p in o.data.polygons: p.use_smooth=True
    return o
def cyl(r,z0,z1,m,loc=(0,0,0),v=48,name="cyl",bw=0.0):
    return prism([(r*math.cos(2*math.pi*i/v),r*math.sin(2*math.pi*i/v)) for i in range(v)],z0,z1,name,m,bw,3,loc)
def torus(R_,r,loc,m,rot=(0,0,0),name="tor",scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=R_,minor_radius=r,major_segments=64,minor_segments=16); o=bpy.context.object; o.name=name; o.scale=scale
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
def tube(pts,rad,m,name="tube",res=4):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=res; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new(name,cu); link(o); cu.materials.append(m); return o
def catmull(ctrl,n=10):
    P=[Vector(c) for c in ctrl]; P=[P[0]]+P+[P[-1]]; out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(P[-2]); return out
def sph(loc,r,m,scale=(1,1,1),seg=24,name="sph"):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,radius=r,segments=seg,ring_count=max(8,seg//2)); o=bpy.context.object; o.scale=scale; o.name=name
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
# --- batched instances: one mesh, many pieces, each with its own 'glow' value (cells, electrodes, charge dots, points)
def _tpl_cube():
    V=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float)*0.5
    F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; return V,F
def _tpl_ico(sub=2):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0)
    V=np.array([v.co[:] for v in bm.verts]); F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V,F
TPL_CUBE=_tpl_cube(); TPL_ICO=_tpl_ico(2)
def batch(name,tpl,locs,scales,glows,m,rots=None,bw=0.0,smooth_=False):
    V0,F0=tpl; n=len(locs)
    if n==0: return None
    locs=np.asarray(locs,float); sc=np.asarray(scales,float)
    if sc.ndim==1: sc=np.repeat(sc[:,None],3,1)
    P=V0[None,:,:]*sc[:,None,:]
    if rots is not None: P=np.einsum('nij,nvj->nvi',np.asarray(rots,float),P)
    P=P+locs[:,None,:]; nv=len(V0)
    F=[tuple(i*nv+k for k in f) for i in range(n) for f in F0]
    g=np.repeat(np.asarray(glows,float),nv)
    o=mesh_obj(name,P.reshape(-1,3),F,[m],smooth_,{"glow":g})
    if bw: bevel(o,bw,2,30)
    return o
def rotm(ax,ay,az): return np.array(Matrix.Rotation(az,3,'Z')@Matrix.Rotation(ay,3,'Y')@Matrix.Rotation(ax,3,'X'))

# ============================ the phone (local frame: long axis Y, front glass up, origin at the middle on the table) ============================
PW,PHH,PT=7.2,15.0,0.80                 # width, height, thickness (cm)
TOPZ=PT+0.01                            # glass top
BY=-6.25                                # button centre (local y)
BR=0.50                                 # button radius (1 cm button)
BL=Vector((0,BY,TOPZ))
PH=bpy.data.objects.new("PH",None); link(PH)
PH.location=(1.0,3.0,0.0); PH.rotation_euler=(0,0,math.radians(7.0))
def P(o):
    o.parent=PH; return o
def phone(wake=0.0,ring=0.0,ringcol=(0.55,0.85,1.0),icons=0.0,btn_hole=False):
    body=P(prism(rrect(PW,PHH,0.95,12),0.0,PT-0.06,"body",FRAME,0.22,5))
    bk=P(prism(rrect(PW-0.5,PHH-0.5,0.75,12),-0.004,0.02,"back",BACK))
    gl=P(prism(rrect(PW-0.16,PHH-0.16,0.86,12),PT-0.08,TOPZ-0.002,"glass",GLASS,0.05,3))
    dm=display("disp",wake)
    ds=P(prism(rrect(PW-0.62,PHH-2.9,0.55,10),TOPZ-0.0015,TOPZ+0.0005,"screen",dm)); ds.location.y=0.55
    # earpiece slot, front camera, sensors
    P(prism(rrect(1.3,0.12,0.06,6),TOPZ-0.001,TOPZ+0.0008,"spk",SPK)).location.y=PHH/2-0.62
    P(cyl(0.13,TOPZ-0.001,TOPZ+0.0012,LENS,(-1.15,PHH/2-0.62,0),32,"fcam"))
    # side keys (volume, power) on the frame
    for (y0,l) in ((3.6,1.5),(1.6,1.2)):
        P(prism(rrect(0.14,l,0.06,6),0.22,0.55,"key",FRAME,0.03)).location=(-PW/2-0.04,y0,0)
    P(prism(rrect(0.14,1.6,0.06,6),0.22,0.55,"key",FRAME,0.03)).location=(PW/2+0.04,2.6,0)
    # bottom edge: USB-C port and speaker holes
    u_=P(prism(rrect(0.9,0.28,0.13,6),0.0,0.02,"usb",DARKM)); u_.rotation_euler=(math.pi/2,0,0); u_.location=(0,-PHH/2+0.005,0.40)
    for k in range(6):
        o=P(cyl(0.05,0,0.03,DARKM,(1.1+0.22*k,-PHH/2+0.012,0.40),12,"hole")); o.rotation_euler=(math.pi/2,0,0)
    # the round fingerprint button: steel ring + dark sapphire cap, a soft light ring around it
    P(torus(BR+0.045,0.045,(0,BY,TOPZ-0.012),RINGM,name="bring"))
    if not btn_hole:
        cap=P(cyl(BR,TOPZ-0.06,TOPZ-0.012,BTNM,(0,BY,0),64,"bcap",0.02))
    else:
        P(cyl(BR,TOPZ-0.30,TOPZ-0.012,DARKM,(0,BY,0),64,"bhole"))
    if ring>0.01:
        lm=simple("lring",ringcol,0.3,0.0,emit=ringcol,es=2.2*ring)
        P(torus(BR+0.15,0.016,(0,BY,TOPZ+0.002),lm,name="lring",scale=(1,1,0.35)))
        P(torus(BR+0.16,0.07,(0,BY,TOPZ+0.001),beam_mat("halo2",ringcol,0.0),name="halo",scale=(1,1,0.03)))
        hm=bpy.data.materials["halo2"].node_tree; [n_ for n_ in hm.nodes if n_.bl_idname=="ShaderNodeEmission"][0].inputs["Strength"].default_value=0.6*ring
        for l_ in list(hm.links):
            if l_.to_node.bl_idname=="ShaderNodeEmission" and l_.to_socket.name=="Strength": hm.links.remove(l_)
    # lock-screen glyph (a padlock drawn in light) and app icons when unlocked
    if wake>0.02:
        u=max(0.0,1.0-icons*1.6)
        if u>0.01:
            gm=simple("glyph",(1.0,0.9,0.8),0.3,0.0,emit=(1.0,0.86,0.70),es=2.0*wake*u)
            P(prism(rrect(0.70,0.55,0.10,6),TOPZ,TOPZ+0.006,"glyphb",gm)).location=(0,3.6,0)
            P(torus(0.22,0.045,(0,3.6+0.27+0.10*icons*1.6,TOPZ+0.003),gm,rot=(0,0,0),name="glyphs",scale=(1,1.25,0.12)))
        if icons>0.01:
            cols=[(0.95,0.45,0.15),(0.25,0.65,0.95),(0.95,0.75,0.25),(0.35,0.85,0.45),(0.85,0.30,0.55),(0.95,0.95,0.90),(0.45,0.40,0.95),(0.95,0.55,0.35)]
            k=0
            for row in range(5):
                for col in range(4):
                    a=pop((icons-0.05*(row+col*0.5))/0.55)
                    if a<=0.01: k+=1; continue
                    c=cols[(row*4+col)%len(cols)]
                    im_=simple("ic%d"%k,c,0.25,0.0,coat=1.0,emit=c,es=0.8)
                    o=P(prism(rrect(1.05*a,1.05*a,0.28*a,6),TOPZ,TOPZ+0.012,"icon",im_)); o.location=(-2.25+1.5*col,5.1-1.55*row,0); k+=1
def W_(v):
    """phone-local -> world"""
    PH_m=Matrix.Translation(PH.location)@PH.rotation_euler.to_matrix().to_4x4(); return PH_m@Vector(v)

# ============================ the finger (built in the phone frame, pad on the button) ============================
FR_=0.80                                    # fingertip radius: 1.6 cm wide
def fsurf(s,th,Lf,Rf):
    t=(s+Lf/2)/(Lf+Rf)
    r=Rf*(1.12-0.14*t)
    for sj,dep in ((-Lf*0.12,0.035),(Lf*0.28,0.028)):     # knuckle creases
        r*=1-dep*math.exp(-((s-sj)/(Rf*0.10))**2)*(0.6+0.4*math.sin(th))
    if s>Lf/2: r*=math.sqrt(max(0,1-((s-Lf/2)/Rf)**2))
    pad=0.0
    if math.sin(th)<0: pad=0.10*Rf*math.exp(-((s-Lf*0.42)/(Rf*0.9))**2)*(-math.sin(th))
    return Vector((s,r*math.cos(th)*0.96,r*math.sin(th)*0.86-pad))
def finger(contact,pitch=32.0,yaw=180.0,lift=0.0,Lf=11.0,Rf=FR_,press=0.03):
    """finger lying along -X toward the button (yaw 180: it comes from +X), pad down; its lowest point lands on 'contact' (+lift)"""
    vs=[];fs=[]; n=110; ring=48; s0=-Lf/2; s1=Lf/2+Rf
    for i in range(n+1):
        s=s0+(s1-s0)*(1-(1-i/n)**1.4)
        for j in range(ring): vs.append(fsurf(s,2*math.pi*j/ring,Lf,Rf))
    for i in range(n):
        for j in range(ring):
            a=i*ring+j;b=i*ring+(j+1)%ring; fs.append((a,b,b+ring,a+ring))
    tip=len(vs); vs.append(Vector((s1,0,0)))
    for j in range(ring): fs.append((n*ring+j,n*ring+(j+1)%ring,tip))
    fs.append(tuple(range(ring-1,-1,-1)))
    Mr=Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(pitch),3,'Y')
    W=[Mr@v for v in vs]
    # lowest point near the tip -> contact
    lo=min(W[int(n*0.55)*ring:],key=lambda p:p.z)
    off=Vector(contact)-lo+Vector((0,0,lift-press))
    W=[p+off for p in W]
    # nail plate following the surface
    nv=[];nf=[]; NU,NV=24,16; sN=Lf/2-0.30*Rf; lN=0.62*Rf
    for i in range(NU+1):
        u=-1+2*i/NU; w=math.sqrt(max(0.05,1-max(0,u)**4))*math.sqrt(max(0.05,1-max(0,-u)**8))
        for j in range(NV+1):
            v=(-1+2*j/NV)*w; th=math.pi/2+v*0.95
            p=fsurf(sN+u*lN,th,Lf,Rf); nrm=Vector((0,math.cos(th),math.sin(th)))
            nv.append(Mr@(p+nrm*(0.012+0.016*(1-v*v)))+off)
    for i in range(NU):
        for j in range(NV):
            a=i*(NV+1)+j; nf.append((a,a+1,a+NV+2,a+NV+1))
    c=Vector(contact)+Vector((0,0,lift)); d=(Mr@Vector((1,0,0))); d.z=0; d.normalize(); side=Vector((-d.y,d.x,0))
    sk=skin_mat("skin",FPIMG,(c,side,d))
    o=P(mesh_obj("finger",W,fs,[sk])); s_=o.modifiers.new("s","SUBSURF"); s_.levels=1; s_.render_levels=1
    nl=P(mesh_obj("nail",nv,nf,[NAILM])); sd=nl.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.025
    return o

# ============================ the electrical map hologram (projected above the screen from the button) ============================
NU_,NV_=72,90
PANC=Vector((0,BY+4.6,TOPZ+5.6)); PSZ=2.5            # panel centre (local), half-width in cm (u=-1..1 -> x)
def pan(u,v,sc=1.0,c=None):
    c=PANC if c is None else c
    return Vector((c.x+u*PSZ*sc,c.y,c.z+v*PSZ*sc))
_ug=np.linspace(-1+1/NU_,1-1/NU_,NU_); _vg=np.linspace(-1.25+1.25/NV_,1.25-1.25/NV_,NV_)
CU,CV=np.meshgrid(_ug,_vg)                        # rows: v index
CRID=fridge(CU,CV); CMSK=fmask(CU,CV,0.02)>0.5
CRND=np.random.RandomState(3).rand(*CU.shape,4)
def cmap(rows=1.0,lit=1.0,fade=0.0,spread=0.0,shrink=1.0,c=None,dark=False,scanbar=True,name="cells"):
    """the fingerprint as a grid of cells: rows (0..1) built top->bottom, lit cells where a ridge touches"""
    locs=[];scs=[];gl=[];rots=[]
    cell=2*PSZ*shrink/NU_; t=cell*0.80; nrow=rows*NV_
    for iv in range(NV_):
        rr=NV_-1-iv                                # build from the top row
        if rr>nrow: continue
        for iu in range(NU_):
            if not CMSK[iv,iu]: continue
            on=CRID[iv,iu]>0.52
            a=CRND[iv,iu]
            g=(1.0 if on else 0.0)*lit
            fresh=max(0.0,1.0-(nrow-rr)/3.0)       # the newest rows flash
            g=g+fresh*0.8*(0.4 if not on else 1.0)
            if dark: g=0.0
            s=1.0-fade*(0.0 if False else 1.0)
            if s<=0.02: continue
            p=pan(CU[iv,iu],CV[iv,iu],shrink,c)
            if spread>0:
                out=Vector((CU[iv,iu],0,CV[iv,iu]*0.8)); dl=spread*(0.25+0.9*a[0])
                p=p+out*dl*1.4+Vector((0,-1,0))*spread*(0.3+2.6*a[1])+Vector((a[2]-0.5,0,a[3]-0.5))*spread*0.8
                rots.append(rotm(spread*(a[0]-0.5)*3.0,spread*(a[1]-0.5)*3.0,spread*(a[2]-0.5)*3.0))
            else: rots.append(np.eye(3))
            locs.append(tuple(p)); scs.append((t*s,0.02*shrink*s,t*s)); gl.append(g*(1.0-fade))
    m=glow_mat("cellm",(0.25,0.75,1.0),2.6,(0.02,0.035,0.05),floor=0.04 if not dark else 0.0)
    o=batch(name,TPL_CUBE,locs,scs,gl,m,rots,bw=0.0)
    if o: P(o)
    if scanbar and rows<1.0:
        zb=pan(0,1.25-2.5*rows,shrink,c)
        bm_=simple("scanb",(0.6,0.9,1.0),0.2,0.0,emit=(0.55,0.88,1.0),es=6.0)
        o2=P(prism(rrect(2*PSZ*shrink*0.98,0.05,0.024,4),-0.02,0.02,"scan",bm_)); o2.rotation_euler=(math.pi/2,0,0); o2.location=zb
    return o
def panel_frame(sc=1.0,c=None,alpha=1.0):
    """thin glass plate the map lives on + soft projection beam from the button"""
    c=PANC if c is None else c
    pm=simple("plate",(0.75,0.88,1.0),0.05,0.0,trans=1.0,ior=1.2)
    o=P(prism(rrect(2*PSZ*sc*1.08,2*PSZ*1.25*sc*1.06,0.35*sc,10),-0.012*sc,0.012*sc,"plate",pm,0.008)); o.rotation_euler=(math.pi/2,0,0); o.location=c+Vector((0,0.03,0))
    beam(sc,c,alpha)
def beam(sc=1.0,c=None,alpha=1.0,col=(0.35,0.75,1.0)):
    c=PANC if c is None else c
    n=48; V=[];F=[]; UV=[]
    for i in range(n):
        a=2*math.pi*i/n
        V.append((BR*0.95*math.cos(a),BY+BR*0.95*math.sin(a),TOPZ+0.01))
        V.append((c.x+PSZ*sc*0.98*math.cos(a),c.y,c.z+PSZ*1.22*sc*math.sin(a)))
    for i in range(n):
        j=(i+1)%n; F.append((2*i,2*j,2*j+1,2*i+1))
    o=P(mesh_obj("beam",V,F,[beam_mat("beamm",col,0.055*alpha)],True))
    uvl=o.data.uv_layers.new(name="UV")
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            vi=o.data.loops[li].vertex_index; uvl.data[li].uv=(0.0,float(vi%2))
    o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    return o
def minu_pos(sc=1.0,c=None,rot=0.0,shift=(0,0)):
    out=[]
    for (u,v,s) in MINU:
        uu=u*math.cos(rot)-v*math.sin(rot)+shift[0]; vv=u*math.sin(rot)+v*math.cos(rot)+shift[1]
        out.append(pan(uu,vv,sc,c))
    return out
def points(ps,size,glows,col=(1.0,0.55,0.12),name="pts",rings=True):
    m=glow_mat(name+"m",col,2.4,(0.3,0.15,0.04),rough=0.2)
    keep=[(p,g) for p,g in zip(ps,glows) if g>0.01]
    if not keep: return None
    o=P(batch(name,TPL_ICO,[tuple(p) for p,g in keep],[size*g for p,g in keep],[min(1.0,g) for p,g in keep],m,smooth_=True))
    if rings:
        rm=simple(name+"r",col,0.3,0.0,emit=col,es=2.5)
        for p,g in zip(ps,glows):
            if g>0.05: P(torus(size*2.1,size*0.22,tuple(p+Vector((0,-0.01,0))),rm,rot=(math.pi/2,0,0),name=name+"ring",scale=(g,g,g)))
    return o

# ============================ macro pieces ============================
def chip_stack(lift=1.0,wave=0.5,amb=0.0):
    """exploded button: sapphire cap + steel ring float up, the sensor die below with a dense electrode grid lit by a wave"""
    z0=TOPZ+0.25+0.35*lift                        # die top
    die=P(prism(rrect(1.10,1.10,0.08,6),z0-0.10,z0,"die",chip_die("diem"),0.01)); die.location=(0,BY,0)
    sub=P(prism(rrect(1.30,1.30,0.12,6),z0-0.16,z0-0.10,"sub",PCB,0.01)); sub.location=(0,BY,0)
    # bond pads along the die edge
    for k in range(9):
        for sx in (-1,1):
            P(prism(rrect(0.05,0.03,0.008,4),z0-0.101,z0-0.096,"pad",GOLD)).location=(sx*0.60,BY-0.4+0.1*k,0)
    # electrode grid: 40 x 40 tiny squares; a wave of charge runs across it
    n=40; pitch=0.95/n; locs=[];scs=[];gl=[]
    for i in range(n):
        for j in range(n):
            x=-0.475+pitch*(i+0.5); y=-0.475+pitch*(j+0.5)
            if x*x+y*y>0.50**2: continue
            ph=(x*0.8+y*0.6)/0.62                 # -1..1 across the diagonal
            g=math.exp(-((ph-(wave*2.6-1.3))/0.18)**2)
            g=max(g,amb*(0.25+0.75*float(fridge(x/0.5,y/0.5*1.25))))
            locs.append((x,BY+y,z0+0.006+0.018*g)); scs.append((pitch*0.72,pitch*0.72,0.012)); gl.append(g)
    em=glow_mat("elm",(0.20,0.62,1.0),2.6,(0.90,0.58,0.24),rough=0.32); em.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0
    P(batch("electrodes",TPL_CUBE,locs,scs,gl,em))
    # flex ribbon from the die down into the button hole (it is connected, not floating)
    fl=[Vector((0.55,BY,z0-0.13)),Vector((0.75,BY,z0-0.25)),Vector((0.62,BY,TOPZ+0.06)),Vector((0.30,BY,TOPZ-0.10))]
    pts=catmull(fl,8); bm=bmesh.new(); prev=None
    for p in pts:
        a=bm.verts.new(p+Vector((0,-0.22,0))); b=bm.verts.new(p+Vector((0,0.22,0)))
        if prev: bm.faces.new((prev[0],prev[1],b,a))
        prev=(a,b)
    me=bpy.data.meshes.new("flex"); bm.to_mesh(me); bm.free(); fo=P(link(bpy.data.objects.new("flex",me))); me.materials.append(FLEX)
    sd=fo.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.012
    # the cap and ring above
    zc=z0+0.35+0.55*lift
    capm=simple("capg",(0.10,0.12,0.16),0.04,0.0,trans=0.75,ior=1.76,coat=1.0)
    P(cyl(BR,zc-0.05,zc,capm,(0,BY,0),64,"capx",0.012))
    P(torus(BR+0.045,0.045,(0,BY,zc-0.025),RINGM,name="ringx"))
    return z0
def tissue(name,col,cells=0.0,fib=0.0,sc=6.0):
    """painted section face of living tissue: cell walls (voronoi) or fibres (stretched noise), satin"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=6.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    cr=ramp(nt,[(0.3,tuple(c*0.82 for c in col)),(0.7,tuple(min(1,c*1.08) for c in col))]); L(nt,w.outputs["Fac"],cr.inputs["Fac"])
    out=cr.outputs["Color"]; h=w.outputs["Fac"]
    if cells>0:
        vo=N(nt,"ShaderNodeTexVoronoi",Scale=sc); vo.feature='DISTANCE_TO_EDGE'; L(nt,tc.outputs["Object"],vo.inputs["Vector"])
        e=N(nt,"ShaderNodeMapRange"); e.inputs["From Min"].default_value=0.0; e.inputs["From Max"].default_value=0.06; L(nt,vo.outputs["Distance"],e.inputs["Value"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'SUBTRACT',va=1.0,b=e.outputs["Result"]),mx.inputs[0]); L(nt,out,mx.inputs[6]); mx.inputs[7].default_value=(1-cells*0.45,1-cells*0.5,1-cells*0.5,1)
        out=mx.outputs[2]; h=e.outputs["Result"]
    if fib>0:
        mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.0,7.0); mp.inputs["Rotation"].default_value=(0,0.5,0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
        f=N(nt,"ShaderNodeTexNoise",Scale=sc,Detail=8.0,Distortion=1.5); L(nt,mp.outputs[0],f.inputs["Vector"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=fib; L(nt,out,mx.inputs[6]); L(nt,f.outputs["Color"],mx.inputs[7])
        out=mx.outputs[2]; h=f.outputs["Fac"]
    L(nt,out,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.40; b.inputs["Coat Weight"].default_value=0.35; b.inputs["Coat Roughness"].default_value=0.22
    b.inputs["Subsurface Weight"].default_value=0.15; b.inputs["Subsurface Scale"].default_value=0.05
    bm=N(nt,"ShaderNodeBump",Strength=0.08,Distance=0.01); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def section_model(touch=1.0,dots=1.0,ph=0.0):
    """museum-style cross-section on the table: sensor chip + cover glass below, a magnified slice of fingertip skin above.
       Ridges touch the glass, valleys leave air; charge dots pile higher under ridges."""
    X0=-15.5; Y0=-1.0                             # world (table) position, not phone frame
    Wd=11.0; Dp=3.0; pitch=0.47; nel=int(Wd/pitch)
    zchip=1.4; zgl=zchip+0.9; yf=Y0-Dp/2
    base=prism(rrect(Wd+1.0,Dp+0.8,0.3,6),0.0,0.35,"plinth",simple("plinthm",(0.04,0.035,0.03),0.45,0.15,bscale=60.0,coat=0.3),0.06); base.location=(X0,Y0,0)
    ch=prism(rrect(Wd,Dp,0.05,4),0.35,zchip,"chipblk",chip_die("dieb"),0.03); ch.location=(X0,Y0,0)
    def slab(prof,y0,y1,name,m,loc=(X0,Y0,0)):
        nn=len(prof); V=[(x,y0,z) for x,z in prof]+[(x,y1,z) for x,z in prof]
        F=[tuple(range(nn)),tuple(range(2*nn-1,nn-1,-1))]+[(i,(i+1)%nn,nn+(i+1)%nn,nn+i) for i in range(nn)]
        o=mesh_obj(name,V,F,[m],smooth_=False); o.location=loc; return o
    FY0,FY1=-Dp/2-0.012,-Dp/2-0.002             # painted section skins sit a hair in front of the solids
    slab([(-Wd/2,0.36),(Wd/2,0.36),(Wd/2,zchip),(-Wd/2,zchip)],FY0,FY1,"chipface",chip_die("chipc"))
    slab([(-Wd/2,zchip-0.12),(Wd/2,zchip-0.12),(Wd/2,zchip),(-Wd/2,zchip)],FY0-0.002,FY1,"metal1",cut_face("m1",(0.30,0.32,0.36)))
    gl=prism(rrect(Wd,Dp,0.04,4),zchip+0.10,zgl,"cover",GLASSC,0.02); gl.location=(X0,Y0,0)
    gf=simple("glassface",(0.62,0.82,0.92),0.22,0.0,trans=0.55,ior=1.5,coat=0.6)
    slab([(-Wd/2,zchip+0.10),(Wd/2,zchip+0.10),(Wd/2,zgl),(-Wd/2,zgl)],FY0,FY1,"glassface",gf)
    em=cut_face("el",(0.85,0.55,0.18)); em.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=0.6
    locs=[];scs=[];gl_=[]
    per=1.41
    ridgex=lambda x: 0.5+0.5*math.cos(2*math.pi*x/per)
    for k in range(nel):
        x=-Wd/2+pitch*(k+0.5)
        e=prism(rrect(pitch*0.80,Dp*0.92,0.03,4),zchip-0.01,zchip+0.10,"elec",em,0.01); e.location=(X0+x,Y0,0)
        slab([(x-pitch*0.4,zchip-0.01),(x+pitch*0.4,zchip-0.01),(x+pitch*0.4,zchip+0.10),(x-pitch*0.4,zchip+0.10)],FY0-0.004,FY1,"elecf",em)
        q=ridgex(x)**2                              # 1 under a ridge, 0 under a valley
        nmax=1+int(round(3*q)); nshow=nmax*dots
        for d in range(nmax):
            gg=min(1.0,max(0.0,nshow-d))
            if gg<=0: break
            locs.append((X0+x,yf-0.10,zchip+0.20+0.17*d)); scs.append(0.072*pop(gg)); gl_.append(gg)
    if locs: batch("charges",TPL_ICO,locs,scs,gl_,glow_mat("chm",(0.10,0.38,1.0),3.2,(0.03,0.10,0.45)),smooth_=True)
    # skin slice: ridged underside, layered section face, rising out of frame
    gap=0.6*(1-touch)
    zb=lambda x: zgl+gap+0.40*(1-ridgex(x))**1.3    # skin bottom: ridges on the glass, valleys 0.40 up (air)
    n=260; xs=[-Wd/2+Wd*i/n for i in range(n+1)]
    top=zgl+16.0
    sk=slab([(x,zb(x)) for x in xs]+[(Wd/2,top),(-Wd/2,top)],-Dp/2,Dp/2,"skinslab",skin_mat("skins"))
    # epidermis (cells) with dermal papillae as a finer wavy lower boundary, dermis (fibres), deeper fat
    pap=lambda x: zb(x)+0.95+0.16*math.cos(2*math.pi*x/per*2.0)+0.10*(1-ridgex(x))
    def band(f0,f1,m,name):
        return slab([(x,f0(x)) for x in xs]+[(x,f1(x)) for x in reversed(xs)],FY0,FY1,name,m)
    band(lambda x: zb(x),lambda x: zb(x)+0.10,tissue("strat",(0.66,0.48,0.38),0.0),"stratum")
    band(lambda x: zb(x)+0.10,pap,tissue("epi",(0.80,0.56,0.46),1.0,0,9.0),"epi")
    band(pap,lambda x: zb(x)+3.6,tissue("derm",(0.62,0.20,0.16),0,0.55,3.0),"derm")
    slab([(x,zb(x)+3.6) for x in xs]+[(Wd/2,top),(-Wd/2,top)],FY0,FY1,"fat",tissue("fatm",(0.78,0.62,0.30),0.7,0,1.6))
    # sweat ducts: coiled tubes rising through each ridge to a pore at its crest
    dm=simple("duct",(0.25,0.30,0.48),0.35,0.0,coat=0.4)
    for k in range(-4,5):
        x0=k*per
        if abs(x0)>Wd/2-0.4: continue
        pts=[]
        for i in range(60):
            t=i/59; z=zb(x0)+0.02+t*2.6; r=0.07*(1-t*0.3)*(1 if t>0.15 else t/0.15)
            pts.append((X0+x0+r*math.sin(t*28),yf-0.03,z))
        tube(pts,0.018,dm,"duct",3)
    # capillary loops in the papillae
    vm=simple("vess",(0.50,0.03,0.04),0.3,0.0,coat=0.6)
    for k in range(-8,9):
        x0=k*per/2.0+per/4
        if abs(x0)>Wd/2-0.3: continue
        z0=pap(x0)+0.05
        tube([(X0+x0-0.08,yf-0.025,z0+0.55),(X0+x0-0.08,yf-0.025,z0+0.08),(X0+x0,yf-0.025,z0-0.06),(X0+x0+0.08,yf-0.025,z0+0.08),(X0+x0+0.08,yf-0.025,z0+0.55)],0.03,vm,"cap",3)
    return Vector((X0,yf,zgl))
def DOME(u,v): return 1.6*(1-(u/2.0)**2-(v/2.6)**2)
def skin_patch():
    """magnified fingertip pad as a landscape: ridges = mountain ranges, valleys between, pores on the crests"""
    S0=7.0; Z0=60.0; nu,nv=560,640
    u=np.linspace(-1.5,1.7,nu); v=np.linspace(-1.5,2.2,nv); U,V=np.meshgrid(u,v)
    rg=fridge(U,V); dome=DOME(U,V)
    vary=0.80+0.4*(0.5+0.5*np.sin(U*23.0+np.cos(V*17.0)*2.0)*np.cos(V*11.0-U*5.0))
    Z=Z0+dome+0.42*(rg**2.0)*vary
    X=U*S0; Y=V*S0
    Vt=np.stack([X,Y,Z],-1).reshape(-1,3)
    F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    m=skin_landscape_mat()
    o=mesh_obj("skinland",Vt,F,[m],True,{"rg":(rg**1.6).ravel()})
    return o,(S0,Z0)
def skin_landscape_mat():
    m,nt,b=NM("skinl"); tc=N(nt,"ShaderNodeTexCoord"); at=N(nt,"ShaderNodeAttribute"); at.attribute_name="rg"
    mo=N(nt,"ShaderNodeTexNoise",Scale=0.25,Detail=5.0); L(nt,tc.outputs["Object"],mo.inputs["Vector"])
    cr=ramp(nt,[(0.0,(0.40,0.17,0.13)),(0.45,(0.66,0.38,0.30)),(1.0,(0.86,0.60,0.50))]); L(nt,at.outputs["Fac"],cr.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=0.35; L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,mo.outputs["Color"],mx.inputs[7])
    mx2=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); mx2.inputs[0].default_value=0.75; L(nt,cr.outputs["Color"],mx2.inputs[6]); L(nt,mx.outputs[2],mx2.inputs[7])
    L(nt,mx2.outputs[2],b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value=0.45; b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2); b.inputs["Subsurface Scale"].default_value=0.25
    b.inputs["Roughness"].default_value=0.42; b.inputs["Coat Weight"].default_value=0.25; b.inputs["Coat Roughness"].default_value=0.3
    # pores on the crests + fine skin texture
    vo=N(nt,"ShaderNodeTexVoronoi",Scale=2.6); L(nt,tc.outputs["Object"],vo.inputs["Vector"])
    pr=N(nt,"ShaderNodeMapRange"); pr.inputs["From Min"].default_value=0.10; pr.inputs["From Max"].default_value=0.20; pr.inputs["To Min"].default_value=-1.0; pr.inputs["To Max"].default_value=0.0; L(nt,vo.outputs["Distance"],pr.inputs["Value"])
    crest=math_(nt,'POWER',at.outputs["Fac"],vb=3.0)
    pore=math_(nt,'MULTIPLY',pr.outputs["Result"],crest)
    fn=N(nt,"ShaderNodeTexNoise",Scale=14.0,Detail=10.0); L(nt,tc.outputs["Object"],fn.inputs["Vector"])
    cz=N(nt,"ShaderNodeTexWave",Scale=1.6,Distortion=6.0,Detail=4.0); L(nt,tc.outputs["Object"],cz.inputs["Vector"])
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',pore,vb=0.5),math_(nt,'ADD',math_(nt,'MULTIPLY',fn.outputs["Fac"],vb=0.18),math_(nt,'MULTIPLY',cz.outputs["Fac"],vb=0.05)))
    pc=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,mx2.outputs[2],pc.inputs[6]); pc.inputs[7].default_value=(0.35,0.16,0.12,1)
    L(nt,math_(nt,'MULTIPLY',pore,vb=-1.0),pc.inputs[0]); L(nt,pc.outputs[2],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.8,Distance=0.04); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def padlock(loc,s=1.0,closed=1.0,name="lock",rot=0.0):
    """3D padlock: gold body with keyhole, steel shackle that drops in when it locks"""
    x,y,z=loc; Mrot=Matrix.Rotation(rot,4,'Z')
    objs=[]
    b=prism(rrect(1.0*s,0.55*s,0.14*s,8),0,0.82*s,name+"b",LOCKB,0.05*s); objs.append(b)
    kh=cyl(0.075*s,0,0.03*s,DARKM,(0,0,0),24,name+"kh"); kh.rotation_euler=(math.pi/2,0,0); kh.location=(0,-0.28*s,0.50*s); objs.append(kh)
    kb=prism(rrect(0.06*s,0.20*s,0.02*s,4),0,0.03*s,name+"kb",DARKM); kb.rotation_euler=(math.pi/2,0,0); kb.location=(0,-0.28*s,0.36*s); objs.append(kb)
    up=(1-closed)*0.38*s
    sh=tube([(-0.30*s,0,0.62*s+up)]+[(0.30*s*math.cos(math.pi*(1-i/16)),0,(1.02+0.30*math.sin(math.pi*i/16))*s+up) for i in range(17)]+[(0.30*s,0,0.62*s+up)],0.085*s,STEEL,name+"sh",4); objs.append(sh)
    for o in objs:
        o.matrix_world=Matrix.Translation(Vector(loc))@Mrot@o.matrix_basis
    return objs
def secure_chip(loc,glow=0.0,closed=1.0):
    """small processor on the table (secure enclave): black package, gold pins, a padlock standing on it"""
    x,y,z=loc
    pk=prism(rrect(3.0,3.0,0.18,6),0.0,0.36,"pkg",chip_die("pkgm"),0.05); pk.location=loc
    pm=simple("pinm",(0.95,0.70,0.35),0.2,0.05,metal=1.0)
    for k in range(10):
        t=(-1.0+2.0*k/9)*1.2
        for (dx,dy,rz) in ((1.62,t,0),(-1.62,t,0),(t,1.62,math.pi/2),(t,-1.62,math.pi/2)):
            o=prism(rrect(0.30,0.09,0.03,3),0.0,0.05,"pin",pm,0.01); o.location=(x+dx,y+dy,0.0); o.rotation_euler=(0,0,rz)
    gm=simple("dieglow",(0.60,0.30,0.08),0.2,0.0,emit=(1.0,0.45,0.08),es=1.8*glow)
    d=prism(rrect(2.1,2.1,0.12,6),0.36,0.375,"pkgwin",gm); d.location=loc
    return padlock((x,y,0.375),1.55,closed,"lk",0.0)
def paper_sheet(press=1.0):
    """photo paper with a printed fingerprint, pressed onto the button (bends over it)"""
    w,h=4.6,5.4; nu,nv=46,54; V=[];F=[];UV=[]
    for j in range(nv+1):
        for i in range(nu+1):
            x=-w/2+w*i/nu; y=-h/2+h*j/nv
            r=math.hypot(x,y)
            z=TOPZ+0.03+0.012*max(0.0,1-r/0.55)*press+0.25*(1-press)*(1+0.3*math.sin(x))+0.04*max(0.0,abs(x)-1.6)**2
            V.append((x,BY+y+0.9,z)); UV.append((i/nu,j/nv))
    for j in range(nv):
        for i in range(nu):
            a=j*(nu+1)+i; F.append((a,a+1,a+nu+2,a+nu+1))
    o=P(mesh_obj("paper",V,F,[paper_mat("paperm",INKIMG)]))
    uvl=o.data.uv_layers.new(name="UV")
    for poly in o.data.polygons:
        for li in poly.loop_indices: uvl.data[li].uv=UV[o.data.loops[li].vertex_index]
    # print area: fingerprint occupies the middle (uv mapping)
    mp=[n_ for n_ in o.data.materials[0].node_tree.nodes if n_.bl_idname=="ShaderNodeMapping"][0]
    mp.inputs["Scale"].default_value=(1.53,1.5,1); mp.inputs["Location"].default_value=(-0.267,0.0,0)
    sd=o.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.02
    return o
def tick(loc,s,a):
    pts=[Vector((-0.55,0,0.05)),Vector((-0.18,0,-0.38)),Vector((0.62,0,0.55))]
    pp=[]
    for k in range(25):
        t=k/24*min(1.0,a*1.0)*2
        if t<=1: pp.append(pts[0].lerp(pts[1],t))
        else: pp.append(pts[1].lerp(pts[2],t-1))
    pp=[tuple(Vector(loc)+p*s) for p in pp]
    return P(tube(pp,0.11*s,TICKM,"tick",6))
def xmark(loc,s,a):
    g=pop(a); o=[]
    for d in (1,-1):
        o.append(P(tube([tuple(Vector(loc)+Vector((-0.5*d,0,-0.5))*s*g),tuple(Vector(loc)+Vector((0.5*d,0,0.5))*s*g)],0.11*s*g,XM,"xbar",6)))
    return o
def cable():
    """a white charging cable lying on the table near the phone (prop)"""
    pts=catmull([(-24.0,8.0,0.22),(-19.5,12.5,0.22),(-14.0,15.0,0.22),(-8.5,17.6,0.22),(-5.2,16.4,0.22),(-3.6,14.2,0.22)],10)
    tube([tuple(p) for p in pts],0.20,simple("cab",(0.85,0.84,0.80),0.45,0.08,bscale=80.0),"cable",4)
    e=pts[-1]; d=(pts[-1]-pts[-2]).normalized(); ang=math.atan2(d.y,d.x)
    o=prism(rrect(1.6,0.7,0.2,6),0.02,0.48,"plug",simple("plg",(0.88,0.87,0.84),0.35,0.05)); o.location=(e.x+d.x*0.8,e.y+d.y*0.8,0); o.rotation_euler=(0,0,ang)
    o=prism(rrect(0.8,0.28,0.12,4),0.12,0.36,"plugm",STEEL); o.location=(e.x+d.x*1.9,e.y+d.y*1.9,0); o.rotation_euler=(0,0,ang)
def key_prop():
    k=torus(0.9,0.16,(16.5,-2.0,0.16),STEEL,name="keyring",scale=(1,1,1))
    b=prism(rrect(2.4,1.6,0.5,8),0.0,0.24,"keyhead",simple("keyh",(0.80,0.60,0.30),0.25,0.05,metal=1.0),0.05); b.location=(13.8,-1.2,0)
    s=prism(rrect(3.2,0.55,0.06,4),0.0,0.14,"keyblade",simple("keyb",(0.82,0.64,0.34),0.22,0.05,metal=1.0),0.02); s.location=(11.2,-0.6,0); s.rotation_euler=(0,0,math.radians(-12))

# ============================ SCENES ============================
SC=SCN; C=None; ROLL=0.0; PUSH=0.10; ORB=3.0; EXPO=0.0; FSTOP=float(os.environ.get("FST","8.0")); CARDK=1.0
LOC_=True                       # camera given in phone-local coordinates
CON=BL                          # button centre = finger contact point
def lerpC(A,Bc,u):
    return (tuple(Vector(A[0]).lerp(Vector(Bc[0]),u)),tuple(Vector(A[1]).lerp(Vector(Bc[1]),u)),A[2]+(Bc[2]-A[2])*u)
HERO=((4.6,-15.0,10.5),(0.2,-4.0,1.0),34)            # three-quarter view: button low, screen receding, finger from the right
if SC in (1,12):
    if SC==1:
        lift=6.0*(1-sm2(0.0,0.42,T))**1.6; ring=sm2(0.42,0.55,T); wake=sm2(0.50,0.66,T); icons=sm2(0.70,0.98,T)
        C=lerpC(((6.0,-18.5,13.5),(0.3,-3.2,1.0),34),HERO,sm(T)); PUSH=0.0; ORB=5.0
    else:
        lift=0.0; ring=sm2(0.05,0.25,T); wake=sm2(0.22,0.42,T); icons=sm2(0.50,0.85,T)
        C=lerpC(HERO,((6.0,-18.5,13.5),(0.3,-3.2,1.0),34),sm2(0.3,1.0,T)); PUSH=0.0; ORB=4.0
    phone(wake,ring,(0.30,0.72,1.0),icons)
    finger(CON,30.0,172.0,lift)
elif SC==2:
    o,(S0,Z0)=skin_patch(); LOC_=False
    # sweat beads rising out of pores on a few crests (they grow)
    rr=random.Random(9); k=0; tries=0
    while k<55 and tries<20000:
        tries+=1
        u=rr.uniform(0.25,0.85); v=rr.uniform(-0.45,0.35)
        r_=float(fridge(np.array(u),np.array(v)))
        if r_<0.99: continue
        g=sm2(rr.uniform(-0.4,0.6),rr.uniform(0.8,1.3),T)
        if g>0.02:
            vary=0.80+0.4*(0.5+0.5*math.sin(u*23.0+math.cos(v*17.0)*2.0)*math.cos(v*11.0-u*5.0))
            z=Z0+DOME(u,v)+0.42*vary
            sph((u*S0,v*S0,z-0.02),rr.uniform(0.09,0.16)*g,BEAD,(1,1,0.6),24,"sweat")
        k+=1
    _u,_v=0.40,-0.22+0.20*T; _z=Z0+DOME(_u,_v)
    tg=Vector((_u*S0,_v*S0,_z)); cp=tg+Vector((-1.3,-3.5,3.3))
    C=(tuple(cp),tuple(tg),22); PUSH=0.0; ORB=8.0; FSTOP=float(os.environ.get("FST","4.0"))
    os.environ.setdefault("KEY","-8.0,4.5,3.0"); os.environ.setdefault("LGLOSS","1"); os.environ.setdefault("KEYE","1500")
elif SC==3:
    phone(0.0,0.25+0.15*math.sin(T*6.0)**2,(0.55,0.85,1.0),0.0,btn_hole=True)
    z0=chip_stack(sm2(0.0,0.6,T)*0.6+0.4,T,0.0)
    C=((1.45,BY-2.75,TOPZ+2.55),(0,BY,z0+0.25),46); PUSH=0.12; ORB=8.0; FSTOP=float(os.environ.get("FST","5.6"))
elif SC==4:
    phone(0.0,0.0); LOC_=False
    tch=sm2(0.0,0.25,T); dts=sm2(0.18,0.72,T)
    fc=section_model(tch,dts)
    tg=fc+Vector((0.3,0.0,0.55)); C=(tuple(tg+Vector((-0.7,-11.5,0.55))),tuple(tg),56); PUSH=0.10; ORB=4.0; FSTOP=float(os.environ.get("FST","11.0"))
elif SC==5:
    phone(0.0,0.7)
    finger(CON,30.0,172.0,0.0)
    panel_frame(); cmap(rows=min(1.0,T*1.05),lit=1.0)
    C=((3.5,BY-11.0,TOPZ+7.5),(0.2,PANC.y-0.5,PANC.z-0.6),38); PUSH=0.08; ORB=4.0
elif SC==6:
    phone(0.0,0.3)
    sp_=sm2(0.15,1.0,T)
    panel_frame(1.0,None,1.0-0.6*sp_); cmap(rows=1.0,spread=sp_*1.0)
    C=lerpC(((1.5,BY-6.5,TOPZ+6.0),(0.1,PANC.y,PANC.z),38),((6.0,BY-16.5,TOPZ+9.5),(0.2,PANC.y-1.0,PANC.z-1.0),38),sm(T)); PUSH=0.0; ORB=3.0
elif SC==7:
    phone(0.0,0.2)
    fd=sm2(0.25,0.85,T)
    if fd<0.98: cmap(rows=1.0,spread=1.0,fade=fd,lit=1.0-fd)
    beam(1.0,None,0.4*(1-fd))
    ps=minu_pos(); gl=[pop((T-0.08-0.05*i)/0.28) for i in range(len(ps))]
    points(ps,0.15,gl)
    C=((5.0,BY-15.0,TOPZ+9.0),(0.2,PANC.y-0.8,PANC.z-0.6),38); PUSH=0.10; ORB=4.0
elif SC==8:
    phone(0.0,0.0)
    chipL=Vector((-7.2,-3.0,0.0)); cw=W_(chipL)
    cls=sm2(0.70,0.88,T)
    for o in secure_chip(tuple(cw),sm2(0.35,0.8,T),cls): pass
    # points fly along arcs from the map into the chip
    ps0=minu_pos(); ps=[];gl=[]
    for i,p in enumerate(ps0):
        u=sm2(0.05+0.025*i,0.55+0.025*i,T)
        tgt=chipL+Vector((0,-0.2,1.0))
        mid=(p+tgt)*0.5+Vector((0,-1.5,3.0))
        q=(1-u)**2*p+2*(1-u)*u*mid+u*u*tgt
        if u<0.995: ps.append(q); gl.append(1.0-0.6*u)
    if ps: points(ps,0.11,gl,rings=False)
    # little light trails behind the flying points
    for i,p in enumerate(ps0):
        u=sm2(0.05+0.025*i,0.55+0.025*i,T)
        if 0.02<u<0.97:
            tgt=chipL+Vector((0,-0.2,1.0)); mid=(p+tgt)*0.5+Vector((0,-1.5,3.0)); tr=[]
            for k in range(10):
                uu=max(0.0,u-0.12*k/9); tr.append(tuple((1-uu)**2*p+2*(1-uu)*uu*mid+uu*uu*tgt))
            P(tube(tr,0.03,simple("trail",(1.0,0.5,0.1),0.3,0.0,emit=(1.0,0.45,0.08),es=0.9),"trail",2))
    _t=chipL+Vector((2.3,0.6,1.9)); C=(tuple(_t+Vector((1.4,-11.2,4.6))),tuple(_t),30); PUSH=0.10; ORB=-4.0
elif SC==9:
    ok=sm2(0.62,0.80,T)
    phone(0.0,0.6+0.4*ok,(0.55,0.85,1.0) if ok<0.5 else (0.35,1.0,0.45))
    finger(CON,30.0,172.0,0.0)
    beam(1.0,None,0.6)
    cmap(rows=1.0,lit=0.22,scanbar=False,name="ghost")
    sp=minu_pos(); npnt=minu_pos(1.0,None,math.radians(4.0),(0.03,-0.02))
    gi=[pop((T-0.02*i)/0.2) for i in range(len(sp))]
    points(sp,0.15,gi,(1.0,0.55,0.12),"stored",False)
    gn=[pop((T-0.10-0.03*i)/0.2) for i in range(len(sp))]
    points(npnt,0.11,gn,(0.30,0.80,1.0),"newp",True)
    lm=simple("lnk",(0.5,0.9,1.0),0.3,0.0,emit=(0.6,0.95,1.0),es=3.0)
    for i,(a,b) in enumerate(zip(sp,npnt)):
        u=sm2(0.20+0.025*i,0.42+0.025*i,T)
        if u>0.02:
            d=b-a
            ext=a+(b-a)*u
            P(tube([tuple(a+Vector((0,-0.05,0))),tuple(ext+Vector((0,-0.05,0)))],0.035,lm,"link",3))
    if ok>0.01: tick(PANC+Vector((0,-1.2,0.2)),2.4*pop(ok),ok)
    C=((4.0,BY-14.0,TOPZ+8.0),(0.2,PANC.y-1.0,PANC.z-1.4),36); PUSH=0.10; ORB=4.0
elif SC==10:
    pr=sm2(0.0,0.35,T)
    phone(0.0,0.0)
    paper_sheet(pr)
    finger(CON+Vector((0,0,0.06)),30.0,172.0,1.8*(1-pr))
    panel_frame(1.0,None,0.25); cmap(rows=1.0,dark=True)
    xa=sm2(0.50,0.72,T)
    if xa>0.01: xmark(PANC+Vector((0,-1.2,0.0)),2.6,xa)
    C=((4.5,BY-14.5,TOPZ+8.5),(0.2,PANC.y-1.6,PANC.z-2.2),34); PUSH=0.10; ORB=4.0
elif SC==11:
    s=1.0-sm2(0.0,0.80,T)
    lift=4.5*sm2(0.60,1.0,T)
    phone(0.0,0.4+0.6*s)
    finger(CON,30.0,172.0,lift)
    if s>0.02:
        c=BL.lerp(PANC,s)+Vector((0,0,0.0))
        cmap(rows=1.0,shrink=s,c=c,scanbar=False)
        beam(s,c,1.0)
    C=((5.0,BY-14.0,TOPZ+7.0),(0.2,BY+1.5,TOPZ+2.6),34); PUSH=0.10; ORB=4.0
else:
    raise SystemExit("no scene %d"%SC)
if SC!=2:
    cable(); key_prop()
if LOC_:
    C=(tuple(W_(C[0])),tuple(W_(C[1])),C[2])
# slow push-in + slight orbit (camera always moves)
_p=Vector(C[0]); _t=Vector(C[1]); _v=(_p-_t)*(1-PUSH*T); _v.rotate(Matrix.Rotation(math.radians(ORB*(T-0.5)),3,'Z')); C=(tuple(_t+_v),C[1],C[2])

# ---------------- stage, light, camera ----------------
_l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
build_stage(W,S,mat,put,light)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.45'))
FC=Vector(C[1])
if SC==2:
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name.startswith('pool'): o.data.energy=0.0
_kx,_ky,_kz=(float(v) for v in os.environ.get("KEY","-7.5,-2.5,6.5").split(","))
aim(light('AREA',(FC.x+_kx,FC.y+_ky,FC.z+_kz),float(os.environ.get("KEYE","1500")),(1.0,0.84,0.62),5.0),FC)          # warm key, high and to the left
aim(light('AREA',(FC.x+6.0,FC.y+5.0,FC.z+3.0),float(os.environ.get("RIM","900")),(1.0,0.72,0.45),9.0),FC)           # warm rim, back-right
aim(light('AREA',(FC.x+7.0,FC.y-4.0,FC.z+1.0),float(os.environ.get("FIL","220")),(0.70,0.85,1.0),6.0),FC)            # weak cool fill, right
_cp=Vector(C[0]); _cd=(_cp-FC).length
_up=Vector((0,0,1)); _sd0=_up.cross((_cp-FC).normalized()).normalized()
aim(light('AREA',tuple(FC+(_cp-FC)*0.9+_up*_cd*0.55-_sd0*_cd*0.55),float(os.environ.get("LF","1.6"))*_cd*_cd,(1.0,0.96,0.90),max(0.5,_cd*0.5)),FC)   # soft fill from above-left of the lens
def card(pos,tgt,sx,sy,strength,col=(1,1,1)):
    """studio reflector: an emissive panel seen only in reflections, so glass and metal get clean highlights"""
    bpy.ops.mesh.primitive_plane_add(location=pos); o=bpy.context.object; o.scale=(sx,sy,1); o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('Z','Y').to_euler()
    m=simple("card%d"%len(bpy.data.materials),(0,0,0),1.0,0.0,emit=col,es=strength); o.data.materials.append(m)
    o.visible_camera=False; o.visible_diffuse=False; o.visible_shadow=False; o.visible_volume_scatter=False; o.visible_transmission=False
    return o
_cv=(_cp-FC).normalized(); _sd=Vector((0,0,1)).cross(_cv).normalized()
card(tuple(FC+_cv*_cd*0.8+Vector((0,0,_cd*0.9))-_sd*_cd*0.4),FC,_cd*0.45,_cd*0.16,1.1*CARDK)
card(tuple(FC-_cv*_cd*0.3+_sd*_cd*1.0+Vector((0,0,_cd*0.3))),FC,_cd*0.08,_cd*0.8,1.6*CARDK)
card(tuple(FC+_cv*_cd*0.2-_sd*_cd*1.1+Vector((0,0,_cd*0.1))),FC,_cd*0.06,_cd*0.6,0.8*CARDK,(0.85,0.92,1.0))
for o in bpy.data.objects:
    if o.type=='LIGHT':
        o.visible_camera=False; o.visible_transmission=False
        if os.environ.get("LGLOSS","0")!="1": o.visible_glossy=False
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FSTOP)
if ROLL:
    bpy.context.view_layer.update(); _cam.matrix_world=_cam.matrix_world@Matrix.Rotation(math.radians(ROLL),4,'Z')
S.camera.data.clip_start=0.005
S.cycles.transparent_max_bounces=32; S.cycles.transmission_bounces=16; S.cycles.max_bounces=16
S.cycles.sample_clamp_indirect=float(os.environ.get("CLAMP","6"))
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
