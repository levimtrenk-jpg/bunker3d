# Build hummus from scratch (line A, 14.12): don't say what we build until the reveal.
# Units: 1 = 10 cm everywhere (kitchen set from onion/oscene3.py uses the same scale). SCN picks the shot, CT (0..1) its time.
#  1 hook: a dry chickpea drops into a planting hole in crumbly soil, camera dives after it
#  2 time-lapse: sprout breaks the soil and grows into a bush with feathery leaves and white flowers
#  3 a hairy green pod on the plant splits open: one or two green seeds inside ("תרמיל")
#  4 golden field at sunset, crane down to chickpeas drying on a cloth
#  5 glass bowl of water: chickpeas swell overnight (night light, then morning)
#  6 boiling pot: chickpeas tumble, steam              12 macro: the back of a spoon squashes one soft chickpea
#  7 sesame field: tall plant with upright capsules   13 macro: a ripe sesame capsule splits and flings seeds (slow motion)
#  8 sesame seeds toasting in a pan, spatula         14 stone mill: smooth tahini pours into a bowl
#  9 food processor: chickpeas, tahini, lemon, garlic blend to a smooth paste
# 10 reveal: hummus plate (swirl, olive oil, paprika, whole chickpeas) and pita wiping through it
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Euler, noise
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
exec(_o.split("# ============================ SCENES ============================")[0])
for _n in ("soil_mat","blob"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0))
_f=open(os.path.join(here,'..','fuel','ffilm.py')).read()
exec(_f[_f.index("def link(o):"):_f.index("def drop_along")])
_d=open(os.path.join(here,'..','dig','dfilm.py')).read()
for _n in ("nmat","finish","roughen","stone_mesh"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_d,re.S|re.M).group(0))
T=CT; SC=SCN; C=None; FST=float(os.environ.get("FST","2.8"))
GLOSS_OK=("glass","WAT","water","oil","tahini","hummus","steam","smoke","flame","bubble","sky","sun","pot","spoon","blade","jar","juice","lemon","bokeh")
def lerp(a,b,u): return Vector(a).lerp(Vector(b),u)

