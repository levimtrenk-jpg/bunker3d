# Why is the sea salty and rivers are not? (line A, 17.12 round 2: our style).
# A detailed diorama world (sea with boats, beach with palms, a village, a bridge, jungle, a waterfall from the hills, a lake)
# standing ON the channel's giant wooden table with the pine-green backdrop; the underwater shots have their own set.
# SCN picks the shot, CT (0..1) its time. Units: 1 = table unit; the diorama tile is 40 x 26 and stands ZO high on the table.
#  1 hook: the river mouth on the diorama, boats, birds, the table and green backdrop around   2 a giant salt shaker pours into the river mouth
#  3 low over the sea, the warm sun lamp above, vapour curls rising                         4 wide: clouds drift over the land, rain on the hills
#  5 one big raindrop in the air above the diorama, small gas molecules drifting into it       6 macro: drops hit a rock by the river, mineral grains wash off
#  7 the river from above: grains ride the current, foam streaks                             8 underwater: corals, fish and seaweed eat coloured grains
#  9 white + green grains snap into a salt crystal                                          10 salt grains rain down, a white layer builds on the sea floor
# 11 follow the river down past the waterfall to the sea
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Euler, Quaternion, noise
here=os.path.dirname(os.path.abspath(__file__))
_fo=open(os.path.join(here,'..','fold','ffilm.py')).read()
_fo=_fo.replace("here=os.path.dirname(os.path.abspath(__file__))","here=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fold')")
exec(_fo[:_fo.index("# ============================ SCENES")])
here=os.path.dirname(os.path.abspath(__file__))
_d=open(os.path.join(here,'..','dig','dfilm.py')).read()
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
for _n in ("smoke",):
    if _n not in globals(): exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0))
for _n in ("nmat","roughen","stone_mesh","stone","sky","cloud","foliage","ocean_surface","steam"):
    if _n not in globals(): exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_d,re.S|re.M).group(0))
SMESH=[stone_mesh(i) for i in range(16)]
exec(open(os.path.join(here,'..','common','stage.py')).read())
LEAFM=None
T=CT; SC=SCN; C=None; FST=float(os.environ.get("FST","4.0"))
GLOSS_OK=GLOSS_OK+("sea","river","lake","drop","water","salt","sand","cloud","foam","glass","boat","coral","shell","fishs")
ZO=3.4                               # the tile's base sits on the table top; world z=-3.3 is the table

