# Dig straight down from the yard: where do you come out? (Levi approved 14.12, hook 1 + his additions).
# SCN picks the shot, CT (0..1) its time. Units: metres in the yard/ground shots, globe radius 10 in planet shots.
# Levi 14.12: detail everywhere down to the smallest stone; globe spins fast to each guess and the country fills with its flag.
#  1 hook: a shovel bites into a backyard lawn, dirt flies          10 guess: globe whips to China / Australia / USA, each fills with its flag
#  2 cut-away: the hole goes down, each spadeful lifts less         3 the shovel hits packed rock: sparks, the handle shakes
#  4 a drill bit spins down, the rock reddens, steam rises          5 planet cut-away: the 12 km hole is a scratch in the crust (pull out)
#  6 the mantle: thick glowing rock flowing slowly like caramel     7 the drill head is squeezed flat; the core glows behind
#  8 a straight line through the globe from Israel exits in the Pacific; the 3 guesses get crossed out
#  9 the shovel pops out of the open ocean, a tiny island far off   11 the core next to the sun (for "almost like the sun")
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Quaternion, Euler, noise
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
exec(_o.split("# ============================ materials ============================")[0])
for _n in ("simple","post","soil_mat","blob","smoke"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0).replace("p*0.42","p*0.72"))
_f=open(os.path.join(here,'..','fuel','ffilm.py')).read()
exec(_f[_f.index("def link(o):"):_f.index("def drop_along")])
T=CT; SC=SCN; RR=random.Random(7)
W.node_tree.nodes["Background"].inputs[0].default_value=(0.35,0.55,0.85,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.6
C=None; FST=float(os.environ.get("FST","4.0")); TMP=os.environ.get("TMPD","/tmp")

# ============================ materials ============================
def nmat(name,cols,scale=6.0,detail=10.0,rough=0.6,bump=0.4,bscale=None,coord="Object",emit=None,es=0.0,coat=0.0,dist=0.02):
    """noise-coloured material: cols = ramp stops; bump from the same noise plus fine grain"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=scale,Detail=detail,Roughness=0.7); L(nt,tc.outputs[coord],n.inputs["Vector"])
    g=N(nt,"ShaderNodeTexNoise",Scale=(bscale or scale*12),Detail=6.0); L(nt,tc.outputs[coord],g.inputs["Vector"])
    cr=ramp(nt,cols); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat
    if bump:
        h=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',g.outputs["Fac"],vb=0.5))
        bm=N(nt,"ShaderNodeBump",Strength=bump,Distance=dist); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    return m
HOTTOP=2.8
def hotrock(name,heat,base=((0.18,0.16,0.15),(0.36,0.33,0.30))):
    """rock that glows from its cracks as heat (0..1) rises"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=10.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    wv=N(nt,"ShaderNodeMix",data_type='VECTOR'); wv.inputs[0].default_value=0.4; L(nt,tc.outputs["Object"],wv.inputs[4]); L(nt,n.outputs["Color"],wv.inputs[5])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=3.0,Randomness=1.0); v.feature='DISTANCE_TO_EDGE'; L(nt,wv.outputs[1],v.inputs["Vector"])
    cr=ramp(nt,[(0.2,base[0]),(0.7,base[1])]); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    hot=ramp(nt,[(0.0,(1.0,0.35,0.05)),(0.02*max(0.05,heat)+0.004,(0.0,0.0,0.0))]); L(nt,v.outputs["Distance"],hot.inputs["Fac"])
    gp=N(nt,"ShaderNodeNewGeometry"); gz=N(nt,"ShaderNodeSeparateXYZ"); L(nt,gp.outputs["Position"],gz.inputs[0])
    hz=N(nt,"ShaderNodeMapRange"); hz.inputs["From Min"].default_value=-HOTTOP; hz.inputs["From Max"].default_value=-HOTTOP-2.2; L(nt,gz.outputs["Z"],hz.inputs["Value"])
    mix=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,math_(nt,'MULTIPLY',hz.outputs["Result"],vb=0.6*heat),mix.inputs[0])
    L(nt,cr.outputs["Color"],mix.inputs[6]); L(nt,hot.outputs["Color"],mix.inputs[7]); L(nt,mix.outputs[2],b.inputs["Base Color"])
    L(nt,hot.outputs["Color"],b.inputs["Emission Color"]); L(nt,math_(nt,'MULTIPLY',hz.outputs["Result"],vb=5.0*heat),b.inputs["Emission Strength"])
    bm=N(nt,"ShaderNodeBump",Strength=0.6,Distance=0.03); L(nt,v.outputs["Distance"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.85; return m
GRASS=nmat("grass",[(0.2,(0.06,0.16,0.03)),(0.55,(0.16,0.32,0.06)),(0.85,(0.30,0.42,0.10))],scale=9.0,bump=0.5)
BLADE=simple("blade",(0.12,0.30,0.05),0.55,0.0,coat=0.1)
BLADE2=simple("blade2",(0.22,0.38,0.08),0.55,0.0,coat=0.1)
TOPSOIL=soil_mat("topsoil",(0.06,0.035,0.02),(0.16,0.09,0.05))
SUBSOIL=soil_mat("subsoil",(0.20,0.11,0.05),(0.40,0.24,0.12))
CLAY=soil_mat("clay",(0.34,0.16,0.07),(0.55,0.30,0.15))
GRAVEL=soil_mat("gravel",(0.22,0.20,0.17),(0.42,0.38,0.32))
ROCK=nmat("rock",[(0.25,(0.16,0.15,0.15)),(0.6,(0.33,0.31,0.29)),(0.9,(0.48,0.45,0.41))],scale=2.5,bump=0.8,dist=0.05)
ROOT=nmat("root",[(0.3,(0.20,0.12,0.06)),(0.8,(0.36,0.24,0.13))],scale=40.0,bump=0.6)
STONES=[simple("st%d"%i,c,0.7,0.6,80.0) for i,c in enumerate(((0.32,0.30,0.27),(0.45,0.40,0.33),(0.24,0.22,0.21),(0.52,0.47,0.40),(0.38,0.28,0.20),(0.60,0.56,0.50)))]
STEEL=simple("steel",(0.62,0.63,0.66),0.28,0.15,300.0,metal=1.0)
WOOD=nmat("wood",[(0.2,(0.30,0.16,0.06)),(0.7,(0.50,0.30,0.14))],scale=3.0,bump=0.3,bscale=400.0)
PAINT=simple("paint",(0.70,0.10,0.06),0.55,0.3)
def dirtsteel():
    m,nt,b=NM("dirtsteel"); tc=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=10.0); L(nt,tc.outputs["Generated"],n.inputs["Vector"])
    sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Generated"],sp.inputs[0])
    mask=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',sp.outputs["Z"],vb=-0.9))    # soil caked near the cutting edge
    mr=N(nt,"ShaderNodeMapRange"); mr.inputs["From Min"].default_value=0.15; mr.inputs["From Max"].default_value=0.35; L(nt,mask,mr.inputs["Value"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA'); mx.inputs[6].default_value=(0.10,0.06,0.03,1); mx.inputs[7].default_value=(0.55,0.56,0.58,1); L(nt,mr.outputs["Result"],mx.inputs[0]); L(nt,mx.outputs[2],b.inputs["Base Color"])
    mt=N(nt,"ShaderNodeMapRange"); L(nt,mr.outputs["Result"],mt.inputs["Value"]); mt.inputs["To Min"].default_value=0.0; mt.inputs["To Max"].default_value=0.9; L(nt,mt.outputs["Result"],b.inputs["Metallic"])
    b.inputs["Roughness"].default_value=0.55; return m
DIRTSTEEL=dirtsteel()

def stone_mesh(seed,r=1.0):
    rr=random.Random(seed); kind=seed%4      # 0 river-rounded, 1 flat slab, 2 elongated, 3 angular broken rock
    bm_=bmesh.new(); bmesh.ops.create_icosphere(bm_,subdivisions=(1 if kind==3 else 2),radius=r); off=Vector((seed*1.7,seed*0.3,seed*2.1))
    sx,sy,sz={0:(1,0.85,0.75),1:(1.2,1.0,0.35),2:(1.7,0.7,0.6),3:(1,0.9,0.8)}[kind]
    for v in bm_.verts:
        d=v.co.normalized(); k=1+0.28*noise.noise(d*1.6+off)+0.10*noise.noise(d*5+off)+(rr.uniform(-0.18,0.18) if kind==3 else 0); v.co=Vector((d.x*k*sx,d.y*k*sy,d.z*k*sz))
    me=bpy.data.meshes.new("stone%d"%seed); bm_.to_mesh(me); bm_.free()
    for p in me.polygons: p.use_smooth=(kind!=3)
    me.materials.append(STONES[0]); return me
SMESH=[stone_mesh(i) for i in range(16)]
def stone(loc,r,seed,m=None):
    o=bpy.data.objects.new("st",SMESH[seed%16]); bpy.context.collection.objects.link(o); o.location=loc; o.scale=(r,r,r)
    rr=random.Random(seed); o.rotation_euler=(rr.uniform(0,6.3),rr.uniform(0,6.3),rr.uniform(0,6.3))
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m or STONES[seed%len(STONES)]; return o


# ============================ finish pass: no clean CG look (Levi 14.12) ============================
# ROOT CAUSE of the glossy/smooth look: materials were flat single colours with low roughness (0.25-0.4) and coat,
# and the bump noise was in absolute object units (scale 120, distance 0.01): invisible on a 10-unit globe, so big
# objects rendered like glass. This pass fixes it at the source for EVERY material: roughness floor, no coat,
# low specular, roughness variation, grime/colour variation and a micro bump, all in Generated coordinates so the
# detail scales with each object's own size.
GLOSS_OK=("line","hole","spark","star","sky","bd","sea","spray","glass","inner","sunsurf","cloudsh","clouds","smoke","carbide","WAT")
def finish(minr=0.62):
    sizes={}
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        d=max(o.dimensions) if max(o.dimensions)>0 else 1.0
        for sl in o.material_slots:
            if sl.material: sizes[sl.material.name]=max(sizes.get(sl.material.name,0),d)
    for m in bpy.data.materials:
        if not m.use_nodes or m.name not in sizes: continue
        nt=m.node_tree; b=nt.nodes.get("Principled BSDF")
        if b is None: continue
        metal=b.inputs["Metallic"].default_value>0.5; skip=any(m.name.startswith(k) for k in GLOSS_OK)
        b.inputs["Coat Weight"].default_value=min(b.inputs["Coat Weight"].default_value,0.03 if not skip else 1.0)
        if skip: continue
        b.inputs["Specular IOR Level"].default_value=0.28
        r0=max(b.inputs["Roughness"].default_value,0.38 if metal else minr)
        tc=N(nt,"ShaderNodeTexCoord")
        na=N(nt,"ShaderNodeTexNoise",Scale=18.0,Detail=12.0,Roughness=0.7); L(nt,tc.outputs["Generated"],na.inputs["Vector"])
        nb=N(nt,"ShaderNodeTexNoise",Scale=260.0,Detail=6.0,Roughness=0.6); L(nt,tc.outputs["Generated"],nb.inputs["Vector"])
        if not b.inputs["Roughness"].is_linked:
            mr=N(nt,"ShaderNodeMapRange"); mr.inputs["To Min"].default_value=r0; mr.inputs["To Max"].default_value=min(1.0,r0+0.25)
            L(nt,na.outputs["Fac"],mr.inputs["Value"]); L(nt,mr.outputs["Result"],b.inputs["Roughness"])
        # grime and colour variation: darker in noisy patches, never one flat colour
        gr=ramp(nt,[(0.30,(0.70,0.68,0.66)),(0.70,(1.04,1.02,1.0))]); L(nt,na.outputs["Fac"],gr.inputs["Fac"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.0
        if b.inputs["Base Color"].is_linked:
            src=b.inputs["Base Color"].links[0].from_socket; L(nt,src,mx.inputs[6])
        else: mx.inputs[6].default_value=b.inputs["Base Color"].default_value
        L(nt,gr.outputs["Color"],mx.inputs[7]); L(nt,mx.outputs[2],b.inputs["Base Color"])
        # micro bump on top of any bump the material already has, sized to the object
        h=math_(nt,'ADD',na.outputs["Fac"],math_(nt,'MULTIPLY',nb.outputs["Fac"],vb=0.6))
        bm=N(nt,"ShaderNodeBump",Strength=0.45,Distance=0.004*sizes[m.name]); L(nt,h,bm.inputs["Height"])
        if b.inputs["Normal"].is_linked: L(nt,b.inputs["Normal"].links[0].from_socket,bm.inputs["Normal"])
        L(nt,bm.outputs["Normal"],b.inputs["Normal"])
def roughen(o,amp,scale,levels=5):
    """real geometry relief: subdivide and displace with noise (cut faces, rock walls)"""
    sb=o.modifiers.new("sd","SUBSURF"); sb.subdivision_type='SIMPLE'; sb.levels=levels; sb.render_levels=levels
    tx=bpy.data.textures.new("rx","CLOUDS"); tx.noise_scale=scale; tx.noise_depth=4
    dp=o.modifiers.new("dp","DISPLACE"); dp.texture=tx; dp.strength=amp; dp.mid_level=0.5; dp.texture_coords='GLOBAL'
    for p in o.data.polygons: p.use_smooth=True
    return o

# ============================ the yard (shot 1 and the loop at the end) ============================
def sky():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=300,location=(0,0,0)); o=bpy.context.object
    m,nt,b=NM("sky"); tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
    mr=N(nt,"ShaderNodeMapRange"); mr.inputs["From Min"].default_value=0; mr.inputs["From Max"].default_value=200; L(nt,sp.outputs["Z"],mr.inputs["Value"])
    cr=ramp(nt,[(0.0,(0.75,0.85,0.95)),(0.5,(0.30,0.52,0.86)),(1.0,(0.12,0.30,0.72))]); L(nt,mr.outputs["Result"],cr.inputs["Fac"])
    em=N(nt,"ShaderNodeEmission"); em.inputs["Strength"].default_value=1.0; L(nt,cr.outputs["Color"],em.inputs["Color"]); L(nt,em.outputs[0],nt.nodes["Material Output"].inputs["Surface"])
    o.data.materials.append(m); o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False
def cloud(c,s,seed):
    rr=random.Random(seed); CL=simple("cloud%d"%seed,(0.95,0.96,0.98),1.0,0.0); CLB=simple("cloudb%d"%seed,(0.62,0.66,0.72),1.0,0.0)
    for k in range(10): blob(Vector(c)+Vector((rr.uniform(-1.8,1.8)*s,rr.uniform(-0.4,0.4)*s,-0.25*s)),(s*rr.uniform(0.6,0.9),s*0.6,s*0.22),CLB,rr.randint(0,99),0.15,20)
    for k in range(22):
        p=Vector(c)+Vector((rr.uniform(-1.6,1.6)*s,rr.uniform(-0.4,0.4)*s,rr.uniform(-0.2,0.6)*s)); blob(p,(s*rr.uniform(0.7,1.1),s*0.7,s*rr.uniform(0.45,0.7)),CL,rr.randint(0,99),0.18,24)
LEAFM=None
def foliage(p,rad,seed,n=900,shade=1.0):
    """a leafy clump: a dark inner mass plus hundreds of leaf-shaped cards, each tilted and coloured differently"""
    global LEAFM
    if LEAFM is None:
        LEAFM=[]
        for i,c in enumerate([(0.08,0.24,0.04),(0.14,0.33,0.06),(0.05,0.18,0.03),(0.20,0.36,0.08),(0.11,0.28,0.10)]):
            m,nt,b=NM("leaf%d"%i); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=0.6
            b.inputs["Subsurface Weight"].default_value=0.0; b.inputs["Transmission Weight"].default_value=0.0
            tc=N(nt,"ShaderNodeTexCoord"); w_=N(nt,"ShaderNodeTexWave",Scale=40.0); L(nt,tc.outputs["Object"],w_.inputs["Vector"])   # veins
            bm=N(nt,"ShaderNodeBump",Strength=0.3,Distance=0.002); L(nt,w_.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
            LEAFM.append(m)
    rr=random.Random(seed)
    blob(p,(rad*0.7,)*3,simple("inner%d"%seed,(0.02*shade,0.06*shade,0.015),0.9,0.4,30.0),seed,0.3,20)
    bmL=bmesh.new(); mi=[]
    for j in range(n):
        dvec=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1)*0.8)).normalized(); c0=Vector(p)+dvec*rad*(rr.uniform(0.7,1.1)**0.5)
        t1=dvec.orthogonal().normalized(); t2=dvec.cross(t1); a=rr.uniform(0,6.28); u_=t1*math.cos(a)+t2*math.sin(a); w_=dvec.cross(u_)
        u_=(u_+dvec*rr.uniform(-0.5,0.5)).normalized(); ls=rad*rr.uniform(0.06,0.10)
        q=[bmL.verts.new(c0-u_*ls),bmL.verts.new(c0-u_*ls*0.2+w_*ls*0.42),bmL.verts.new(c0+u_*ls),bmL.verts.new(c0-u_*ls*0.2-w_*ls*0.42)]   # pointed leaf
        bmL.faces.new(q); mi.append(rr.randrange(5) if dvec.z>-0.3 else 2)
    lv=from_bm(bmL,"leaves",LEAFM,False)
    for f,k in zip(lv.data.polygons,mi): f.material_index=k
    return lv
def tree(c,h,seed):
    rr=random.Random(seed); BK=nmat("bark%d"%seed,[(0.2,(0.12,0.08,0.05)),(0.8,(0.28,0.19,0.11))],scale=8.0,bump=0.8)
    sweep([Vector(c),Vector(c)+Vector((0.2,0,h*0.5)),Vector(c)+Vector((0.1,0.1,h*0.75))],0.18*h/5,0,16,False,"trunk",(BK,None))
    for k in range(14):
        p=Vector(c)+Vector((rr.uniform(-1.4,1.4),rr.uniform(-1.2,1.2),h*0.7+rr.uniform(-0.6,1.6)))*(h/5)
        col=(0.06+rr.uniform(0,0.06),0.20+rr.uniform(0,0.12),0.04)
        rad=h/5*rr.uniform(0.9,1.4)
        foliage(p,rad,seed*100+k,1100)
    for k in range(5):        # visible branches reaching into the crown
        a_=rr.uniform(0,6.28); b0=Vector(c)+Vector((0.15,0.05,h*0.55)); b1=b0+Vector((math.cos(a_)*h*0.25,math.sin(a_)*h*0.2,h*0.2))
        sweep([b0,(b0+b1)/2+Vector((0,0,h*0.05)),b1],0.05*h/5,0,8,False,"branch",(BK,None))
def fence(x0,x1,y):
    for i in range(int((x1-x0)/0.16)):
        x=x0+i*0.16+0.07; box("pk",(x,y,0.65),(0.13,0.03,1.3),WOOD,0.01)
    for z in (0.35,1.05): box("rail",((x0+x1)/2,y+0.03,z),(x1-x0,0.04,0.09),WOOD,0.01)
def lawn(hole=0.0,size=14.0,nblades=14000,seed=3):
    """lawn plane with a dark hole; thousands of grass blades near the camera side"""
    bm_=bmesh.new(); seg=128; R0=max(hole,0.0)+1e-4
    rings=[R0*1.0]+[R0+0.004*(1.18**k) for k in range(60) if R0+0.004*(1.18**k)<size*0.75]
    G=[[bm_.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),0.03*noise.noise(Vector((r*math.cos(2*math.pi*i/seg)*0.6,r*math.sin(2*math.pi*i/seg)*0.6,0))) if r>R0+0.05 else 0.0)) for i in range(seg)] for r in rings]
    for a in range(len(G)-1):
        for i in range(seg): bm_.faces.new((G[a][i],G[a][(i+1)%seg],G[a+1][(i+1)%seg],G[a+1][i]))
    rim=[(v.co.x,v.co.y) for v in G[0]]
    o=from_bm(bm_,"lawn",[GRASS],True)
    if hole>0:      # a real hole cut in the turf: soil wall under the cut grass edge, then a dark bowl of dug earth
        dep=0.10+0.6*hole; bmP=bmesh.new(); P=[]
        for k in range(12):
            r=hole*(1-k/12)*(1+0.0); z=-0.035 if k==0 else -0.035-(dep-0.035)*(1-(r/hole)**2)
            P.append([bmP.verts.new((r*math.cos(2*math.pi*i/seg)*(1+0.06*noise.noise(Vector((i*0.3,k*0.4,1)))),r*math.sin(2*math.pi*i/seg)*(1+0.06*noise.noise(Vector((i*0.3,k*0.4,1)))),z)) for i in range(seg)])
        top=[bmP.verts.new((rim[i][0],rim[i][1],0.0)) for i in range(seg)]
        P=[top]+P
        for a in range(len(P)-1):
            for i in range(seg): bmP.faces.new((P[a][i],P[a][(i+1)%seg],P[a+1][(i+1)%seg],P[a+1][i]))
        bmP.faces.new(P[-1][::-1])
        pit=from_bm(bmP,"pit",[TOPSOIL],True); roughen(pit,0.012,0.03,2)
        rr0=random.Random(seed+9)
        for k in range(34):      # clods and crumbs thrown onto the turf around the rim
            a_=rr0.uniform(0,6.28); r_=hole*rr0.uniform(1.02,1.6); stone((math.cos(a_)*r_,math.sin(a_)*r_,0.008),rr0.uniform(0.006,0.022),200+k,TOPSOIL)
        for k in range(26):      # torn roots hanging into the hole from the cut turf
            a_=rr0.uniform(0,6.28); c0=Vector((math.cos(a_)*hole*0.99,math.sin(a_)*hole*0.99,-0.01))
            sweep([c0,c0+Vector((-math.cos(a_)*0.015,-math.sin(a_)*0.015,-rr0.uniform(0.02,0.05)))],0.0012,0,4,False,"root",(ROOT,None))
    rr=random.Random(seed); bm2=bmesh.new()
    for k in range(nblades):
        x=rr.uniform(-1.6,1.6); y=rr.uniform(-1.8,1.4)
        if hole>0 and math.hypot(x,y)<hole*1.12: continue
        h=rr.uniform(0.03,0.07); a=rr.uniform(0,6.28); bend=rr.uniform(0.008,0.025); w=0.0028
        b0=Vector((x,y,0.0)); d=Vector((math.cos(a),math.sin(a),0))
        v1=bm2.verts.new(b0-d.cross(Vector((0,0,1)))*w); v2=bm2.verts.new(b0+d.cross(Vector((0,0,1)))*w)
        v3=bm2.verts.new(b0+Vector((0,0,h*0.6))+d*bend*0.4+d.cross(Vector((0,0,1)))*w*0.6); v4=bm2.verts.new(b0+Vector((0,0,h*0.6))+d*bend*0.4-d.cross(Vector((0,0,1)))*w*0.6)
        v5=bm2.verts.new(b0+Vector((0,0,h))+d*bend)
        bm2.faces.new((v1,v2,v3,v4)); bm2.faces.new((v4,v3,v5))
    gb=from_bm(bm2,"blades",[BLADE,BLADE2],False)
    for i,p in enumerate(gb.data.polygons): p.material_index=(i//7)%2
    return o
def shovel(tip,ang,dig=0.0):
    """garden spade: blade tip at `tip`, handle leaning back by ang (radians); returns objects"""
    up=Vector((0,-math.sin(ang),math.cos(ang))); side=Vector((1,0,0)); out=[]
    bm_=bmesh.new(); W_,H_=0.19,0.28; nu,nv=10,8
    G={}
    for i in range(nu+1):
        for j in range(nv+1):
            u=i/nu-0.5; v=j/nv
            p=Vector(tip)+side*(u*W_*(0.82+0.18*v))+up*(v*H_-0.02*math.cos(math.pi*u)*(1-v))+Vector((0,-0.025,0))*(4*u*u)
            G[(i,j)]=bm_.verts.new(p)
    for i in range(nu):
        for j in range(nv): bm_.faces.new((G[(i,j)],G[(i+1,j)],G[(i+1,j+1)],G[(i,j+1)]))
    bl=from_bm(bm_,"spade",[DIRTSTEEL],True); s=bl.modifiers.new("t","SOLIDIFY"); s.thickness=0.006; out.append(bl)
    top=Vector(tip)+up*H_
    out.append(sweep([top-up*0.05,top+up*0.06],0.022,0,20,False,"collar",(STEEL,None)))
    out.append(sweep([top+up*0.05,top+up*0.95],0.017,0,20,False,"shaft",(WOOD,None)))
    hd=top+up*0.95
    out.append(sweep([hd-side*0.08,hd+side*0.08],0.018,0,16,False,"grip",(PAINT,None)))
    out.append(sweep([hd-side*0.07,hd-side*0.07+up*-0.12+Vector((0,0,0))],0.012,0,12,False,"yoke1",(PAINT,None)))
    out.append(sweep([hd+side*0.07,hd+side*0.07+up*-0.12],0.012,0,12,False,"yoke2",(PAINT,None)))
    return out
def yard(hole,flying=0.0,seed=1):
    sky(); lawn(hole)
    fence(-7,7,4.5)
    for c,h,s in (((-5.0,6.0,0),5.0,1),((4.2,7.0,0),6.0,2),((-1.5,9.0,0),4.0,3)): tree(c,h,s)
    for x,s in ((-3.6,0.55),(2.8,0.7),(-1.0,0.45),(5.4,0.6)): [foliage((x+dx*s,4.1,s*0.6+dz*s),s*0.75,int(x*10)+i,700,0.8) for i,(dx,dz) in enumerate(((-0.5,0),(0.5,0.05),(0,0.35)))]
    for p,s,sd in (((-30,140,60),9.0,1),((40,160,70),12.0,2),((5,180,85),10.0,3)): cloud(p,s,sd)
    # house wall corner on the left, with a window
    box("wall",(-6.5,2.5,1.6),(3.0,0.25,3.2),nmat("stucco",[(0.2,(0.80,0.74,0.64)),(0.8,(0.92,0.87,0.78))],scale=30.0,bump=0.3),0.02)
    box("winf",(-6.2,2.36,1.7),(1.2,0.06,1.0),simple("frame",(0.92,0.92,0.90),0.4,0.0),0.02)
    box("glass",(-6.2,2.33,1.7),(1.05,0.02,0.85),simple("glass",(0.15,0.22,0.30),0.05,0.0,coat=1.0),0.0)
    # stray stones and a small bucket on the lawn
    rr=random.Random(seed)
    for k in range(30):
        a=rr.uniform(0,6.28); r=hole*rr.uniform(1.1,2.2)+0.1; stone((math.cos(a)*r,math.sin(a)*r,0.01),rr.uniform(0.012,0.03),k)
    LEAF=[simple("leaf%d"%i,c,0.8,0.3) for i,c in enumerate(((0.45,0.25,0.06),(0.55,0.38,0.10),(0.30,0.22,0.08)))]
    for k in range(160):          # fallen leaves, twigs and little flowers in the grass
        x=rr.uniform(-1.6,1.6); y=rr.uniform(-1.6,1.4)
        if math.hypot(x,y)<hole*1.3: continue
        if k%4==0: sweep([Vector((x,y,0.008)),Vector((x+rr.uniform(-0.12,0.12),y+rr.uniform(-0.12,0.12),0.01))],0.003,0,6,False,"twig",(ROOT,None))
        elif k%4==1:
            sweep([Vector((x,y,0)),Vector((x,y,0.06))],0.0015,0,5,False,"stem",(BLADE,None)); sph((x,y,0.062),0.008,simple("flw%d"%(k%3),((1.0,0.85,0.1),(1,1,1),(0.95,0.95,0.6))[k%3],0.8,0.0),(1,1,0.5),10)
        else: blob((x,y,0.004),(0.018,0.011,0.002),LEAF[k%3],k,0.3,12)
    GALV=nmat("galv",[(0.3,(0.42,0.43,0.44)),(0.7,(0.62,0.63,0.64))],scale=40.0,bump=0.3,rough=0.5); GALV.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=0.85
    bc=Vector((0.75,0.55,0)); lathe("bucket",[(0.0,0.0),(0.13,0.0),(0.165,0.26),(0.158,0.26),(0.124,0.008),(0.0,0.008)],GALV,loc=tuple(bc))
    sweep([bc+Vector((0.165*math.cos(2*math.pi*i/40),0.165*math.sin(2*math.pi*i/40),0.262)) for i in range(41)],0.008,0,10,False,"rim",(GALV,None))
    sweep([bc+Vector((0.168*math.cos(a_),0,0.20+0.13*math.sin(a_))) for a_ in [math.pi*i/20 for i in range(21)]],0.003,0,8,False,"handle",(GALV,None))
    for k in range(8): stone(bc+Vector((rr.uniform(-0.08,0.08),rr.uniform(-0.08,0.08),0.24)),rr.uniform(0.02,0.04),k+3,TOPSOIL)
def lathe(name,prof,m,loc=(0,0,0),seg=48):
    bm_=bmesh.new(); R_=[]
    for r,z in prof: R_.append([bm_.verts.new((loc[0]+r*math.cos(2*math.pi*k/seg),loc[1]+r*math.sin(2*math.pi*k/seg),loc[2]+z)) for k in range(seg)])
    for a in range(len(R_)-1):
        for k in range(seg): bm_.faces.new((R_[a][k],R_[a][(k+1)%seg],R_[a+1][(k+1)%seg],R_[a+1][k]))
    return from_bm(bm_,name,[m],True)
def dirt_spray(c,u,n=40,seed=2,up=1.0):
    """clods thrown out of the hole: ballistic arcs"""
    rr=random.Random(seed)
    for k in range(n):
        ph=(u*1.4+rr.random())%1.0; v=Vector((rr.uniform(-1.2,1.2),rr.uniform(-1.4,0.2),rr.uniform(1.4,2.4)*up))
        p=Vector(c)+v*ph*0.55+Vector((0,0,-4.9*(ph*0.55)**2))
        if p.z<0.0: continue
        stone(p,rr.uniform(0.006,0.022),k,TOPSOIL if k%3 else STONES[k%6])

# ============================ the ground cut-away (shots 2-4) ============================
CLAYB=soil_mat("clayB",(0.36,0.14,0.05),(0.62,0.34,0.14))
SAPRO=soil_mat("saprolite",(0.36,0.30,0.22),(0.58,0.50,0.38))
GRANITE=nmat("granite",[(0.25,(0.20,0.18,0.18)),(0.45,(0.52,0.44,0.42)),(0.62,(0.70,0.58,0.52)),(0.80,(0.30,0.28,0.28)),(0.92,(0.80,0.76,0.72))],scale=60.0,detail=4.0,bump=0.5)
LAY=[(0.00,0.35,TOPSOIL,"topsoil"),(0.35,1.20,CLAYB,"subsoil"),(1.20,2.0,SAPRO,"clay"),(2.0,2.8,GRAVEL,"gravel"),(2.8,9.0,GRANITE,"rock")]
def ground_cut(depth,hw=0.35,x0=-3.0,x1=3.0,heat=0.0):
    """layered slab cut at y=0, a shaft of half-width hw dug down to `depth` at x=0; stones of every size in every layer"""
    rr=random.Random(5)
    for top,bot,m,nm in LAY:
        mm=m if nm!="rock" or heat<=0 else hotrock("hot",heat)
        if nm=="rock" and heat<=0:      # fractures in the bedrock
            for k in range(14):
                x=rr.uniform(x0,x1); z=-rr.uniform(top,min(bot,top+3)); pts=[Vector((x,-0.01,z))]
                for j in range(5): pts.append(pts[-1]+Vector((rr.uniform(-0.25,0.25),0,rr.uniform(-0.3,0.3))))
                sweep(pts,0.008,0,6,False,"frac",(simple("fracture",(0.03,0.025,0.02),0.9,0.0),None))
        if depth>top:
            d=min(depth,bot)
            roughen(box(nm+"L",((x0-hw)/2,0.8,-(top+d)/2),(-x0-hw,1.6,d-top),mm,0.0),0.025,0.08); roughen(box(nm+"R",((x1+hw)/2,0.8,-(top+d)/2),(x1-hw,1.6,d-top),mm,0.0),0.025,0.08)
            if d<bot: roughen(box(nm+"B",(0,0.8,-(d+bot)/2),(x1-x0,1.6,bot-d),mm,0.0),0.025,0.08)
        else: roughen(box(nm,(0,0.8,-(top+bot)/2),(x1-x0,1.6,bot-top),mm,0.0),0.025,0.08)
        # stones half sunk in the cut face, sized by layer
        big={"topsoil":0.03,"subsoil":0.06,"clay":0.05,"gravel":0.09,"rock":0.25}[nm]; cnt={"topsoil":520,"subsoil":560,"clay":360,"gravel":900,"rock":140}[nm]
        for k in range(cnt):
            x=rr.uniform(x0,x1); z=-rr.uniform(top,bot)
            if abs(x)<hw and -z<depth: continue
            r=big*rr.uniform(0.08,1.0)**1.6; stone((x,rr.uniform(-0.3,0.3)*r,z),r,k+int(top*100))
    # earthworms in the topsoil, pink and segmented
    WORM=nmat("worm",[(0.3,(0.55,0.22,0.22)),(0.7,(0.72,0.36,0.34))],scale=200.0,bump=0.6)
    for k in range(7):
        x=rr.uniform(x0+0.3,x1-0.3)
        if abs(x)<hw+0.1: continue
        z=-rr.uniform(0.06,0.30); pts=[Vector((x+0.03*j,0.004,z+0.012*math.sin(j*1.4+k))) for j in range(7)]
        sweep(catmull(pts,4),0.0045,0,10,False,"worm",(WORM,None),rfun=lambda j,kk: 0.85+0.15*math.sin(j*2.2))
    # roots in the top layers
    for k in range(34):
        x=rr.uniform(x0,x1)
        if abs(x)<hw+0.05: continue
        pts=[Vector((x,0.01,0.0))]
        for j in range(6): pts.append(pts[-1]+Vector((rr.uniform(-0.12,0.12),0,-rr.uniform(0.08,0.2))))
        cp=catmull(pts,4); sweep(cp,rr.uniform(0.006,0.016),0,8,False,"root",(ROOT,None))
        for j in range(2,len(cp),3):     # fine root hairs branching off
            q=[cp[j]]
            for _ in range(3): q.append(q[-1]+Vector((rr.uniform(-0.05,0.05),0,-rr.uniform(0.02,0.05))))
            sweep(q,0.0025,0,6,False,"rh",(ROOT,None))
    # lawn on top with blades along the cut edge
    box("turf",(0,0.8,0.015),(x1-x0,1.6,0.03),GRASS,0.0)
    if depth>0:
        for s_ in (-1,1): box("turfcut",(s_*(hw+0.0),0.8,0.015),(0.001,1.6,0.03),TOPSOIL,0.0)
    bm2=bmesh.new()
    for k in range(1500):
        x=rr.uniform(x0,x1); y=rr.uniform(0.0,0.6)
        if abs(x)<hw: continue
        h=rr.uniform(0.04,0.10); a=rr.uniform(0,6.28); d=Vector((math.cos(a),math.sin(a),0))*0.02
        v1=bm2.verts.new((x-0.004,y,0.03)); v2=bm2.verts.new((x+0.004,y,0.03)); v3=bm2.verts.new(Vector((x,y,0.03+h))+d)
        bm2.faces.new((v1,v2,v3))
    from_bm(bm2,"cutblades",[BLADE],False)
    # the back wall of the shaft so the hole reads as a hole
    if depth>0: box("shaftback",(0,1.0,-depth/2),(2*hw,0.05,depth),TOPSOIL if depth<0.3 else SUBSOIL,0.0)
def sparks(c,u,n=30,seed=4):
    SP=simple("spark",(1.0,0.7,0.2),0.5,0.0,emit=(1.0,0.6,0.15),es=40.0); rr=random.Random(seed)
    for k in range(n):
        ph=(u*3+rr.random())%1.0; v=Vector((rr.uniform(-1,1),rr.uniform(-0.6,0.1),rr.uniform(0.3,1.2))).normalized()*0.6
        p=Vector(c)+v*ph+Vector((0,0,-0.8*ph*ph)); sph(p,0.004,SP,(1,1,3),8)
def drill(tip,spin,L_=1.4):
    """drill bit: steel shaft with a two-start helical flute and a carbide tip"""
    out=[sweep([Vector(tip)+Vector((0,0,0.05)),Vector(tip)+Vector((0,0,L_))],0.05,0,24,False,"core",(STEEL,None))]
    for s_ in (0,math.pi):
        pts=[Vector(tip)+Vector((0.065*math.cos(spin+s_+2*math.pi*i/14),0.065*math.sin(spin+s_+2*math.pi*i/14),0.05+i*0.02)) for i in range(int((L_-0.2)/0.02))]
        out.append(sweep(pts,0.022,0,10,False,"flute",(STEEL,None)))
    lathe("tip",[(0.0,0.0),(0.07,0.07),(0.07,0.10),(0.0,0.10)],simple("carbide",(0.25,0.25,0.28),0.3,0.1,metal=0.8),loc=tip)
    return out
def steam(c,w,h,seed=0.0):
    smoke(c,w,h,col=(0.9,0.9,0.92),dens=8.0,es=0.0,seed=seed)


def molten(name,t=0.0):
    """molten rock: dark cooled crust plates with glowing cracks between them, slowly drifting (convection)"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Location"].default_value=(t*0.15,0,-t*0.25); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    wn=N(nt,"ShaderNodeTexNoise",Scale=1.5,Detail=6.0,Distortion=1.5); L(nt,mp.outputs[0],wn.inputs["Vector"])
    mx=N(nt,"ShaderNodeMix",data_type='VECTOR'); mx.inputs[0].default_value=0.2; L(nt,mp.outputs[0],mx.inputs[4]); L(nt,wn.outputs["Color"],mx.inputs[5])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=1.6); v.feature='DISTANCE_TO_EDGE'; L(nt,mx.outputs[1],v.inputs["Vector"])
    v2=N(nt,"ShaderNodeTexVoronoi",Scale=5.0); v2.feature='DISTANCE_TO_EDGE'; L(nt,mx.outputs[1],v2.inputs["Vector"])
    crack=math_(nt,'MINIMUM',v.outputs["Distance"],math_(nt,'MULTIPLY',v2.outputs["Distance"],vb=6.0))   # big plates, only a few fine cracks
    hot=ramp(nt,[(0.0,(1.0,0.62,0.18)),(0.012,(0.95,0.28,0.03)),(0.035,(0.25,0.03,0.005)),(0.06,(0.0,0.0,0.0))]); L(nt,crack,hot.inputs["Fac"])
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=12.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    cr=ramp(nt,[(0.3,(0.04,0.025,0.02)),(0.7,(0.13,0.07,0.04))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    rim=ramp(nt,[(0.0,(1.6,1.2,1.0)),(0.12,(1.0,1.0,1.0)),(0.4,(0.55,0.55,0.55))]); L(nt,crack,rim.inputs["Fac"])     # plate edges lit by the glow, centres darker: reads as thick plates
    cm=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); cm.inputs[0].default_value=1.0; L(nt,cr.outputs["Color"],cm.inputs[6]); L(nt,rim.outputs["Color"],cm.inputs[7])
    L(nt,cm.outputs[2],b.inputs["Base Color"]); L(nt,hot.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=2.2
    h=math_(nt,'ADD',math_(nt,'MINIMUM',crack,vb=0.1),math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.05))
    bm=N(nt,"ShaderNodeBump",Strength=1.0,Distance=0.06); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    dp=N(nt,"ShaderNodeDisplacement"); dp.inputs["Scale"].default_value=0.08; dp.inputs["Midlevel"].default_value=0.05
    L(nt,math_(nt,'MINIMUM',crack,vb=0.12),dp.inputs["Height"]); L(nt,dp.outputs[0],nt.nodes["Material Output"].inputs["Displacement"])
    m.displacement_method='BUMP'   # true displacement smeared the glow; the bump plus darker plate centres give the depth
    b.inputs["Roughness"].default_value=0.9; return m
def mantle_block(hw,depth,t,squeeze=0.0):
    """cut-away slab of molten rock with a vertical shaft (half-width hw) down to `depth`"""
    M=molten("molten",t)
    for s_ in (-1,1):
        cx=s_*(hw+2.0); roughen(box("mside",(cx,0.8,-1.5),(4.0,1.6,7.0),M,0.0),0.05,0.25,5)
    roughen(box("mbot",(0,0.8,depth-2.0),(2*hw+0.02,1.6,4.0),M,0.0),0.05,0.25,4)
    roughen(box("mback",(0,1.4,-1.5),(2*hw,0.4,7.0),M,0.0),0.04,0.2,4)
def embers(c,t,n=40,seed=3):
    EM=simple("ember",(1.0,0.5,0.1),0.5,0.0,emit=(1.0,0.45,0.08),es=30.0); rr=random.Random(seed)
    for k in range(n):
        ph=(t*1.5+rr.random())%1.0; p=Vector(c)+Vector((rr.uniform(-0.25,0.25),rr.uniform(-0.3,0.1),ph*1.6))
        sph(p,rr.uniform(0.004,0.01),EM,(1,1,1),8)

# ============================ the planet (shots 5-8, 10, 11) ============================
RG=10.0
CONT={
 "namerica":[(70,-165),(72,-140),(70,-100),(75,-85),(65,-65),(60,-64),(47,-53),(45,-66),(41,-70),(35,-75),(30,-81),(25,-80),(30,-85),(29,-95),(22,-97),(18,-95),(15,-88),(9,-80),(8,-77),(15,-92),(20,-105),(30,-115),(34,-120),(40,-124),(48,-125),(58,-137),(60,-150),(55,-165),(60,-165)],
 "samerica":[(12,-72),(10,-62),(5,-52),(0,-50),(-5,-35),(-10,-37),(-23,-42),(-34,-53),(-39,-62),(-52,-68),(-55,-67),(-52,-75),(-40,-73),(-30,-71),(-18,-70),(-5,-81),(2,-79),(8,-77)],
 "eurasia":[(36,-9),(43,-9),(48,-4),(51,2),(54,8),(57,8),(58,6),(63,5),(70,20),(71,28),(68,40),(70,60),(73,80),(76,100),(73,130),(70,160),(66,179),(62,165),(60,163),(55,160),(51,157),(59,142),(54,141),(47,140),(43,132),(39,128),(35,126),(39,121),(31,122),(23,117),(21,110),(19,106),(10,107),(9,105),(1,104),(7,100),(14,98),(16,95),(22,91),(20,86),(14,80),(8,77),(15,74),(21,72),(25,66),(25,57),(26,56),(24,52),(30,48),(29,48),(23,59),(16,52),(13,45),(21,39),(28,34),(31,32),(36,36),(37,28),(41,26),(38,22),(40,19),(45,13),(42,15),(38,16),(44,8),(43,3),(39,0),(36,-6)],
 "africa":[(35,-6),(36,10),(32,20),(31,32),(22,37),(12,43),(11,51),(2,45),(-10,40),(-18,37),(-26,33),(-34,26),(-35,20),(-29,16),(-17,12),(-6,12),(5,9),(4,2),(5,-5),(4,-8),(10,-15),(15,-17),(21,-17),(28,-13)],
 "australia":[(-11,142),(-16,146),(-25,153),(-33,152),(-38,148),(-39,146),(-38,140),(-35,137),(-32,133),(-35,117),(-32,115),(-22,114),(-20,119),(-14,126),(-12,131),(-12,136),(-15,135),(-18,140)],
 "greenland":[(83,-35),(78,-18),(70,-22),(60,-43),(65,-52),(76,-70),(82,-60)],
 "uk":[(50,-5),(51,1),(53,0),(58,-3),(58,-6),(55,-5)],
 "japan":[(31,130),(35,136),(41,141),(45,142),(43,145),(39,141),(35,140),(34,132)],
 "madagascar":[(-12,49),(-25,47),(-25,44),(-16,44)],
 "borneo":[(7,117),(1,119),(-4,116),(-3,111),(2,109)],"sumatra":[(5,95),(-1,100),(-6,105),(-4,102),(2,97)],
 "nz":[(-35,173),(-41,176),(-46,170),(-44,168),(-40,173)],"newguinea":[(-1,131),(-3,141),(-8,148),(-10,147),(-8,139),(-4,133)],
 "antarctica":[(-70,lo) for lo in range(-180,181,20)]+[(-89,180),(-89,-180)],
}
COUNTRY={
 "china":[(53,123),(48,135),(42,131),(40,124),(37,122),(35,119),(31,122),(25,119),(22,114),(21,110),(22,106),(23,101),(21,99),(28,97),(28,88),(31,79),(36,76),(40,74),(45,80),(47,83),(49,87),(45,90),(42,97),(42,105),(45,112),(47,119),(50,119)],
 "australia":CONT["australia"],
 "usa":[(49,-124),(49,-95),(46,-84),(43,-82),(42,-79),(45,-75),(45,-67),(41,-70),(35,-75),(30,-81),(25,-80),(30,-85),(29,-89),(29,-95),(26,-97),(29,-103),(32,-106),(32,-117),(34,-120),(40,-124)],
}
ISRAEL=(31.8,35.2); ANTI=(-31.8,-144.8); RAPA=(-27.6,-144.3)
def ll(lat,lon,r=RG):
    la,lo=math.radians(lat),math.radians(lon); return Vector((r*math.cos(la)*math.cos(lo),r*math.cos(la)*math.sin(lo),r*math.sin(la)))
def flag_png(kind):
    from PIL import Image, ImageDraw
    w,h=600,400; im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    def star(cx,cy,r,col,rot=0):
        pts=[]
        for i in range(10):
            a=rot-math.pi/2+i*math.pi/5; rr_=r if i%2==0 else r*0.4; pts.append((cx+rr_*math.cos(a),cy+rr_*math.sin(a)))
        d.polygon(pts,fill=col)
    if kind=="china":
        d.rectangle((0,0,w,h),fill=(222,41,16)); star(100,100,60,(255,222,0))
        for cx,cy in ((200,40),(240,80),(240,140),(200,180)): star(cx,cy,20,(255,222,0),0.5)
    elif kind=="usa":
        for i in range(13): d.rectangle((0,i*h/13,w,(i+1)*h/13),fill=(178,34,52) if i%2==0 else (255,255,255))
        d.rectangle((0,0,w*0.4,h*7/13),fill=(60,59,110))
        for i in range(9):
            for j in range(6 if i%2==0 else 5):
                star(20+j*40+(20 if i%2 else 0),15+i*24,8,(255,255,255))
    else:   # australia
        d.rectangle((0,0,w,h),fill=(0,0,139)); cw,ch=w/2,h/2
        d.line((0,0,cw,ch),fill=(255,255,255),width=40); d.line((0,ch,cw,0),fill=(255,255,255),width=40)
        d.line((0,0,cw,ch),fill=(228,0,43),width=14); d.line((0,ch,cw,0),fill=(228,0,43),width=14)
        d.rectangle((cw/2-25,0,cw/2+25,ch),fill=(255,255,255)); d.rectangle((0,ch/2-25,cw,ch/2+25),fill=(255,255,255))
        d.rectangle((cw/2-14,0,cw/2+14,ch),fill=(228,0,43)); d.rectangle((0,ch/2-14,cw,ch/2+14),fill=(228,0,43))
        star(150,300,50,(255,255,255))
        for cx,cy,r in ((450,320,30),(380,190,30),(450,70,30),(520,170,30),(490,230,15)): star(cx,cy,r,(255,255,255))
    p=os.path.join(TMP,"flag_%s.png"%kind); im.save(p); return p
def land_mat(name):
    """forest, grass, desert and rock by noise; snow and ice towards the poles (world height)"""
    m=nmat(name,[(0.15,(0.05,0.14,0.03)),(0.40,(0.14,0.24,0.06)),(0.55,(0.36,0.30,0.14)),(0.70,(0.62,0.50,0.30)),(0.86,(0.40,0.36,0.32))],scale=2.4,detail=14.0,bump=1.0,dist=0.08,rough=0.85)
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]; src=b.inputs["Base Color"].links[0].from_socket
    tco=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tco.outputs["Object"],sp.inputs[0])
    az=math_(nt,'ABSOLUTE',math_(nt,'DIVIDE',sp.outputs["Z"],vb=RG))
    mr=N(nt,"ShaderNodeMapRange"); mr.inputs["From Min"].default_value=0.89; mr.inputs["From Max"].default_value=0.95; L(nt,az,mr.inputs["Value"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,mr.outputs["Result"],mx.inputs[0]); L(nt,src,mx.inputs[6]); mx.inputs[7].default_value=(0.88,0.90,0.93,1); L(nt,mx.outputs[2],b.inputs["Base Color"])
    return m
def flag_mat(kind,fill,box_):
    """flag image mapped over the country's lat/lon box, mixed over land by `fill` (0..1) as a wipe"""
    m,nt,b=NM("flag_"+kind); tc=N(nt,"ShaderNodeTexCoord"); at=N(nt,"ShaderNodeAttribute"); at.attribute_name="ll"
    img=N(nt,"ShaderNodeTexImage"); img.image=bpy.data.images.load(flag_png(kind)); img.extension='EXTEND'
    L(nt,at.outputs["Vector"],img.inputs["Vector"])
    lm=land_mat(kind+"land"); lb=lm.node_tree.nodes["Principled BSDF"]
    # wipe: the flag sweeps west to east across the country, so its real coastline shapes the filled part at every moment
    sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,at.outputs["Vector"],sp.inputs[0])
    r=math_(nt,'ADD',sp.outputs["X"],math_(nt,'MULTIPLY',sp.outputs["Y"],vb=0.15))
    lt=N(nt,"ShaderNodeMath",operation='LESS_THAN'); L(nt,r,lt.inputs[0]); lt.inputs[1].default_value=1.25*fill-0.05
    cr=ramp(nt,[(0.0,(0.22,0.33,0.10)),(1.0,(0.45,0.38,0.20))]); n=N(nt,"ShaderNodeTexNoise",Scale=3.0); L(nt,tc.outputs["Object"],n.inputs["Vector"]); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,lt.outputs[0],mx.inputs[0]); L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,img.outputs["Color"],mx.inputs[7])
    L(nt,mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.5; b.inputs["Coat Weight"].default_value=0.3
    L(nt,img.outputs["Color"],b.inputs["Emission Color"]); em=math_(nt,'MULTIPLY',lt.outputs[0],vb=0.35); L(nt,em,b.inputs["Emission Strength"])
    if HAVE_TEX:     # outside the spreading flag the patch is invisible, so the real map shows through
        tr=N(nt,"ShaderNodeBsdfTransparent"); ms=N(nt,"ShaderNodeMixShader"); L(nt,lt.outputs[0],ms.inputs[0]); L(nt,tr.outputs[0],ms.inputs[1]); L(nt,b.outputs[0],ms.inputs[2])
        L(nt,ms.outputs[0],nt.nodes["Material Output"].inputs["Surface"])
    return m
CLIPW=False; JITTER0=False
def poly_patch(name,pts,m,lift=0.02,sub=3,box_=None):
    """fill a lat/lon outline, subdivide, wrap onto the sphere; store normalised lat/lon in attribute 'll' for flags"""
    dense=[]
    for i in range(len(pts)):          # densify the outline and roughen it so coasts look natural, not polygons
        a=pts[i]; b_=pts[(i+1)%len(pts)]; n_=max(1,int(math.hypot(b_[0]-a[0],b_[1]-a[1])/0.8))
        for k in range(n_):
            t=k/n_; la=a[0]+(b_[0]-a[0])*t; lo=a[1]+(b_[1]-a[1])*t
            j=0.0 if JITTER0 else 1.3*noise.noise(Vector((la*0.35,lo*0.35,7.0)))+0.5*noise.noise(Vector((la*1.3,lo*1.3,3.0)))
            dense.append((la+j,lo+j*0.8))
    pts=dense
    bm_=bmesh.new(); vs=[bm_.verts.new((lo,la,0)) for la,lo in pts]
    try: bm_.faces.new(vs)
    except ValueError: pass
    bmesh.ops.triangulate(bm_,faces=bm_.faces[:])
    for _ in range(sub): bmesh.ops.subdivide_edges(bm_,edges=bm_.edges[:],cuts=1,use_grid_fill=True)
    las=[p[0] for p in pts]; los=[p[1] for p in pts]; bx=box_ or (min(las),max(las),min(los),max(los))
    UV=[]
    for v in bm_.verts:
        lo,la=v.co.x,v.co.y; UV.append(((lo-bx[2])/max(1e-6,bx[3]-bx[2]),(la-bx[0])/max(1e-6,bx[1]-bx[0])))
        h=lift+0.10*max(0.0,noise.noise(Vector((lo*0.08,la*0.08,0))))+0.06*abs(noise.noise(Vector((lo*0.4,la*0.4,1.0))))+0.02*noise.noise(Vector((lo*1.5,la*1.5,2.0)))
        v.co=ll(la,lo,RG+h)
    if CLIPW:      # drop the faces inside the cut-away wedge (x>0, y<0, z>0) so land never covers the opening
        UVd={v:UV[i] for i,v in enumerate(bm_.verts)}
        dead=[f for f in bm_.faces if (lambda c:(c.x>0 and c.y<0 and c.z>0))(f.calc_center_median())]
        bmesh.ops.delete(bm_,geom=dead,context='FACES')
        loose=[v for v in bm_.verts if not v.link_faces]; bmesh.ops.delete(bm_,geom=loose,context='VERTS')
        UV=[UVd[v] for v in bm_.verts]
    me=bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    at=me.attributes.new("ll",'FLOAT_VECTOR','POINT')
    for i,(u,v) in enumerate(UV): at.data[i].vector=(u,v,0)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    s=o.modifiers.new("t","SOLIDIFY"); s.thickness=0.06; s.offset=-1
    return o

EARTH_TEX=os.environ.get("EARTH_TEX",os.path.join(here,"assets","earth_color.jpg")); EARTH_ELEV=os.path.join(here,"assets","earth_elev.png")
HAVE_TEX=os.path.exists(EARTH_TEX)
def earth_mat(name="earthtex"):
    """NASA Blue Marble colour + elevation, mapped by longitude/latitude computed from object coordinates"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
    lon=math_(nt,'ARCTAN2',sp.outputs["Y"],sp.outputs["X"])
    ln=N(nt,"ShaderNodeVectorMath",operation='LENGTH'); L(nt,tc.outputs["Object"],ln.inputs[0])
    lat=math_(nt,'ARCSINE',math_(nt,'DIVIDE',sp.outputs["Z"],ln.outputs["Value"]))
    u=math_(nt,'ADD',math_(nt,'DIVIDE',lon,vb=2*math.pi),vb=0.5); v=math_(nt,'ADD',math_(nt,'DIVIDE',lat,vb=math.pi),vb=0.5)
    cm=N(nt,"ShaderNodeCombineXYZ"); L(nt,u,cm.inputs[0]); L(nt,v,cm.inputs[1])
    ic=N(nt,"ShaderNodeTexImage"); ic.image=bpy.data.images.load(EARTH_TEX); ic.interpolation='Cubic'; L(nt,cm.outputs[0],ic.inputs["Vector"])
    # the Natural Earth map is pastel: turn its light-blue water into deep ocean and give land natural, darker colours
    sc=N(nt,"ShaderNodeSeparateColor"); L(nt,ic.outputs["Color"],sc.inputs[0])
    wmask=N(nt,"ShaderNodeMapRange"); wmask.inputs["From Min"].default_value=0.05; wmask.inputs["From Max"].default_value=0.16
    L(nt,math_(nt,'SUBTRACT',sc.outputs["Blue"],sc.outputs["Red"]),wmask.inputs["Value"])
    deep=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); deep.inputs[0].default_value=1.0; deep.inputs[7].default_value=(0.06,0.16,0.34,1); L(nt,ic.outputs["Color"],deep.inputs[6])
    land=N(nt,"ShaderNodeHueSaturation"); land.inputs["Saturation"].default_value=1.5; land.inputs["Value"].default_value=0.42; L(nt,ic.outputs["Color"],land.inputs["Color"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,wmask.outputs["Result"],mx.inputs[0]); L(nt,land.outputs["Color"],mx.inputs[6]); L(nt,deep.outputs[2],mx.inputs[7])
    L(nt,mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.7
    if os.path.exists(EARTH_ELEV):
        ie=N(nt,"ShaderNodeTexImage"); ie.image=bpy.data.images.load(EARTH_ELEV); ie.image.colorspace_settings.name='Non-Color'; L(nt,cm.outputs[0],ie.inputs["Vector"])
        bm=N(nt,"ShaderNodeBump",Strength=0.9,Distance=0.06); L(nt,ie.outputs["Color"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def country_pts(iso):
    """largest outer ring of a Natural Earth country (lat, lon)"""
    import json
    g=json.load(open(os.path.join(here,"assets","countries4.json")))[iso]
    polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
    ring=max((p[0] for p in polys),key=len)
    return [(la,lo) for lo,la in ring]
def globe(rot,fills={},cut=False,clouds=True,par=None):
    """the Earth: deep ocean, rough continents, optional flag fills, thin cloud shell; all parented to an empty with `rot`"""
    E=bpy.data.objects.new("earth",None); bpy.context.collection.objects.link(E)
    OCEAN=nmat("ocean",[(0.2,(0.006,0.035,0.12)),(0.55,(0.012,0.075,0.22)),(0.9,(0.03,0.15,0.32))],scale=1.6,detail=12.0,bump=0.25,rough=0.55,dist=0.03)
    global JITTER0
    if HAVE_TEX:
        objs=[sph((0,0,0),RG,earth_mat(),(1,1,1),160)]
        for k,f in fills.items():
            iso={"china":"CHN","australia":"AUS","usa":"USA"}[k]
            JITTER0=True; objs.append(poly_patch("c_"+k,country_pts(iso),flag_mat(k,f,None),0.03,4)); JITTER0=False
    else:
        objs=[sph((0,0,0),RG,OCEAN,(1,1,1),96)]
        LM=land_mat("land")
        for k,pts in CONT.items():
            if k=="australia" and "australia" in fills: continue
            objs.append(poly_patch(k,pts,LM,0.02,2))
        for k,f in fills.items(): objs.append(poly_patch("c_"+k,COUNTRY[k],flag_mat(k,f,None),0.05,4))
    if clouds:
        CLS=simple("cloudsh",(1,1,1),0.9,0.0); m,nt,b=NM("clouds"); tc=N(nt,"ShaderNodeTexCoord")
        n=N(nt,"ShaderNodeTexNoise",Scale=0.45,Detail=15.0,Roughness=0.62,Distortion=0.35); L(nt,tc.outputs["Object"],n.inputs["Vector"])
        cr=ramp(nt,[(0.56,(0,0,0)),(0.68,(0.55,0.56,0.58)),(0.80,(0.95,0.96,0.97))]); pr0=nt.nodes["Principled BSDF"]; pr0.inputs["Roughness"].default_value=1.0; pr0.inputs["Specular IOR Level"].default_value=0.0; L(nt,n.outputs["Fac"],cr.inputs["Fac"])
        tr=N(nt,"ShaderNodeBsdfTransparent"); pr=nt.nodes["Principled BSDF"]; mx=N(nt,"ShaderNodeMixShader")
        L(nt,cr.outputs["Color"],mx.inputs[0]); L(nt,tr.outputs[0],mx.inputs[1]); L(nt,pr.outputs[0],mx.inputs[2]); L(nt,mx.outputs[0],nt.nodes["Material Output"].inputs["Surface"])
        objs.append(sph((0,0,0),RG*1.012,m,(1,1,1),96))
    atm=simple("atm",(0.4,0.65,1.0),0.5,0.0,trans=1.0,ior=1.0)
    for o in objs: o.parent=E
    E.rotation_mode='QUATERNION'; E.rotation_quaternion=rot
    return E
def face_quat(lat,lon):
    """rotation that brings (lat,lon) to face the camera on -y"""
    return Quaternion((1,0,0),math.radians(lat))@Quaternion((0,0,1),math.radians(-90-lon))
def space():
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.002,0.004,0.012,1); W.node_tree.nodes["Background"].inputs[1].default_value=1.0
    SP=simple("star",(1,1,1),0.5,0.0,emit=(1,1,1),es=6.0); rr=random.Random(2)
    for k in range(260):
        d=Vector((rr.uniform(-1,1),rr.uniform(0.2,1),rr.uniform(-1,1))).normalized(); sph(d*180,rr.uniform(0.08,0.25),SP,(1,1,1),6)
CRUSTCUT=nmat("crustcut",[(0.2,(0.22,0.16,0.11)),(0.45,(0.40,0.30,0.20)),(0.65,(0.30,0.30,0.30)),(0.85,(0.56,0.46,0.34))],scale=14.0,detail=14.0,bump=0.9)
def sunmat():
    """photosphere: bright granules with dark lanes (voronoi), darker towards the edge, a few sunspots"""
    m,nt,b=NM("sunsurf"); tc=N(nt,"ShaderNodeTexCoord")
    wn=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=4.0); L(nt,tc.outputs["Object"],wn.inputs["Vector"])
    vm=N(nt,"ShaderNodeMix",data_type='VECTOR'); vm.inputs[0].default_value=0.25; L(nt,tc.outputs["Object"],vm.inputs[4]); L(nt,wn.outputs["Color"],vm.inputs[5])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=2.2); v.feature='DISTANCE_TO_EDGE'; L(nt,vm.outputs[1],v.inputs["Vector"])
    gr=ramp(nt,[(0.0,(0.70,0.10,0.005)),(0.06,(1.0,0.32,0.01)),(0.18,(1.0,0.52,0.03)),(0.35,(1.0,0.66,0.10))]); L(nt,v.outputs["Distance"],gr.inputs["Fac"])
    n=N(nt,"ShaderNodeTexNoise",Scale=0.6,Detail=4.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    spot=ramp(nt,[(0.70,(1,1,1)),(0.74,(0.25,0.10,0.04))]); L(nt,n.outputs["Fac"],spot.inputs["Fac"])
    lw=N(nt,"ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.5
    limb=ramp(nt,[(0.0,(1,1,1)),(0.9,(0.55,0.35,0.25))]); L(nt,lw.outputs["Facing"],limb.inputs["Fac"])
    m1=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); m1.inputs[0].default_value=1.0; L(nt,gr.outputs["Color"],m1.inputs[6]); L(nt,spot.outputs["Color"],m1.inputs[7])
    m2=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); m2.inputs[0].default_value=1.0; L(nt,m1.outputs[2],m2.inputs[6]); L(nt,limb.outputs["Color"],m2.inputs[7])
    em=N(nt,"ShaderNodeEmission"); em.inputs["Strength"].default_value=1.2; L(nt,m2.outputs[2],em.inputs["Color"]); L(nt,em.outputs[0],nt.nodes["Material Output"].inputs["Surface"])
    return m
def corona():
    m,nt,b=NM("corona_"); lw=N(nt,"ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.9
    f=math_(nt,'MULTIPLY',math_(nt,'POWER',lw.outputs["Facing"],vb=2.0),math_(nt,'SUBTRACT',va=1.0,b=lw.outputs["Facing"]))   # faint halo just outside the disc, fading out
    em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(1.0,0.55,0.18,1)
    tc=N(nt,"ShaderNodeTexCoord"); sn=N(nt,"ShaderNodeTexNoise",Scale=1.2,Detail=8.0,Distortion=2.0); L(nt,tc.outputs["Object"],sn.inputs["Vector"])   # streaky flares
    L(nt,math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',f,vb=4.0),math_(nt,'ADD',sn.outputs["Fac"],vb=0.3)),em.inputs["Strength"])
    tr=N(nt,"ShaderNodeBsdfTransparent"); ad=N(nt,"ShaderNodeAddShader"); L(nt,em.outputs[0],ad.inputs[0]); L(nt,tr.outputs[0],ad.inputs[1])
    L(nt,ad.outputs[0],nt.nodes["Material Output"].inputs["Surface"]); return m
def mantlex():
    """mantle cut face: slow convection swirls, darker cooler streaks, glow only in the hottest veins"""
    m=nmat("mantle",[(0.20,(0.16,0.025,0.005)),(0.42,(0.45,0.08,0.01)),(0.60,(0.78,0.22,0.02)),(0.80,(0.98,0.48,0.07)),(0.93,(1.0,0.78,0.30))],scale=0.7,detail=15.0,bump=0.6,dist=0.06,emit=(1.0,0.35,0.04),es=0.12)
    m.node_tree.nodes["Noise Texture"].inputs["Distortion"].default_value=3.5; return m
MANTLEX=mantlex()
def planet_cut(wedge=True):
    """layered Earth with a quarter cut out, facing -y: crust, mantle, outer core, inner core"""
    rs=[(RG,"crust",earth_mat("earthcut") if HAVE_TEX else nmat("crustc",[(0.2,(0.006,0.035,0.12)),(0.55,(0.012,0.075,0.22)),(0.9,(0.03,0.15,0.32))],scale=1.6,detail=12.0,bump=0.25,rough=0.55)),
        (RG*0.993,"mantle",MANTLEX),
        (RG*0.545,"outer",nmat("outer",[(0.25,(0.85,0.32,0.03)),(0.55,(1.0,0.55,0.10)),(0.85,(1.0,0.78,0.30))],scale=1.1,detail=14.0,bump=0.3,emit=(1.0,0.5,0.08),es=0.6)),
        (RG*0.19,"inner",simple("inner",(1.0,0.9,0.6),0.3,0.0,emit=(1.0,0.88,0.5),es=4.0))]
    out=[]
    for r,nm,m in rs:
        o=sph((0,0,0),r,m,(1,1,1),128)
        if nm=="crust": roughen(o,0.05,0.6,1)
        if wedge:
            cb=box("cutter",(r*0.5,-r*0.5,r*0.5),(r*1.02,r*1.02,r*1.02),m,0.0); cb.display_type='WIRE'
            bo=o.modifiers.new("b","BOOLEAN"); bo.object=cb; bo.operation='DIFFERENCE'; cb.hide_render=True
            if nm=="crust":
                cb.data.materials.clear(); cb.data.materials.append(CRUSTCUT); bo.material_mode='TRANSFER'; CB0=cb
        out.append(o)
    if wedge and not HAVE_TEX:      # hand-drawn continents only when there is no real map
        global CLIPW; CLIPW=True; LM=land_mat("landp")
        for k,pts in CONT.items():
            if k=="antarctica": continue
            pp=poly_patch(k,[(la,lo-60) for la,lo in pts],LM,0.02,3)   # turned so Africa and Europe face the camera
        CLIPW=False
    return out
def ocean_surface(size=60,t=0.0):
    bm_=bmesh.new(); n=160; G={}
    for i in range(n+1):
        for j in range(n+1):
            x=-size/2+size*i/n; y=-size/2+size*j/n
            z=0.15*math.sin(x*0.7+t*4)+0.10*math.sin(y*1.1-t*3+x*0.3)+0.08*noise.noise(Vector((x*0.5,y*0.5,t)))
            G[(i,j)]=bm_.verts.new((x,y,z))
    for i in range(n):
        for j in range(n): bm_.faces.new((G[(i,j)],G[(i+1,j)],G[(i+1,j+1)],G[(i,j+1)]))
    SEA=nmat("sea",[(0.55,(0.006,0.05,0.12)),(0.80,(0.02,0.12,0.22)),(0.93,(0.75,0.80,0.82))],scale=3.0,detail=12.0,bump=0.5,rough=0.12,dist=0.05)
    return from_bm(bm_,"sea",[SEA],True)

# ============================ SCENES ============================
def lights_out(tg,d=6.0,sun=3.0):
    S_=light('SUN',(0,0,10),sun,(1.0,0.95,0.85)); S_.rotation_euler=(math.radians(50),math.radians(-20),math.radians(35))
    aim(light('AREA',tuple(Vector(tg)+Vector((1.2,-1.4,0.6))*d),60*d*d/16,(0.75,0.85,1.0),d*0.8),Vector(tg))
if SC in (1,9.5):   # the yard: the shovel bites in, clods fly; camera low at grass level, pushing in with a small orbit
    hole=0.10+0.18*sm(T)
    yard(hole)
    SANDS=soil_mat("sandsoil",(0.30,0.19,0.10),(0.58,0.42,0.25))
    # three real dig strokes: push in, lift a heap of soil on the blade, flick it onto a growing pile
    cyc=T*3.0; n_done=int(cyc); c=cyc-n_done; PILE=Vector((0.27,0.20,0.0))
    if c<0.4: e=sm(c/0.4); tip=Vector((0.02,-0.05,0.04-0.16*e)); ang=math.radians(26-6*e); load=0.0
    elif c<0.7: e=sm((c-0.4)/0.3); tip=Vector((0.02,-0.05,-0.12)).lerp(PILE*0.55+Vector((0,-0.05,0.26)),e); ang=math.radians(20+22*e); load=1.0
    else: e=sm((c-0.7)/0.3); tip=(PILE*0.55+Vector((0,-0.05,0.26))).lerp(Vector((0.02,-0.05,0.04)),e); ang=math.radians(42-16*e); load=0.0
    shovel(tuple(tip),ang)
    up_=Vector((0,-math.sin(ang),math.cos(ang)))
    if load>0:      # the heap riding on the blade: lumpy soil with crumbs falling off its edges
        roughen(blob(tip+up_*0.11+Vector((0,-0.035,0.0)),(0.085,0.05,0.05),SANDS,7+n_done,0.4,24),0.006,0.02,2)
        rr=random.Random(30+n_done)
        for k in range(14): stone(tip+up_*rr.uniform(0.0,0.18)+Vector((rr.uniform(-0.09,0.09),-0.05,-rr.uniform(0,0.12))),rr.uniform(0.003,0.009),k,SANDS)
    if c>=0.7:      # the flick: the heap breaks into clods and sand grains flying onto the pile
        rr=random.Random(50+n_done); f=(c-0.7)/0.3; o=PILE*0.55+Vector((0,-0.05,0.32))
        for k in range(70):
            v=Vector((rr.uniform(0.2,0.9),rr.uniform(0.1,0.7),rr.uniform(0.6,1.5))); tt=f*0.45*rr.uniform(0.8,1.2)
            q_=o+v*tt+Vector((0,0,-4.9*tt*tt))
            if q_.z>0.005: stone(q_,rr.uniform(0.003,0.016) if k%4 else rr.uniform(0.012,0.025),k,SANDS if k%3 else TOPSOIL)
    pg=min(1.0,(n_done+(1.0 if c>0.8 else 0.0))/3.0)     # the pile grows with every stroke
    if pg>0:
        roughen(blob(PILE+Vector((0,0,0.0)),(0.20*(0.5+0.5*pg),0.16*(0.5+0.5*pg),0.09*pg),SANDS,11,0.35,32),0.01,0.03,2)
        rr=random.Random(77)
        for k in range(int(40*pg)):
            a_=rr.uniform(0,6.28); r_=rr.uniform(0.05,0.26)*(0.5+0.5*pg); stone(PILE+Vector((math.cos(a_)*r_,math.sin(a_)*r_*0.8,0.01+0.05*pg*max(0,1-r_/0.22))),rr.uniform(0.006,0.02),300+k,TOPSOIL if k%2 else SANDS)
    dirt_spray((0,0,0.0),T,30)
    lights_out((0,0,0.3),4.0,3.5)
    a=math.radians(-35+35*sm(T)); d=1.45-0.45*sm(T)
    C=((math.sin(a)*d,-math.cos(a)*d,0.22+0.08*sm(T)),(0.0,0.05,0.22),30)
elif SC==10:   # the guess: whip-spin to China, Australia, USA; each fills with its flag
    space()
    tg=[("china",35,104),("australia",-25,134),("usa",39,-98)]
    SEG=[(0.0,0.126),(0.235,0.314),(0.523,0.603)]     # spin windows in T: each country lands just before its name is said (shot ~2.8 s)
    k=max(i for i in range(3) if T>=SEG[i][0]); a0,b0=SEG[k]; u=min(1.0,max(0.0,(T-a0)/(b0-a0)))
    prev=face_quat(*tg[k-1][1:]) if k>0 else face_quat(20,60)
    q=prev.slerp(face_quat(*tg[k][1:]),sm(u))
    fills={tg[i][0]:(1.0 if i<k else sm((T-b0)/0.12)) for i in range(k+1)}
    globe(q,fills)
    sun=light('SUN',(0,0,0),4.0,(1.0,0.96,0.9)); sun.rotation_euler=(math.radians(60),math.radians(-30),math.radians(-40))
    aim(light('AREA',(-25,-18,10),9000,(0.6,0.75,1.0),20),(0,0,0))
    bounce=0.6*math.sin(u*math.pi)
    C=((0,-33+bounce,4.0),(0,0,0.8),38)
elif SC in (2,3,4):    # ground cut-away: the hole deepens; 3 = shovel stops on rock; 4 = drill and heat
    if SC==2:
        depth=0.2+1.4*sm(T); ground_cut(depth)
        lift=max(0.0,math.sin(T*math.pi*4)); tip=(0.0,0.4,-depth+0.005+0.12*lift)
        shovel(tip,math.radians(4))
        rr=random.Random(3)
        for k in range(12): stone((rr.uniform(-0.15,0.15),0.4+rr.uniform(-0.1,0.1),-depth+0.08+0.25*lift+rr.uniform(0,0.06)),rr.uniform(0.01,0.03),k,SUBSOIL if k%2 else STONES[k%6])
        tg=Vector((0,0.3,-depth*0.65)); C=((0.5-0.4*T,-2.7+0.4*T,-depth*0.45+0.35),tuple(tg),32)
    elif SC==3:
        depth=2.82; ground_cut(depth)
        hit=abs(math.sin(T*math.pi*5)); shake=0.012*math.sin(T*180)*(1-hit)
        shovel((shake,0.4,-depth+0.02+0.15*hit),math.radians(4+3*math.sin(T*60)*(1-hit)))
        sparks((0,0.3,-depth),T,40)
        for k in range(6): stone((0.12*math.cos(k)+0.0,0.2,-depth+0.01),0.015,k,ROCK)
        C=((0.55-0.3*T,-2.2+0.3*T,-depth+0.55),(0,0.3,-depth+0.15),34)
    else:
        heat=sm(T); depth=3.2+1.6*sm(T); HOTTOP=depth-1.8; ground_cut(depth,0.2,heat=heat)
        drill((0,0.4,-depth),T*40)
        steam((0,0.3,-depth+0.6),0.5,1.6*heat,seed=T)
        light('POINT',(0,0.0,-depth+0.2),300*heat,(1.0,0.45,0.1),0.3)
        C=((0.9-0.6*T,-3.8+0.8*T,-depth+1.0),(0,0.3,-depth+0.3),32)
    sky() if SC==2 else None
    lights_out(C[1],5.0,2.5 if SC==2 else 1.2)
    W.node_tree.nodes["Background"].inputs[1].default_value=0.4
elif SC==5:    # crust cross-section in km: sediment, granite, dark basalt, then the glowing mantle; Everest on top for scale, the 12 km hole beside it
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.40,0.60,0.90,1)
    sky()
    def strata(name,cols,bands,bandk,speck=None,scale=0.35):
        """layered rock seen in a cut: noise colour x horizontal bands along Z (warped), optional mineral speckle"""
        m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
        n=N(nt,"ShaderNodeTexNoise",Scale=scale,Detail=14.0,Roughness=0.7); L(nt,tc.outputs["Object"],n.inputs["Vector"])
        cr=ramp(nt,cols); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
        wv=N(nt,"ShaderNodeTexWave",Scale=bands,Distortion=6.0,Detail=6.0); wv.wave_type='BANDS'; wv.bands_direction='Z'; L(nt,tc.outputs["Object"],wv.inputs["Vector"])
        br=ramp(nt,[(0.0,(1-bandk,1-bandk*1.05,1-bandk*1.1)),(1.0,(1,1,1))]); L(nt,wv.outputs["Fac"],br.inputs["Fac"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.0; L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,br.outputs["Color"],mx.inputs[7]); out=mx.outputs[2]
        if speck:
            v=N(nt,"ShaderNodeTexVoronoi",Scale=speck[0]); L(nt,tc.outputs["Object"],v.inputs["Vector"])
            sr=ramp(nt,[(0.0,speck[1]),(0.5,(1,1,1))],'CONSTANT'); L(nt,v.outputs["Distance"],sr.inputs["Fac"])
            m2=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); m2.inputs[0].default_value=1.0; L(nt,out,m2.inputs[6]); L(nt,sr.outputs["Color"],m2.inputs[7]); out=m2.outputs[2]
        L(nt,out,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.9
        h=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',wv.outputs["Fac"],vb=0.4))
        bm=N(nt,"ShaderNodeBump",Strength=0.7,Distance=0.05); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); return m
    SED=strata("sed",[(0.2,(0.62,0.40,0.18)),(0.5,(0.80,0.60,0.32)),(0.8,(0.55,0.32,0.15))],2.2,0.35)
    GRK=strata("granitekm",[(0.25,(0.62,0.38,0.32)),(0.55,(0.78,0.56,0.48)),(0.8,(0.58,0.42,0.38))],0.25,0.15,(4.0,(0.45,0.40,0.40)),0.25)
    BAS=strata("basalt",[(0.3,(0.08,0.08,0.10)),(0.7,(0.20,0.19,0.21))],0.4,0.2,(14.0,(0.30,0.34,0.24)),0.3)
    for top,bot,m in ((0,3,SED),(3,20,GRK),(20,35,BAS)):
        roughen(box("cr",(0,3,-(top+bot)/2),(80,6,bot-top),m,0.0),0.15,3.0,4)
    roughen(box("mant",(0,3,-42),(80,6,14),MANTLEX,0.0),0.2,3.0,4)
    for z in (-3,-20,-35):        # wavy layer boundaries
        sweep([Vector((-40+2*i,-0.02,z+0.6*math.sin(i*0.7))) for i in range(41)],0.08,0,6,False,"bnd",(simple("bnd",(0.05,0.04,0.03),0.9,0.0),None))
    bmE=bmesh.new(); n=60; G={}
    for i in range(n+1):
        for j in range(n+1):
            x=-40+80*i/n; y=-0.05+6*j/n; dd=abs(x+1)+0.35*abs(y-3); ev=8.8*max(0.0,1-dd/7.0)**1.5*(1+0.10*noise.noise(Vector((x*0.6,y*0.6,0))))
            ev=max(ev,8.5*max(0.0,1-(abs(x-2.2)+0.4*abs(y-3.5))/5.5)**1.6,7.8*max(0.0,1-(abs(x+4.2)+0.4*abs(y-2.5))/5.0)**1.6)
            hills=0.6*abs(noise.noise(Vector((x*0.15,y*0.3,1.0))))
            G[(i,j)]=bmE.verts.new((x,y,max(ev,hills)))
    for i in range(n):
        for j in range(n): bmE.faces.new((G[(i,j)],G[(i+1,j)],G[(i+1,j+1)],G[(i,j+1)]))
    for j0,j1 in ((0,0),(n,n)):    # close the front (cut face) and back down to the crust top, so the mountain reads as solid rock
        base=[bmE.verts.new((G[(i,j0)].co.x,G[(i,j0)].co.y,-0.05)) for i in range(n+1)]
        for i in range(n): bmE.faces.new((G[(i,j0)],G[(i+1,j0)],base[i+1],base[i]))
    def mtn_mat():
        m,nt,b=NM("mtn"); tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
        n_=N(nt,"ShaderNodeTexNoise",Scale=0.9,Detail=14.0,Roughness=0.7); L(nt,tc.outputs["Object"],n_.inputs["Vector"])
        rock=ramp(nt,[(0.3,(0.26,0.20,0.15)),(0.55,(0.46,0.36,0.26)),(0.8,(0.34,0.28,0.22))]); L(nt,n_.outputs["Fac"],rock.inputs["Fac"])
        wv=N(nt,"ShaderNodeTexWave",Scale=0.6,Distortion=4.0,Detail=6.0); wv.wave_type='BANDS'; wv.bands_direction='Z'; L(nt,tc.outputs["Object"],wv.inputs["Vector"])
        br=ramp(nt,[(0.0,(0.86,0.83,0.80)),(1.0,(1,1,1))]); L(nt,wv.outputs["Fac"],br.inputs["Fac"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.0; L(nt,rock.outputs["Color"],mx.inputs[6]); L(nt,br.outputs["Color"],mx.inputs[7])
        hz=math_(nt,'ADD',sx.outputs["Z"],math_(nt,'MULTIPLY',n_.outputs["Fac"],vb=2.0))     # snow line ~6 km, ragged
        sn=N(nt,"ShaderNodeMapRange"); sn.inputs["From Min"].default_value=6.2; sn.inputs["From Max"].default_value=7.0; L(nt,hz,sn.inputs["Value"])
        sm_=math_(nt,'MULTIPLY',sn.outputs["Result"],math_(nt,'GREATER_THAN',sx.outputs["Y"],vb=0.05))   # no snow on the cut face
        m2=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,sm_,m2.inputs[0]); L(nt,mx.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(0.90,0.92,0.96,1); L(nt,m2.outputs[2],b.inputs["Base Color"])
        b.inputs["Roughness"].default_value=0.85
        bm_=N(nt,"ShaderNodeBump",Strength=0.8,Distance=0.08); L(nt,math_(nt,'ADD',n_.outputs["Fac"],math_(nt,'MULTIPLY',wv.outputs["Fac"],vb=0.3)),bm_.inputs["Height"]); L(nt,bm_.outputs["Normal"],b.inputs["Normal"]); return m
    mtn=from_bm(bmE,"everest",[mtn_mat()],True)
    HOLE=simple("hole",(1.0,0.85,0.3),0.4,0.0,emit=(1.0,0.75,0.25),es=12.0)
    u=sm(T/0.6); sweep([Vector((-12,-0.05,0.3)),Vector((-12,-0.05,0.3-12.3*max(0.03,u)))],0.18,0,10,False,"kola",(HOLE,None))
    sun=light('SUN',(0,0,0),3.0,(1.0,0.96,0.9)); sun.rotation_euler=(math.radians(55),math.radians(15),math.radians(-30))
    C=((-6+1.5*T,-34+3*T,1.0),(-6,3,-3.0),36)
elif SC==12:    # planet cut-away: pull out from the crust to the whole planet
    space(); planet_cut()
    HOLE=simple("hole",(1.0,0.9,0.3),0.4,0.0,emit=(1.0,0.85,0.3),es=20.0)
    p0=ll(45,-90,RG)+Vector((0.012,0,0)); dn=-p0.normalized()
    sweep([p0+(-dn)*0.05,p0+dn*RG*(12/6371)*6],0.006,0,8,False,"borehole",(HOLE,None))   # 6x exaggerated so it reads at all
    sun=light('SUN',(0,0,0),3.5,(1.0,0.96,0.9)); sun.rotation_euler=(math.radians(60),math.radians(10),math.radians(-35))
    aim(light('AREA',tuple(p0+Vector((3,-1,1))),40,(1.0,0.95,0.9),2.0),p0)
    u=sm(T); tg=p0.lerp(Vector((0,0,0)),u)
    C=(tuple(tg+Vector((1.0,-0.55,0.35)).normalized()*(0.8+42*u**1.6)),tuple(tg),40)
elif SC==6:    # the mantle: a cut-away block of molten rock under a dark crust that cracks and flows; the drill goes down a shaft
    mantle_block(0.22,0.3-0.7*sm(T),T)
    drill((0.0,0.25,0.3-0.7*sm(T)),T*30,3.0)
    embers((0,0.0,0.6-0.7*sm(T)),T)
    aim(light('AREA',(3.0,-3.0,2.5),120,(1.0,0.8,0.6),2.0),(0,0,0))
    C=((-0.9+1.1*T,-3.2,1.1-0.5*T),(0,0.25,0.0-0.6*T),30)
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.04,0.01,0.005,1)
elif SC==7:    # pressure: the two sides of the shaft close in and squeeze the drill head flat
    sq=sm((T-0.15)/0.7)
    mantle_block(0.22+0.5*(1-sq)-0.18*sq,-0.4,T,squeeze=sq)
    objs=drill((0,0.25,-0.7),T*10,2.0)
    for o in objs: o.scale=(1-0.55*sq,1+0.4*sq,1-0.25*sq)
    embers((0,0.0,-0.3),T)
    aim(light('AREA',(3.0,-3.0,2.0),120,(1.0,0.8,0.6),2.0),(0,0,0))
    C=((0.4-0.3*T,-2.6+0.3*T,0.2),(0,0.25,-0.4),32)
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.04,0.01,0.005,1)
elif SC==11:   # the core glowing next to the sun's surface for scale of heat
    space(); planet_cut()
    SUN=sunmat()
    E11=bpy.data.objects.new("p11",None); bpy.context.collection.objects.link(E11)
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.location.length<RG*2: o.parent=E11
    E11.location=(0,0,-9.0); E11.rotation_euler=(math.radians(-20),0,math.radians(-35))
    sph((3.0,40,22),9.0,SUN,(1,1,1),128); sph((3.0,40,22),13.5,corona(),(1,1,1),96)
    sun=light('SUN',(0,0,0),3.0,(1.0,0.96,0.9)); sun.rotation_euler=(math.radians(70),math.radians(0),math.radians(-20))
    C=((12.0-3*T,-50+3*T,9.0),(1.0,0,2.0),34)
elif SC==8:    # Israel turned to the top, the near half of the Earth cut away: a straight line runs from Israel through the centre and out the bottom, into the Pacific
    space()
    def halfcut(o,yf):
        cb=bpy.data.objects.get("hc%.3f"%yf)
        if cb is None: cb=box("hc%.3f"%yf,(0,yf-30,0),(80,60,80),ROCK,0.0); cb.hide_render=True; cb.display_type='WIRE'
        bo=o.modifiers.new("hb","BOOLEAN"); bo.object=cb; bo.operation='DIFFERENCE'
    v=ll(*ISRAEL,1).normalized(); q0=v.rotation_difference(Vector((0,0,1)))
    q=Quaternion((0,0,1),math.radians(25+25*sm(T)))@q0
    E=globe(q,{},clouds=False)
    for o in list(E.children):
        if o.name.startswith("Sphere") or o.type=='MESH' and o.dimensions.x>RG*1.9:
            sl=o.modifiers.new("shell","SOLIDIFY"); sl.thickness=RG*0.03; sl.offset=-1
        halfcut(o,0.0)
    PL=planet_cut(False); bpy.data.objects.remove(PL[0])
    for k,o in enumerate(PL[1:]): halfcut(o,-0.03*(k+1))
    LINE=simple("line",(1.0,0.85,0.2),0.4,0.0,emit=(1.0,0.8,0.2),es=12.0)
    u=sm(T/0.75); top=Vector((0,-0.15,RG+0.25)); bot=Vector((0,-0.15,RG+0.25-(2*RG+0.5)*max(0.02,u)))
    sweep([top,bot],0.09,0,14,False,"through",(LINE,None))
    sph(Vector((0,-0.15,RG+0.25)),0.22,LINE,(1,1,1),24)
    if u>0.97: sph(Vector((0,-0.15,-RG-0.25)),0.22,LINE,(1,1,1),24)
    sun=light('SUN',(0,0,0),3.5,(1.0,0.96,0.9)); sun.rotation_euler=(math.radians(60),math.radians(15),math.radians(-30))
    C=((-27.0+6*T,-24,7.0-2*T),(0,0,0.0),36)
elif SC==9:    # the shovel bursts up out of the open ocean: crown splash, foam ring, a plume of dark dirt; a small island with palms far off
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.45,0.65,0.95,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.8
    sky(); ocean_surface(80,T)
    up=-0.8+0.95*sm(T/0.55)
    shovel((0,0,up),math.radians(-8))
    rr=random.Random(6); burst=sm(T/0.4)
    WATR=simple("WATdrop",(0.80,0.90,0.95),0.05,0.0,trans=0.9,ior=1.33)
    SPRAY=simple("spray",(0.86,0.91,0.95),0.35,0.3,60.0,trans=0.45,ior=1.33)    # aerated white water, not glass
    FOAM=nmat("foam",[(0.25,(0.30,0.45,0.55)),(0.55,(0.75,0.82,0.86)),(0.8,(0.95,0.97,0.98))],scale=40.0,bump=0.6,rough=0.8)   # lacy foam with water showing through
    FOAM.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.55
    for k in range(6):            # the water column the shovel drags up with it
        h0=(0.15+0.22*k)*burst*(1.0-0.6*sm((T-0.6)/0.4))
        pass
    for k in range(14):           # streams of water dragged up with the shovel and peeling outwards
        a_=2*math.pi*k/26+rr.uniform(-0.1,0.1); hh=burst*rr.uniform(0.6,1.3)*(1.0-0.5*sm((T-0.6)/0.4)); r0=0.05+0.08*rr.random()
        pts=[Vector((math.cos(a_)*(r0+0.25*f*f),math.sin(a_)*(r0+0.25*f*f),0.08+hh*(2*f-f*f))) for f in (0,0.25,0.5,0.75,1.0)]
        sweep(catmull(pts,4),rr.uniform(0.018,0.04),0,8,False,"stream",(WATR,None),rfun=lambda jj,kk: max(0.25,1.0-jj/20))
    for k in range(420):          # crown splash: drops thrown up and out in a ring, falling back
        a_=rr.uniform(0,6.28); sp_=rr.uniform(0.6,1.6); ph=min(1.0,T*1.6+rr.uniform(-0.1,0.1))
        p=Vector((math.cos(a_)*(0.12+sp_*0.45*ph),math.sin(a_)*(0.12+sp_*0.45*ph),0.1+rr.uniform(1.2,2.4)*ph-2.2*ph*ph))
        if p.z>-0.05: sph(p,rr.uniform(0.004,0.018),WATR if k%3 else SPRAY,(1,1,1.8),10)
    def wz(x,y): return 0.15*math.sin(x*0.7+T*4)+0.10*math.sin(y*1.1-T*3+x*0.3)+0.08*noise.noise(Vector((x*0.5,y*0.5,T)))
    m,nt,b=NM("whitewater"); tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=9.0); v.feature='DISTANCE_TO_EDGE'; L(nt,tc.outputs["Object"],v.inputs["Vector"])
    n_=N(nt,"ShaderNodeTexNoise",Scale=4.0,Detail=10.0); L(nt,tc.outputs["Object"],n_.inputs["Vector"])
    gr_=N(nt,"ShaderNodeTexGradient"); gr_.gradient_type="SPHERICAL"; mp_=N(nt,"ShaderNodeMapping"); mp_.inputs["Scale"].default_value=(1/(0.4+0.9*burst),)*3
    L(nt,tc.outputs["Object"],mp_.inputs["Vector"]); L(nt,mp_.outputs[0],gr_.inputs["Vector"])
    n_.inputs["Scale"].default_value=7.0; n_.inputs["Detail"].default_value=15.0; n_.inputs["Roughness"].default_value=0.75; n_.inputs["Distortion"].default_value=1.2
    lace=math_(nt,'ADD',n_.outputs["Fac"],math_(nt,'MULTIPLY',v.outputs["Distance"],vb=-0.25))    # patchy foam with holes, a hint of cell streaks
    msk=math_(nt,'ADD',lace,math_(nt,'MULTIPLY',gr_.outputs["Fac"],vb=0.9))
    cl=N(nt,"ShaderNodeMapRange"); cl.inputs["From Min"].default_value=0.95; cl.inputs["From Max"].default_value=1.12; L(nt,msk,cl.inputs["Value"])
    b.inputs["Base Color"].default_value=(0.92,0.95,0.97,1); b.inputs["Roughness"].default_value=0.7
    tr=N(nt,"ShaderNodeBsdfTransparent"); ms=N(nt,"ShaderNodeMixShader"); L(nt,cl.outputs["Result"],ms.inputs[0]); L(nt,tr.outputs[0],ms.inputs[1]); L(nt,b.outputs[0],ms.inputs[2])
    L(nt,ms.outputs[0],nt.nodes["Material Output"].inputs["Surface"])
    bmW=bmesh.new(); RW=[]
    for k in range(40):
        r=0.05+1.6*k/39; RW.append([bmW.verts.new((r*math.cos(2*math.pi*i/96),r*math.sin(2*math.pi*i/96),wz(r*math.cos(2*math.pi*i/96),r*math.sin(2*math.pi*i/96))+0.012)) for i in range(96)])
    for a in range(39):
        for i in range(96): bmW.faces.new((RW[a][i],RW[a][(i+1)%96],RW[a+1][(i+1)%96],RW[a+1][i]))
    from_bm(bmW,"whitewater",[m],True)
    for k in range(0):          # broken foam ring: many lumps, never a clean torus
        a_=2*math.pi*k/160+rr.uniform(-0.03,0.03); r_=(0.22+0.5*burst)*rr.uniform(0.85,1.15)
        blob((math.cos(a_)*r_,math.sin(a_)*r_,0.10),(rr.uniform(0.02,0.05),rr.uniform(0.015,0.035),rr.uniform(0.004,0.01)),FOAM,500+k,0.6,10)
    for k in range(0):           # foam patches around the hole (replaced by the whitewater sheet)
        a_=rr.uniform(0,6.28); r_=rr.uniform(0.15,1.3)*(0.5+burst); blob((math.cos(a_)*r_,math.sin(a_)*r_,0.10),(rr.uniform(0.015,0.045),rr.uniform(0.01,0.03),0.003),FOAM,k,0.6,12)
    MUD=simple("mud",(0.10,0.06,0.03),0.9,0.5)
    for k in range(260):          # dirt and pebbles from the tunnel, thrown up with the water
        ph=min(1.0,T*1.4+rr.uniform(-0.15,0.1)); v=Vector((rr.uniform(-0.6,0.6),rr.uniform(-0.6,0.6),rr.uniform(1.0,2.2)))
        p=v*ph*0.8+Vector((0,0,0.1-2.0*(ph*0.8)**2))
        if p.z>0.0: stone(p,rr.uniform(0.008,0.045),k,MUD if k%3 else STONES[k%6])
    smoke((0,0.05,0.4),0.45,1.6*burst,col=(0.35,0.25,0.18),dens=9.0,es=0.0,seed=2.0)   # brown spray haze
    ISL=nmat("island",[(0.2,(0.10,0.25,0.07)),(0.8,(0.25,0.40,0.12))],scale=3.0,bump=0.8)
    ROCKI=nmat("rocki",[(0.3,(0.22,0.20,0.18)),(0.7,(0.40,0.36,0.32))],scale=4.0,bump=0.8)
    IY=14.0
    roughen(blob((4.2,IY,0.0),(2.4,1.3,1.1),ROCKI,3,0.35,40),0.12,0.6,2); foliage((4.5,IY,1.0),1.0,77,900,0.9)
    blob((2.4,IY-0.3,0.0),(2.2,1.2,0.22),nmat("sand",[(0.3,(0.80,0.70,0.50)),(0.7,(0.90,0.82,0.62))],scale=8.0,bump=0.4),4,0.2,24)
    TRK=nmat("palmtrunk",[(0.3,(0.30,0.22,0.14)),(0.7,(0.45,0.35,0.22))],scale=20.0,bump=0.8)
    FR=simple("frond",(0.12,0.30,0.08),0.8,0.4)
    FR2=simple("frond2",(0.18,0.38,0.10),0.7,0.3)
    for k,(x,h_) in enumerate(((2.6,1.8),(1.8,1.5),(3.4,2.0))):
        base=Vector((x,IY-0.3,0.15)); top=base+Vector((0.35,0,h_))
        sweep(catmull([base,base+Vector((0.18,0,h_*0.5)),top],5),0.045,0,10,False,"palm",(TRK,None))
        bmF=bmesh.new()
        for j in range(9):
            a_=2*math.pi*j/9+k; d=Vector((math.cos(a_),math.sin(a_)*0.7,0))
            sp_=catmull([top,top+d*0.35+Vector((0,0,0.18)),top+d*0.75+Vector((0,0,-0.12))],6)
            for i in range(1,len(sp_)-1):                   # leaflets along the spine, drooping
                t_=(sp_[i+1]-sp_[i-1]).normalized(); side=t_.cross(Vector((0,0,1))).normalized(); ll_=0.16*(1-i/len(sp_))+0.04
                for sg in (-1,1):
                    e=sp_[i]+side*sg*ll_+Vector((0,0,-0.06))
                    bmF.faces.new((bmF.verts.new(sp_[i]),bmF.verts.new(sp_[i]+t_*0.03),bmF.verts.new(e+t_*0.03),bmF.verts.new(e)))
        fo=from_bm(bmF,"fronds",[FR,FR2],False)
        for i_,f in enumerate(fo.data.polygons): f.material_index=i_%2
    for p,s_,sd in (((-30,140,40),9.0,1),((40,160,50),12.0,2),((-60,150,30),7.0,3),((15,170,45),10.0,4)): cloud(p,s_,sd)
    lights_out((0,0,0.5),5.0,4.0)
    a=math.radians(20-25*sm(T)); d=1.55
    C=((math.sin(a)*d-0.35,-math.cos(a)*d,0.30),(0.35,0.6,0.70+0.15*sm(T)),22)

# ============================ camera, render ============================
finish()
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.005; S.camera.data.clip_end=2000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
S.cycles.max_bounces=8; S.cycles.transparent_max_bounces=16
# speed knobs for tests (unset = the approved quality settings)
# approved speed settings (Levi 14.12): 4 bounces + adaptive threshold 0.03 + 20 samples = ~40% faster, no visible difference (measured on S7 and S1)
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=b_
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.03"))
if os.environ.get("CLAMPI"): S.cycles.sample_clamp_indirect=float(os.environ["CLAMPI"])
import time as _t; _T0=_t.time()
S.view_settings.exposure=float(os.environ.get("EXP","0.0"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
