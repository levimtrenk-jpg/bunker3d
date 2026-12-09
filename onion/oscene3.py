import bpy, bmesh, math, os, random
from mathutils import Vector, noise, Euler
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
T=CT
W.node_tree.nodes["Background"].inputs[0].default_value=(0.02,0.05,0.06,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.12
OR,OH=0.36,0.40          # onion radius / half height
LAYERS=7

# ============================ node helpers ============================
def NM(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    return m,nt,nt.nodes["Principled BSDF"]
def N(nt,kind,**kw):
    n=nt.nodes.new(kind)
    for k,v in kw.items():
        if k in ("operation","data_type","blend_type","interpolation"): setattr(n,k,v)
        else: n.inputs[k].default_value=v
    return n
def L(nt,a,b): nt.links.new(a,b)
def ramp(nt,stops,interp='LINEAR'):
    r=nt.nodes.new("ShaderNodeValToRGB"); cr=r.color_ramp; cr.interpolation=interp
    while len(cr.elements)<len(stops): cr.elements.new(0.5)
    for e,(p,c) in zip(cr.elements,stops): e.position=p; e.color=(*c,1)
    return r
def math_(nt,op,a=None,b=None,va=None,vb=None):
    n=nt.nodes.new("ShaderNodeMath"); n.operation=op
    if a is not None: L(nt,a,n.inputs[0])
    elif va is not None: n.inputs[0].default_value=va
    if b is not None: L(nt,b,n.inputs[1])
    elif vb is not None: n.inputs[1].default_value=vb
    return n.outputs[0]

# ============================ materials ============================
def skin_mat(name,frost=0.0):
    """red-onion skin: satin, meridian streaks (noise in angle space), fine pores; optional frost coat"""
    m,nt,b=NM(name)
    tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    ang=math_(nt,'ARCTAN2',sx.outputs["Y"],sx.outputs["X"])
    cb=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'MULTIPLY',ang,vb=9.0),cb.inputs["X"]); L(nt,math_(nt,'MULTIPLY',sx.outputs["Z"],vb=1.3),cb.inputs["Y"])
    n=N(nt,"ShaderNodeTexNoise",Scale=5.0,Detail=10.0,Roughness=0.65); L(nt,cb.outputs[0],n.inputs["Vector"])
    cr=ramp(nt,[(0.25,(0.10,0.008,0.05)),(0.5,(0.30,0.025,0.13)),(0.68,(0.46,0.06,0.22)),(0.85,(0.62,0.22,0.34))])
    L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    fine=N(nt,"ShaderNodeTexNoise",Scale=220.0,Detail=6.0); L(nt,tc.outputs["Object"],fine.inputs["Vector"])
    h=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',fine.outputs["Fac"],vb=0.25))
    bm=N(nt,"ShaderNodeBump",Strength=0.5,Distance=0.012); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    col=cr.outputs["Color"]; b.inputs["Roughness"].default_value=0.32; b.inputs["Coat Weight"].default_value=0.5; b.inputs["Coat Roughness"].default_value=0.2
    if frost>0:
        fn=N(nt,"ShaderNodeTexNoise",Scale=38.0,Detail=12.0,Roughness=0.75); L(nt,tc.outputs["Object"],fn.inputs["Vector"])
        fr=ramp(nt,[(0.50,(0,0,0)),(0.66,(1,1,1))]); L(nt,fn.outputs["Fac"],fr.inputs["Fac"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,fr.outputs["Color"],mx.inputs[0]); L(nt,col,mx.inputs[6]); mx.inputs[7].default_value=(0.86,0.94,1.0,1)
        col=mx.outputs[2]
        rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.3; rr.inputs["To Max"].default_value=0.75
        L(nt,fr.outputs["Color"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    L(nt,col,b.inputs["Base Color"])
    return m
def cut_mat(name,frost=0.0):
    """wet cut face. UV.x = 0 at the core .. 1 at the skin. each layer: purple outer membrane fading into pale juicy flesh"""
    m,nt,b=NM(name)
    tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["UV"],sx.inputs[0]); u=sx.outputs["X"]
    band=math_(nt,'FRACT',math_(nt,'MULTIPLY',u,vb=float(LAYERS)))
    cr=ramp(nt,[(0.0,(0.12,0.01,0.06)),(0.05,(0.80,0.74,0.72)),(0.5,(0.90,0.84,0.80)),(0.84,(0.86,0.70,0.76)),(0.93,(0.50,0.08,0.28)),(0.98,(0.30,0.02,0.15)),(1.0,(0.12,0.01,0.06))])
    L(nt,band,cr.inputs["Fac"])
    # the purple gets stronger toward the outside, the heart is pale yellow-green
    dr=ramp(nt,[(0.0,(0.80,0.84,0.40)),(0.10,(0.95,0.93,0.66)),(0.16,(1.0,1.0,1.0)),(0.6,(1.0,0.97,0.97)),(0.93,(1.0,0.86,0.92)),(0.975,(0.5,0.12,0.3)),(1.0,(0.22,0.02,0.10))]); L(nt,u,dr.inputs["Fac"])
    m2=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); m2.inputs[0].default_value=1.0
    L(nt,cr.outputs["Color"],m2.inputs[6]); L(nt,dr.outputs["Color"],m2.inputs[7])
    # juicy cell structure: radial fibres + tiny cells + blotches of translucency
    cb=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'MULTIPLY',sx.outputs["Y"],vb=260.0),cb.inputs["X"]); L(nt,math_(nt,'MULTIPLY',u,vb=7.0),cb.inputs["Y"])
    fib=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=6.0); L(nt,cb.outputs[0],fib.inputs["Vector"])
    cells=N(nt,"ShaderNodeTexVoronoi",Scale=420.0); L(nt,tc.outputs["Object"],cells.inputs["Vector"])
    blot=N(nt,"ShaderNodeTexNoise",Scale=14.0,Detail=5.0); L(nt,tc.outputs["Object"],blot.inputs["Vector"])
    tex=math_(nt,'ADD',math_(nt,'MULTIPLY',fib.outputs["Fac"],vb=0.5),math_(nt,'ADD',math_(nt,'MULTIPLY',cells.outputs["Distance"],vb=0.5),math_(nt,'MULTIPLY',blot.outputs["Fac"],vb=0.4)))
    tr=ramp(nt,[(0.35,(0.72,0.66,0.68)),(0.9,(1.05,1.05,1.05))]); L(nt,tex,tr.inputs["Fac"])
    m3=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); m3.inputs[0].default_value=1.0; L(nt,m2.outputs[2],m3.inputs[6]); L(nt,tr.outputs["Color"],m3.inputs[7]); col=m3.outputs[2]
    bm=N(nt,"ShaderNodeBump",Strength=0.35,Distance=0.004); L(nt,tex,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.08; rr.inputs["To Max"].default_value=0.38; L(nt,blot.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value=0.7; b.inputs["Coat Roughness"].default_value=0.08
    b.inputs["Subsurface Weight"].default_value=0.55; b.inputs["Subsurface Radius"].default_value=(0.9,0.5,0.6); b.inputs["Subsurface Scale"].default_value=0.035
    if frost>0:
        fn=N(nt,"ShaderNodeTexNoise",Scale=55.0,Detail=12.0,Roughness=0.8); L(nt,tc.outputs["Object"],fn.inputs["Vector"])
        fr=ramp(nt,[(0.42,(0,0,0)),(0.62,(1,1,1))]); L(nt,fn.outputs["Fac"],fr.inputs["Fac"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,math_(nt,'MULTIPLY',fr.outputs["Color"],vb=frost),mx.inputs[0]); L(nt,col,mx.inputs[6]); mx.inputs[7].default_value=(0.78,0.88,0.96,1)
        col=mx.outputs[2]
        r2=N(nt,"ShaderNodeMapRange"); r2.inputs["To Min"].default_value=0.2; r2.inputs["To Max"].default_value=0.8; L(nt,fr.outputs["Color"],r2.inputs["Value"]); L(nt,r2.outputs["Result"],b.inputs["Roughness"])
        b.inputs["Coat Weight"].default_value=0.2
    L(nt,col,b.inputs["Base Color"])
    return m
def paper_mat():
    m,nt,b=NM("paper")
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(40,40,3)
    L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=10.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    cr=ramp(nt,[(0.3,(0.30,0.13,0.05)),(0.55,(0.62,0.36,0.16)),(0.8,(0.80,0.58,0.32))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.8,Distance=0.01); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.7; return m
def wood_mat(name,dark=(0.16,0.07,0.03),mid=(0.42,0.21,0.09),lite=(0.62,0.36,0.17)):
    m,nt,b=NM(name)
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(0.5,9.0,9.0)
    L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.6,Detail=9.0,Roughness=0.62,Distortion=1.2); L(nt,mp.outputs[0],n.inputs["Vector"])
    mp2=N(nt,"ShaderNodeMapping"); mp2.inputs["Scale"].default_value=(2.0,90.0,90.0); L(nt,tc.outputs["Object"],mp2.inputs["Vector"])
    f=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=4.0); L(nt,mp2.outputs[0],f.inputs["Vector"])
    v=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',f.outputs["Fac"],vb=0.5),vb=0.22))
    cr=ramp(nt,[(0.30,dark),(0.47,mid),(0.60,lite),(0.72,mid)]); L(nt,v,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.006); L(nt,v,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.28; rr.inputs["To Max"].default_value=0.55; L(nt,v,rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value=0.15; return m
def stone_mat():
    m,nt,b=NM("stone")
    tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=120.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=10.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.0,(0.35,0.36,0.36)),(0.06,(0.035,0.045,0.05)),(1.0,(0.02,0.028,0.032))]); L(nt,v.outputs["Distance"],cr.inputs["Fac"])
    cr2=ramp(nt,[(0.35,(0.6,0.6,0.6)),(0.7,(1.4,1.4,1.4))]); L(nt,n.outputs["Fac"],cr2.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.0; L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,cr2.outputs["Color"],mx.inputs[7])
    L(nt,mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.42; b.inputs["Coat Weight"].default_value=0.1; return m
def tile_mat(i):
    r=random.Random(i); k=r.uniform(0.75,1.2)
    m,nt,b=NM("tile%d"%i); b.inputs["Base Color"].default_value=(0.006*k,0.085*k,0.10*k,1); b.inputs["Roughness"].default_value=0.08; b.inputs["Coat Weight"].default_value=1.0
    tc=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise",Scale=4.0,Detail=3.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    bm=N(nt,"ShaderNodeBump",Strength=0.12,Distance=0.05); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); return m
def cloth_mat():
    m,nt,b=NM("cloth"); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexWave",Scale=160.0,Distortion=0.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,1.5708); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    w2=N(nt,"ShaderNodeTexWave",Scale=160.0,Distortion=0.0); L(nt,mp.outputs[0],w2.inputs["Vector"])
    h=math_(nt,'MULTIPLY',w.outputs["Fac"],w2.outputs["Fac"])
    st=N(nt,"ShaderNodeTexWave",Scale=3.2,Distortion=0.0); L(nt,tc.outputs["Object"],st.inputs["Vector"])
    cr=ramp(nt,[(0.45,(0.80,0.74,0.62)),(0.55,(0.62,0.10,0.07))],'CONSTANT'); L(nt,st.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.9,Distance=0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.9
    b.inputs["Sheen Weight"].default_value=0.5; return m
def simple(name,col,rough=0.4,bump=0.2,bscale=120.0,coat=0.0,metal=0.0,trans=0.0,ior=1.45,emit=None,es=0.0):
    m,nt,b=NM(name); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat
    b.inputs["Metallic"].default_value=metal; b.inputs["Transmission Weight"].default_value=trans; b.inputs["IOR"].default_value=ior
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    if bump>0:
        tc=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise",Scale=bscale,Detail=8.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
        bm=N(nt,"ShaderNodeBump",Strength=bump,Distance=0.01); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def steel_mat():
    m,nt,b=NM("steel"); b.inputs["Base Color"].default_value=(0.72,0.74,0.77,1); b.inputs["Metallic"].default_value=1.0
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.0,400.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.0,Detail=3.0); L(nt,mp.outputs[0],n.inputs["Vector"])        # brushed along the blade
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.16; rr.inputs["To Max"].default_value=0.34; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    bm=N(nt,"ShaderNodeBump",Strength=0.06,Distance=0.002); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); return m

SKIN=skin_mat("skin"); SKINF=skin_mat("skinF",1.0); CUT=cut_mat("cut"); CUTF=cut_mat("cutF",0.8); PAPER=paper_mat()
WOOD=wood_mat("wood"); HANDLE=wood_mat("handle",(0.03,0.015,0.01),(0.09,0.04,0.02),(0.16,0.08,0.04)); STONE=stone_mat(); STEEL=steel_mat(); CLOTH=cloth_mat()
ROOT=simple("root",(0.50,0.40,0.26),0.8,0.8,300); ICE=simple("ice",(0.85,0.95,1.0),0.06,0.3,25,coat=1.0,trans=0.95,ior=1.31)
HOAR=simple("hoar",(0.92,0.97,1.0),0.35,0.0,trans=0.35,ior=1.31,coat=0.6)
RINGM=simple("ringm",(0.80,0.70,0.72),0.14,0.35,260,coat=0.8)
RINGM.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.5
RINGM.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value=0.03
JUICE=simple("juice",(1.0,0.97,0.95),0.02,0.0,trans=1.0,ior=1.34); GARLIC=simple("garlic",(0.90,0.86,0.78),0.45,0.5,60,coat=0.2)
CERAM=simple("ceram",(0.72,0.30,0.14),0.18,0.25,14,coat=0.9); GROUT=simple("grout",(0.30,0.32,0.30),0.9,0.6,200)
OILG=simple("oil",(0.42,0.50,0.06),0.03,0.0,trans=0.9,ior=1.47,coat=1.0); CORK=simple("cork",(0.55,0.38,0.2),0.8,0.9,150)
LEAF=simple("leaf",(0.06,0.30,0.05),0.4,0.5,60,coat=0.3); CHILI=simple("chili",(0.65,0.03,0.02),0.15,0.2,40,coat=0.9)

# ============================ geometry ============================
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    return o
def bulb_mesh(R=OR,H=OH,seed=0,half=True,seg=96):
    """teardrop onion bulb (deformed sphere, slightly irregular). half=True → cut at local y=0, cap = material slot 1"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2); o=bpy.context.object; me=o.data
    bm_=bmesh.new(); bm_.from_mesh(me)
    for v in bm_.verts:
        x,y,z=v.co; t=max(0.0,z)
        g=1.0-0.86*(t**2.2)                       # taper to the neck
        zz=z*H+0.30*H*(t**3)                       # stretch the top
        if z<-0.75: zz=-0.75*H+(z+0.75)*H*0.55     # flatten the root end
        a=math.atan2(y,x); lobes=1.0+0.018*math.sin(3*a+seed)+0.012*math.sin(7*a+seed*2)
        nz=noise.noise(Vector((x*1.5+seed,y*1.5,z*1.5)))*0.025
        v.co=(x*R*g*lobes*(1+nz),y*R*g*lobes*(1+nz),zz)
    if half:
        bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)   # keep y>=0
        be=[e for e in bm_.edges if e.is_boundary]
        # ordered boundary loop
        adj={}
        for e in be:
            v0,v1=e.verts; adj.setdefault(v0,[]).append(v1); adj.setdefault(v1,[]).append(v0)
        start=be[0].verts[0]; loop=[start]; prev=None; cur=start
        while True:
            nx=[v for v in adj[cur] if v is not prev]
            if not nx: break
            nxt=nx[0]
            if nxt is start: break
            loop.append(nxt); prev,cur=cur,nxt
            if len(loop)>5000: break
        cz=-0.06*H; NL=LAYERS; K=NL*14; uvl=bm_.loops.layers.uv.verify()
        rings=[loop]; tv={v:1.0 for v in loop}
        for k in range(1,K):
            t=1.0-k/K; fr=(t*NL)%1.0
            bulge=0.011*R*(math.sin(math.pi*fr)**0.35) if t>1.0/NL else 0.006*R      # every layer is a little cushion, grooves between
            step=0.004*R*int(t*NL)                                                   # inner layers sit a hair lower: the knife dragged them
            rg=[]
            for v in loop:
                nv=bm_.verts.new((v.co.x*t,-bulge+step*0.0,cz+(v.co.z-cz)*t)); tv[nv]=t; rg.append(nv)
            rings.append(rg)
        cv=bm_.verts.new((0,-0.006*R,cz)); tv[cv]=0.0
        n_=len(loop); caps=[]
        for k in range(K-1):
            A,B=rings[k],rings[k+1]
            for i in range(n_):
                try: caps.append(bm_.faces.new((A[i],A[(i+1)%n_],B[(i+1)%n_],B[i])))
                except Exception: pass
        for i in range(n_):
            try: caps.append(bm_.faces.new((rings[-1][i],rings[-1][(i+1)%n_],cv)))
            except Exception: pass
        for f in caps:
            f.material_index=1; f.smooth=True
            for l in f.loops: l[uvl].uv=(tv[l.vert],math.atan2(l.vert.co.z-cz,l.vert.co.x)/6.2832+0.5)
        bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces[:])
    bm_.normal_update(); bm_.to_mesh(me); bm_.free()
    for p in me.polygons:
        if p.material_index==0: p.use_smooth=True
    return o
def onion_half(loc,rot,frost=False,seed=0,roots=True):
    o=bulb_mesh(seed=seed); o.data.materials.append(SKINF if frost else SKIN); o.data.materials.append(CUTF if frost else CUT)
    o.location=loc; o.rotation_euler=rot
    # dry neck stub + root plate & hairs, parented so they follow the tilt
    kids=[]
    bpy.ops.mesh.primitive_cone_add(radius1=0.034,radius2=0.006,depth=0.13,location=(0,0.02,OH*1.30+0.035),vertices=20); c=smooth(bpy.context.object); put(c,PAPER); kids.append(c)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05,location=(0,0.02,-OH*0.89)); p=smooth(bpy.context.object); p.scale=(1,0.7,0.35); put(p,ROOT); kids.append(p)
    r=random.Random(seed)
    if roots:
        for i in range(46):
            a=r.uniform(0,math.pi); ln=r.uniform(0.03,0.09); s=Vector((0.03*math.cos(a),0.02+0.02*math.sin(a),-OH*0.90)); e=s+Vector((math.cos(a)*ln*0.7,math.sin(a)*ln*0.5,-ln*0.6))
            d=e-s; bpy.ops.mesh.primitive_cone_add(radius1=0.0018,radius2=0.0006,depth=d.length,location=(s+e)/2,vertices=5); q=bpy.context.object; q.rotation_euler=d.to_track_quat('Z','Y').to_euler(); put(q,ROOT); kids.append(q)
    for k in kids: k.parent=o
    return o
def onion_whole(loc,s=1.0,rz=0.0,seed=0,tilt=0.0):
    o=bulb_mesh(seed=seed,half=False,seg=48); put(o,SKIN); o.location=loc; o.scale=(s,s,s); o.rotation_euler=(tilt,0,rz)
    bpy.ops.mesh.primitive_cone_add(radius1=0.05,radius2=0.01,depth=0.16,location=(0,0,OH*1.30+0.05),vertices=16); c=smooth(bpy.context.object); put(c,PAPER); c.parent=o
    return o
def peel(loc,rot,s=1.0,seed=0):
    """a curled flake of dry skin: patch of a sphere shell"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=0.2*s); o=bpy.context.object; me=o.data
    bm_=bmesh.new(); bm_.from_mesh(me)
    bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0,0,-0.13*s),plane_no=(0,0,1),clear_outer=True)
    bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0.03*s,0,0),plane_no=(1,0.3,0),clear_outer=True)
    bm_.to_mesh(me); bm_.free(); smooth(o)
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.004
    o.location=loc; o.rotation_euler=rot; put(o,SKIN if seed%2 else PAPER); return o