# ============================ materials ============================
def seed_mat(name,dark,mid,lite,sss=0.15,rough=0.55,wr=150.0,wb=0.55):
    """chickpea / seed skin: colour by noise, fine wrinkles (stretched noise) + pores; a little light through the skin"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=wr*0.15,Detail=8.0,Roughness=0.65); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,3.2,1.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    w=N(nt,"ShaderNodeTexNoise",Scale=wr,Detail=6.0,Roughness=0.7); L(nt,mp.outputs[0],w.inputs["Vector"])
    p=N(nt,"ShaderNodeTexVoronoi",Scale=wr*4.0); L(nt,tc.outputs["Object"],p.inputs["Vector"])
    cr=ramp(nt,[(0.25,dark),(0.55,mid),(0.85,lite)]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough; b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(1.0,0.6,0.3)
    b.inputs["Subsurface Scale"].default_value=0.01
    h=math_(nt,'ADD',w.outputs["Fac"],math_(nt,'MULTIPLY',p.outputs["Distance"],vb=0.25))
    bm=N(nt,"ShaderNodeBump",Strength=wb,Distance=0.002); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
DRYPEA=seed_mat("drypea",(0.42,0.27,0.12),(0.62,0.44,0.24),(0.74,0.58,0.36))
SOAKPEA=seed_mat("soakpea",(0.42,0.28,0.12),(0.62,0.44,0.22),(0.74,0.56,0.32),sss=0.15,rough=0.45,wb=0.45)
COOKPEA=seed_mat("cookpea",(0.55,0.38,0.15),(0.70,0.52,0.26),(0.80,0.64,0.36),sss=0.2,rough=0.42,wb=0.35)
GREENPEA=seed_mat("greenpea",(0.20,0.40,0.06),(0.38,0.58,0.14),(0.55,0.72,0.26),sss=0.4,rough=0.4,wb=0.12)
SESAME=seed_mat("sesame",(0.55,0.42,0.26),(0.72,0.60,0.42),(0.82,0.72,0.54),sss=0.25,rough=0.45,wr=400.0,wb=0.3)
SESTOAST=seed_mat("sestoast",(0.42,0.22,0.06),(0.66,0.42,0.16),(0.82,0.60,0.28),sss=0.2,rough=0.4,wr=400.0,wb=0.3)
def plant_mat(name,cols,sheen=0.0,trans=0.0):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=40.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,cols); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.55; b.inputs["Sheen Weight"].default_value=sheen; b.inputs["Sheen Tint"].default_value=(0.9,1.0,0.85,1)
    b.inputs["Subsurface Weight"].default_value=trans; b.inputs["Subsurface Scale"].default_value=0.02
    v=N(nt,"ShaderNodeTexWave",Scale=70.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])                    # veins
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.002); L(nt,v.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
LEAFG=plant_mat("leafg",[(0.2,(0.10,0.26,0.05)),(0.6,(0.20,0.38,0.08)),(0.9,(0.30,0.46,0.12))],sheen=0.6,trans=0.25)   # chickpea leaves: bluish/grey-green, hairy
STEMG=plant_mat("stemg",[(0.2,(0.14,0.28,0.06)),(0.8,(0.26,0.40,0.10))],sheen=0.8)
PODG=plant_mat("podg",[(0.2,(0.30,0.50,0.10)),(0.6,(0.44,0.62,0.16)),(0.9,(0.56,0.70,0.24))],sheen=1.0,trans=0.3)
PODIN=simple("podin",(0.78,0.86,0.58),0.6,0.4,90)                                                                       # pale inner wall
LEAFD=plant_mat("leafd",[(0.2,(0.40,0.25,0.08)),(0.6,(0.62,0.44,0.16)),(0.9,(0.78,0.60,0.26))],sheen=0.3)            # dry, golden
STEMD=plant_mat("stemd",[(0.2,(0.36,0.22,0.08)),(0.8,(0.56,0.38,0.14))],sheen=0.3)
PODD=plant_mat("podd",[(0.2,(0.48,0.32,0.12)),(0.6,(0.70,0.52,0.24)),(0.9,(0.84,0.68,0.36))],sheen=0.8)
FLOWER=simple("flower",(0.86,0.86,0.82),0.5,0.2,200); FLOWER.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.5
SESLEAF=plant_mat("sesleaf",[(0.2,(0.06,0.22,0.03)),(0.6,(0.12,0.32,0.05)),(0.9,(0.20,0.40,0.08))],sheen=0.3,trans=0.2)
SESCAP=plant_mat("sescap",[(0.2,(0.16,0.32,0.05)),(0.7,(0.28,0.44,0.10))],sheen=0.6)
SESRIPE=plant_mat("sesripe",[(0.2,(0.16,0.10,0.04)),(0.6,(0.32,0.21,0.09)),(0.9,(0.46,0.34,0.16))],sheen=0.4)
SESFLW=simple("sesflower",(0.88,0.76,0.80),0.5,0.2,200); SESFLW.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.5
SOIL=soil_mat("soil",(0.05,0.03,0.018),(0.16,0.10,0.055)); SOILD=soil_mat("soild",(0.20,0.13,0.07),(0.42,0.30,0.17))   # dark wet garden soil, dry field soil
CRUMB=[soil_mat("crumb%d"%i,(0.04+0.02*i,0.025+0.012*i,0.015),(0.14+0.03*i,0.09+0.02*i,0.05)) for i in range(3)]
BURLAP=nmat("burlap",[(0.3,(0.36,0.25,0.12)),(0.7,(0.52,0.38,0.20))],scale=30.0,bump=0.0)
def weave(m,sc=420.0):
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=N(nt,"ShaderNodeTexCoord")
    w1=N(nt,"ShaderNodeTexWave",Scale=sc); w1.bands_direction='X'; L(nt,tc.outputs["Object"],w1.inputs["Vector"])
    w2=N(nt,"ShaderNodeTexWave",Scale=sc); w2.bands_direction='Y'; L(nt,tc.outputs["Object"],w2.inputs["Vector"])
    h=math_(nt,'MULTIPLY',w1.outputs["Fac"],w2.outputs["Fac"]); bm=N(nt,"ShaderNodeBump",Strength=0.8,Distance=0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
weave(BURLAP)
GLASS=simple("glass",(0.95,0.98,1.0),0.02,0.0,trans=1.0,ior=1.5); WATER=simple("water",(0.92,0.97,1.0),0.0,0.0,trans=1.0,ior=1.33)
BUBBLE=simple("bubble",(1,1,1),0.0,0.0,trans=1.0,ior=1.0)
def steel2(name,rough=(0.10,0.22)):
    m,nt,b=NM(name); b.inputs["Base Color"].default_value=(0.80,0.80,0.82,1); b.inputs["Metallic"].default_value=1.0
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(30.0,30.0,1.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=4.0,Detail=4.0); L(nt,mp.outputs[0],n.inputs["Vector"])                 # brushed rings
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=rough[0]; rr.inputs["To Max"].default_value=rough[1]; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    return m
POT=steel2("pot"); SPOON=steel2("spoon",(0.08,0.16)); BLADE=steel2("blade",(0.06,0.14))
IRON=nmat("iron",[(0.3,(0.025,0.025,0.03)),(0.8,(0.07,0.065,0.06))],scale=20.0,rough=0.55,bump=0.5)
FLAME=simple("flame",(0.2,0.4,1.0),0.5,0.0,emit=(0.25,0.45,1.0),es=8.0)
TAHINI=simple("tahini",(0.62,0.44,0.22),0.22,0.05,60,coat=0.5); TAHINI.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.4
HUMMUS=nmat("hummus",[(0.3,(0.72,0.56,0.32)),(0.6,(0.82,0.67,0.42)),(0.9,(0.88,0.76,0.52))],scale=30.0,rough=0.45,bump=0.25,dist=0.004)
HUMMUS.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.3
MASH=nmat("hummusmash",[(0.3,(0.66,0.50,0.26)),(0.7,(0.80,0.64,0.38))],scale=18.0,rough=0.5,bump=0.9,dist=0.01)
OLIVE=simple("oilolive",(0.85,0.72,0.12),0.0,0.0,trans=0.9,ior=1.47,coat=1.0)
PAPRIKA=simple("paprika",(0.55,0.06,0.02),0.8,0.4,300); PARSLEY=simple("parsley",(0.06,0.28,0.04),0.5,0.3,100)
PLATE=simple("plate",(0.86,0.84,0.80),0.25,0.1,40,coat=0.6); PLATEB=simple("plateb",(0.10,0.22,0.48),0.25,0.1,40,coat=0.6)
PITA=nmat("pita",[(0.25,(0.40,0.20,0.06)),(0.45,(0.66,0.44,0.18)),(0.7,(0.82,0.64,0.38)),(0.9,(0.88,0.74,0.50))],scale=14.0,rough=0.7,bump=0.4,dist=0.01)
PITAIN=nmat("pitain",[(0.3,(0.86,0.80,0.66)),(0.8,(0.94,0.90,0.80))],scale=60.0,rough=0.8,bump=0.9,dist=0.006)
LEMON=nmat("lemonrind",[(0.3,(0.80,0.58,0.02)),(0.8,(0.95,0.78,0.08))],scale=20.0,rough=0.35,bump=0.6,bscale=900.0,dist=0.003)
LEMONIN=simple("lemonflesh",(0.95,0.85,0.35),0.15,0.3,80,trans=0.4); LEMONW=simple("lemonpith",(0.95,0.93,0.82),0.6,0.2,80)
BASALT=nmat("basalt",[(0.3,(0.08,0.08,0.08)),(0.6,(0.18,0.17,0.16)),(0.85,(0.30,0.28,0.26))],scale=12.0,rough=0.8,bump=0.8)
PLASTIC=simple("glassproc",(0.94,0.97,1.0),0.04,0.0,trans=0.92,ior=1.49)
GREYPL=simple("greypl",(0.12,0.12,0.13),0.45,0.1,60)

# ============================ small helpers ============================
def tube_bm(bm,pts,r,seg=6,rfun=None):
    """add a tube along pts into an existing bmesh (many stems/stalks in one object)"""
    pts=[Vector(p) for p in pts]; F=frames_along(pts); rings=[]
    for j,(p,t,nn,bi) in enumerate(F):
        rr_=r*(rfun(j/(len(pts)-1)) if rfun else 1.0)
        rings.append([bm.verts.new(p+(nn*math.cos(2*math.pi*k/seg)+bi*math.sin(2*math.pi*k/seg))*rr_) for k in range(seg)])
    for j in range(len(pts)-1):
        for k in range(seg): bm.faces.new((rings[j][k],rings[j][(k+1)%seg],rings[j+1][(k+1)%seg],rings[j+1][k]))
    bm.faces.new(rings[-1]); return rings
def leaflet_bm(bm,c,u,w,ln,wd,mi=0,serr=True,cup=0.15,tipped=False):
    """flat oval leaflet with a toothed edge, slightly cupped. c centre of base, u along, w across"""
    n_=18; vs=[bm.verts.new(c)]; nrm=u.cross(w).normalized()
    pts=[]
    for side in (1,-1):
        for k in range(1,n_):
            x=k/n_; y=math.sin(math.pi*x**0.8)*(0.5 if not tipped else 0.5*(1-x)**0.4)*(1.0+(0.14 if (serr and k%2 and x>0.35) else 0.0))
            pts.append((x,side*y))
    pts=pts[:n_-1]+[(1.0,0.0)]+pts[n_-1:][::-1]
    ring=[bm.verts.new(c+u*ln*x+w*wd*y+nrm*(cup*wd*(y*2)**2)) for x,y in pts]
    f=[]
    for i in range(len(ring)):
        f.append(bm.faces.new((vs[0],ring[i],ring[(i+1)%len(ring)])))
    for ff in f: ff.material_index=mi
    return f
def sesame_seed_bm(bm,c,s,rot,dark=False):
    """flat teardrop seed ~3 mm"""
    q=Euler(rot).to_matrix(); n_=10; top=[];bot=[]
    for k in range(n_):
        a=2*math.pi*k/n_; x=math.cos(a); y=math.sin(a)*(0.62-0.22*x)
        top.append(bm.verts.new(c+q@Vector((x*0.15,y*0.15,0.035))*s)); bot.append(bm.verts.new(c+q@Vector((x*0.15,y*0.15,-0.035))*s))
    ct=bm.verts.new(c+q@Vector((0,0,0.05))*s); cb=bm.verts.new(c+q@Vector((0,0,-0.05))*s)
    for k in range(n_):
        k2=(k+1)%n_; bm.faces.new((ct,top[k],top[k2])); bm.faces.new((cb,bot[k2],bot[k])); bm.faces.new((top[k],bot[k],bot[k2],top[k2]))

# chickpea: round seed with a beak (the 'ram head'), a crease and wrinkles
def pea_mesh(seed,cooked=False):
    rr=random.Random(seed); bm_=bmesh.new(); bmesh.ops.create_icosphere(bm_,subdivisions=4,radius=1.0); off=Vector((seed*2.3,seed*0.7,seed*1.1))
    beak=Vector((1,0,-0.25)).normalized()
    for v in bm_.verts:
        d=v.co.normalized(); k=1+0.10*noise.noise(d*2.0+off)+(0.025 if not cooked else 0.01)*noise.noise(d*9+off)
        b_=max(0.0,d.dot(beak))**7; k+=0.42*b_
        if d.x<0.6: k-=0.07*math.exp(-(d.y/0.10)**2)*max(0,d.z+0.3)     # crease over the top
        k-=0.05*max(0,d.dot(beak))**2*abs(d.y)*2
        v.co=Vector((d.x*k,d.y*k*0.86,d.z*k*0.9))
    me=bpy.data.meshes.new("pea%d"%seed); bm_.to_mesh(me); bm_.free()
    for p in me.polygons: p.use_smooth=True
    return me
PEAM=[pea_mesh(i) for i in range(6)]; PEAC=[pea_mesh(i+10,True) for i in range(4)]
PR=0.045                                                          # dry chickpea radius: 9 mm across
def pea(loc,s=1.0,seed=0,m=None,rot=None,cooked=False):
    o=link(bpy.data.objects.new("pea",(PEAC if cooked else PEAM)[seed%(4 if cooked else 6)])); o.location=loc; o.scale=(PR*s,)*3
    rr=random.Random(seed*7+1); o.rotation_euler=rot or (rr.uniform(0,6.3),rr.uniform(0,6.3),rr.uniform(0,6.3))
    if not o.data.materials: o.data.materials.append(DRYPEA)
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m or (COOKPEA if cooked else DRYPEA); return o
def pile(center,rad,n,s,seed,m=None,zbase=0.0,cooked=False,dome=0.6):
    """a heap of peas: settled in layers, higher in the middle"""
    rr=random.Random(seed); out=[]
    for i in range(n):
        a=rr.uniform(0,6.283); d=rad*math.sqrt(rr.random()); z=zbase+PR*s*0.8+dome*PR*s*2.2*(1-(d/rad)**2)*rr.random()
        out.append(pea((center[0]+d*math.cos(a),center[1]+d*math.sin(a),z),s*rr.uniform(0.9,1.08),rr.randrange(99),m,cooked=cooked))
    return out

def sky_grad(cols,es=1.0,R=600):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R,location=(0,0,0)); o=bpy.context.object
    m,nt,b=NM("sky"); tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
    mr=N(nt,"ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-R*0.05; mr.inputs["From Max"].default_value=R*0.6; L(nt,sp.outputs["Z"],mr.inputs["Value"])
    cr=ramp(nt,cols); L(nt,mr.outputs["Result"],cr.inputs["Fac"])
    em=N(nt,"ShaderNodeEmission"); em.inputs["Strength"].default_value=es; L(nt,cr.outputs["Color"],em.inputs["Color"]); L(nt,em.outputs[0],nt.nodes["Material Output"].inputs["Surface"])
    o.data.materials.append(m); o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False; return o
def ground(size,m,amp=0.06,scale=0.9,loc=(0,0,0),sub=7):
    bpy.ops.mesh.primitive_plane_add(size=size,location=loc); g=bpy.context.object; put(g,m); roughen(g,amp,scale,sub); return g
def crumbs(center,rad,n,seed,zf=None,smin=0.012,smax=0.05,hole=None):
    """soil crumbs and tiny clods in one mesh (3 materials)"""
    rr=random.Random(seed); bm=bmesh.new(); mi=[]
    for i in range(n):
        a=rr.uniform(0,6.283); d=rad*math.sqrt(rr.random()); x=center[0]+d*math.cos(a); y=center[1]+d*math.sin(a)
        if hole and math.hypot(x-hole[0],y-hole[1])<hole[2]: continue
        s=rr.uniform(smin,smax)*(1 if rr.random()<0.85 else 2.2); z=(zf(x,y) if zf else 0.0)+s*0.3
        g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=s)
        off=Vector((rr.random()*9,rr.random()*9,i))
        for v in g["verts"]:
            k=1+0.35*noise.noise(v.co/s*1.3+off); v.co=Vector((x,y,z))+Vector((v.co.x*k,v.co.y*k*rr.uniform(0.8,1.1),v.co.z*k*0.7))
        mi.append(rr.randrange(3))
    k=0; nf=len(bm.faces)//max(1,len(mi)) if mi else 0
    o=from_bm(bm,"crumbs",CRUMB,True)
    for f in o.data.polygons: f.material_index=mi[min(len(mi)-1,f.index//max(1,nf))] if mi else 0
    return o
STONES=[simple("st%d"%i,c,0.8,0.6,80.0) for i,c in enumerate(((0.16,0.13,0.10),(0.24,0.20,0.15),(0.12,0.10,0.08),(0.30,0.25,0.19)))]
STM=[stone_mesh(i,1.0) for i in range(8)]
def pebble(loc,r,seed):
    o=link(bpy.data.objects.new("st",STM[seed%8])); o.location=loc; o.scale=(r,r,r); rr=random.Random(seed); o.rotation_euler=(rr.uniform(0,6),rr.uniform(0,6),rr.uniform(0,6))
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=STONES[seed%4]; return o

# ============================ chickpea plant ============================
def compound_leaf(bm,base,u,up,L_,nl,lw,mi_leaf,rach,ls=1.0,droop=0.25,rr=None):
    """pinnate leaf: a rachis with nl pairs of small toothed leaflets + one at the tip"""
    side=u.cross(up).normalized(); pts=[base+u*L_*t+up*(L_*0.25*t-droop*L_*t*t) for t in (0,0.25,0.5,0.75,1.0)]
    rach.append(pts)
    for i in range(nl):
        t=0.18+0.78*i/max(1,nl-1); p=base+u*L_*t+up*(L_*0.25*t-droop*L_*t*t)
        for sg in (1,-1):
            d=(side*sg+u*0.35+up*rr.uniform(0.05,0.35)).normalized(); w=d.cross(up).normalized()
            if w.length<0.1: w=u
            leaflet_bm(bm,p,d,w,lw*ls*rr.uniform(0.85,1.1),lw*0.62*ls,mi_leaf,True,0.2)
    tip=pts[-1]; leaflet_bm(bm,tip,(u+up*0.1).normalized(),side,lw*ls,lw*0.62*ls,mi_leaf,True,0.2)
def chickpea_plant(base,g,seed,dry=False,flowers=0.0,pods=0,hero_pod=None,scale=1.0):
    """bushy chickpea plant ~40 cm (4 units) when g=1. Returns the object list."""
    rr=random.Random(seed); bmS=bmesh.new(); bmL=bmesh.new(); bmF=bmesh.new(); bmP=bmesh.new(); rach=[]
    H=3.4*scale*max(0.02,g); base=Vector(base); stems=[]
    nb=max(1,int(1+9*min(1,g*1.4)))
    for b in range(nb):
        a=rr.uniform(0,6.283)+b*2.4; lean=(0.25 if b==0 else rr.uniform(0.6,1.1))*min(1,g*1.5)
        hb=H*(1.0 if b==0 else rr.uniform(0.6,0.95)); s0=base+Vector((0,0,H*0.06*(b>0)))
        ctrl=[s0,s0+Vector((math.cos(a)*lean*hb*0.25,math.sin(a)*lean*hb*0.25,hb*0.35)),s0+Vector((math.cos(a)*lean*hb*0.55,math.sin(a)*lean*hb*0.55,hb*0.7)),s0+Vector((math.cos(a)*lean*hb*0.7,math.sin(a)*lean*hb*0.7,hb))]
        pts=catmull(ctrl,6); stems.append(pts)
        tube_bm(bmS,pts,0.028*scale*min(1,0.4+g),6,lambda t:1-0.6*t)
        nleaf=max(1,int(len(pts)*1.7*min(1,g*1.3)))
        for k in range(nleaf):
            t=0.12+0.86*k/max(1,nleaf-1); p,tg=along(pts,t)
            ang=k*2.4+b; u=Vector((math.cos(ang),math.sin(ang),0.55)).normalized()
            Ls=(0.55 if not dry else 0.45)*scale*min(1,0.3+g)*(1.0-0.35*t)
            compound_leaf(bmL,p,u,Vector((0,0,1)),Ls,6 if g>0.4 else 3,0.13*scale*min(1,0.35+g)*(0.75 if dry else 1.0),rr.randrange(1),rach,1.0,0.35 if not dry else 0.6,rr)
            if flowers>0 and rr.random()<flowers and t>0.35:
                q=p+u*0.12*scale+Vector((0,0,0.06*scale)); rach.append([p,p+u*0.06*scale+Vector((0,0,0.06*scale)),q])
                for j in range(5):            # small white pea-flower: a round banner and two wings around a keel
                    aa=j*1.2566; d=Vector((math.cos(aa),math.sin(aa),0.6)).normalized(); w=d.cross(Vector((0,0,1))).normalized()
                    leaflet_bm(bmF,q,d,w if w.length>0.1 else Vector((1,0,0)),0.10*scale,0.09*scale,0,False,0.5)
            if pods>0 and rr.random()<pods and t>0.25:
                q=p+u*0.10*scale-Vector((0,0,0.12*scale)); rach.append([p,p+u*0.08*scale,q])
                pod_bm(bmP,q,Vector((rr.uniform(-0.3,0.3),rr.uniform(-0.3,0.3),-1)).normalized(),0.22*scale,0.13*scale,rr.random())
    for pts in rach: tube_bm(bmS,pts,0.006*scale,4)
    out=[from_bm(bmS,"stem",[STEMD if dry else STEMG]),from_bm(bmL,"leaves",[LEAFD if dry else LEAFG],False)]
    if bmF.verts: out.append(from_bm(bmF,"flowers",[FLOWER],False))
    else: bmF.free()
    if bmP.verts: out.append(from_bm(bmP,"pods",[PODD if dry else PODG]))
    else: bmP.free()
    return out,stems
def pod_bm(bm,c,d,ln,wd,seed):
    """inflated pod (oval balloon) with a beaked tip, hanging along d"""
    g=bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1.0); q=d.to_track_quat('Z','Y').to_matrix()
    for v in g["verts"]:
        x,y,z=v.co; z2=(z+1)/2; k=1+0.05*noise.noise(Vector((x,y,z))*2+Vector((seed*9,0,0)))
        r_=wd*0.5*k*(1-0.12*z2); p=Vector((x*r_,y*r_*0.85,z*ln*0.5))
        if z>0.85: p.z+=ln*0.12*(z-0.85)/0.15
        v.co=c+q@(p+Vector((0,0,ln*0.5)))

# ============================ sesame ============================
def capsule_bm(bm,c,d,ln,wd,open_=0.0,mi=0):
    """oblong 4-sided capsule; open_ splits the top into 4 valves that curl outwards"""
    q=d.to_track_quat('Z','Y').to_matrix(); nz=16; na=24
    for vq in range(4):                       # one valve = a quarter of the wall, thickness via double surface
        rings=[]
        for i in range(nz+1):
            z=i/nz; prof=math.sin(math.pi*min(1,z*1.15)**0.7)*0.5+0.5*(z<0.9); r_=wd*0.5*(0.35+0.65*math.sin(math.pi*min(0.999,z*0.95+0.03))**0.5)
            if z>0.92: r_*=1-(z-0.92)/0.08*0.7
            row=[]
            for j in range(na//4+1):
                a=(vq+j/(na//4))*math.pi/2; groove=1-0.18*(abs(math.sin(2*a))<0.15)
                rad=r_*(0.92+0.08*abs(math.cos(2*a)))*groove
                p=Vector((rad*math.cos(a),rad*math.sin(a),z*ln))
                if open_>0 and z>0.6:       # valve peels outwards from 35% height up
                    am=(vq+0.5)*math.pi/2; outv=Vector((math.cos(am),math.sin(am),0)); s_=(z-0.6)/0.4
                    ang=open_*0.75*s_**1.6; p=p+outv*ln*0.65*math.sin(ang)*s_ - Vector((0,0,ln*0.65*(1-math.cos(ang))*s_*0.6))
                    p=p+outv*wd*0.15*open_*s_
                row.append(bm.verts.new(c+q@p))
            rings.append(row)
        for i in range(nz):
            for j in range(na//4):
                f=bm.faces.new((rings[i][j],rings[i][j+1],rings[i+1][j+1],rings[i+1][j])); f.material_index=mi
def sesame_plant(base,h,seed,ripe=False,flowers=True,hero=False,open_=0.0):
    rr=random.Random(seed); base=Vector(base); bmS=bmesh.new(); bmL=bmesh.new(); bmC=bmesh.new(); bmF=bmesh.new()
    lean=Vector((rr.uniform(-0.06,0.06),rr.uniform(-0.06,0.06),1)).normalized()
    pts=catmull([base,base+lean*h*0.35+Vector((rr.uniform(-.1,.1),0,0)),base+lean*h*0.7,base+lean*h],6)
    tube_bm(bmS,pts,0.07,8,lambda t:1-0.55*t)
    nn=20
    for k in range(nn):
        t=0.1+0.85*k/nn; p,tg=along(pts,t); a=k*math.pi/2+rr.uniform(-0.2,0.2)
        for sg in (1,-1):                       # opposite pairs of long lance leaves
            d=Vector((math.cos(a)*sg,math.sin(a)*sg,0.35-0.5*(t<0.5))).normalized(); w=d.cross(Vector((0,0,1))).normalized()
            lf=1.4*(1.2-0.7*t); p2=p+d*0.08
            if ripe and t<0.6: continue        # lower leaves fall before harvest
            leaflet_bm(bmL,p2,(d-Vector((0,0,0.3))).normalized(),w,lf,lf*(0.55 if t<0.4 else 0.32),0,False,0.25,True)
            tube_bm(bmS,[p,p2],0.012,4)
        if t>0.3:                               # capsules in the leaf axils, pointing up along the stem
            for sg in (1,-1):
                d=(Vector((math.cos(a+0.8)*sg,math.sin(a+0.8)*sg,0))*0.35+Vector((0,0,1))).normalized()
                c0=p+Vector((math.cos(a+0.8)*sg,math.sin(a+0.8)*sg,0))*0.09
                if t<0.85 or ripe: capsule_bm(bmC,c0,d,0.28*(0.8 if t>0.75 else 1.0),0.10,open_ if (ripe and rr.random()<0.4) else 0.0)
                elif flowers:                   # tubular pale-pink flower near the top
                    g=bmesh.ops.create_cone(bmF,cap_ends=False,segments=12,radius1=0.02,radius2=0.07,depth=0.22)
                    qq=d.to_track_quat('Z','Y').to_matrix()
                    for v in g["verts"]: v.co=c0+qq@(v.co+Vector((0,0,0.11)))
    out=[from_bm(bmS,"sstem",[SESRIPE if ripe else STEMG]),from_bm(bmL,"sleaves",[SESLEAF],False),from_bm(bmC,"caps",[SESRIPE if ripe else SESCAP])]
    if bmF.verts: out.append(from_bm(bmF,"sflowers",[SESFLW],False))
    else: bmF.free()
    for o in out[2:3]:
        for p in o.data.polygons: p.use_smooth=True
    return out

# ============================ kitchen pieces ============================
def bowl_glass(loc,R,H):
    lathe("glassbowl",[(0.0,0.0),(R*0.55,0.0),(R*0.85,H*0.15),(R,H*0.75),(R,H),(R-0.025,H),(R-0.025,H*0.75),(R*0.83,H*0.17),(R*0.53,0.025),(0.0,0.025)],GLASS,loc=loc,seg=96)
def lamp_glow(): pass
def pot(loc,R,H):
    lathe("potbody",[(0.0,0.0),(R-0.08,0.0),(R,0.08),(R,H),(R+0.03,H+0.02),(R-0.02,H+0.02),(R-0.03,0.1),(R-0.1,0.03),(0.0,0.03)],POT,loc=loc,seg=96)
    for sg in (1,-1):                          # side handles
        sweep([Vector(loc)+Vector((sg*(R-0.02),0,H*0.8)),Vector(loc)+Vector((sg*(R+0.22),0,H*0.85)),Vector(loc)+Vector((sg*(R+0.26),0,H*0.9))],0.04,0,12,False,"handle",(POT,None))
def burner(loc,R):
    x,y,z=loc
    lathe("burnercap",[(0.0,0.0),(R*0.35,0.0),(R*0.35,0.06),(R*0.3,0.08),(0.0,0.08)],IRON,loc=(x,y,z))
    for k in range(4):                         # cast-iron grate arms
        a=k*math.pi/2+math.pi/4; box("grate",(x+math.cos(a)*R*0.75,y+math.sin(a)*R*0.75,z+0.12),(R*0.9,0.06,0.07),IRON,0.01,rot=(0,0,a))
    lathe("grater",[(R*1.05,0.0),(R*1.15,0.0),(R*1.15,0.14),(R*1.05,0.14)],IRON,loc=(x,y,z))
    bm=bmesh.new()
    for k in range(28):                        # blue flame tongues round the cap
        a=2*math.pi*k/28; g=bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=0.022,radius2=0.0,depth=0.09)
        for v in g["verts"]: v.co=Vector((x+math.cos(a)*(R*0.36+v.co.z*0.4),y+math.sin(a)*(R*0.36+v.co.z*0.4),z+0.08+0.045+v.co.z))+Vector((v.co.x,v.co.y,0))
    from_bm(bm,"flame",[FLAME])
RIG=None
def counter_light(warm=1.0,cool=1.0,night=0.0):
    """kitchen lights are placed relative to the camera at the end (studio_rig), so the key always rakes across the subject"""
    global RIG; RIG=(warm,cool,night)
def studio_rig(cam,tgt,warm=1.0,cool=1.0,night=0.0):
    # ROOT CAUSE of the flat 'unlit' look (Levi 14.12, soaking bowl): the key came from the camera's side and every light was a huge
    # soft panel, so nothing had a lit side, a dark side or a contact shadow. Rule: key 60-100 deg off the camera axis, raised ~45 deg,
    # small enough to cast a defined shadow; fill <= 1/4 of the key on the other side; warm rim from behind; wall wash only on the tiles.
    cam=Vector(cam); tgt=Vector(tgt); d=(tgt-cam); d.z=0; d.normalize(); side=Vector((-d.y,d.x,0))
    D=max(2.5,(cam-tgt).length*1.1)
    def put_(az_side,back,up,dist,e,col,size):
        p=tgt+(side*az_side+d*back).normalized()*dist*math.cos(math.radians(up))+Vector((0,0,dist*math.sin(math.radians(up))))
        aim(light('AREA',tuple(p),e*dist*dist/9.0,col,size),tgt)
    k=(1-0.85*night)*warm
    put_(-1.0,0.35,48,D,300*k,(1.0,0.80,0.58),0.55)             # key: warm, from the left, slightly behind the subject
    put_(1.0,-0.4,25,D,45*cool,(0.60,0.78,1.0),2.0)              # fill: cool, weak, other side
    put_(0.5,1.0,35,D,220,(1.0,0.72,0.42),0.8)                   # rim from behind
    if night>0: put_(1.0,0.6,40,D,260*night,(0.45,0.6,1.0),0.7)  # moonlight from the window side (not from the camera)
    aim(light('AREA',(0,0.6,3.4),22,(0.6,0.9,1.0),4.0),(0,2.3,1.2))   # wall wash so the tiles glow
def lightcheck(cam,tgt):
    """pre-render gate: every object must be able to take light and shadow. Prints FAIL lines; LCHK=strict makes them fatal."""
    bpy.context.view_layer.update()
    fails=[]; cam=Vector(cam); tgt=Vector(tgt); v=(cam-tgt).normalized()
    glow=("flame","sky","sun","bokeh","steam","smoke","star","galaxy")
    used=set(sl.material.name for o in bpy.data.objects if o.type=='MESH' for sl in o.material_slots if sl.material)
    for o in bpy.data.objects:
        for ps in getattr(o,'particle_systems',[]): pass
    for m in bpy.data.materials:
        if not m.use_nodes or m.name not in used: continue
        b=m.node_tree.nodes.get("Principled BSDF")
        if b is None: continue
        es=b.inputs["Emission Strength"].default_value
        if es>0 and any(c>0 for c in b.inputs["Emission Color"].default_value[:3]) and not m.name.startswith(glow): fails.append("emission on "+m.name)
        if b.inputs["Base Color"].default_value[:3]!=(0,0,0) and max(b.inputs["Base Color"].default_value[:3])>0.92 and not b.inputs["Base Color"].is_linked and not m.name.startswith(GLOSS_OK): fails.append("near-white albedo "+m.name)
    noshadow=("glass","water","sky","bokeh","flame","smoke","steam","sundisc","oilolive")
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.visible_shadow and not any((sl.material and sl.material.name.startswith(noshadow)) for sl in o.material_slots): fails.append("no shadow "+o.name)
    keys=[o for o in bpy.data.objects if o.type=='LIGHT']
    best=max(keys,key=lambda o:o.data.energy/max(1.0,(o.location-tgt).length**2) if o.data.type!='SUN' else 1e9,default=None)
    if best:
        ld=(Vector((0,0,1)) if best.data.type=='SUN' else (best.location-tgt)).normalized()
        if best.data.type=='SUN': ld=best.matrix_world.to_3x3()@Vector((0,0,1))
        ang=math.degrees(v.angle(ld)); print("LIGHTCHECK key %s %.0f deg off the camera axis"%(best.name,ang))
        if ang<40 or ang>150: fails.append("key light only %.0f deg from the camera: flat front light"%ang)
    for f in fails: print("LIGHTCHECK FAIL",f)
    if fails and os.environ.get("LCHK")=="strict": raise SystemExit("lightcheck failed")

# ============================ SCENES ============================
SUNSET=[(0.0,(1.0,0.62,0.30)),(0.12,(1.0,0.72,0.42)),(0.45,(0.55,0.62,0.78)),(1.0,(0.18,0.30,0.62))]
DAY=[(0.0,(0.85,0.88,0.92)),(0.2,(0.62,0.76,0.95)),(1.0,(0.20,0.40,0.85))]
def garden(hole=(0,0,0.16),seed=1,sprout=None):
    """crumbly garden bed with a planting hole: undulating soil + crumbs + pebbles + a few weeds; far field blurred"""
    hx,hy,hr=hole
    def zf(x,y):
        d=math.hypot(x-hx,y-hy); dip=-0.17*math.exp(-(d/hr)**2*1.2)
        return 0.035*noise.noise(Vector((x*1.6,y*1.6,0.3)))+dip+0.02*math.exp(-((d-hr*1.25)/(hr*0.45))**2)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=300,y_subdivisions=300,size=14,location=(0,0,0)); g=bpy.context.object
    for v in g.data.vertices: v.co.z=zf(v.co.x,v.co.y)
    for p in g.data.polygons: p.use_smooth=True
    put(g,SOIL); tx=bpy.data.textures.new("gx","CLOUDS"); tx.noise_scale=0.08; dp=g.modifiers.new("dp","DISPLACE"); dp.texture=tx; dp.strength=0.012; dp.texture_coords='GLOBAL'
    ground(160,SOIL,0.12,4.0,(0,0,-0.32),6)
    crumbs((hx,hy),1.8,1400,seed,zf,0.008,0.035,(hx,hy,hr*0.55))
    crumbs((hx,hy),hr*0.9,260,seed+5,zf,0.006,0.018)                 # loose crumbs inside the hole
    rr=random.Random(seed)
    for i in range(30):
        a=rr.uniform(0,6.28); d=rr.uniform(0.55,2.5); x=hx+d*math.cos(a); y=hy+d*math.sin(a); pebble((x,y,zf(x,y)+0.01),rr.uniform(0.015,0.045),rr.randrange(99))
    for i in range(14):                         # small weeds/grass tufts at the edges of view
        a=rr.uniform(0,6.28); d=rr.uniform(1.0,3.5); x=hx+d*math.cos(a); y=hy+d*math.sin(a); bm=bmesh.new()
        for j in range(9):
            b_=rr.uniform(0,6.28); h_=rr.uniform(0.15,0.4); tube_bm(bm,[Vector((x,y,zf(x,y))),Vector((x+math.cos(b_)*h_*0.2,y+math.sin(b_)*h_*0.2,zf(x,y)+h_*0.6)),Vector((x+math.cos(b_)*h_*0.45,y+math.sin(b_)*h_*0.45,zf(x,y)+h_))],0.008,4,lambda t:1-0.8*t)
        from_bm(bm,"weed",[STEMG])
    return zf

if SC==1:   # hook: a dry chickpea falls into the hole; the camera dives after it
    zf=garden()
    sky_grad(DAY,1.2)
    sun=light('SUN',(0,0,10),4.0,(1.0,0.92,0.80)); sun.rotation_euler=(math.radians(62),0,math.radians(95)); sun.data.angle=math.radians(3)
    aim(light('AREA',(-1.5,-1.2,1.2),40,(0.7,0.82,1.0),1.5),(0,0,0))
    # the seed: falls from above the frame, lands, one small bounce, settles in the hole
    u=T
    if u<0.42: z=1.2-1.2*(u/0.42)**2; x=0.0
    elif u<0.55: s_=(u-0.42)/0.13; z=0.05*math.sin(math.pi*s_); x=0.02*s_
    else: z=0.0; x=0.02
    z0=zf(0.02,0)+PR*0.85
    pea((x,0.0,z0+max(0.0,z)),1.0,3,rot=(0.4+u*6,0.2,0.3+u*2))
    # dust puff when it lands
    if 0.42<u<0.8:
        rr=random.Random(5); bm=bmesh.new(); k_=(u-0.42)/0.38
        for i in range(70):
            a=rr.uniform(0,6.28); r_=0.04+0.25*k_*rr.uniform(0.5,1.2); hh=0.12*math.sin(math.pi*min(1,k_*1.2))*rr.uniform(0.3,1.0)
            g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.004,0.01))
            for v in g["verts"]: v.co+=Vector((r_*math.cos(a),r_*math.sin(a),zf(0,0)+hh))
        from_bm(bm,"dust",[CRUMB[1]])
    p0=Vector((0.9,-1.9,1.25)); p1=Vector((0.12,-0.36,0.40)); e=sm(T)
    C=(p0.lerp(p1,e),Vector((0.0,0.0,0.05+0.6*(1-e)*max(0,0.45-T)-0.17*e)),38+20*e); FST=2.0

elif SC==2:   # time-lapse: sprout -> bush with flowers
    zf=garden()
    sky_grad(DAY,1.2)
    sun=light('SUN',(0,0,10),4.0,(1.0,0.93,0.82)); sun.rotation_euler=(math.radians(58),0,math.radians(110-30*T)); sun.data.angle=math.radians(3)  # the sun swings across: time passing
    aim(light('AREA',(-2,-2,2),60,(0.7,0.82,1.0),2.0),(0,0,0.6))
    g=0.03+0.97*sm(T/0.92)
    if g<0.12:                                 # the seedling: a hooked shoot pushing up, two first leaves
        hh=0.35*g/0.12; bm=bmesh.new(); tube_bm(bm,catmull([(0,0,zf(0,0)-0.02),(0,0.02,zf(0,0)+hh*0.5),(0.03,0.0,zf(0,0)+hh)],6),0.022,8)
        from_bm(bm,"shoot",[STEMG])
        bmL=bmesh.new(); rr=random.Random(1)
        compound_leaf(bmL,Vector((0.03,0,zf(0,0)+hh)),Vector((1,0,0.4)).normalized(),Vector((0,0,1)),0.18*g/0.12+0.02,2,0.06,0,[],1.0,0.2,rr)
        from_bm(bmL,"leaves",[LEAFG],False)
        pea((0,0,zf(0,0)+0.01),1.25,3,SOAKPEA)                 # the split seed coat still at the base
    else:
        chickpea_plant((0,0,zf(0,0)),g,4,flowers=min(1,max(0,(T-0.6)/0.25))*0.7)
    # neighbours, out of focus, so it reads as a field row
    for i,(x,y) in enumerate(((-2.6,3.2),(2.9,4.5),(-0.5,6.0),(4.6,2.0),(-4.5,5.5))):
        chickpea_plant((x,y,0),min(1,g*1.05),10+i,flowers=max(0,(T-0.62)/0.3)*0.35)
    h_=0.3+3.6*g
    p0=Vector((1.2,-2.6,0.6)); a=math.radians(-20+35*T); r_=2.4+3.0*g
    C=(Vector((math.sin(a)*r_,-math.cos(a)*r_,0.35+h_*0.55)),Vector((0,0,0.15+h_*0.45)),32); FST=3.5

elif SC==3:   # the pod: hairy, inflated; splits to show 1-2 green seeds
    sky_grad(DAY,1.0)
    sun=light('SUN',(0,0,10),3.5,(1.0,0.93,0.82)); sun.rotation_euler=(math.radians(55),0,math.radians(-40)); sun.data.angle=math.radians(3)
    aim(light('AREA',(-1.0,-1.2,1.4),18,(0.75,0.85,1.0),0.8),(0,0,1.5)); aim(light('AREA',(0.8,1.2,1.8),25,(1.0,0.9,0.7),0.6),(0,0,1.5))
    # background bush, soft
    chickpea_plant((0.4,1.8,-2.0),1.0,7,pods=0.3); chickpea_plant((-1.2,3.0,-2.0),1.0,8,pods=0.3)
    ground(200,SOILD,0.3,3.0,(0,0,-2.0),5)
    # hero: a stalk, three leaflets and the pod hanging from it
    bm=bmesh.new(); rr=random.Random(3)
    stalk=catmull([(-0.6,0.15,2.15),(-0.25,0.05,2.0),(0.0,0.0,1.82)],6); tube_bm(bm,stalk,0.014,8)
    from_bm(bm,"stalk",[STEMG]); bmL=bmesh.new()
    compound_leaf(bmL,Vector((-0.5,0.12,2.12)),Vector((-0.4,0.6,0.5)).normalized(),Vector((0,0,1)),0.7,4,0.15,0,[],1.0,0.3,rr)
    from_bm(bmL,"leaves",[LEAFG],False)
    HAIRM=simple("hairpod",(0.85,0.95,0.75),0.5,0.0)
    op=sm((T-0.28)/0.4)                                     # pod opens along its seam
    for sg in (1,-1):
        bmP=bmesh.new(); gg=bmesh.ops.create_uvsphere(bmP,u_segments=40,v_segments=24,radius=1.0)
        bmesh.ops.bisect_plane(bmP,geom=bmP.verts[:]+bmP.edges[:]+bmP.faces[:],plane_co=(0,0,0),plane_no=(-sg,0,0),clear_inner=True)
        for v in bmP.verts:
            x,y,z=v.co; k=1+0.04*noise.noise(Vector((x,y,z))*2.5)
            v.co=Vector((x*0.15*k,y*0.12*k,z*0.25*k*(1+0.12*(z>0.7))))
        res=bmesh.ops.solidify(bmP,geom=bmP.faces[:],thickness=0.012)
        for f in bmP.faces: f.material_index=0
        for f in res["geom"]:
            if isinstance(f,bmesh.types.BMFace): f.material_index=1
        for v in bmP.verts: v.co.y-=0.12
        o=from_bm(bmP,"pod",[PODG,PODIN]); o.location=(0,0.12,1.56)
        o.rotation_euler=(0,0,-sg*op*math.radians(62))
        ps=o.modifiers.new("hair",'PARTICLE_SYSTEM'); pt=ps.particle_system.settings; pt.type='HAIR'; pt.count=900; pt.hair_length=0.022
        pt.root_radius=0.0018; pt.tip_radius=0.0002; pt.child_type='NONE'; pt.use_advanced_hair=True
        ps.particle_system.seed=sg+3
        o.data.materials.append(HAIRM); pt.material=3
    # the beak at the bottom of the pod and the stalk joint at the top
    sweep([Vector((0,0,1.79)),Vector((0,0,1.84))],0.014,0,10,False,"calyx",(STEMG,None))
    # the seeds: one big, one small, green and fresh
    pea((0.0,0.0,1.63),1.05,2,GREENPEA,rot=(0.2,0.3,1.6)); pea((0.01,0.0,1.50),0.9,4,GREENPEA,rot=(1.2,0.1,0.4))
    a=math.radians(8+14*T)
    C=(Vector((math.sin(a)*0.25,-1.25+0.25*T,1.66)),Vector((0.0,0.0,1.58)),62); FST=3.2

elif SC==4:   # golden field at sunset -> crane down to the chickpeas drying on a cloth
    sky_grad(SUNSET,1.6,900)
    sun=light('SUN',(0,0,10),4.0,(1.0,0.70,0.38)); sun.rotation_euler=(math.radians(80),0,math.radians(160)); sun.data.angle=math.radians(2)
    aim(light('AREA',(-3,-4,4),120,(0.55,0.65,1.0),5.0),(0,0,0)); aim(light('AREA',(2.5,-3.0,2.2),260,(1.0,0.72,0.45),2.5),(0,0,0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=40,location=(60,820,30)); sd=bpy.context.object; put(sd,simple("sundisc",(1,0.8,0.5),0.5,0.0,emit=(1.0,0.62,0.25),es=18.0)); sd.visible_diffuse=False; sd.visible_shadow=False
    ground(1600,SOILD,0.4,3.0,(0,0,-0.02),6)
    # 6 golden plant variants, instanced in rows to the horizon
    VAR=[]
    for k in range(6):
        objs,_=chickpea_plant((0,0,0),1.0,30+k,dry=True,pods=0.5,scale=1.0)
        for o in objs: o.location.z-=500
        VAR.append(objs)
    rr=random.Random(4); n=0
    for row in range(-14,15):
        for j in range(0,46):
            y=3.5+j*1.6*(1+j*0.04); x=row*2.2+rr.uniform(-0.5,0.5)+(j%2)*1.1
            if abs(x)<2.8 and y<6: continue
            if abs(x)>3+y*1.2: continue
            for o in VAR[rr.randrange(6)]:
                c=o.copy(); link(c); c.location=(x+rr.uniform(-0.3,0.3),y+rr.uniform(-0.3,0.3),0); c.rotation_euler=(0,0,rr.uniform(0,6.3)); s_=rr.uniform(0.85,1.15); c.scale=(s_,s_,s_)
            n+=1
    # the cloth with drying chickpeas in the foreground, a few dried pods on it
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80,y_subdivisions=80,size=4.0,location=(0,0,0.01)); cl=bpy.context.object
    for v in cl.data.vertices: v.co.z=0.015*noise.noise(Vector((v.co.x*2,v.co.y*2,0)))+0.01*math.sin(v.co.x*7+v.co.y*3)
    for p in cl.data.polygons: p.use_smooth=True
    put(cl,BURLAP)
    pile((0.0,0.0),1.35,520,1.0,8,DRYPEA,0.02,dome=0.4)
    bmP=bmesh.new()
    for i in range(14):
        a=rr.uniform(0,6.28); d=rr.uniform(1.3,1.8); pod_bm(bmP,Vector((d*math.cos(a),d*math.sin(a),0.08)),Vector((math.cos(a+1.5),math.sin(a+1.5),0.05)).normalized(),0.22,0.13,rr.random())
    from_bm(bmP,"dpods",[PODD])
    e=sm(T)
    C=(Vector((0.6,-6.0,3.6)).lerp(Vector((0.15,-1.25,0.55)),e),Vector((0.0,6.0,0.8)).lerp(Vector((0.0,0.1,0.05)),e),30+16*e); FST=3.2+2*(1-e)

elif SC in (5,6,12,8,14,9,10):   # kitchen counter (onion set: tiles, shelf with jars, decor)
    kitchen(); decor()
    if SC==5:   # soaking overnight: chickpeas swell (night light, then morning)
        night=math.sin(math.pi*min(1,max(0,(T-0.1)/0.8)))
        counter_light(1.0,1.0,night)
        R=0.85; bowl_glass((0,0,-0.12),R,0.8)
        wo=lathe("water",[(0.0,0.0),(R*0.50,0.0),(R*0.79,0.12),(R*0.93,0.6),(R*0.93,0.62),(0.0,0.62)],WATER,loc=(0,0,-0.12+0.03),seg=96); wo.visible_shadow=False
        for o_ in bpy.data.objects:
            if o_.name.startswith('glassbowl'): o_.visible_shadow=False
        sw=1.0+1.0*sm((T-0.05)/0.85)
        pile((0,0),R*0.7,46,sw,3,SOAKPEA if T>0.5 else DRYPEA,-0.12+0.03,dome=0.9)
        rr=random.Random(9); bm=bmesh.new()                # tiny air bubbles clinging to the seeds and the glass
        for i in range(90):
            a=rr.uniform(0,6.28); d=rr.uniform(0,R*0.9); g=bmesh.ops.create_uvsphere(bm,u_segments=8,v_segments=6,radius=rr.uniform(0.006,0.014))
            for v in g["verts"]: v.co+=Vector((d*math.cos(a),d*math.sin(a),-0.06+rr.uniform(0,0.5)))
        bm.free()    # tiny refracting bubbles rendered as black streaks: left out
        a=math.radians(-12+24*T)
        C=(Vector((math.sin(a)*1.5,-math.cos(a)*1.5,2.0)),Vector((0,0,0.05)),42); FST=2.6
    elif SC==6:   # boiling pot
        counter_light()
        box("stove",(0,0,-0.15),(5,4,0.06),IRON,0.02)
        burner((0,0,-0.12),0.85); R=1.0; H=0.95; z0=0.05
        pot((0,0,z0),R,H)
        bpy.ops.mesh.primitive_circle_add(vertices=96,radius=R-0.035,fill_type='NGON',location=(0,0,z0+H*0.78)); w=bpy.context.object
        sb=w.modifiers.new("s","SUBSURF"); sb.subdivision_type='SIMPLE'; sb.levels=5; sb.render_levels=5
        tx=bpy.data.textures.new("boil","VORONOI"); tx.noise_scale=0.12
        dp=w.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=0.03; dp.texture_coords='GLOBAL'
        w.location.z+=0.0; put(w,simple("waterboil",(0.80,0.72,0.55),0.05,0.0,trans=0.75,ior=1.33))
        rr=random.Random(int(T*40)); bm=bmesh.new()
        for i in range(140):                    # rolling boil: domes of bubbles, foam at the rim
            a=rr.uniform(0,6.28); d=(R-0.06)*math.sqrt(rr.random()); s_=rr.uniform(0.012,0.05)
            g=bmesh.ops.create_uvsphere(bm,u_segments=10,v_segments=6,radius=s_)
            for v in g["verts"]: v.co=Vector((v.co.x,v.co.y,max(0,v.co.z)))+Vector((d*math.cos(a),d*math.sin(a),z0+H*0.78))
        from_bm(bm,"bubbles",[simple("bubblefoam",(0.95,0.92,0.85),0.1,0.0,trans=0.6,ior=1.2)])
        for i in range(48):                     # chickpeas tumbling in the water
            ph=i*1.7+T*9.0; d=0.75*math.sqrt((i*0.618)%1); a=i*2.4+T*(1.5+(i%3))
            pea((d*math.cos(a),d*math.sin(a),z0+H*0.78-0.02+0.03*math.sin(ph)),1.4,i,COOKPEA,rot=(ph,ph*0.7,i),cooked=True)
        for k in range(3): smoke((rr.uniform(-0.3,0.3),rr.uniform(-0.3,0.3),z0+H*0.8),0.45,1.6,(0.95,0.95,0.95),0.35,0.0,seed=k*2.1+T*3)
        a=math.radians(-25+15*T)
        C=(Vector((math.sin(a)*2.3,-math.cos(a)*2.3,2.35-0.2*T)),Vector((0,0,z0+H*0.72)),40); FST=3.0
    elif SC==12:   # the back of a spoon squashes one cooked chickpea
        counter_light()
        lathe("plate",[(0.0,0.0),(0.6,0.0),(0.68,0.04),(0.9,0.09),(0.9,0.1),(0.66,0.06),(0.0,0.02)],PLATE,loc=(0,0,-0.12),seg=96)
        rr=random.Random(2)
        for i in range(6):
            a=i*1.05+0.4; d=0.28+0.05*(i%2); pea((d*math.cos(a),d*math.sin(a),-0.1+PR*1.3),1.4,i,COOKPEA,cooked=True)
        sq=sm((T-0.25)/0.45)                    # squash amount
        if sq<0.98:
            o=pea((0,0,-0.1+PR*1.4*(1-0.7*sq)),1.4,2,COOKPEA,rot=(0.3,0.0,0.4),cooked=True); o.scale=(PR*1.4*(1+0.7*sq),PR*1.4*(1+0.6*sq),PR*1.4*(1-0.72*sq))
        if sq>0.3:                              # the mash: a flat lumpy paste with split skin pieces
            mb=blob((0,0,-0.1+0.01),(PR*2.4*sq,PR*2.1*sq,PR*0.45*sq),MASH,4,0.35,40,4.0)
        zs=-0.1+PR*2.7*(1-0.72*sq)+0.015+0.5*(1-sm(T/0.25))+0.35*sm((T-0.75)/0.25)
        # spoon: oval bowl (back down) + long handle going out of frame
        bm=bmesh.new(); g=bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=20,radius=1.0)
        for v in g["verts"]: v.co=Vector((v.co.x*0.17,v.co.y*0.12,min(0.25,v.co.z)*0.07))
        sp=from_bm(bm,"spoonbowl",[SPOON]); sp.location=(0,0,zs+0.01)
        sweep([Vector((0.18,0,zs+0.02)),Vector((0.6,0.1,zs+0.18)),Vector((1.6,0.35,zs+0.7))],0.028,0,16,False,"spoonh",(SPOON,None))
        C=(Vector((0.35,-0.95+0.1*T,0.45)),Vector((0,0,-0.08)),55); FST=3.2
    elif SC==8:   # sesame toasting in a black pan, wooden spatula stirring
        counter_light(); box("stove",(0,0,-0.15),(5,4,0.06),IRON,0.02); burner((0,0,-0.12),0.85)
        R=1.1; lathe("pan",[(0.0,0.0),(R-0.15,0.0),(R,0.18),(R+0.02,0.2),(R-0.02,0.2),(R-0.17,0.025),(0.0,0.025)],IRON,loc=(0,0,0.05),seg=96)
        sweep([Vector((R,0,0.2)),Vector((R+0.6,0,0.3)),Vector((R+1.6,0,0.42))],0.05,0,12,False,"panh",(IRON,None))
        mix_=sm(T)                              # cream -> golden
        tm=simple("sesmix",(0.86-0.25*mix_,0.76-0.32*mix_,0.58-0.40*mix_),0.45,0.3,300)
        rr=random.Random(1); bm=bmesh.new()
        for i in range(5200):
            a=rr.uniform(0,6.28); d=(R-0.2)*math.sqrt(rr.random()); jump=0.06*max(0,math.sin(T*25+i))**8
            sesame_seed_bm(bm,Vector((d*math.cos(a),d*math.sin(a),0.075+rr.uniform(0,0.03)+jump)),0.11,(rr.uniform(-0.5,0.5),rr.uniform(-0.5,0.5),rr.uniform(0,6.3)))
        o=from_bm(bm,"seeds",[tm])
        ang=T*2.5; cx_,cy_=0.4*math.cos(ang),0.4*math.sin(ang)
        box("spatula",(cx_,cy_,0.11),(0.42,0.30,0.035),WOOD,0.015,rot=(math.radians(25),0,ang))
        sweep([Vector((cx_,cy_,0.12))+Vector((-math.sin(ang),math.cos(ang),0))*0.18,Vector((cx_,cy_,0.12))+Vector((-math.sin(ang),math.cos(ang),0))*1.6+Vector((0,0,0.9))],0.04,0,12,False,"spath",(WOOD,None))
        smoke((0.1,0.1,0.2),0.5,1.2,(0.9,0.9,0.9),0.12+0.25*mix_,0.0,seed=T*2)
        a=math.radians(20-20*T)
        C=(Vector((math.sin(a)*1.9,-math.cos(a)*1.9,1.55)),Vector((0,0,0.08)),46); FST=2.4
    elif SC==14:   # stone mill: tahini pours into a bowl
        counter_light()
        ZM=0.55; box("stand",(0,0.4,ZM/2-0.12),(2.2,1.6,ZM),WOOD,0.03)
        lathe("millbase",[(0.0,0.0),(0.95,0.0),(1.0,0.06),(1.0,0.5),(0.9,0.55),(0.0,0.55)],BASALT,loc=(0,0.4,ZM-0.12),seg=72)
        o=lathe("millstone",[(0.12,0.0),(0.85,0.0),(0.9,0.05),(0.9,0.42),(0.85,0.46),(0.12,0.46)],BASALT,loc=(0,0.4,ZM+0.45),seg=72); o.rotation_euler.z=T*3.0
        lathe("funnel",[(0.0,0.0),(0.12,0.0),(0.35,0.35),(0.38,0.38),(0.34,0.38),(0.10,0.03),(0.0,0.03)],WOOD,loc=(0,0.4,ZM+0.91))
        rr=random.Random(3); bm=bmesh.new()
        for i in range(700):
            a=rr.uniform(0,6.28); d=0.3*math.sqrt(rr.random()); sesame_seed_bm(bm,Vector((d*math.cos(a),0.4+d*math.sin(a),ZM+1.2+rr.uniform(0,0.05))),0.11,(rr.uniform(-.6,.6),rr.uniform(-.6,.6),rr.uniform(0,6)))
        from_bm(bm,"seeds",[SESTOAST])
        box("spout",(0,-0.55,ZM+0.3),(0.22,0.35,0.08),BASALT,0.03,rot=(math.radians(-15),0,0))
        # stream: a thick ribbon that narrows, coiling into the bowl
        lv=0.06+0.16*T; zb=-0.12
        sweep(catmull([(0,-0.70,ZM+0.27),(0,-0.82,ZM+0.1),(0,-0.88,0.15),(0.0,-0.9,zb+lv+0.04)],8),0.035,0,24,False,"tahini",(TAHINI,None),rfun=lambda j,k:1-0.015*j)
        lathe("bowl2",[(0.0,0.0),(0.25,0.0),(0.42,0.06),(0.52,0.26),(0.54,0.30),(0.50,0.30),(0.40,0.09),(0.0,0.035)],CERAM,loc=(0,-0.9,zb),seg=96)
        lathe("tahinipool",[(0.0,0.0),(0.28+0.5*lv,0.0),(0.29+0.52*lv,0.015),(0.0,0.03)],TAHINI,loc=(0,-0.9,zb+0.03+lv),seg=96)
        for k in range(3):  # folds where the stream lands
            lathe("tahinicoil%d"%k,[(0.0,0.0),(0.12-0.03*k,0.0),(0.12-0.03*k,0.03),(0.0,0.03)],TAHINI,loc=(0,-0.9,zb+0.05+lv+0.03*k),seg=48)
        C=(Vector((1.7-0.5*T,-3.0,0.9)),Vector((0,-0.6,0.42)),34); FST=3.5
    elif SC==9:   # food processor blends everything smooth
        counter_light()
        R=0.75
        box("procbase",(0,0.1,0.155),(1.7,1.5,0.55),GREYPL,0.08); box("procbtn",(0,-0.66,0.12),(0.3,0.04,0.14),simple("btn",(0.75,0.08,0.05),0.4,0.1),0.02)
        lathe("procbowl",[(0.0,0.0),(R,0.0),(R,1.3),(R-0.02,1.3),(R-0.02,0.02),(0.0,0.02)],PLASTIC,loc=(0,0,0.43),seg=96)
        lathe("shaft",[(0.0,0.0),(0.06,0.0),(0.06,0.9),(0.0,0.9)],GREYPL,loc=(0,0,0.43))
        bl=sm((T-0.2)/0.3); ang=T*60*bl
        for k in (0,1):
            box("blade%d"%k,(0,0,0.55+0.18*k),(1.15,0.12,0.012),BLADE,0.005,rot=(0,math.radians(8 if k else -8),ang+k*math.pi/2))
        smooth_=sm((T-0.3)/0.6)
        # paste: lumpy at first, smooth and creamy at the end; it climbs the wall as it spins
        prof=[(0.0,0.0),(R*0.98,0.0),(R*0.98,0.45+0.18*smooth_),(R*0.7,0.40),(0.3,0.35+0.05*smooth_),(0.0,0.34)]
        p=lathe("paste",prof,MASH if smooth_<0.6 else HUMMUS,loc=(0,0,0.46),seg=128)
        sb_=p.modifiers.new("sb","SUBSURF"); sb_.subdivision_type='SIMPLE'; sb_.levels=3; sb_.render_levels=3
        tx=bpy.data.textures.new("lumps","CLOUDS"); tx.noise_scale=0.06+0.12*smooth_; dp=p.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=0.09*(1-smooth_)+0.025
        tw=bpy.data.textures.new("swirl","WOOD"); tw.wood_type='RINGNOISE'; tw.noise_scale=0.35; tw.turbulence=8.0; dp2=p.modifiers.new("d2","DISPLACE"); dp2.texture=tw; dp2.strength=0.03*smooth_; dp2.texture_coords='GLOBAL'
        rrb=random.Random(4); bmB=bmesh.new()
        for i in range(int(160*(1-0.6*smooth_))):   # crumbs of chickpea and skin in the paste
            a_=rrb.uniform(0,6.28); d_=0.68*math.sqrt(rrb.random()); g_=bmesh.ops.create_icosphere(bmB,subdivisions=1,radius=rrb.uniform(0.012,0.03))
            for v in g_["verts"]: v.co=Vector((v.co.x,v.co.y,v.co.z*0.6))+Vector((d_*math.cos(a_),d_*math.sin(a_),0.46+0.35+0.05*smooth_+0.012+0.18*(d_/0.7)**4*smooth_))
        from_bm(bmB,"crumbs",[COOKPEA])
        if smooth_<0.8:
            for i in range(int(60*(1-smooth_))): pea(((0.6*math.sqrt((i*0.618)%1))*math.cos(i*2.4+ang*0.1),(0.6*math.sqrt((i*0.618)%1))*math.sin(i*2.4+ang*0.1),0.86+0.04*(i%3)),1.35,i,COOKPEA,cooked=True)
        if T<0.35:                              # lemon squeezed in, garlic and tahini drop
            drop=sm(T/0.3)
            for k,(x,y) in enumerate(((0.2,0.15),(-0.25,0.05),(0.05,-0.25))):
                bpy.ops.mesh.primitive_uv_sphere_add(location=(x,y,1.9-1.0*drop+0.12*k)); c=smooth(bpy.context.object); c.scale=(0.06,0.10,0.05); put(c,GARLIC)
            blob((0,0.1,1.6-0.7*drop),(0.16,0.14,0.10),TAHINI,3,0.2,30)
        # half lemon on the counter
        lathe("lemon",[(0.0,0.0),(0.25,0.0),(0.36,0.12),(0.38,0.25),(0.0,0.25)],LEMON,loc=(1.35,-0.5,-0.12),seg=64)
        lathe("lemoncut",[(0.0,0.0),(0.36,0.0),(0.0,0.0001)],LEMONIN,loc=(1.35,-0.5,0.13),seg=64)
        garlic((-1.3,-0.4,-0.05),0.8,2)
        a=math.radians(-15+20*T)
        C=(Vector((math.sin(a)*3.4,-math.cos(a)*3.4,2.0)),Vector((0,0,0.75)),40); FST=3.0
    elif SC==10:   # the reveal: a plate of hummus, oil in the swirl, paprika, whole chickpeas; pita wipes through
        counter_light()
        lathe("plate",[(0.0,0.0),(0.9,0.0),(1.05,0.05),(1.45,0.14),(1.47,0.16),(1.0,0.08),(0.0,0.04)],PLATE,loc=(0,0,-0.12),seg=128)
        lathe("platerim",[(1.36,0.14),(1.44,0.155),(1.44,0.162),(1.36,0.147)],PLATEB,loc=(0,0,-0.12),seg=128)
        wipe=sm((T-0.45)/0.4)
        # hummus: a mound with a spiral groove made by the back of a spoon; the pita cuts a channel through it
        bpy.ops.mesh.primitive_circle_add(vertices=200,radius=1.0,fill_type='NGON',location=(0,0,0)); hm=bpy.context.object
        sb=hm.modifiers.new("s","SUBSURF"); sb.subdivision_type='SIMPLE'; sb.levels=6; bpy.context.view_layer.objects.active=hm; bpy.ops.object.modifier_apply(modifier="s")
        pth=lambda u:Vector((1.4-2.8*u,-0.15+0.35*u,0))
        for v in hm.data.vertices:
            x,y=v.co.x,v.co.y; r=math.hypot(x,y); th=math.atan2(y,x)
            h=0.22*(1-r**2.2)+0.02
            groove=math.exp(-((r-0.15-0.55*((th+math.pi)/(2*math.pi)))%0.38-0.19)**2/0.004) if r<0.85 else 0
            h-=0.07*groove*(r>0.15)
            if r<0.15: h-=0.05*(1-r/0.15)
            if wipe>0:
                px=1.0-2.0*wipe; dd=abs(y-(-0.1+0.2*(1-x)/2))
                if x>px: h-=0.12*math.exp(-(dd/0.12)**2)
            v.co=Vector((x*0.95,y*0.95,max(0.015,h)+0.012*noise.noise(Vector((x*9,y*9,0)))))
        for p in hm.data.polygons: p.use_smooth=True
        put(hm,HUMMUS); hm.location=(0,0,-0.08)
        # olive oil pooled in the groove and the centre (a thin glossy layer just above the low parts)
        bpy.ops.mesh.primitive_circle_add(vertices=128,radius=0.48,fill_type='NGON',location=(0,0,-0.08+0.185)); ol=bpy.context.object; put(ol,OLIVE)
        sb=ol.modifiers.new("s","SUBSURF"); sb.subdivision_type='SIMPLE'; sb.levels=3
        rr=random.Random(5); bm=bmesh.new()
        for i in range(900):                    # paprika dust: tiny red flakes over the top
            a=rr.uniform(0,6.28); d=0.75*math.sqrt(rr.random()); x=d*math.cos(a); y=d*math.sin(a); z=-0.08+0.22*(1-d**2.2)+0.04
            g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.004,0.009))
            for v in g["verts"]: v.co+=Vector((x,y,z))
        from_bm(bm,"paprika",[PAPRIKA])
        for i in range(9):                      # whole chickpeas in the middle
            a=i*0.7; d=0.04+0.13*math.sqrt(i/9); pea((d*math.cos(a),d*math.sin(a),0.20),1.35,i,COOKPEA,cooked=True)
        bm=bmesh.new()
        for i in range(40):                     # chopped parsley
            a=rr.uniform(0,6.28); d=rr.uniform(0.05,0.35); g=bmesh.ops.create_cube(bm,size=1.0)
            for v in g["verts"]: v.co=Vector((v.co.x*0.03,v.co.y*0.02,v.co.z*0.004))+Vector((d*math.cos(a),d*math.sin(a),0.17-d*0.25))
        from_bm(bm,"parsley",[PARSLEY])
        # the pita wedge: puffy, toasty spots, torn soft edge, sweeping across
        px=1.6-2.2*wipe; py=-0.1+0.2*wipe; bm=bmesh.new(); g=bmesh.ops.create_circle(bm,cap_ends=True,segments=48,radius=1.0)
        bmesh.ops.extrude_face_region(bm,geom=bm.faces[:]);
        for v in bm.verts: pass
        bm.free()
        pt=lathe("pita",[(0.0,0.0),(0.85,0.0),(0.9,0.04),(0.88,0.09),(0.0,0.11)],PITA,loc=(0,0,0),seg=96)
        pt.scale=(1,0.62,1); pt.location=(px+0.75,py,0.05+0.08*(1-wipe)); pt.rotation_euler=(0,math.radians(-14),math.radians(12-20*wipe))
        if wipe>0.2: blob((px-0.05,py,0.18),(0.16*wipe,0.12*wipe,0.06*wipe),HUMMUS,6,0.25,30)
        e=sm(T/0.5)
        C=(Vector((0.4,-1.0,0.75)).lerp(Vector((0.15,-2.6,2.3)),e),Vector((0.05,0,0.08)),44-6*e); FST=3.5

elif SC in (7,13):   # sesame field (7) and the bursting capsule (13)
    sky_grad(SUNSET if SC==13 else DAY,1.4,900)
    sun=light('SUN',(0,0,10),4.0,(1.0,0.82,0.6)); sun.rotation_euler=(math.radians(62 if SC==7 else 75),0,math.radians(150)); sun.data.angle=math.radians(3)
    aim(light('AREA',(-4,-6,8),220,(0.6,0.72,1.0),6.0),(0,0,5))
    ground(1600,SOILD,0.3,3.0,(0,0,0),6)
    rr=random.Random(6)
    if SC==7:
        hero=sesame_plant((0,0,0),12.0,1,ripe=False)
        VAR=[sesame_plant((0,0,0),rr.uniform(10,13),20+k,ripe=False) for k in range(4)]
        for vv in VAR:
            for o in vv: o.location.z-=600
        for row in range(-8,9):
            for j in range(18):
                x=row*3.0+rr.uniform(-0.4,0.4); y=-4+j*3.2
                if abs(x)<2 and abs(y)<3: continue
                for o in VAR[rr.randrange(4)]:
                    c=o.copy(); link(c); c.location=(x,y,0); c.rotation_euler.z=rr.uniform(0,6.3)
        e=sm(T)
        C=(Vector((2.2,-7.0,2.0)).lerp(Vector((1.4,-4.2,10.0)),e),Vector((0,0,2.5)).lerp(Vector((0,0,10.0)),e),34); FST=4.0
    else:
        op=sm((T-0.12)/0.35)
        bmC=bmesh.new(); capsule_bm(bmC,Vector((0,0,0)),Vector((0,0,1)),2.6,1.0,op*0.28); cp=from_bm(bmC,"capsule",[SESRIPE]); cp.location=(0,0,4.0)
        sd_=cp.modifiers.new("th","SOLIDIFY"); sd_.thickness=0.07; sd_.offset=-1
        ps=cp.modifiers.new("hair",'PARTICLE_SYSTEM'); pt=ps.particle_system.settings; pt.type='HAIR'; pt.count=2500; pt.hair_length=0.09
        pt.root_radius=0.006; pt.tip_radius=0.001; pt.child_type='NONE'; cp.data.materials.append(simple("caphair",(0.62,0.52,0.36),0.6,0.0)); pt.material=2
        for k in range(2):                       # the papery walls between the 4 chambers
            box("septum",(0,0,4.0+1.0),(0.80 if k==0 else 0.035,0.035 if k==0 else 0.80,1.9),simple("septum",(0.70,0.58,0.40),0.8,0.3),0.01)
        bm=bmesh.new(); tube_bm(bm,[Vector((0,0.0,0.0)),Vector((0.0,0.1,4.0))],0.35,10); from_bm(bm,"cstem",[SESRIPE])
        bm=bmesh.new()
        for i in range(70):                     # seeds flung out in slow motion along curving paths
            a=rr.uniform(0,6.28); sp=rr.uniform(0.6,1.4); up=rr.uniform(0.8,1.6); t_=max(0,(T-0.18-rr.uniform(0,0.1))/0.8)
            if t_<=0:
                q_=rr.randrange(4)*math.pi/2+math.pi/4; p=Vector((math.cos(q_)*0.22,math.sin(q_)*0.22,4.0+rr.uniform(1.1,2.3)))
            else:
                p=Vector((math.cos(a)*sp*t_*4.0,math.sin(a)*sp*t_*4.0,4.0+2.0+up*t_*3.0-6.0*t_*t_))
            sesame_seed_bm(bm,p,0.65,(rr.uniform(0,6),rr.uniform(0,6),rr.uniform(0,6)))
        for k in range(4):                      # seeds still stacked in each of the 4 chambers
            q_=k*math.pi/2+math.pi/4
            for j in range(14): sesame_seed_bm(bm,Vector((math.cos(q_)*0.2,math.sin(q_)*0.2,4.3+j*0.15)),0.65,(math.pi/2,0,q_))
        from_bm(bm,"seeds",[SESAME])
        for k in range(3):                      # neighbour capsules, unopened
            bmC=bmesh.new(); capsule_bm(bmC,Vector((0,0,0)),Vector((rr.uniform(-.2,.2),rr.uniform(-.2,.2),1)).normalized(),2.4,0.95,0.0); o=from_bm(bmC,"cap2",[SESRIPE]); o.location=(-2.2+2.2*k+rr.uniform(-.3,.3),2.5+k,1.0+k*1.5)
        for i in range(10): pass
        for k in range(5): sesame_plant((-8+4*k,12+3*(k%2),-4),14.0,5+k,ripe=True)
        aim(light('AREA',(2,-8,8),450,(1.0,0.85,0.65),4.0),(0,0,5))
        C=(Vector((0.9,-4.6+0.4*T,7.3)),Vector((0,0,6.2)),58); FST=2.4

# ============================ camera, render ============================
finish()
if RIG: studio_rig(C[0],C[1],*RIG)
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.002; S.camera.data.clip_end=3000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.03"))
import time as _t; _T0=_t.time()
S.view_settings.exposure=float(os.environ.get("EXP","0.0"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