# ============================ materials ============================
SAND=nmat("sand",[(0.3,(0.52,0.36,0.17)),(0.7,(0.68,0.50,0.27))],scale=40.0,detail=12.0,bump=0.25,rough=0.9)
WETS=nmat("sandwet",[(0.3,(0.30,0.20,0.10)),(0.7,(0.40,0.27,0.13))],scale=40.0,detail=12.0,bump=0.2,rough=0.35)
GRASS=nmat("grass",[(0.25,(0.07,0.20,0.04)),(0.55,(0.14,0.32,0.07)),(0.85,(0.24,0.40,0.10))],scale=3.0,detail=12.0,bump=0.5,rough=0.85)
ROCKM=nmat("rockm",[(0.3,(0.30,0.27,0.24)),(0.6,(0.48,0.43,0.37)),(0.9,(0.62,0.55,0.46))],scale=5.0,detail=14.0,bump=0.9,rough=0.8)
CLIFF=nmat("cliffm",[(0.3,(0.28,0.24,0.20)),(0.6,(0.42,0.36,0.30)),(0.9,(0.55,0.48,0.40))],scale=3.0,detail=14.0,bump=1.0,rough=0.85)
def soil_layers(name="soilside"):
    """cut face of the diorama: wavy layers of topsoil, clay, sand and pebbly rock"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexWave",Scale=0.55,Distortion=4.0,Detail=6.0); w.bands_direction='Z'; L(nt,tc.outputs["Object"],w.inputs["Vector"])
    cr=ramp(nt,[(0.0,(0.12,0.07,0.04)),(0.25,(0.34,0.20,0.09)),(0.45,(0.52,0.36,0.18)),(0.62,(0.40,0.30,0.22)),(0.8,(0.24,0.15,0.08)),(1.0,(0.46,0.40,0.34))])
    L(nt,w.outputs["Fac"],cr.inputs["Fac"])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=9.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    pe=ramp(nt,[(0.0,(0.62,0.58,0.52)),(0.12,(1,1,1))]); L(nt,v.outputs["Distance"],pe.inputs["Fac"])        # little pebbles in the layers
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.0; L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,pe.outputs["Color"],mx.inputs[7])
    L(nt,mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.95
    n=N(nt,"ShaderNodeTexNoise",Scale=14.0,Detail=10.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    h=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',v.outputs["Distance"],vb=-0.6))
    bm=N(nt,"ShaderNodeBump",Strength=0.8,Distance=0.06); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
SIDE=soil_layers()
def water_mat(name,deep=(0.01,0.10,0.20),shallow=(0.05,0.34,0.42),flow=False):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=10.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.35,deep),(0.7,shallow)]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.06; b.inputs["Coat Weight"].default_value=0.3
    w=N(nt,"ShaderNodeTexNoise",Scale=18.0,Detail=6.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.05); L(nt,w.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
RIVW=water_mat("riverw",(0.02,0.14,0.22),(0.10,0.40,0.45)); LAKEW=water_mat("lakew")
FOAM=simple("foamw",(0.82,0.86,0.88),0.6,0.4,120.0)
MIN=[simple("saltgo%d"%i,c,0.5,0.1) for i,c in enumerate([(0.85,0.40,0.08),(0.80,0.62,0.15),(0.55,0.25,0.60),(0.25,0.55,0.20)])]
NA=simple("saltna",(0.86,0.86,0.88),0.3,0.1); CL=simple("saltcl",(0.30,0.80,0.35),0.3,0.1)
DR=simple("waterdrop",(0.85,0.93,0.98),0.02,0.0,trans=1.0,ior=1.33)

# ============================ the diorama world ============================
HX,HY=20.0,13.0                     # half size of the tile
RIVP=[Vector(p) for p in catmull([Vector((18,6,0)),Vector((14.5,4.2,0)),Vector((11,4.5,0)),Vector((8,4.5,0)),Vector((3,1.5,0)),Vector((-2,1.0,0)),Vector((-7.5,0.3,0))],8)]
RIVP=[Vector((p.x,p.y)) for p in RIVP]
CLX=12.0                             # the cliff line where the plateau ends and the river falls
def land_h(x,y):
    """terrain: sloping sea floor, beach, rolling jungle, a plateau with a cliff to the east; river valley and lake bowl carved in"""
    if x< -6: return -1.6*sm((-6-x)/5.0)+0.12*noise.noise(Vector((x*0.25,y*0.25,1)))*sm((-6-x)/2)
    b=sm((x+6)/4.0)*0.6
    h=b+sm((x-2)/16.0)**1.6*5.0+0.9*noise.noise(Vector((x*0.18,y*0.18,3)))*sm((x+2)/6)
    h+=1.8*sm((x-CLX)/0.7)                           # plateau + cliff
    d=min((Vector((x,y))-p).length for p in RIVP)
    h-=1.2*max(0.0,1.0-d/1.9)*sm((x+5)/3)            # river valley
    lk=(Vector((x,y))-Vector((7,-7))).length; h-=1.6*max(0,1-lk/3.4)          # lake bowl
    return h
def terrain():
    n=170; nj=int(n*HY/HX); bm=bmesh.new(); G={}
    for i in range(n+1):
        for j in range(nj+1):
            x=-HX+2*HX*i/n; y=-HY+2*HY*j/nj; G[(i,j)]=bm.verts.new((x,y,land_h(x,y)))
    for i in range(n):
        for j in range(nj):
            vs=(G[(i,j)],G[(i+1,j)],G[(i+1,j+1)],G[(i,j+1)]); f=bm.faces.new(vs)
            cx=sum(v.co.x for v in vs)/4; cz=sum(v.co.z for v in vs)/4
            slope=max(v.co.z for v in vs)-min(v.co.z for v in vs)
            f.material_index=1 if cz<0.22 else (2 if (cx<-1.6 and cz<0.8) else (4 if slope>0.45 else 0))
    def skirt(vs):
        for a,b in zip(vs[:-1],vs[1:]):
            lo_a=bm.verts.new((a.co.x,a.co.y,-1.75)); lo_b=bm.verts.new((b.co.x,b.co.y,-1.75))
            f=bm.faces.new((a,b,lo_b,lo_a)) if a.co.x>-6.5 or abs(a.co.y)<HY-0.01 else bm.faces.new((a,b,lo_b,lo_a)); f.material_index=3
    skirt([G[(i,0)] for i in range(n+1)]); skirt([G[(i,nj)] for i in range(n+1)]); skirt([G[(n,j)] for j in range(nj+1)]); skirt([G[(0,j)] for j in range(nj+1)])
    o=from_bm(bm,"terrain",[GRASS,WETS,SAND,SIDE,CLIFF],True)
    for (x,y,w,d) in ((0,-HY,2*HX+0.3,0.3),(0,HY,2*HX+0.3,0.3),(-HX,0,0.3,2*HY),(HX,0,0.3,2*HY)):
        box("side",(x,y,-2.52),(w,d,1.56),SIDE,0.04)
    box("base",(0,0,-3.25),(2*HX+0.3,2*HY+0.3,0.12),SIDE,0.03)
    return o
SEAWALL=simple("waterwall",(0.06,0.36,0.50),0.05,0.0,trans=0.75,ior=1.33)
def wz(x,y,t): return 0.15*math.sin(x*0.7+t*4)+0.10*math.sin(y*1.1-t*3+x*0.3)+0.08*noise.noise(Vector((x*0.5,y*0.5,t)))
def sea(t):
    s=ocean_surface(2*HX,t); s.scale=(0.4,2*HY/(2*HX),0.35); s.location=(-HX+0.4*HX,0,-0.05)
    for (x,y,w,d) in ((-HX+8,-HY,16,0.22),(-HX+8,HY,16,0.22),(-HX,0,0.22,2*HY)):      # the sea's cut faces: see-through water walls
        box("seawall",(x,y,-0.9),(w,d,1.7),SEAWALL,0.02)
    rr=random.Random(21); bm=bmesh.new()
    def foam_line(xc,amp,n,seed,thick,gap=0.0):
        r2=random.Random(seed)
        for i in range(n):
            y=-HY+0.3+(2*HY-0.6)*i/n+r2.uniform(-0.1,0.1); x=xc+amp*math.sin(y*0.9+seed)+r2.uniform(-0.12,0.12)
            if r2.random()<gap: continue
            g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1.0)
            for v in g["verts"]: v.co=Vector((v.co.x*r2.uniform(0.06,0.18)*thick,v.co.y*r2.uniform(0.12,0.3),v.co.z*0.03))+Vector((x,y,0.05+0.3*wz(x,y,t)*0.3))
    for y_ in range(1): foam_line(-6.15,0.25,300,1,1.2,0.1)               # surf on the beach
    for k in range(3): foam_line(-7.8-2.4*k+1.6*sm(t),0.5,150,10+k,0.7,0.45)   # wave crests rolling in
    from_bm(bm,"foam",[FOAM],True)
def boat(c,s,yaw,col,t,seed):
    E=bpy.data.objects.new("boat",None); link(E); E.location=c; E.rotation_euler=(0.04*math.sin(t*5+seed),0.05*math.sin(t*4+seed),yaw)
    H=simple("boathull%d"%seed,col,0.45,0.4); WD=wood_mat("boatdeck%d"%seed) if "wood_mat" in globals() else WOOD
    hull=sph((0,0,0),1.0*s,H,(1.0,0.36,0.32),40); bm=hull.data
    for v in bm.vertices:
        if v.co.z>0: v.co.z=0.0
    ps=[hull,box("deck",(0,0,0.0),(1.7*s,0.62*s,0.06*s),WD,0.02*s),box("cabin",(-0.3*s,0,0.22*s),(0.55*s,0.42*s,0.4*s),simple("boatcab",(0.85,0.83,0.78),0.6,0.3),0.04*s)]
    ps.append(sweep([Vector((0.25*s,0,0)),Vector((0.25*s,0,1.6*s))],0.025*s,0,8,False,"mast",(WD,None)))
    bmS=bmesh.new(); a=bmS.verts.new((0.28*s,0,0.25*s)); b2=bmS.verts.new((0.28*s,0,1.55*s)); c2=bmS.verts.new((0.95*s,0.05*s,0.3*s)); bmS.faces.new((a,b2,c2))
    sl=from_bm(bmS,"sail",[simple("boatsail",(0.88,0.86,0.80),0.8,0.3)],False); sl.modifiers.new("t","SOLIDIFY").thickness=0.01*s; ps.append(sl)
    for o in ps: o.parent=E
    return E
def bird(c,s,flap,yaw):
    E=bpy.data.objects.new("bird",None); link(E); E.location=c; E.rotation_euler=(0,0,yaw)
    BD=simple("birdb",(0.80,0.80,0.78),0.6,0.3); BW=simple("birdw",(0.30,0.32,0.36),0.6,0.3)
    ps=[sph((0,0,0),0.12*s,BD,(1.8,0.6,0.6),12)]
    for sg in (1,-1):
        w=sph((0,sg*0.28*s,0.05*s*flap),0.3*s,BW,(0.35,1.0,0.06),12); w.rotation_euler=(sg*math.radians(-20+45*flap),0,0); ps.append(w)
    for o in ps: o.parent=E
def house(c,yaw,seed):
    rr=random.Random(seed); E=bpy.data.objects.new("house",None); link(E); E.location=c; E.rotation_euler=(0,0,yaw)
    W_=rr.uniform(0.9,1.3); D_=rr.uniform(0.7,0.9); H_=rr.uniform(0.55,0.8)
    wall=simple("housewall%d"%seed,rr.choice([(0.82,0.74,0.60),(0.78,0.68,0.55),(0.86,0.80,0.68),(0.70,0.55,0.42)]),0.8,0.4,90.0)
    roofm=nmat("houseroof%d"%seed,[(0.3,(0.42,0.12,0.06)),(0.7,(0.58,0.20,0.09))],scale=30.0,bump=0.6,rough=0.7)
    ps=[box("walls",(0,0,H_/2-0.05),(W_,D_,H_+0.1),wall,0.02)]
    bm=bmesh.new(); oh=0.12; zr=H_; rh=0.42*D_
    vs=[bm.verts.new(p) for p in ((-W_/2-oh,-D_/2-oh,zr),(W_/2+oh,-D_/2-oh,zr),(W_/2+oh,0,zr+rh),(-W_/2-oh,0,zr+rh),(-W_/2-oh,D_/2+oh,zr),(W_/2+oh,D_/2+oh,zr))]
    bm.faces.new((vs[0],vs[1],vs[2],vs[3])); bm.faces.new((vs[3],vs[2],vs[5],vs[4]))
    rf=from_bm(bm,"roof",[roofm],False); rf.modifiers.new("t","SOLIDIFY").thickness=0.06; ps.append(rf)
    for sg in (1,-1):    # gable ends
        bm2=bmesh.new(); g=[bm2.verts.new(p) for p in ((sg*W_/2,-D_/2,H_),(sg*W_/2,D_/2,H_),(sg*W_/2,0,H_+rh))]; bm2.faces.new(g); ps.append(from_bm(bm2,"gable",[wall],False))
    GL=simple("houseglass",(0.10,0.16,0.22),0.1,0.0); FR=simple("houseframe",(0.92,0.90,0.86),0.6,0.2); DOOR=simple("housedoor",(0.30,0.16,0.08),0.6,0.4)
    for k in range(2):
        x=(-0.25+0.5*k)*W_
        for sg in (1,-1):
            ps.append(box("frame",(x,sg*(D_/2+0.012),H_*0.55),(0.24,0.02,0.24),FR,0.0)); ps.append(box("win",(x,sg*(D_/2+0.022),H_*0.55),(0.18,0.02,0.18),GL,0.0))
    ps.append(box("door",(0.0,-(D_/2+0.015),0.17),(0.18,0.03,0.34),DOOR,0.01))
    ps.append(box("chimney",(W_*0.25,0.15,H_+rh*0.9),(0.14,0.14,0.4),simple("chim",(0.45,0.30,0.22),0.8,0.4),0.01))
    for o in ps: o.parent=E
def bridge(k):
    p=RIVP[k]; q=RIVP[k+1]; dv=(q-p).normalized(); sd=Vector((-dv.y,dv.x))
    z=land_h(p.x+sd.x*1.6,p.y+sd.y*1.6); WD=wood_mat("bridgew") if "wood_mat" in globals() else WOOD
    E=bpy.data.objects.new("bridge",None); link(E); E.location=(p.x,p.y,max(z,0.4)+0.12); E.rotation_euler=(0,0,math.atan2(sd.y,sd.x))
    ps=[]
    for i in range(14): ps.append(box("plank",(-1.75+i*0.27,0,0),(0.24,0.9,0.06),WD,0.01))
    for sg in (1,-1):
        ps.append(box("beam",(0,sg*0.4,-0.08),(3.9,0.08,0.1),WD,0.01)); ps.append(box("rail",(0,sg*0.45,0.42),(3.8,0.05,0.05),WD,0.01))
        for i in range(6): ps.append(box("post",(-1.8+i*0.72,sg*0.45,0.2),(0.07,0.07,0.48),WD,0.01))
    for o in ps: o.parent=E
def river(t,flow=0.0,grains=0):
    cl=catmull([Vector((p.x,p.y,0)) for p in RIVP],3)          # denser, smoother centre line: no zigzag banks
    pts=[Vector((p.x,p.y,max(land_h(p.x,p.y)+0.16,-0.02))) for p in cl]
    def side(k):
        a=pts[max(0,k-1)]; b=pts[min(len(pts)-1,k+1)]; dv=b-a; dv.z=0; dv.normalize(); return dv,Vector((-dv.y,dv.x,0))
    bm=bmesh.new(); L_,R_=[],[]
    for k,p in enumerate(pts):
        dv,sd=side(k); w=0.95+0.08*noise.noise(Vector((p.x*0.4,p.y*0.4,3.0)))
        L_.append(bm.verts.new(p+sd*w)); R_.append(bm.verts.new(p-sd*w))
    for k in range(len(pts)-1): bm.faces.new((L_[k],L_[k+1],R_[k+1],R_[k]))
    rv=from_bm(bm,"river",[RIVW],True)
    rr=random.Random(5); bmF=bmesh.new(); bmB=bmesh.new()
    def at(u,off):
        f=u*(len(pts)-1); k=min(len(pts)-2,int(f)); fr=f-k; p=pts[k].lerp(pts[k+1],fr); dv,sd=side(k); return p+sd*off,dv,sd
    for i in range(150):        # foam streaks: thin curved ribbons that follow the current, fat in the middle, frayed at the ends
        u0=(rr.random()+t*0.35)%0.97; off=rr.uniform(-0.72,0.72); ln=rr.uniform(0.012,0.035); w_=rr.uniform(0.018,0.045); n=7; row=[]
        for j in range(n):
            u=min(0.999,u0+ln*j/(n-1)); q,dv,sd=at(u,off+0.06*math.sin(j*0.9+i)); tw=w_*math.sin(math.pi*(0.08+0.84*j/(n-1)))
            row.append((bmF.verts.new(q-sd*tw+Vector((0,0,0.025))),bmF.verts.new(q+Vector((0,0,0.025+tw*0.6))),bmF.verts.new(q+sd*tw+Vector((0,0,0.025)))))
        for j in range(n-1):
            for c in range(2): bmF.faces.new((row[j][c],row[j+1][c],row[j+1][c+1],row[j][c+1]))
        if rr.random()<0.55:    # a clump of tiny bubbles riding with the streak
            for b_ in range(rr.randint(3,8)):
                q,dv,sd=at(min(0.999,u0+rr.uniform(0,ln)),off+rr.uniform(-0.06,0.06)); g=bmesh.ops.create_icosphere(bmB,subdivisions=1,radius=rr.uniform(0.008,0.022))
                for v in g["verts"]: v.co+=q+Vector((0,0,0.03))
    from_bm(bmF,"foamstreak",[FOAM],True); from_bm(bmB,"foambubble",[FOAM],True)
    rr=random.Random(6)
    if grains:
        bmg=bmesh.new(); mi=[]
        for i in range(grains):
            u=(rr.random()+flow)%1.0; p,dv,sd=at(u,rr.uniform(-0.7,0.7)); p=p+Vector((0,0,0.04))
            g=bmesh.ops.create_icosphere(bmg,subdivisions=2,radius=rr.uniform(0.03,0.07))
            for v in g["verts"]: v.co+=p
            mi.append(rr.randrange(4))
        go=from_bm(bmg,"grains",MIN,True)
        for f_,m_ in zip(range(len(go.data.polygons)),[]): pass
    # waterfall: where the river drops off the cliff, a white churned sheet and mist at the foot
    kf=min(range(len(RIVP)),key=lambda k:abs(RIVP[k].x-CLX)); p=RIVP[kf]
    bmW=bmesh.new(); rows=[]
    for j in range(9):
        z=land_h(p.x+0.5,p.y)+0.18-(j/8)*2.0; x=p.x+0.45-0.25*(j/8)**2
        rows.append([bmW.verts.new((x,p.y+o_,z)) for o_ in (-0.9,-0.3,0.3,0.9)])
    for j in range(8):
        for i in range(3): bmW.faces.new((rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]))
    wm,nt,b=NM("waterfall"); tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,9.0,1.0); mp.inputs["Location"].default_value=(0,0,-t*6)
    L(nt,tc.outputs["Object"],mp.inputs["Vector"]); n_=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=8.0); L(nt,mp.outputs[0],n_.inputs["Vector"])
    cr=ramp(nt,[(0.35,(0.25,0.45,0.55)),(0.6,(0.85,0.90,0.92))]); L(nt,n_.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.3
    from_bm(bmW,"waterfall",[wm],True)
    r3=random.Random(8)
    for i in range(14): sph((p.x-0.2+r3.uniform(-0.4,0.4),p.y+r3.uniform(-0.9,0.9),land_h(p.x-0.3,p.y)+0.15+r3.uniform(0,0.3)),r3.uniform(0.15,0.3),FOAM,(1,1,0.6),12)
    return rv
def lake():
    sph((7,-7,-0.18),3.2,LAKEW,(1,1,0.03),64)
    for k in range(5): sph((7+2.5*math.cos(k*1.3),-7+2.3*math.sin(k*1.3),0.0),0.35,simple("lily",(0.10,0.35,0.08),0.5,0.3),(1,1,0.05),16)
def palm(c,h,seed,lean=(0.4,0.1)):
    rr=random.Random(seed); BK=nmat("palmbark%d"%seed,[(0.3,(0.28,0.20,0.12)),(0.7,(0.45,0.34,0.20))],scale=14.0,bump=0.9)
    top=Vector(c)+Vector((lean[0]*h,lean[1]*h,h))
    sweep(catmull([Vector(c),Vector(c)+Vector((lean[0]*h*0.2,lean[1]*h*0.2,h*0.5)),top],6),0.11*h/4,0,14,False,"palmtrunk",(BK,None),rfun=lambda j,k: 1.0-0.35*j/12)
    for k in range(9):     # trunk rings
        sph(tuple(Vector(c).lerp(top,(k+0.5)/10)),0.12*h/4*(1-0.3*k/9),BK,(1,1,0.35),14)
    FRS=[simple("frond%d_%d"%(seed,i),cc,0.6,0.4) for i,cc in enumerate([(0.10,0.30,0.06),(0.16,0.36,0.08),(0.22,0.30,0.06)])]
    for k in range(13):
        a=2*math.pi*k/13+rr.uniform(-0.15,0.15); L_=h*rr.uniform(0.45,0.65); up=rr.uniform(0.15,0.45)
        sp=[top+Vector((math.cos(a)*L_*f,math.sin(a)*L_*f,L_*(up*f-0.85*f*f))) for f in (0,0.25,0.5,0.75,1.0)]
        bm=bmesh.new(); pts=catmull(sp,5)
        for i in range(len(pts)-1):
            a0,a1=pts[i],pts[i+1]; dv=(a1-a0).normalized(); sd=dv.cross(Vector((0,0,1))).normalized()
            w0=0.26*h/4*math.sin(math.pi*min(1,(i+0.5)/len(pts)))+0.02
            for s_ in (1,-1):
                for jj in range(2):     # two leaflets per segment: a feathery blade
                    b0=a0.lerp(a1,jj*0.5); tip=b0+sd*s_*w0+dv*w0*0.5+Vector((0,0,-0.25*w0))
                    q=[bm.verts.new(b0),bm.verts.new(b0+dv*(a1-a0).length*0.5),bm.verts.new(tip)]; bm.faces.new(q)
        from_bm(bm,"frond",[FRS[k%3]],True)
        sweep(pts,0.012*h/4,0,6,False,"rib",(FRS[0],None))
    for k in range(6): sph(top+Vector((rr.uniform(-0.18,0.18),rr.uniform(-0.18,0.18),-0.12-rr.uniform(0,0.15))),0.11*h/4,simple("coconut",(0.22,0.14,0.06),0.6,0.4),(1,1,1.1),16)
def conifer(c,h,seed):
    rr=random.Random(seed); BK=simple("pinebark",(0.22,0.14,0.08),0.8,0.5)
    sweep([Vector(c),Vector(c)+Vector((0,0,h*0.4))],0.05*h,0,8,False,"pinetrunk",(BK,None))
    NE=simple("needles%d"%(seed%3),[(0.04,0.16,0.06),(0.05,0.20,0.08),(0.03,0.13,0.05)][seed%3],0.8,0.6,200.0)
    for k in range(4):
        bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=h*(0.34-0.06*k),radius2=0.0,depth=h*0.45,location=(c[0],c[1],c[2]+h*(0.35+0.17*k)))
        o=bpy.context.object; put(o,NE); roughen(o,0.03*h,3.0,2)
def round_tree(c,h,seed):
    rr=random.Random(seed); BK=nmat("bark",[(0.2,(0.12,0.08,0.05)),(0.8,(0.28,0.19,0.11))],scale=8.0,bump=0.8)
    sweep([Vector(c)+Vector((0,0,-0.1)),Vector(c)+Vector((0.05,0,h*0.7))],0.07*h/2,0,10,False,"trunk",(BK,None))
    for j in range(3): foliage((c[0]+rr.uniform(-0.35,0.35),c[1]+rr.uniform(-0.35,0.35),c[2]+h*0.8+rr.uniform(0,0.5)),rr.uniform(0.5,0.8)*h/2,seed*10+j,240,1.0)
def jungle(seed=1):
    rr=random.Random(seed); placed=[]
    for k in range(70):
        x=rr.uniform(-1.5,19.0); y=rr.uniform(-12.2,12.2)
        if min((Vector((x,y))-p).length for p in RIVP)<1.7 or (Vector((x,y))-Vector((7,-7))).length<3.8: continue
        if -0.5<x<6.8 and -6.0<y<-0.6: continue                      # the village
        if any((Vector((x,y))-q).length<1.1 for q in placed): continue
        if abs(x-CLX)<0.9: continue
        placed.append(Vector((x,y))); z=land_h(x,y)
        if x>CLX+0.5 and rr.random()<0.7: conifer((x,y,z-0.05),rr.uniform(1.6,2.4),k)
        else: round_tree((x,y,z),rr.uniform(1.6,2.6),k)
def grass_tufts(n=5500,seed=4):
    rr=random.Random(seed); bm=bmesh.new(); mi=[]; GT=[simple("blade%d"%i,c,0.7,0.3) for i,c in enumerate([(0.10,0.28,0.05),(0.18,0.36,0.07),(0.25,0.33,0.09)])]
    for i in range(n):
        x=rr.uniform(-1.4,19.8); y=rr.uniform(-12.8,12.8); z=land_h(x,y)
        if z<0.5 or min((Vector((x,y))-p).length for p in RIVP[::3])<1.1: continue
        a=rr.uniform(0,6.28); hb=rr.uniform(0.08,0.2); w=0.018
        for j in range(3):
            aa=a+j*2.1; tip=Vector((x+math.cos(aa)*hb*0.4,y+math.sin(aa)*hb*0.4,z+hb))
            q=[bm.verts.new((x-math.sin(aa)*w,y+math.cos(aa)*w,z-0.02)),bm.verts.new((x+math.sin(aa)*w,y-math.cos(aa)*w,z-0.02)),bm.verts.new(tip)]; bm.faces.new(q); mi.append(rr.randrange(3))
    o=from_bm(bm,"blades",GT,False)
    for f,k in zip(o.data.polygons,mi): f.material_index=k
def rocks(n=80,seed=3):
    rr=random.Random(seed)
    for k in range(n):
        if k<30:
            p=RIVP[rr.randrange(len(RIVP)//4,len(RIVP)-3)]; a=rr.uniform(0,6.28); r=rr.uniform(1.0,1.9); x,y=p.x+math.cos(a)*r,p.y+math.sin(a)*r
        elif k<50: x,y=CLX+rr.uniform(-0.6,0.4),rr.uniform(-12.5,12.5)       # boulders at the foot of the cliff
        else: x,y=rr.uniform(-5.5,19.5),rr.uniform(-12.5,12.5)
        stone((x,y,land_h(x,y)+0.03),rr.uniform(0.1,0.45 if k>=30 else 0.35),k,ROCKM)
def sun_lamp(c,r=1.3):
    """the sun as a warm glowing disc hanging over the diorama, with a soft halo"""
    s=sph(c,r,sunmat(),(1,1,1),64); s.visible_shadow=False
    h=sph(c,r*1.7,corona(),(1,1,1),48); h.visible_shadow=False
    pl=light('POINT',c,900*r*r,(1.0,0.72,0.42)); pl.data.shadow_soft_size=r
def world(t=0.0,riverflow=0.0,grains=0,extras=True):
    terrain(); sea(t); river(t,riverflow,grains); lake(); rocks()
    if extras:
        jungle(); grass_tufts()
        for k,(x,y,yw) in enumerate(((0.6,-2.4,0.3),(2.0,-3.6,-0.2),(3.6,-2.2,0.5),(1.0,-4.6,1.4),(4.8,-4.0,-0.6),(5.8,-2.2,0.1))):
            house((x,y,land_h(x,y)-0.02),yw,k)
        kb=min(range(len(RIVP)),key=lambda k:abs(RIVP[k].x-1.5)); bridge(kb)
        for k,(x,y,yw,cl) in enumerate(((-14,-7,0.6,(0.75,0.18,0.12)),(-11.5,7.5,-0.4,(0.15,0.30,0.65)),(-17,2.5,1.2,(0.92,0.88,0.80)))):
            boat((x+0.8*t*(1 if k%2 else -1),y,0.05),1.0,yw,cl,t,k)
        for k in range(6): bird((-14+k*2.2+3*t,-3+((k*37)%7)-3,7.5+((k*13)%5)*0.4),1.0,math.sin(t*12+k*1.7),math.radians(10))
        for k,(x,y) in enumerate(((-4.6,-11),(-3.6,-2.2),(-4.0,4.5),(-3.8,8.5),(-3.0,-6.6),(-4.8,11.5),(-3.2,-12.2))): palm((x,y,land_h(x,y)-0.05),3.2+0.5*(k%2),k,(0.25,0.06*(k-3)))
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.03,0.12,0.08,1)
    sun=light('SUN',(0,0,10),2.6,(1.0,0.93,0.82)); sun.data.angle=math.radians(3)
    return sun
def side_sun(sun,cam,tgt,elev=48):
    """put the sun lamp ~95 deg off the camera axis, raised `elev` degrees, so everything has a lit side and a shadow side"""
    v=Vector(cam)-Vector(tgt); v.z=0; v.normalize(); az=math.atan2(v.y,v.x)+math.radians(95)
    d=Vector((math.cos(az)*math.cos(math.radians(elev)),math.sin(az)*math.cos(math.radians(elev)),math.sin(math.radians(elev))))
    sun.rotation_euler=d.to_track_quat('Z','Y').to_euler()
def shaker(c,s=1.0,tilt=0.0):
    """glass salt shaker: thick glass walls, salt inside, a steel cap with real holes"""
    E=bpy.data.objects.new("shaker",None); link(E); E.location=c; E.rotation_euler=(0,tilt,0)
    GL=simple("glassshaker",(0.88,0.93,0.95),0.02,0.0,trans=1.0,ior=1.5); MT=simple("shakercap",(0.72,0.72,0.74),0.16,0.2,metal=1.0)
    a=lathe("shakerglass",[(0.0,0.0),(0.9*s,0.0),(1.0*s,0.12*s),(0.96*s,2.45*s),(0.86*s,2.55*s),(0.80*s,2.55*s),(0.88*s,2.4*s),(0.90*s,0.2*s),(0.0,0.18*s)],GL,seg=64)
    sa=lathe("shakersalt",[(0.0,0.2*s),(0.86*s,0.2*s),(0.86*s,1.3*s),(0.5*s,1.5*s),(0.0,1.55*s)],nmat("saltpile",[(0.4,(0.80,0.80,0.80)),(0.7,(0.92,0.92,0.92))],scale=90.0,bump=0.8),seg=48)
    b=lathe("shakercapm",[(0.0,3.25*s),(0.55*s,3.22*s),(0.85*s,3.0*s),(0.9*s,2.5*s),(0.84*s,2.5*s),(0.0,2.5*s)],MT,seg=64)
    ps=[a,sa,b]
    HO=simple("caphole",(0.02,0.02,0.02),0.5,0.0)
    for k in range(7):
        r_=0.0 if k==0 else 0.32*s; ang=k*math.pi/3
        bpy.ops.mesh.primitive_cylinder_add(radius=0.06*s,depth=0.04*s,vertices=16,location=(r_*math.cos(ang),r_*math.sin(ang),3.24*s-0.06*s*(r_/(0.32*s+1e-6))*0.5)); h=bpy.context.object; put(h,HO); ps.append(h)
    for o in ps: o.parent=E
    return E
def co2(c,s,seed):
    rr=random.Random(seed); CB=simple("carbon",(0.08,0.08,0.09),0.3,0.2); OX=simple("oxygen",(0.80,0.10,0.08),0.3,0.2)
    ax=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized()
    sph(c,0.16*s,CB,(1,1,1),16); sph(Vector(c)+ax*0.27*s,0.14*s,OX,(1,1,1),16); sph(Vector(c)-ax*0.27*s,0.14*s,OX,(1,1,1),16)
    sweep([Vector(c)+ax*0.27*s,Vector(c)-ax*0.27*s],0.035*s,0,8,False,"bond",(simple("bondm",(0.6,0.6,0.62),0.4,0.2),None))
def teardrop(c,r):
    d=sph(c,r,DR,(1,1,1.15),96)
    for v in d.data.vertices:
        if v.co.z>0: f=1-0.35*v.co.z/(r*1.15)*1.0; v.co.x*=f; v.co.y*=f
    return d

# ============================ SCENES ============================
ONTABLE=SC in (1,2,3,4,5,6,7,11)
if ONTABLE:
    sun=world(T,T*0.5,{7:600,11:450}.get(SC,0),extras=True)
    for k,(x,y,z,s) in enumerate(((-8,-6,10.5,1.6),(6,7,11.5,1.9),(14,-8,10.8,1.4))):
        if SC!=4: cloud((x+1.2*T,y,z),s,k+20)
    if SC==1:      # hook: the river mouth on the diorama; slow crane down toward where river meets sea
        sun_lamp((-12,12,12.5),1.1)
        e=sm(T); C=(Vector((4.5-2.5*e,-19.0+2.5*e,9.5-2.0*e)),Vector((-5.0,0.5,0.4)),30); FST=14.0
    elif SC==2:    # a giant salt shaker tips over the river mouth and pours a stream of salt into it
        tilt=math.radians(100+20*math.sin(T*6))*sm(T/0.3)
        shaker((-4.5,0.8,7.0),1.3,-tilt)
        rr=random.Random(8); bmS=bmesh.new()
        if T>0.2:
            top=Vector((-4.5,0.8,7.0))+Matrix.Rotation(-tilt,3,'Y')@Vector((0,0,3.3*1.3))
            for k in range(500):
                f=rr.random(); p=top.lerp(Vector((top.x-0.4,0.8,0.05)),f)+Vector((rr.gauss(0,0.12+0.1*f),rr.gauss(0,0.12+0.1*f),0))
                g=bmesh.ops.create_cube(bmS,size=rr.uniform(0.03,0.07))
                for v in g["verts"]: v.co+=p
            from_bm(bmS,"saltstream",[NA],False)
        e=sm(T); C=(Vector((4.0+2*e,-13+2*e,13-1.5*e)),Vector((-5.0,1.0,2.5)),30); FST=14.0
    elif SC==3:    # low over the sea under the warm sun lamp; vapour curls rise off the water
        sun_lamp((-12,9,7.5),1.3)
        for k in range(10): steam((-15+k*1.2,2+(k%3)*1.6,0.1+0.4*T),0.9,2.6+1.4*T,seed=k+T)
        e=sm(T); C=(Vector((-9.0-2*e,-11.0+2*e,1.6+1.2*e)),Vector((-13,6,3.5+1.0*e)),28); FST=10.0
    elif SC==4:    # wide: clouds drift from the sea over the land and rain on the hills
        sun_lamp((-14,13,13.5),1.1)
        for k in range(4):
            cx=-14+k*3.0+16*sm(T); cloud((cx,-4+k*2.5,9.5+0.4*k),2.0,k)
            if cx>1 and T>0.3:
                rr=random.Random(k); bmR=bmesh.new()
                for i in range(160):
                    x=cx+rr.uniform(-2.0,2.0); y=-4+k*2.5+rr.uniform(-1,1); z0=rr.uniform(land_h(x,y)+0.2,8.6)
                    g=bmesh.ops.create_cone(bmR,cap_ends=True,segments=6,radius1=0.03,radius2=0.0,depth=0.5)
                    for v in g["verts"]: v.co+=Vector((x,y,z0))
                from_bm(bmR,"rain",[simple("waterrain",(0.70,0.82,0.92),0.1,0.0,trans=0.6,ior=1.33)],False)
        e=sm(T); C=(Vector((-22+12*e,-44+6*e,14+6*e)),Vector((1,0,2.0)),30); FST=40.0
    elif SC==5:    # one big raindrop hangs in front of the lens above the diorama; gas molecules drift into it
        dc=Vector((3.0,-10.5,7.2-0.4*T)); teardrop(dc,0.42)
        rr=random.Random(4)
        for k in range(8):
            a=rr.uniform(0,6.28); r=1.7-1.2*sm((T-k*0.05)/0.8); z=rr.uniform(-0.6,0.7)
            co2(dc+Vector((math.cos(a)*r,math.sin(a)*r*0.5,z)),0.35,k)
        for k in range(14): sph((dc.x+rr.uniform(-4,4),dc.y+rr.uniform(2,8),dc.z+rr.uniform(-3,3)),rr.uniform(0.05,0.12),DR,(1,1,1.6),16)
        C=(dc+Vector((0.4,-3.4,0.3)),dc,40); FST=1.6
    elif SC==6:    # macro beside the river: drops hit a rock, coloured grains wash off into the water
        kk=int(len(RIVP)*0.62); p=RIVP[kk]; q=RIVP[kk+1]; dv=(q-p).normalized(); sd=Vector((-dv.y,dv.x))
        rc=Vector((p.x+sd.x*1.25,p.y+sd.y*1.25)); zc=land_h(rc.x,rc.y)
        stone((rc.x,rc.y,zc+0.12),0.42,7,ROCKM)
        rr=random.Random(9)
        for k in range(10):
            z=zc+3.0-3.4*((T*1.6+k*0.13)%1.0); sph((rc.x+rr.uniform(-0.3,0.3),rc.y+rr.uniform(-0.25,0.25),max(zc+0.5,z)),0.05,DR,(1,1,1.4),16)
        bmg=bmesh.new(); mi=[]
        for k in range(150):
            f=(rr.random()+T*0.8)%1.0; a=rr.uniform(-0.9,0.9)
            pp=Vector((rc.x,rc.y,zc+0.45))-Vector((sd.x,sd.y,0))*1.1*f+Vector((dv.x,dv.y,0))*0.35*math.sin(a)+Vector((0,0,-0.45*f))
            g=bmesh.ops.create_icosphere(bmg,subdivisions=2,radius=rr.uniform(0.012,0.028))
            for v in g["verts"]: v.co+=pp
            mi.append(rr.randrange(4))
        go=from_bm(bmg,"grains",MIN,True)
        cam=Vector((rc.x+sd.x*1.9+dv.x*1.5,rc.y+sd.y*1.9+dv.y*1.5,zc+1.5))
        C=(cam,Vector((rc.x-sd.x*0.3,rc.y-sd.y*0.3,zc+0.3)),40); FST=2.2
    elif SC==7:    # from above, following the river: grains ride the current, foam streaks, the bridge passes under
        p=RIVP[int((len(RIVP)-1)*(0.3+0.6*sm(T)))]
        C=(Vector((p.x+1.0,p.y-3.2,land_h(p.x,p.y)+10.5)),Vector((p.x-0.6,p.y,land_h(p.x,p.y)+0.3)),34); FST=14.0
    else:          # 11: follow the river down past the waterfall to the sea
        p=RIVP[int((len(RIVP)-1)*(0.05+0.85*sm(T)))]
        cx,cy=p.x+3.5,p.y-5.0; C=(Vector((cx,cy,max(land_h(cx,cy),land_h(p.x,p.y))+4.2)),Vector((p.x-2.0,p.y,land_h(p.x-2.0,p.y)+0.2)),30); FST=8.0
    side_sun(sun,C[0],C[1],{2:60,5:40,6:42}.get(SC,46))

elif SC in (8,9,10):  # underwater set: rippled sand, corals, shells, starfish, seaweed, striped fish, bubbles, light shafts
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.02,0.18,0.28,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.8
    sky_grad([(0.0,(0.02,0.16,0.24)),(0.5,(0.04,0.30,0.42)),(1.0,(0.20,0.58,0.70))],0.8,120)
    sm_,nt,b=NM("sandfloor"); tc=N(nt,"ShaderNodeTexCoord"); wv=N(nt,"ShaderNodeTexWave",Scale=1.4,Distortion=3.0,Detail=4.0); L(nt,tc.outputs["Object"],wv.inputs["Vector"])
    ns=N(nt,"ShaderNodeTexNoise",Scale=60.0,Detail=8.0); L(nt,tc.outputs["Object"],ns.inputs["Vector"])
    cr=ramp(nt,[(0.3,(0.55,0.45,0.30)),(0.7,(0.72,0.62,0.44))]); L(nt,ns.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.9
    bmp=N(nt,"ShaderNodeBump",Strength=0.6,Distance=0.15); L(nt,math_(nt,'ADD',wv.outputs["Fac"],math_(nt,'MULTIPLY',ns.outputs["Fac"],vb=0.3)),bmp.inputs["Height"]); L(nt,bmp.outputs["Normal"],b.inputs["Normal"])
    ground(80,sm_,0.15,0.6,(0,0,0),6)
    rr=random.Random(12); SW=[simple("weed%d"%i,c,0.5,0.3) for i,c in enumerate([(0.10,0.35,0.10),(0.25,0.45,0.08),(0.45,0.30,0.08)])]
    for k in range(26):          # seaweed: clumps of thin flat blades swaying, each blade twisting a little
        cx,cy=rr.uniform(-8,8),rr.uniform(1,12)
        for bl in range(rr.randint(3,6)):
            x,y=cx+rr.uniform(-0.25,0.25),cy+rr.uniform(-0.25,0.25); hh=rr.uniform(1.2,3.6); ph=rr.uniform(0,6); yw=rr.uniform(0,3.14)
            pts=[Vector((x+0.35*math.sin(ph+T*3+f*2)*f,y+0.12*math.cos(ph+T*2+f*3)*f,hh*f)) for f in (0,0.2,0.4,0.6,0.8,1.0)]
            o=sweep(catmull(pts,4),rr.uniform(0.045,0.07),0,6,False,"weed",(SW[(k+bl)%3],None),rfun=lambda j,kk: (0.5+0.5*math.sin(math.pi*min(1,j/20+0.15)))); o.scale=(1,0.12,1); o.rotation_euler=(0,0,yw)
    CORS=[simple("coral%d"%i,c,0.6,0.6,80.0) for i,c in enumerate([(0.85,0.30,0.35),(0.90,0.55,0.20),(0.60,0.25,0.70),(0.95,0.75,0.55)])]
    def branch_coral(c,s,seed):
        r2=random.Random(seed); m=CORS[seed%4]
        def grow(p,d,l,depth):
            q=p+d*l; sweep([p,q],0.06*s*(depth+1)/3,0,8,False,"coralb",(m,None)); sph(q,0.07*s*(depth+1)/3,m,(1,1,1),10)
            if depth>0:
                for _ in range(2):
                    nd=(d+Vector((r2.uniform(-0.7,0.7),r2.uniform(-0.7,0.7),r2.uniform(0.0,0.5)))).normalized(); grow(q,nd,l*0.72,depth-1)
        grow(Vector(c),Vector((0,0,1)),0.55*s,3)
    for k in range(9): branch_coral((rr.uniform(-6,6),rr.uniform(2,10),0.0),rr.uniform(0.8,1.4),k)
    for k in range(7):           # brain corals: bumpy domes
        o=sph((rr.uniform(-6,6),rr.uniform(1,10),0.1),rr.uniform(0.35,0.7),nmat("coralbrain%d"%k,[(0.3,(0.70,0.55,0.30)),(0.7,(0.88,0.72,0.45))],scale=14.0,bump=1.2),(1,1,0.6),32)
    for k in range(10):          # scallop shells and starfish on the sand
        x,y=rr.uniform(-5,5),rr.uniform(0.5,8)
        if k%2:
            sh=sph((x,y,0.05),0.18,nmat("shell%d"%k,[(0.3,(0.85,0.70,0.60)),(0.7,(0.95,0.85,0.75))],scale=30.0,bump=0.8),(1,0.9,0.25),24); sh.rotation_euler=(0.2,0,rr.uniform(0,6))
        else:
            bm=bmesh.new(); cv=bm.verts.new((x,y,0.08)); ring=[]
            for i in range(10):
                a=i*math.pi/5; r=0.28 if i%2==0 else 0.09; ring.append(bm.verts.new((x+r*math.cos(a),y+r*math.sin(a),0.04)))
            for i in range(10): bm.faces.new((cv,ring[i],ring[(i+1)%10]))
            st_=from_bm(bm,"starfish",[nmat("starf%d"%k,[(0.3,(0.80,0.30,0.10)),(0.7,(0.95,0.50,0.15))],scale=40.0,bump=0.9)],True); st_.modifiers.new("t","SOLIDIFY").thickness=0.05
    for k in range(8): stone((rr.uniform(-7,7),rr.uniform(0,10),0.1),rr.uniform(0.2,0.6),40+k,ROCKM)
    def fish(c,s,yaw,cols,wag,seed):
        E=bpy.data.objects.new("fish",None); link(E); E.location=c; E.rotation_euler=(0,0,yaw)
        m,nt,b=NM("fishs%d"%seed); tc=N(nt,"ShaderNodeTexCoord"); w=N(nt,"ShaderNodeTexWave",Scale=3.0/s,Distortion=0.5); w.bands_direction='X'; L(nt,tc.outputs["Object"],w.inputs["Vector"])
        cr=ramp(nt,[(0.45,cols[0]),(0.55,cols[1])]); L(nt,w.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.3
        FN=simple("fishfin%d"%seed,cols[0],0.4,0.2,trans=0.3)
        ps=[sph((0,0,0),0.5*s,m,(1.0,0.36,0.55),28)]
        t_=sph((-0.62*s,0,0),0.3*s,FN,(0.45,0.04,0.65),12); t_.rotation_euler=(0,0,0.4*math.sin(wag)); ps.append(t_)
        d_=sph((0.0,0,0.3*s),0.25*s,FN,(0.7,0.03,0.35),12); ps.append(d_)
        for sg in (1,-1):
            f_=sph((0.15*s,sg*0.17*s,-0.08*s),0.14*s,FN,(0.6,0.15,0.05),10); f_.rotation_euler=(sg*0.6,0,0.3*math.sin(wag*1.3)); ps.append(f_)
            ps.append(sph((0.33*s,sg*0.14*s,0.07*s),0.065*s,simple("fisheye",(0.02,0.02,0.02),0.1,0.0),(1,1,1),10))
            ps.append(sph((0.36*s,sg*0.16*s,0.08*s),0.03*s,simple("fisheyehi",(0.85,0.85,0.85),0.2,0.0),(1,1,1),8))
        for o in ps: o.parent=E
    CS=[((0.95,0.45,0.05),(0.95,0.92,0.88)),((0.10,0.35,0.85),(0.95,0.85,0.20)),((0.92,0.80,0.15),(0.10,0.10,0.12)),((0.85,0.20,0.25),(0.95,0.90,0.85))]
    for k in range(8): fish((rr.uniform(-5,5)+2*T*(1 if k%2 else -1),rr.uniform(2,8),rr.uniform(1,4)),rr.uniform(0.6,1.2),0.0 if k%2 else math.pi,CS[k%4],T*20+k,k)
    for k in range(60):          # bubbles rising
        z=(rr.uniform(0,6)+T*3)%6.0; sph((rr.uniform(-5,5),rr.uniform(1,8),z),rr.uniform(0.03,0.09),simple("glassbubble",(0.9,0.95,1.0),0.02,0.0,trans=1.0,ior=1.33),(1,1,1),12)
    sh_m,nt,_=NM("skyshaft"); out=nt.nodes["Material Output"]
    for nd in list(nt.nodes):
        if nd.type=='BSDF_PRINCIPLED': nt.nodes.remove(nd)
    tc=N(nt,"ShaderNodeTexCoord"); gr=N(nt,"ShaderNodeTexGradient"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Generated"],sp.inputs[0])
    fac=math_(nt,'MULTIPLY',math_(nt,'POWER',math_(nt,'SINE',math_(nt,'MULTIPLY',sp.outputs["X"],vb=math.pi)),vb=3.0),math_(nt,'POWER',math_(nt,'SINE',math_(nt,'MULTIPLY',sp.outputs["Y"],vb=math.pi)),vb=1.5))
    em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(0.55,0.85,0.95,1); L(nt,math_(nt,'MULTIPLY',fac,vb=0.22),em.inputs["Strength"])
    tr=N(nt,"ShaderNodeBsdfTransparent"); ad=N(nt,"ShaderNodeAddShader"); L(nt,em.outputs[0],ad.inputs[0]); L(nt,tr.outputs[0],ad.inputs[1]); L(nt,ad.outputs[0],out.inputs["Surface"])
    for k in range(6):           # soft light shafts slanting down from the surface
        bpy.ops.mesh.primitive_plane_add(size=1.0,location=(-6+k*2.6+rr.uniform(-0.5,0.5),5+rr.uniform(-2,4),4.5)); o=bpy.context.object
        o.scale=(rr.uniform(0.35,0.7),9.0,1); o.rotation_euler=(math.radians(90),math.radians(rr.uniform(-18,-8)),rr.uniform(-0.3,0.3)); put(o,sh_m); o.visible_shadow=False
    bmg=bmesh.new(); mi=[]
    for k in range(240):
        p=Vector((rr.uniform(-4,4),rr.uniform(1,7),rr.uniform(0.3,4.5))); kind=rr.randrange(6)
        if kind<4 and rr.random()<sm((T-0.1)/0.6) and SC==8: continue          # coloured grains get eaten
        if kind>=4 and SC==9: continue
        if SC==10: continue
        gg=bmesh.ops.create_icosphere(bmg,subdivisions=2,radius=0.06)
        for v in gg["verts"]: v.co+=p
        mi.append(kind)
    o=from_bm(bmg,"grains",MIN+[NA,CL],True)
    if SC==9:      # Na and Cl grains fly together into a salt crystal lattice
        k_=sm(T/0.7); n=4
        for i in range(n):
            for j in range(n):
                for l in range(n):
                    tgt=Vector((i-1.5,j-1.5+4,l+1.0))*0.38; rr2=random.Random(i*16+j*4+l); src=Vector((rr2.uniform(-4,4),rr2.uniform(1,7),rr2.uniform(0.3,4.5)))
                    p=src.lerp(tgt,k_); sph(p,0.11 if (i+j+l)%2 else 0.16,CL if (i+j+l)%2 else NA,(1,1,1),16)
        kb=sm((T-0.45)/0.25)
        if kb>0:                 # bonds snap in between neighbours once the ions have landed
            ctr=Vector((0,4,0))*0.38+Vector((0,0,2.75*0.38-0.38*1.0+0.38))
            for i in range(n):
                for j in range(n):
                    for l in range(n):
                        a=Vector((i-1.5,j-1.5+4,l+1.0))*0.38
                        for d_ in ((1,0,0),(0,1,0),(0,0,1)):
                            if i+d_[0]<n and j+d_[1]<n and l+d_[2]<n:
                                b=a+Vector(d_)*0.38; sweep([a,a.lerp(b,kb)],0.025,0,8,True,"bond",(simple("bondm",(0.85,0.85,0.88),0.5,0.2),None))
        kc=sm((T-0.65)/0.35)
        if kc>0:                 # the clear salt cube: a glassy shell with stepped faces, like a real halite crystal
            cm=simple("crystal",(0.92,0.94,0.96),0.12,0.0); bs=cm.node_tree.nodes.get("Principled BSDF")
            if bs: bs.inputs["Transmission Weight"].default_value=0.85; bs.inputs["IOR"].default_value=1.54
            cc=Vector((0,4*0.38,2.5*0.38+0.38*1.0-0.19))
            for st in range(3):
                sz=(1.7+0.18*st)*kc*0.95; box("crystal",tuple(cc),(sz,sz,sz*(1-0.04*st)),cm,0.04)

    if SC==10:
        lay=0.03+0.20*sm(T); ground(30,nmat("saltbed",[(0.3,(0.70,0.70,0.68)),(0.7,(0.86,0.86,0.84))],scale=30.0,bump=0.4),0.06,1.0,(0,4,lay),5)
        bmS=bmesh.new(); r3=random.Random(13)
        for k in range(500):
            f=(r3.random()+T*0.7)%1.0; p=Vector((r3.uniform(-5,5),r3.uniform(0,9),lay+5.5*(1-f)))
            g=bmesh.ops.create_cube(bmS,size=r3.uniform(0.04,0.08))
            for v in g["verts"]: v.co+=p
        from_bm(bmS,"saltsink",[NA],False)
    sun=light('SUN',(0,0,10),3.0,(0.85,0.95,1.0)); sun.data.angle=math.radians(4)
    if SC==10: C=(Vector((-5.5+1.5*T,-2.5,1.2+0.8*T)),Vector((0,4.0,0.6)),30)
    else: C=(Vector((-6+2*T,-3,2.0)),Vector((0,4.5,1.8)),30) if SC==8 else (Vector((2.2-1.2*T,-1.0,2.6)),Vector((0,1.52,1.5)),36)
    FST=5.0
    side_sun(sun,C[0],C[1],62)

# ============================ camera, render ============================
finish()
if ONTABLE:      # lift the diorama onto the table, then build the table and the pine-green studio around it
    for o in bpy.data.objects:
        if o.parent is None and o.type!='LIGHT': o.location.z+=ZO
        elif o.type=='LIGHT' and o.data.type!='SUN': o.location.z+=ZO
    C=(Vector(C[0])+Vector((0,0,ZO)),Vector(C[1])+Vector((0,0,ZO)),C[2])
    _before=set(bpy.data.objects)
    build_stage(W,S,mat,put,light)
    for o in [o for o in bpy.data.objects if o not in _before]:
        if o.type=='LIGHT': o.data.energy*=float(os.environ.get("STG","0.35")); continue
        if os.environ.get('CHK'): print('STG',o.name,o.type,tuple(round(c,2) for c in o.location))
        bc=o.matrix_world@(sum((Vector(v) for v in o.bound_box),Vector())/8.0) if o.type in ('MESH','CURVE') else None
        if bc is not None and abs(bc.x)<HX+1.0 and abs(bc.y)<HY+1.0 and bc.z>-0.3 and max(o.dimensions)<20: bpy.data.objects.remove(o)
        elif bc is not None and abs(bc.x)<HX+6.0 and abs(bc.y)<HY+6.0 and max(o.dimensions)<20 and o.name.split('.')[0] in ('Cylinder','Cone','Cube'): bpy.data.objects.remove(o)   # coin/pencil/pins poking in front of the tile   # table props hidden under the tile
if ONTABLE and 'dome' in bpy.data.materials:      # darker green backdrop so the bright diorama, not the wall, holds the eye
    for nd in bpy.data.materials['dome'].node_tree.nodes:
        if nd.type=='EMISSION': nd.inputs[1].default_value=float(os.environ.get('DOME','0.38'))
if RIG: studio_rig(C[0],C[1],*RIG)
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.05; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.03"))
import time as _t; _T0=_t.time()
S.view_settings.exposure=float(os.environ.get("EXP","0.0"))
if os.environ.get("CHK"): exec(open(os.environ["CHK"]).read())
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