def ring(loc,rad,rot=(0,0,0),th=0.02,nest=3):
    """onion slice: nested flat rings (rectangular section), purple outer edge on each"""
    r0=rad
    for k in range(nest):
        w=r0*0.17; prof=[(r0-w,0.0),(r0,0.0),(r0+0.002,0.004),(r0+0.002,th*2-0.004),(r0,th*2),(r0-w,th*2),(r0-w-0.001,th),(r0-w,0.0)]
        o=lathe("slice",prof,RINGM,loc=loc); 
        o2=lathe("sliceskin",[(r0+0.001,0.002),(r0+0.0045,0.004),(r0+0.0045,th*2-0.004),(r0+0.001,th*2-0.002)],SKIN,loc=loc)
        r0=r0-w-0.012-0.004*k
        if r0<0.03: break
def droplet(loc,r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=16,ring_count=8); o=smooth(bpy.context.object); o.scale=(1,1,0.45); put(o,JUICE)
def garlic(loc,s=1.0,seed=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24); o=bpy.context.object
    for v in o.data.vertices:
        x,y,z=v.co; a=math.atan2(y,x); t=max(0,z); lob=1+0.10*abs(math.sin(3*a+seed))*(1-abs(z)); g=1-0.9*t**1.6
        v.co=(x*0.17*s*g*lob,y*0.17*s*g*lob,(z*0.13+0.16*t**2.5)*s)
    smooth(o); o.location=loc; put(o,GARLIC); return o
def knife(loc,rot,L_=0.95):
    me=bpy.data.meshes.new("bl"); P=[(-0.08,0.26),(0.55,0.26),(0.80,0.20),(0.96,0.07),(0.99,0.0),(0.80,0.0),(-0.08,0.0)]
    me.from_pydata([(p[0]*L_,0,p[1]) for p in P],[],[tuple(range(len(P)))[::-1]]); me.update()
    o=bpy.data.objects.new("bl",me); bpy.context.collection.objects.link(o)
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.012; sd.offset=0
    bv=o.modifiers.new("b","BEVEL"); bv.width=0.0045; bv.segments=3
    put(o,STEEL)
    h=box("hd",(-0.30*L_,0,0.15),(0.44*L_,0.055,0.11),HANDLE,0.025); h.parent=o
    bo=box("bolster",(-0.085*L_,0,0.14),(0.035,0.06,0.20),STEEL,0.01); bo.parent=o
    for xr in (-0.42,-0.30,-0.18):
        for sy in (-1,1):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.014,depth=0.004,location=(xr*L_,sy*0.028,0.15),rotation=(math.pi/2,0,0)); r=bpy.context.object; put(r,STEEL); r.parent=o
    o.location=loc; o.rotation_euler=rot; return o
def frost_shards(parent_loc,rot,n,seed=1,face=True):
    """hoar frost: thousands of tiny ice grains hugging the surface, denser in patches, plus a few small needles"""
    r=random.Random(seed); e=Euler(rot).to_matrix(); bm_=bmesh.new()
    for i in range(n*22):
        if face and r.random()<0.5:
            t=r.random()**0.5; a=r.uniform(0,6.283); zt=math.sin(a); k=1.25 if zt>0 else 0.9
            p=Vector((math.cos(a)*OR*t*0.97,-0.012*OR,-0.06*OH+zt*OH*k*t*0.9)); nrm=Vector((0,-1,0))
        else:
            a=r.uniform(0.0,math.pi); zz=r.uniform(-0.85,0.95); tt=max(0,zz); g=1-0.86*tt**2.2
            zc=zz*OH+0.30*OH*tt**3 if zz>-0.75 else -0.75*OH+(zz+0.75)*OH*0.55
            cs=math.sqrt(max(0.0,1-zz*zz)) if zz<0 else 1.0
            p=Vector((math.cos(a)*OR*g*cs,math.sin(a)*OR*g*cs,zc)); nrm=Vector((math.cos(a),math.sin(a),0.2))
        if noise.noise(p*9+Vector((seed,0,0)))<-0.12: continue           # patchy
        nrm.normalize(); needle=r.random()<0.035
        sz=r.uniform(0.0025,0.007); ln=r.uniform(0.012,0.03) if needle else sz
        res=bmesh.ops.create_cube(bm_,size=1.0)
        q=Euler((r.uniform(0,3),r.uniform(0,3),r.uniform(0,3))).to_matrix() if not needle else nrm.to_track_quat('Z','Y').to_matrix()
        for v in res["verts"]:
            c=Vector((v.co.x*sz,v.co.y*sz,v.co.z*ln*(2 if needle else 1)))
            if needle and v.co.z>0: c.x*=0.15; c.y*=0.15
            v.co=e@(p+nrm*ln*0.6+q@c)+Vector(parent_loc)
    me=bpy.data.meshes.new("frost"); bm_.to_mesh(me); bm_.free(); o=bpy.data.objects.new("frost",me); bpy.context.collection.objects.link(o); put(o,HOAR)
def ice_cube(loc,s=0.11,rz=0.0):
    o=box("icec",loc,(s,s,s),ICE,s*0.22,rot=(0.1,0.05,rz)); return o
def smoke(loc,w,h,col=(0.78,0.92,0.30),dens=3.0,es=0.7,seed=0.0):
    """one wispy rising plume: noise-shaped density inside a box domain, thin at the base, opening and curling upward"""
    bpy.ops.mesh.primitive_cube_add(size=2,location=(loc[0],loc[1],loc[2]+h/2)); o=bpy.context.object; o.scale=(w,w*0.6,h/2); o.name="smoke"
    m=bpy.data.materials.new("smoke"); m.use_nodes=True; nt=m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out=nt.nodes.new("ShaderNodeOutputMaterial"); v=nt.nodes.new("ShaderNodeVolumePrincipled")
    tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])       # -1..1 in the box
    z01=math_(nt,'ADD',math_(nt,'MULTIPLY',sx.outputs["Z"],vb=0.5),vb=0.5)
    # swaying centre line
    sway=math_(nt,'MULTIPLY',math_(nt,'SINE',math_(nt,'ADD',math_(nt,'MULTIPLY',z01,vb=5.0),vb=seed)),math_(nt,'MULTIPLY',z01,vb=0.45))
    dx=math_(nt,'SUBTRACT',sx.outputs["X"],sway)
    rad=math_(nt,'SQRT',math_(nt,'ADD',math_(nt,'POWER',dx,vb=2.0),math_(nt,'POWER',sx.outputs["Y"],vb=2.0)))
    width=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'POWER',z01,vb=0.7),vb=0.62),vb=0.10)
    core=math_(nt,'SUBTRACT',va=1.0,b=math_(nt,'DIVIDE',rad,width)); core=math_(nt,'MAXIMUM',core,vb=0.0)
    fade=math_(nt,'MULTIPLY',math_(nt,'MINIMUM',math_(nt,'MULTIPLY',z01,vb=8.0),vb=1.0),math_(nt,'MINIMUM',math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=z01),vb=3.0),vb=1.0))
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.0,0.75); mp.inputs["Location"].default_value=(seed,0,-T*1.6); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=3.2,Detail=10.0,Roughness=0.7,Distortion=3.5); L(nt,mp.outputs[0],n.inputs["Vector"])
    nn=N(nt,"ShaderNodeMapRange"); nn.inputs["From Min"].default_value=0.45; nn.inputs["From Max"].default_value=0.66; L(nt,n.outputs["Fac"],nn.inputs["Value"])
    edge=math_(nt,'MULTIPLY',math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',va=1.0,b=math_(nt,'POWER',math_(nt,'ABSOLUTE',sx.outputs["X"]),vb=1.6)),vb=0.0),math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',va=1.0,b=math_(nt,'POWER',math_(nt,'ABSOLUTE',sx.outputs["Y"]),vb=1.6)),vb=0.0))
    d=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',nn.outputs["Result"],math_(nt,'POWER',core,vb=2.2)),fade),edge),vb=dens)
    L(nt,d,v.inputs["Density"]); v.inputs["Color"].default_value=(*col,1); v.inputs["Emission Color"].default_value=(*col,1); L(nt,math_(nt,"MULTIPLY",d,vb=es*0.04),v.inputs["Emission Strength"])
    v.inputs["Anisotropy"].default_value=0.3
    L(nt,v.outputs["Volume"],out.inputs["Volume"]); o.data.materials.append(m); return o
def cold_mist(loc,sx_,sy_,h):
    bpy.ops.mesh.primitive_cube_add(size=2,location=(loc[0],loc[1],loc[2]+h/2)); o=bpy.context.object; o.scale=(sx_,sy_,h/2)
    m=bpy.data.materials.new("mist"); m.use_nodes=True; nt=m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out=nt.nodes.new("ShaderNodeOutputMaterial"); v=nt.nodes.new("ShaderNodeVolumePrincipled")
    tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.5,Detail=8.0,Distortion=1.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    nn=N(nt,"ShaderNodeMapRange"); nn.inputs["From Min"].default_value=0.45; nn.inputs["From Max"].default_value=0.75; L(nt,n.outputs["Fac"],nn.inputs["Value"])
    top=math_(nt,'POWER',math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=sx.outputs["Z"]),vb=0.5),vb=0.0),vb=2.5)
    rad=math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',va=1.0,b=math_(nt,'SQRT',math_(nt,'ADD',math_(nt,'POWER',sx.outputs["X"],vb=2.0),math_(nt,'POWER',sx.outputs["Y"],vb=2.0)))),vb=0.0)
    L(nt,math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',nn.outputs["Result"],top),rad),vb=1.3),v.inputs["Density"])
    v.inputs["Color"].default_value=(0.8,0.93,1.0,1); v.inputs["Emission Color"].default_value=(0.55,0.8,1.0,1); v.inputs["Emission Strength"].default_value=0.0
    L(nt,v.outputs["Volume"],out.inputs["Volume"]); o.data.materials.append(m)

# ============================ kitchen set ============================
def kitchen(wall_y=2.3):
    box("counter",(0,0.3,-0.22),(9,5.2,0.2),STONE,0.03)
    box("grout",(0,wall_y+0.06,1.6),(9,0.08,4.4),GROUT,0.0)
    tm=[tile_mat(i) for i in range(6)]; r=random.Random(2); ts=0.34
    for ix in range(-12,13):
        for iz in range(0,12):
            box("tl",(ix*ts+(ts/2 if iz%2 else 0),wall_y,-0.10+ts*0.5*0.5+iz*ts*0.5),(ts-0.012,0.05,ts*0.5-0.012),tm[r.randrange(6)],0.012)   # subway tiles
    # wooden shelf with jars, blurred in the back
    box("shelf",(0.2,wall_y-0.22,1.95),(3.2,0.36,0.06),WOOD,0.012)
    for k,(x,c) in enumerate(((-0.9,(0.8,0.5,0.1)),(-0.45,(0.5,0.1,0.08)),(0.1,(0.75,0.7,0.5)),(0.6,(0.2,0.35,0.1)),(1.1,(0.6,0.3,0.1)))):
        lathe("jar%d"%k,[(0.0,0.0),(0.12,0.0),(0.13,0.02),(0.13,0.26),(0.10,0.30),(0.10,0.34),(0.0,0.34)],simple("jg%d"%k,c,0.05,0.0,trans=0.55,coat=1.0),loc=(x,wall_y-0.22,1.98))
        lathe("lid%d"%k,[(0.0,0.0),(0.11,0.0),(0.11,0.04),(0.0,0.04)],CORK,loc=(x,wall_y-0.22,2.32))
def board(x=0,y=-0.1):
    b=box("board",(x,y,-0.07),(2.7,1.7,0.10),WOOD,0.03); return b
def decor(left=True):
    r=random.Random(4)
    # ceramic bowl with small onions
    lathe("bowl",[(0.0,0.0),(0.2,0.0),(0.34,0.07),(0.44,0.22),(0.46,0.30),(0.42,0.30),(0.30,0.11),(0.0,0.06)],CERAM,loc=(-0.95,1.15,-0.12))
    for i,(dx,dy,dz) in enumerate(((-0.12,0,0.14),(0.13,0.05,0.14),(0.0,-0.1,0.3))): onion_whole((-0.95+dx,1.15+dy,dz),0.5,r.uniform(0,3),i,r.uniform(-0.5,0.5))
    garlic((1.05,0.95,0.0),1.0,1); garlic((0.8,1.2,-0.02),0.8,3)
    for i in range(3):   # cloves
        bpy.ops.mesh.primitive_uv_sphere_add(location=(1.45+0.1*i,0.62-0.05*i,-0.09)); c=smooth(bpy.context.object); c.scale=(0.035,0.06,0.03); c.rotation_euler=(0,0,r.uniform(0,3)); put(c,GARLIC)
    lathe("oil",[(0.0,0.0),(0.085,0.0),(0.09,0.02),(0.09,0.36),(0.035,0.50),(0.032,0.66),(0.04,0.67),(0.0,0.67)],OILG,loc=(1.55,1.6,-0.12))
    lathe("oilcork",[(0.0,0.0),(0.03,0.0),(0.034,0.05),(0.0,0.05)],CORK,loc=(1.55,1.6,0.55))
    t=box("towel",(1.2,-0.15,-0.105),(0.75,1.0,0.03),CLOTH,0.012,rot=(0,0,0.3))
    # chili + herb sprigs
    for i in range(2):
        bpy.ops.mesh.primitive_cone_add(radius1=0.03,radius2=0.004,depth=0.26,location=(-1.35+0.1*i,0.35-0.12*i,-0.09),rotation=(math.pi/2,0,0.6+0.5*i),vertices=16); put(smooth(bpy.context.object),CHILI)
    for i in range(14):
        a=r.uniform(-0.6,0.6); bpy.ops.mesh.primitive_uv_sphere_add(location=(-1.2+r.uniform(-0.18,0.18),-0.45+r.uniform(-0.15,0.15),-0.105+0.004*i)); lf=smooth(bpy.context.object); lf.scale=(0.07,0.03,0.004); lf.rotation_euler=(r.uniform(-0.2,0.2),0,r.uniform(0,3)); put(lf,LEAF)
def lights(warm=1.0,cool=1.0):
    for loc,e,col,size,tg in (((-3.6,-1.6,3.2),420*warm,(1.0,0.80,0.58),1.6,(0,0,0.3)),      # key: warm window light, left
                              ((3.2,-3.0,1.2),45*cool,(0.55,0.78,1.0),3.5,(0,0,0.4)),         # weak cool fill, right
                              ((2.2,1.9,1.6),260,(1.0,0.72,0.42),1.2,(0,-0.2,0.4)),            # warm rim from behind
                              ((0,0.6,3.4),22,(0.6,0.9,1.0),4.0,(0,2.3,1.2))):                # wall wash so the tiles glow
        aim(light('AREA',loc,e,col,size),tg)
def post():
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageChops
        im=Image.open(OUT).convert('RGB'); w,h=im.size
        v=Image.new('L',(w,h),0); d=ImageDraw.Draw(v); d.ellipse((-w*0.35,-h*0.12,w*1.35,h*1.12),fill=255); v=v.filter(ImageFilter.GaussianBlur(w*0.16))
        dark=im.point(lambda p:int(p*0.42)); im=Image.composite(im,dark,v)
        gl=im.filter(ImageFilter.GaussianBlur(w*0.02)).point(lambda p:int(max(0,p-170)*0.9)); im=ImageChops.screen(im,gl)      # soft bloom on highlights
        im.save(OUT)
        if os.environ.get('JPG'): im.save(OUT[:-4]+'.jpg',quality=90); os.remove(OUT)
    except Exception as e: print("post skipped",e)

# ============================ SCENES ============================
if SCN==1:   # HOOK: same knife, two onions. the warm one pours gas, the frozen one barely breathes
    kitchen(); board(0,-0.1); decor()
    for cx,frost,sd in ((-0.56,False,1),(0.60,True,5)):
        back=onion_half((cx+0.05,0.30,OH*0.89),(0,0,math.radians(-22 if cx<0 else 18)),frost,sd)                       # standing half, face 3/4 to camera
        rot=(math.radians(-62),0,math.radians(14 if cx<0 else -12)); loc=(cx-0.02,-0.42,OR*0.93)
        onion_half(loc,rot,frost,sd+1)                                                                                  # fallen half, wet face up
        if frost:
            frost_shards(loc,rot,260,seed=3); frost_shards((cx+0.05,0.30,OH*0.89),(0,0,math.radians(18)),200,seed=4)
    # warm gas: three plumes that merge
    g=0.06+0.94*sm((T-0.12)/0.45)
    smoke((-0.55,-0.1,0.6),0.75,2.3*g,dens=60.0,seed=0.0); smoke((-0.40,0.05,0.75),0.42,1.8*g,dens=55.0,seed=2.1); smoke((-0.80,-0.2,0.5),0.36,1.6*g,dens=48.0,seed=4.2)
    smoke((0.60,-0.40,0.42),0.12,0.42,dens=22.0,seed=1.3)                                                                # cold: a tiny puff
    cold_mist((0.62,-0.2,-0.02),0.95,0.9,0.5)
    for i,(x,y,rz) in enumerate(((1.02,-0.62,0.3),(1.12,-0.42,1.1),(0.92,-0.80,0.7),(0.25,-0.86,0.2))): ice_cube((x,y,0.035),0.10+0.01*i,rz)
    A=((-0.95,-0.62,1.12),(-22,5,-4)); B=((-0.95,-0.62,0.02),(-22,5,-4)); C=((-0.38,-0.9,0.006),(90,0,7))
    if T<0.10: u=sm(T/0.10); P,Q=A,B
    elif T<0.16: u=0.0; P,Q=B,B
    else: u=sm((T-0.16)/0.14); P,Q=B,C
    kl=[P[0][i]+(Q[0][i]-P[0][i])*u for i in range(3)]; kr=[math.radians(P[1][i]+(Q[1][i]-P[1][i])*u) for i in range(3)]
    if 0<u<1 and P is B: kl[2]+=0.35*math.sin(math.pi*u)
    knife(tuple(kl),tuple(kr),0.9-0.1*(u if P is B and Q is C else 0)); aim(light('AREA',(0.3,-5.0,2.6),90,(1,0.95,0.9),5.0),(0,0,0.5))
    for i,(x,y,r_) in enumerate(((0.02,-0.60,0.12),(-1.02,-0.30,0.10))): ring((x,y,-0.02),r_,(0,0,0),0.014)
    peel((-1.05,-0.55,0.03),(2.6,0.3,0.5),0.8,1); peel((-0.15,0.55,0.03),(2.9,0.2,2.0),0.6,2); peel((0.15,-0.62,0.02),(3.0,0.1,1.2),0.5,3)
    rr=random.Random(8)
    for i in range(40): droplet((rr.uniform(-1.0,0.2),rr.uniform(-0.9,0.1),-0.02),rr.uniform(0.006,0.018))
    camera(Vector((0.10*T-0.02,-3.75+0.25*T,1.7)),Vector((0.0,-0.1,0.5)),lens=40,fstop=3.2,focus=3.5)
    lights()


# ============================ extra materials / props for scenes 3-6 ============================
def gel_mat(name,col,deep,rough=0.18,sss=0.6,bump=0.3,scale=30.0,coat=0.8):
    """wet living tissue: colour blotches, subsurface glow, fine cell-sap speckle"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=scale,Detail=8.0,Roughness=0.6); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=scale*7); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    cr=ramp(nt,[(0.3,deep),(0.7,col)]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    h=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',v.outputs["Distance"],vb=0.4))
    bm=N(nt,"ShaderNodeBump",Strength=bump,Distance=0.01); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=0.1
    b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(1.0,0.4,0.5); b.inputs["Subsurface Scale"].default_value=0.06
    return m
WALLM=gel_mat("wallm",(0.40,0.05,0.22),(0.16,0.012,0.08),0.3,0.3,0.6,22.0,0.5)
CYTO=gel_mat("cyto",(0.90,0.62,0.68),(0.72,0.36,0.50),0.16,0.7,0.3,26.0)
CYTOC=gel_mat("cytoc",(0.66,0.74,0.86),(0.42,0.52,0.74),0.3,0.5,0.4,26.0,0.4)
VAC=gel_mat("vac",(0.95,0.80,0.25),(0.80,0.55,0.10),0.1,0.8,0.2,40.0,1.0)
NUC=gel_mat("nuc",(0.50,0.16,0.36),(0.28,0.06,0.22),0.35,0.4,0.8,90.0,0.3)
ENZ=simple("enz",(1.0,0.36,0.03),0.25,0.4,300,coat=0.6,emit=(1.0,0.3,0.02),es=1.2)
ENZC=simple("enzc",(0.25,0.45,0.95),0.3,0.4,300,coat=0.6,emit=(0.15,0.35,1.0),es=0.5)
SULF=simple("sulf",(1.0,0.82,0.10),0.2,0.5,200,coat=0.8,emit=(1.0,0.75,0.05),es=1.0)
GLASSM=simple("glassm",(0.92,0.97,1.0),0.03,0.0,trans=1.0,ior=1.45)
PLAST=simple("plast",(0.50,0.57,0.63),0.35,0.25,55,coat=0.3)
PLASTD=simple("plastd",(0.45,0.52,0.60),0.4,0.3,55,coat=0.2)
LEDM=simple("ledm",(0.8,0.95,1.0),0.2,0.0,emit=(0.75,0.92,1.0),es=6.0)
LEAFO=simple("leafo",(0.10,0.36,0.08),0.35,0.5,45,coat=0.4)
def soil_mat(name,dark,lite):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=60.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=9.0,Detail=12.0,Roughness=0.75); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    n2=N(nt,"ShaderNodeTexNoise",Scale=260.0,Detail=4.0); L(nt,tc.outputs["Object"],n2.inputs["Vector"])
    cr=ramp(nt,[(0.25,dark),(0.6,lite),(0.85,(lite[0]*1.5,lite[1]*1.45,lite[2]*1.4))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=0.7
    c2=ramp(nt,[(0.0,(0.35,0.3,0.28)),(0.35,(1,1,1))]); L(nt,v.outputs["Distance"],c2.inputs["Fac"]); L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,c2.outputs["Color"],mx.inputs[7]); L(nt,mx.outputs[2],b.inputs["Base Color"])
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',v.outputs["Distance"],vb=1.0),math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',n2.outputs["Fac"],vb=0.3)))
    bm=N(nt,"ShaderNodeBump",Strength=1.0,Distance=0.03); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.92; return m
def blob(loc,sc,m,seed=0,amp=0.12,seg=40,freq=1.6):
    """organic lump: sphere with low-frequency noise so nothing is a perfect ball (pure bmesh: fast)"""
    bm_=bmesh.new(); bmesh.ops.create_uvsphere(bm_,u_segments=seg,v_segments=max(3,seg//2),radius=1.0)
    off=Vector((seed*3.1,seed,0))
    for v in bm_.verts:
        k=1+amp*noise.noise(v.co*freq+off); v.co=(v.co.x*sc[0]*k,v.co.y*sc[1]*k,v.co.z*sc[2]*k)
    for f in bm_.faces: f.smooth=True
    me=bpy.data.meshes.new("blob"); bm_.to_mesh(me); bm_.free(); o=bpy.data.objects.new("blob",me); bpy.context.collection.objects.link(o); o.location=loc; me.materials.append(m); return o
def cushion(loc,size,m,seed=0,amp=0.035,bw=0.4):
    """soft rounded slab (a cell body): super-ellipsoid with gentle noise"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=56,ring_count=28); o=bpy.context.object; e=0.42
    for v in o.data.vertices:
        x,y,z=v.co; sg=lambda a: (abs(a)**e)*(1 if a>=0 else -1)
        k=1+amp*noise.noise(Vector((x,y,z))*1.4+Vector((seed*2.7,seed*0.3,0)))
        v.co=(sg(x)*size[0]/2*k,sg(y)*size[1]/2,sg(z)*size[2]/2*k)
    smooth(o); o.location=loc; put(o,m); return o
def plant_cell(x,z,w,h,seed=0,y=0.0,cold=False,leak=0.0,lod=False):
    r=random.Random(seed)
    cushion((x,y+0.10,z),(w,0.30,h),WALLM,seed)                                   # cell wall
    cushion((x,y+0.0,z),(w-0.05,0.26,h-0.05),CYTOC if cold else CYTO,seed+1,0.02) # cytoplasm pillow bulging forward
    blob((x+r.uniform(-0.02,0.02),y-0.085,z-h*0.10),(w*0.30,0.06,h*0.30),VAC,seed,0.10)               # vacuole: sulfur store
    blob((x+r.uniform(-0.06,0.06),y-0.10,z+h*0.30),(w*0.14,0.05,w*0.14),NUC,seed+2,0.08)               # nucleus
    blob((x+r.uniform(-0.06,0.06)+0.012,y-0.135,z+h*0.30+0.01),(w*0.05,0.02,w*0.05),simple("nucl%d"%seed,(0.2,0.03,0.12),0.4,0.3),seed)  # nucleolus
    if lod: return
    for k in range(8):                                                             # sulfur grains kept inside the vacuole
        a=r.uniform(0,6.28); rr=r.uniform(0,0.8); blob((x+math.cos(a)*w*0.2*rr,y-0.14,z-h*0.10+math.sin(a)*h*0.2*rr),(0.014,0.012,0.014),SULF,seed+k,0.2,12)
    for k in range(9):                                                             # enzymes locked away near the wall
        ex=x+r.choice((-1,1))*w*r.uniform(0.30,0.40)*(1-leak)+leak*r.uniform(-0.1,0.1)*w; ez=z+r.uniform(-h*0.40,h*0.42)
        blob((ex,y-0.11,ez),(0.02,0.018,0.02),ENZC if cold else ENZ,seed+k+20,0.25,12)
    for k in range(14):                                                            # tiny organelles
        blob((x+r.uniform(-w*0.36,w*0.36),y-0.105,z+r.uniform(-h*0.42,h*0.42)),(0.008,0.006,0.008),simple("org",(0.75,0.35,0.5),0.4,0.0),k,0.2,8)
def tissue(cols,rows,w=0.40,h=0.86,y=0.0,seed=0,cold=False,skip=(),lod=False):
    r=random.Random(seed); cells=[]
    for iz in range(rows):
        for ix in range(cols):
            x=(ix-(cols-1)/2)*(w+0.012); z=iz*(h+0.012)+(h*0.5 if ix%2 else 0.0)
            if (ix,iz) in skip: continue
            plant_cell(x,z,w*r.uniform(0.97,1.0),h*r.uniform(0.97,1.0),seed+ix*7+iz*13,y,cold,0.0,lod); cells.append((x,z))
    return cells
def big_blade(loc,rot,L_=3.2,Hh=1.2):
    me=bpy.data.meshes.new("bl"); P=[(0,0),(L_,0),(L_,Hh),(0,Hh)]
    me.from_pydata([(-L_/2+p[0],0,p[1]) for p in P],[],[(0,1,2,3)]); me.update()
    o=bpy.data.objects.new("bl",me); bpy.context.collection.objects.link(o)
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.05; sd.offset=0
    # ground bevel: taper the bottom edge to a razor
    bm_=bmesh.new(); bm_.from_mesh(me); bmesh.ops.subdivide_edges(bm_,edges=[e for e in bm_.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>0.1],cuts=6); bm_.to_mesh(me); bm_.free()
    put(o,STEEL); o.location=loc; o.rotation_euler=rot; return o
def thermometer(loc,level,hot=True,s=1.0):
    lathe("thg",[(0.0,0.0),(0.06,0.0),(0.075,0.05),(0.06,0.11),(0.028,0.14),(0.028,0.9),(0.0,0.92)],GLASSM,loc=loc,sx=s,sy=s)
    c=(0.95,0.08,0.04) if hot else (0.10,0.35,1.0); m=simple("thm%d"%hot,c,0.2,0.0,emit=c,es=2.5)
    lathe("thl",[(0.0,0.01),(0.045,0.012),(0.055,0.05),(0.045,0.10),(0.014,0.13),(0.014,0.13+0.72*level),(0.0,0.14+0.72*level)],m,loc=loc,sx=s,sy=s)
    for k in range(9): box("tick",(loc[0]+0.05*s,loc[1]-0.02,loc[2]+0.2+0.075*k),(0.04 if k%2 else 0.06,0.006,0.006),simple("tk",(0.9,0.9,0.9),0.4,0.0),0.0)
def onion_leaves(base,n=5,hh=1.1,seed=0):
    r=random.Random(seed)
    for i in range(n):
        cu=bpy.data.curves.new("lf",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2)
        lean=r.uniform(-0.45,0.45); dy=r.uniform(-0.12,0.12); H2=hh*r.uniform(0.7,1.05)
        pts=[(0,0,0),(lean*0.35,dy*0.5,H2*0.55),(lean*1.1,dy,H2)]
        for bp,p,rad in zip(sp.bezier_points,pts,(1.0,0.8,0.08)): bp.co=p; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'; bp.radius=rad
        cu.bevel_depth=0.022; cu.bevel_resolution=4; cu.resolution_u=16
        o=bpy.data.objects.new("lf",cu); bpy.context.collection.objects.link(o); o.location=base; o.data.materials.append(LEAFO)
def root_system(base,n=11,depth=0.8,seed=0,spread=0.6):
    r=random.Random(seed)
    for i in range(n):
        cu=bpy.data.curves.new("rt",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(3)
        a=(i/(n-1)-0.5)*2; D=depth*r.uniform(0.6,1.0)
        pts=[(a*0.05,0,0),(a*spread*0.35+r.uniform(-0.05,0.05),r.uniform(-0.03,0.03),-D*0.35),(a*spread*0.7+r.uniform(-0.08,0.08),r.uniform(-0.05,0.05),-D*0.7),(a*spread+r.uniform(-0.1,0.1),r.uniform(-0.05,0.05),-D)]
        for bp,p,rad in zip(sp.bezier_points,pts,(1.0,0.7,0.45,0.1)): bp.co=p; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'; bp.radius=rad
        cu.bevel_depth=0.009; cu.bevel_resolution=3; cu.resolution_u=14
        o=bpy.data.objects.new("rt",cu); bpy.context.collection.objects.link(o); o.location=base; o.data.materials.append(ROOT)
def soil_block(center,size,m,seed=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(scale=True)
    sb=o.modifiers.new("sd","SUBSURF"); sb.subdivision_type='SIMPLE'; sb.levels=5; sb.render_levels=6
    t=bpy.data.textures.new("st%d"%seed,'CLOUDS'); t.noise_scale=0.09; t.noise_depth=4
    d=o.modifiers.new("dp","DISPLACE"); d.texture=t; d.strength=0.06; d.texture_coords='GLOBAL'
    t2=bpy.data.textures.new("sv%d"%seed,'VORONOI'); t2.noise_scale=0.05
    d2=o.modifiers.new("dp2","DISPLACE"); d2.texture=t2; d2.strength=0.025; d2.texture_coords='GLOBAL'
    smooth(o); put(o,m); return o
def backdrop(col=(0.006,0.085,0.10),y=3.0):
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,y,1),rotation=(math.pi/2,0,0)); p=bpy.context.object
    m,nt,b=NM("bd"); tc=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise",Scale=0.35,Detail=3.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.3,(col[0]*0.4,col[1]*0.4,col[2]*0.4)),(0.75,(col[0]*1.8,col[1]*1.8,col[2]*1.8))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.9
    put(p,m)
def motes(n,seed,xr,yr,zr,col=(1.0,0.85,0.6),es=3.0,sz=0.006):
    r=random.Random(seed); m=simple("mote%d"%seed,col,0.4,0.0,emit=col,es=es); bm_=bmesh.new()
    for i in range(n):
        res=bmesh.ops.create_icosphere(bm_,subdivisions=1,radius=sz*r.uniform(0.4,1.4)); p=Vector((r.uniform(*xr),r.uniform(*yr),r.uniform(*zr)))
        for v in res["verts"]: v.co+=p
    me=bpy.data.meshes.new("motes"); bm_.to_mesh(me); bm_.free(); o=bpy.data.objects.new("motes",me); bpy.context.collection.objects.link(o); put(o,m)
def micro_lights():
    for loc,e,col,size,tg in (((-2.6,-3.2,3.2),520,(1.0,0.82,0.66),2.0,(0,0,1.6)),((3.0,-2.6,0.6),90,(0.5,0.75,1.0),3.0,(0,0,1.6)),
                              ((0.8,2.2,2.4),600,(1.0,0.45,0.55),2.5,(0,0,1.6)),((0,-1.5,-1.2),60,(1.0,0.7,0.8),3.0,(0,0,1.5))):
        aim(light('AREA',loc,e,col,size),tg)

# ============================ real onion-epidermis tissue ============================
def cell_mat(name,cold=False):
    """turgid red-onion epidermal cell: every cell its own shade of magenta, wet, slightly translucent, grainy sap"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); oi=nt.nodes.new("ShaderNodeObjectInfo")
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=8.0,Roughness=0.6); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=230.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    fac=math_(nt,'ADD',math_(nt,'MULTIPLY',oi.outputs["Random"],vb=0.7),math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.3))
    st=[(0.1,(0.30,0.40,0.62)),(0.55,(0.50,0.62,0.82)),(0.9,(0.72,0.82,0.94))] if cold else [(0.1,(0.36,0.02,0.20)),(0.5,(0.62,0.10,0.36)),(0.9,(0.86,0.42,0.60))]
    cr=ramp(nt,st); L(nt,fac,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.6),math_(nt,'MULTIPLY',v.outputs["Distance"],vb=0.5))
    bm=N(nt,"ShaderNodeBump",Strength=0.3,Distance=0.006); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.14 if not cold else 0.3; b.inputs["Coat Weight"].default_value=0.9; b.inputs["Coat Roughness"].default_value=0.06
    b.inputs["Subsurface Weight"].default_value=0.6; b.inputs["Subsurface Radius"].default_value=(1.0,0.3,0.5); b.inputs["Subsurface Scale"].default_value=0.05
    return m
CELLM=cell_mat("cellm"); CELLC=cell_mat("cellc",True)
VACC=simple("vacc",(0.90,0.84,0.98),0.04,0.0,trans=0.55,ior=1.36,coat=1.0)
GRAN=simple("gran",(0.95,0.75,0.85),0.3,0.0)
def poly_cell(pts,y=0.0,seed=0,cold=False,lod=False,gap=0.012,depth=0.16,dome=0.075,osz=1.0,leak=0.0):
    """one cell from its outline (list of (x,z)); neighbours share outlines so the tissue is packed with thin walls like a real peel"""
    P=[]; n=len(pts)
    for i in range(n):
        a=Vector((pts[i][0],pts[i][1])); b_=Vector((pts[(i+1)%n][0],pts[(i+1)%n][1]))
        for t in (0,0.2,0.4,0.6,0.8): P.append(a+(b_-a)*t)
    for it in range(3): P=[(P[i-1]+P[i]*2+P[(i+1)%len(P)])/4 for i in range(len(P))]       # soft corners
    c=sum(P,Vector((0,0)))/len(P); P=[p-(p-c).normalized()*gap for p in P]
    w=max(p.x for p in P)-min(p.x for p in P); h=max(p.y for p in P)-min(p.y for p in P)
    bm_=bmesh.new(); rings=[]
    for s_,yy in ((1.0,depth),(1.0,0.0),(0.965,-dome*0.42),(0.90,-dome*0.72),(0.76,-dome*0.9),(0.5,-dome*0.98),(0.22,-dome)):
        rings.append([bm_.verts.new((c.x+(p.x-c.x)*s_,y+yy,c.y+(p.y-c.y)*s_)) for p in P])
    m_=len(P)
    for a,b_ in zip(rings,rings[1:]):
        for i in range(m_): bm_.faces.new((a[i],a[(i+1)%m_],b_[(i+1)%m_],b_[i]))
    cv=bm_.verts.new((c.x,y-dome,c.y)); cb=bm_.verts.new((c.x,y+depth,c.y))
    for i in range(m_): bm_.faces.new((rings[-1][i],rings[-1][(i+1)%m_],cv)); bm_.faces.new((rings[0][(i+1)%m_],rings[0][i],cb))
    bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces[:])
    me=bpy.data.meshes.new("cell"); bm_.to_mesh(me); bm_.free(); o=bpy.data.objects.new("cell",me); bpy.context.collection.objects.link(o); smooth(o); put(o,CELLC if cold else CELLM)
    r=random.Random(seed); yo=y-dome*0.80
    sx_=r.choice((-1,1)); nx=c.x+sx_*w*0.24; nz=c.y+r.uniform(-0.3,0.3)*h
    blob((nx,yo-0.008,nz),(w*0.13,0.035*osz,w*0.13),NUC,seed,0.08,28)                                           # nucleus pressed to the side wall
    blob((nx+w*0.03,yo-0.035*osz,nz+w*0.02),(w*0.04,0.012*osz,w*0.04),simple("nucl",(0.16,0.02,0.10),0.4,0.0),seed,0.1,12)
    if lod: return o,c,w,h
    vx=c.x-sx_*w*0.10; vz=c.y
    blob((vx,yo-0.012,vz),(w*0.27,0.03*osz,h*0.30),VACC,seed+3,0.10,32)                                         # vacuole: the sac that holds the enzymes
    for k in range(9):                                                                                          # enzymes (orange): inside the vacuole until the cell is cut
        a=r.uniform(0,6.28); rr=r.uniform(0,0.8)*(1+leak*1.4)
        blob((vx+math.cos(a)*w*0.2*rr,yo-0.04*osz,vz+math.sin(a)*h*0.22*rr),(0.016*osz,0.014*osz,0.016*osz),ENZC if cold else ENZ,seed+k,0.25,10)
    for k in range(10):                                                                                         # sulfur compounds (yellow): out in the cytoplasm
        a=r.uniform(0,6.28); p=(c.x+math.cos(a)*w*0.38,yo+0.012,c.y+math.sin(a)*h*0.40)
        blob(p,(0.013*osz,0.012*osz,0.013*osz),SULF,seed+k+30,0.3,8)
    for k in range(16): blob((c.x+r.uniform(-0.36,0.36)*w,yo+0.004,c.y+r.uniform(-0.4,0.4)*h),(0.006*osz,0.005*osz,0.006*osz),GRAN,k,0.2,6)
    return o,c,w,h
def tissue_poly(cols,rows,w=0.40,h=0.86,y=0.0,seed=0,cold=False,skip=None,lod=False,zc=1.85):
    x0=-(cols*w)/2; z0=zc-rows*h/2
    def V(i,k):
        r=random.Random(seed*100003+i*971+k*13); return (x0+i*w+r.uniform(-0.05,0.05),z0+k*h/2+r.uniform(-0.085,0.085))
    box("wallslab",(0,y+0.105,zc),(cols*w+0.6,0.2,rows*h+1.2),WALLM,0.0)
    for ix in range(cols):
        for j in range(-1,rows):
            k0=2*j+(ix%2); pts=[V(ix,k0),V(ix+1,k0),V(ix+1,k0+1),V(ix+1,k0+2),V(ix,k0+2),V(ix,k0+1)]
            cx=sum(p[0] for p in pts)/6; cz=sum(p[1] for p in pts)/6
            if skip and skip(cx,cz): continue
            poly_cell(pts,y,seed+ix*17+j*31,cold,lod)
def wedge_blade(loc,rz,L_=2.8,H=3.2,back=0.3):
    prof=[(-0.04,H),(0.04,H),(0.04,0.5),(0.0,0.0),(-0.04,0.5)]
    vs=[(x,y_,z) for x in (-back,L_) for (y_,z) in prof]; fs=[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]+[(0,4,3,2,1),(5,6,7,8,9)]
    me=bpy.data.meshes.new("wb"); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new("wb",me); bpy.context.collection.objects.link(o)
    put(o,simple('steel2',(0.80,0.82,0.86),0.38,0.15,300,metal=1.0)); o.location=loc; o.rotation_euler=(0,0,rz); return o
def thermo(loc,level,hot=True,s=1.0):
    g=lathe("thg",[(0.0,0.0),(0.06,0.0),(0.075,0.05),(0.06,0.11),(0.028,0.14),(0.028,0.9),(0.0,0.92)],GLASSM,loc=loc); g.scale=(s,s,s)
    c=(0.95,0.08,0.04) if hot else (0.10,0.35,1.0); m=simple("thm%d"%hot,c,0.2,0.0,emit=c,es=3.0)
    q=lathe("thl",[(0.0,0.01),(0.045,0.012),(0.055,0.05),(0.045,0.10),(0.014,0.13),(0.014,0.13+0.72*level),(0.0,0.14+0.72*level)],m,loc=loc); q.scale=(s,s,s)
    box("thback",(loc[0],loc[1]+0.05*s,loc[2]+0.5*s),(0.2*s,0.02,1.0*s),simple("thb",(0.92,0.9,0.85),0.5,0.2,80),0.03)
    for k in range(9): box("tick",(loc[0]+0.065*s,loc[1]+0.035*s,loc[2]+(0.2+0.075*k)*s),((0.04 if k%2 else 0.06)*s,0.006,0.008*s),simple("tk",(0.1,0.1,0.1),0.5,0.0),0.0)
def worm(p0,ln=0.7,seed=0):
    cu=bpy.data.curves.new("wm",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(3)
    for i,bp in enumerate(sp.bezier_points): bp.co=(i*ln/3,0,0.07*math.sin(i*2.1+seed)); bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'; bp.radius=1.0 if 0<i<3 else 0.6
    cu.bevel_depth=0.026; cu.bevel_resolution=5; cu.resolution_u=16
    o=bpy.data.objects.new("wm",cu); bpy.context.collection.objects.link(o); o.location=p0; o.data.materials.append(simple("wormm",(0.62,0.30,0.28),0.3,0.6,260,coat=0.7))

if SCN==3:    # INSIDE: the blade splits a row of cells; enzymes spill out of the vacuoles onto the sulfur; gas is born
    backdrop((0.05,0.008,0.04))
    cut=sm((T-0.3)/0.2); zedge=4.25-2.85*cut; cxk=0.21
    tissue_poly(9,6,0.40,0.86,0.0,seed=3,skip=lambda cx,cz: abs(cx-cxk)<0.17 and cz>zedge-0.25)
    wedge_blade((cxk,0.12,zedge),math.radians(-66),1.25)
    r=random.Random(9); zt=min(zedge+1.5,3.9)
    for k in range(18):     # torn cell walls and collapsed cells along the cut
        z_=r.uniform(zedge-0.35,zt); sd=r.choice((-1,1)); blob((cxk+sd*r.uniform(0.07,0.17),-0.01,z_),(r.uniform(0.04,0.09),0.035,r.uniform(0.08,0.2)),CELLM,k,0.55,20,2.6)
    blob((cxk,0.0,zedge-0.05),(0.2,0.05,0.42),gel_mat("sap",(0.98,0.80,0.80),(0.92,0.60,0.66),0.05,0.8,0.15,18.0,1.0),4,0.3)        # pooled cell sap under the edge
    for k in range(70):     # enzymes meeting sulfur in the spill
        z_=r.uniform(zedge-0.42,zt); p=(cxk+r.uniform(-0.17,0.17),-0.06+r.uniform(-0.02,0.01),z_)
        blob(p,(0.02,0.018,0.02),ENZ if k%2 else SULF,k,0.25,10)
    for k in range(40): blob((cxk+r.uniform(-0.5,0.5),-0.10,r.uniform(zedge-1.0,zedge+0.8)),(r.uniform(0.006,0.02),)*3,JUICE,k,0.1,10)
    g=sm((T-0.55)/0.3)
    if g>0.02:
        smoke((cxk-0.25,-0.3,zedge-0.1),0.42,2.0*g+0.3,dens=120.0,seed=0.7); smoke((cxk+0.3,-0.28,zedge+0.1),0.34,1.6*g+0.2,dens=55.0,seed=3.0)
    motes(140,3,(-1.2,1.2),(-1.2,-0.2),(0.2,3.6),(1.0,0.8,0.85),2.0,0.004)
    camera(Vector((0.35-0.3*T,-4.2+0.5*T,1.9)),Vector((0.1,0,1.85)),lens=44,fstop=5.0,focus=3.95-0.5*T)
    micro_lights(); aim(light('AREA',(-3.5,-3.0,2.5),260,(1,1,1),5.0),(0.3,-0.8,2.4)); aim(light('AREA',(3.8,-2.0,3.0),200,(0.9,0.95,1),5.0),(0.3,-0.8,2.4))
elif SCN==4:  # COLD vs WARM: the same cut cell twice. warm: enzymes race, lots of gas. cold: they crawl, almost none
    backdrop((0.02,0.02,0.05))
    tissue_poly(9,7,0.40,0.86,1.1,seed=70,lod=True,zc=1.9)
    r=random.Random(5); w_,h_=1.12,1.02
    def hexp(zc): return [(-w_/2,zc-h_/2+0.04),(w_/2,zc-h_/2),(w_/2+0.05,zc+0.02),(w_/2,zc+h_/2),(-w_/2,zc+h_/2-0.05),(-w_/2-0.05,zc)]
    ZW,ZC=2.85,0.85; XO=-0.14
    hp=lambda zc:[(x+XO,z) for x,z in hexp(zc)]
    poly_cell(hp(ZW),0.0,11,False,False,0.0,0.3,0.14,2.2,leak=1.0)
    for k in range(46):     # racing enzymes with motion trails
        a=r.uniform(0,6.28)+T*7.0; rad=r.uniform(0.08,0.46); p=Vector((XO+math.cos(a)*rad*1.05,-0.19,ZW+math.sin(a)*rad*0.9)); t=Vector((-math.sin(a),0,math.cos(a)))
        blob(p,(0.028,0.024,0.028),ENZ,k,0.25,10)
        for j in range(1,6): blob(p-t*0.03*j,(0.024*(1-j*0.15),)*3,ENZ,k,0.1,6)
    smoke((XO,-0.34,ZW+0.1),0.62,1.7,dens=120.0,seed=0.4); smoke((XO-0.38,-0.34,ZW+0.1),0.42,1.4,dens=55.0,seed=2.5); smoke((XO+0.36,-0.34,ZW+0.15),0.42,1.5,dens=55.0,seed=5.0)
    thermo((0.86,-0.45,ZW-0.75),0.88,True,1.55)
    poly_cell(hp(ZC),0.0,12,True,False,0.0,0.3,0.14,2.2,leak=0.0)
    bm_=bmesh.new()
    for i in range(6500):   # hoar frost creeping in from the rim
        a=r.uniform(0,6.28); rr=r.uniform(0.6,1.04) if r.random()<0.8 else r.uniform(0,1)
        p=Vector((XO+math.cos(a)*0.60*rr,-0.05-0.13*(1-rr**2)+r.uniform(-0.03,0.0),ZC+math.sin(a)*0.54*rr))
        if noise.noise(p*5)<-0.2: continue
        sz=r.uniform(0.004,0.011); res=bmesh.ops.create_cube(bm_,size=1.0); q=Euler((r.uniform(0,3),r.uniform(0,3),r.uniform(0,3))).to_matrix()
        for v in res["verts"]: v.co=p+q@(Vector(v.co)*sz)
    me=bpy.data.meshes.new("fr"); bm_.to_mesh(me); bm_.free(); o=bpy.data.objects.new("fr",me); bpy.context.collection.objects.link(o); put(o,HOAR)
    for k in range(8): ice_cube((XO+r.uniform(-0.8,0.8),-0.3+r.uniform(-0.1,0.1),ZC-0.62+r.uniform(-0.05,0.05)),r.uniform(0.10,0.17),r.uniform(0,3))
    smoke((XO+0.05,-0.3,ZC+0.45),0.13,0.5,dens=45.0,seed=1.1)
    cold_mist((XO,-0.4,ZC-0.9),1.5,0.8,1.0)
    thermo((0.86,-0.45,ZC-0.75),0.10,False,1.55)
    motes(110,4,(-1.2,1.2),(-1.0,-0.3),(0.0,4.2),(0.9,0.95,1.0),1.5,0.004)
    camera(Vector((0.2*T-0.1,-5.6+0.4*T,2.05)),Vector((0.0,0,1.9)),lens=40,fstop=4.0,focus=5.3)
    for loc,e,col,size,tg in (((-2.6,-3.0,4.6),700,(1.0,0.72,0.45),2.0,(0,0,2.7)),((2.8,-3.0,0.0),380,(0.45,0.72,1.0),2.5,(0,0,0.8)),
                              ((0.8,-0.6,5.4),300,(1.0,0.5,0.55),2.5,(0,0.6,2.0)),((-2.5,-2.0,0.5),70,(0.7,0.85,1.0),3.0,(0,0,0.8))):
        aim(light('AREA',loc,e,col,size),tg)
elif SCN==5:  # SOIL: one garden bed cut open. left: sulfur-rich dark soil, strong onion. right: poor pale soil, mild onion
    backdrop((0.02,0.10,0.12),5.0)
    for sgn,rich in ((-1,1),(1,0)):
        sm_=soil_mat("soil%d"%rich,(0.030,0.014,0.007) if rich else (0.17,0.12,0.075),(0.12,0.06,0.028) if rich else (0.36,0.28,0.18))
        sb=soil_block((sgn*2.0,1.2,-1.6),(4.04,3.0,3.2),sm_,rich); sb.modifiers["sd"].levels=6; sb.modifiers["sd"].render_levels=7; sb.modifiers["dp"].strength=0.03; sb.modifiers["dp2"].strength=0.012
        r=random.Random(20+rich); x=sgn*0.60; s_=1.0 if rich else 0.78
        for k in range(46):
            px=sgn*r.uniform(0.03,1.45); blob((px,-0.31,r.uniform(-2.6,-0.06)),(r.uniform(0.025,0.07),0.035,r.uniform(0.02,0.05)),simple("peb%d"%(k%5),(0.30+0.05*(k%5),0.27+0.04*(k%5),0.24),0.8,0.8,60),k,0.3,14)
        for k in range(170 if rich else 9):
            p=(sgn*r.uniform(0.03,1.45),-0.325,r.uniform(-2.6,-0.05)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r.uniform(0.012,0.026),location=p,rotation=(r.uniform(0,3),r.uniform(0,3),0)); put(bpy.context.object,SULF)
        for k in range(150):
            gx=sgn*r.uniform(0.0,1.6); gy=r.uniform(-0.28,1.6)
            if abs(gx-x)<0.3 and gy<0.1: continue
            bpy.ops.mesh.primitive_cone_add(radius1=0.012,radius2=0.0,depth=r.uniform(0.10,0.3),location=(gx,gy,0.08),rotation=(r.uniform(-0.3,0.3),r.uniform(-0.4,0.4),0),vertices=4); put(bpy.context.object,LEAF)
        for k in range(8): blob((sgn*r.uniform(0.1,1.5),r.uniform(-0.2,1.2),0.02),(r.uniform(0.04,0.09),r.uniform(0.04,0.08),0.035),simple("stn%d"%(k%3),(0.36+0.05*(k%3),0.33,0.3),0.8,0.8,50),k,0.3,14)
        bz=0.80*OH*s_-0.05
        o=onion_half((x,-0.30,bz),(0,0,0),False,3+rich,roots=False); o.scale=(s_,s_,s_)
        onion_leaves((x,-0.24,bz+OH*1.28*s_),7 if rich else 4,1.35 if rich else 0.8,rich)
        root_system((x,-0.325,bz-OH*0.86*s_),15 if rich else 8,1.1 if rich else 0.55,rich,0.9 if rich else 0.6)
        if rich:
            for k in range(34):   # sulfur being pulled up the roots into the bulb
                u=(k/34+T*1.6)%1.0; blob((x+math.sin(u*8)*0.3*(1-u),-0.345,-1.0+u*1.0),(0.02,)*3,SULF,k,0.3,8)
            smoke((x,-0.45,bz+0.15),0.5,0.5+1.1*sm(T*2.2),dens=65.0,seed=0.3)
            worm((-1.35,-0.33,-1.55),0.5,1)
        else: smoke((x,-0.45,bz+0.15),0.12,0.4,dens=40.0,seed=0.3)
    r=random.Random(77)
    for k in range(9): box("fence",(-2.0+0.5*k,2.9,0.9+r.uniform(-0.06,0.06)),(0.42,0.06,1.9),WOOD,0.02,rot=(0,r.uniform(-0.02,0.02),0))
    for k in range(7): blob((r.uniform(-1.8,1.8),r.uniform(2.0,2.6),0.3),(r.uniform(0.35,0.6),0.4,r.uniform(0.3,0.5)),simple('bush',(0.03,0.14,0.04),0.6,0.9,25),k,0.35,24,3.0)
    motes(90,5,(-1.2,1.2),(-1.2,0.3),(0.1,2.4),(1.0,0.9,0.6),2.0,0.005)
    camera(Vector((0.2*T-0.1,-5.7+0.4*T,0.15)),Vector((0,0,-0.25)),lens=40,fstop=4.0,focus=5.4)
    for loc,e,col,size,tg in (((-3.0,-3.5,4.0),1000,(1.0,0.80,0.55),2.0,(0,0,0.0)),((3.0,-3.0,-0.5),150,(0.5,0.75,1.0),3.0,(0,0,-0.5)),
                              ((1.8,1.2,3.2),480,(1.0,0.75,0.45),2.0,(0,-0.3,0.6)),((0,-3.0,-3.0),80,(1,0.85,0.7),3.0,(0,0,-1.5))):
        aim(light('AREA',loc,e,col,size),tg)
elif SCN==6:  # PAYOFF: 30 minutes in the fridge before cutting
    W.node_tree.nodes["Background"].inputs[1].default_value=0.02
    FW,FD,FH=3.0,1.7,4.6
    PL=simple("plf",(0.20,0.30,0.34),0.32,0.25,55,coat=0.35)
    box("fback",(0,FD/2,FH/2),(FW,0.08,FH),PL,0.0); box("fl",(-FW/2,0,FH/2),(0.08,FD,FH),PL,0.0); box("fr",(FW/2,0,FH/2),(0.08,FD,FH),PL,0.0)
    box("ftop",(0,0,FH),(FW,FD,0.08),PL,0.0); box("fbot",(0,0,-0.04),(FW,FD,0.08),PL,0.0)
    for k in range(24): box("rib",(-FW/2+0.125*k+0.06,FD/2-0.05,FH/2),(0.045,0.03,FH),PL,0.012)
    box("led",(0,-0.1,FH-0.07),(FW*0.7,0.10,0.03),LEDM,0.01)
    zs,zt=1.22,2.80
    for sz in (zs-0.02,zt-0.02):
        box("gshelf",(0,0.02,sz),(FW-0.1,FD-0.12,0.035),GLASSM,0.006); box("trim",(0,-FD/2+0.09,sz),(FW-0.08,0.05,0.07),simple("trimm",(0.85,0.87,0.9),0.25,0.1,80,metal=0.8),0.015)
    box("drawer",(0,-0.05,0.50),(FW-0.2,FD-0.3,0.9),simple("drw",(0.80,0.92,0.95),0.03,0.0,trans=0.9,ior=1.3),0.05)
    r=random.Random(6)
    for k in range(6):
        p=(-1.1+0.44*k,-0.35+0.1*(k%2),0.25)
        if k%3==0: blob(p,(0.19,0.19,0.16),simple("tom",(0.70,0.05,0.03),0.2,0.2,30,coat=0.7),k,0.05); bpy.ops.mesh.primitive_cone_add(radius1=0.06,radius2=0.01,depth=0.05,location=(p[0],p[1],p[2]+0.16),vertices=5); put(bpy.context.object,LEAF)
        elif k%3==1: blob((p[0],p[1],0.2),(0.11,0.34,0.11),simple("cuc",(0.08,0.30,0.06),0.35,0.9,60,coat=0.4),k,0.08).rotation_euler=(0,0,0.4)
        else: blob(p,(0.2,0.18,0.22),simple("pep",(0.92,0.62,0.04),0.15,0.2,20,coat=0.8),k,0.14,40,2.2)
    hz=zs+OH*0.89
    onion_whole((0.0,-0.30,hz),1.0,0.6,2).data.materials[0]=SKINF
    fn_=int(12+178*sm(T*1.6)); frost_shards((0.0,-0.30,hz),(0,0,0.6),fn_,seed=8,face=False); frost_shards((0.0,-0.30,hz),(0,0,0.6+math.pi),fn_,seed=9,face=False)
    lathe("jar1",[(0.0,0.0),(0.17,0.0),(0.185,0.03),(0.185,0.42),(0.15,0.47),(0.15,0.52),(0.0,0.52)],simple("jam",(0.5,0.03,0.06),0.05,0.0,trans=0.45,coat=1.0),loc=(-0.95,0.2,zs))
    lathe("lid1",[(0.0,0.0),(0.16,0.0),(0.16,0.06),(0.0,0.06)],simple("lidm",(0.75,0.12,0.1),0.3,0.3,80,metal=0.6),loc=(-0.95,0.2,zs+0.52))
    lathe("milk",[(0.0,0.0),(0.15,0.0),(0.16,0.03),(0.16,0.58),(0.07,0.78),(0.07,0.88),(0.0,0.88)],GLASSM,loc=(0.95,0.3,zs))
    lathe("milkin",[(0.0,0.01),(0.145,0.012),(0.15,0.03),(0.15,0.52),(0.0,0.53)],simple("milkw",(0.96,0.95,0.92),0.3,0.0),loc=(0.95,0.3,zs))
    for k in range(5): blob((-0.42+0.17*k,0.5,zs+0.09),(0.075,0.075,0.098),simple("egg",(0.80,0.62,0.46),0.45,0.3,160),k,0.01)
    box("eggtray",(-0.08,0.5,zs+0.02),(0.95,0.22,0.05),simple("tray",(0.5,0.45,0.38),0.9,0.9,90),0.02)
    blob((0.62,-0.42,zs+0.105),(0.15,0.115,0.105),simple("lemon",(0.92,0.74,0.06),0.35,0.8,70,coat=0.4),3,0.05)
    box("butter",(-0.62,-0.42,zs+0.07),(0.36,0.2,0.12),simple("butter",(0.93,0.80,0.36),0.3,0.3,90,coat=0.3),0.025,rot=(0,0,0.3))
    box("dish",(-0.62,-0.42,zs+0.008),(0.46,0.3,0.02),simple("dishm",(0.9,0.92,0.95),0.1,0.1,60,coat=0.8),0.008,rot=(0,0,0.3))
    for k,(x,c) in enumerate(((-1.0,(0.85,0.45,0.05)),(-0.5,(0.25,0.5,0.12)),(0.05,(0.6,0.08,0.06)),(0.55,(0.9,0.85,0.7)),(1.05,(0.3,0.15,0.5)))):
        lathe("bt%d"%k,[(0.0,0.0),(0.12,0.0),(0.13,0.03),(0.13,0.42),(0.05,0.62),(0.05,0.8),(0.0,0.8)],simple("btm%d"%k,c,0.06,0.0,trans=0.5,coat=1.0),loc=(x,0.25,zt))
        lathe("cap%d"%k,[(0.0,0.0),(0.055,0.0),(0.055,0.05),(0.0,0.05)],simple("capm%d"%k,(0.75,0.6,0.2),0.3,0.3,100,metal=0.8),loc=(x,0.25,zt+0.8))
    cold_mist((0,-0.5,zs-0.15),1.3,0.9,0.5)
    smoke((0.0,-0.32,hz+OH*0.9),0.09,0.32,dens=35.0,seed=1.0)
    for k in range(40): droplet((r.uniform(-1.3,1.3),r.uniform(-0.72,-0.5),zs+0.002),r.uniform(0.006,0.016))
    motes(60,6,(-1.0,1.0),(-1.4,-0.4),(1.0,3.2),(0.85,0.95,1.0),2.0,0.004)
    camera(Vector((0.3-0.4*T,-4.5+0.4*T,2.0)),Vector((0,0,1.9)),lens=40,fstop=3.2,focus=4.1)
    for loc,e,col,size,tg in (((0,-0.3,FH-0.3),90,(0.7,0.9,1.0),1.4,(0,-0.2,1.3)),((-2.4,-3.4,2.8),330,(1.0,0.74,0.48),1.6,(0,-0.2,1.6)),
                              ((2.4,-3.2,1.0),45,(0.55,0.8,1.0),3.0,(0,0,1.6)),((0.0,-3.6,0.6),40,(0.6,0.9,1.0),2.0,(0,-0.3,1.4))):
        aim(light('AREA',loc,e,col,size),tg)

S.view_settings.look='AgX - Punchy'
S.render.use_motion_blur=False
S.cycles.volume_step_rate=1.0; S.cycles.volume_bounces=1
bpy.ops.render.render(write_still=True)
post()
