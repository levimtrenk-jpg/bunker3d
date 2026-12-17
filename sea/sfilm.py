# Why is the sea salty and rivers are not? (line A, adapted from the Kurzgesagt short, 17.12).
# One floating diorama world (sea, beach with palms, jungle, hills, a river, a lake) shot from many cameras, plus a few close-up sets.
# SCN picks the shot, CT (0..1) its time. Units: metres in the diorama (40 x 26 tile).
#  1 hook: low glide over the beach, waves rolling in, a gull on the sand        2 top view of the river mouth, a giant salt shaker pours into the sea
#  3 the sea surface under a hot sun, vapour curls rising                         4 wide diorama: clouds drift from the sea over the land, rain on the hills
#  5 one big raindrop falling, small gas molecules (CO2) drifting into it         6 macro: drops hit rocks by a stream, orange/white mineral grains wash off
#  7 the river from above, mineral grains riding the current into the sea         8 underwater: seaweed and fish gobble coloured grains; white + green grains are left
#  9 the left-over grains snap together into a salt cube on the sea floor          10 sea cut-away: salt flows in at the river mouth, a white layer settles on the floor
# 11 follow the river down to the sea (minerals just passing through)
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
LEAFM=None
T=CT; SC=SCN; C=None; FST=float(os.environ.get("FST","4.0"))
GLOSS_OK=GLOSS_OK+("sea","river","lake","drop","water","salt","sand","cloud","foam")

# ============================ materials ============================
SAND=nmat("sand",[(0.3,(0.52,0.36,0.17)),(0.7,(0.68,0.50,0.27))],scale=40.0,detail=12.0,bump=0.25,rough=0.9)
WETS=nmat("sandwet",[(0.3,(0.34,0.22,0.11)),(0.7,(0.44,0.30,0.15))],scale=40.0,detail=12.0,bump=0.2,rough=0.4)
GRASS=nmat("grass",[(0.25,(0.07,0.20,0.04)),(0.55,(0.14,0.32,0.07)),(0.85,(0.24,0.40,0.10))],scale=3.0,detail=12.0,bump=0.5,rough=0.85)
ROCKM=nmat("rockm",[(0.3,(0.30,0.27,0.24)),(0.6,(0.48,0.43,0.37)),(0.9,(0.62,0.55,0.46))],scale=5.0,detail=14.0,bump=0.9,rough=0.8)
SIDE=nmat("soilside",[(0.2,(0.20,0.12,0.06)),(0.5,(0.34,0.22,0.11)),(0.8,(0.46,0.32,0.17))],scale=2.0,detail=10.0,bump=0.6,rough=0.95)
def water_mat(name,deep=(0.01,0.10,0.20),shallow=(0.05,0.34,0.42)):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=10.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.35,deep),(0.7,shallow)]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.06; b.inputs["Coat Weight"].default_value=0.3
    w=N(nt,"ShaderNodeTexNoise",Scale=18.0,Detail=6.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.05); L(nt,w.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
RIVW=water_mat("riverw",(0.02,0.14,0.22),(0.10,0.40,0.45)); LAKEW=water_mat("lakew")
MIN=[simple("saltgo%d"%i,c,0.5,0.1) for i,c in enumerate([(0.85,0.40,0.08),(0.80,0.62,0.15),(0.55,0.25,0.60),(0.25,0.55,0.20)])]
NA=simple("saltna",(0.86,0.86,0.88),0.3,0.1); CL=simple("saltcl",(0.30,0.80,0.35),0.3,0.1)

# ============================ the diorama world ============================
HX,HY=20.0,13.0                     # half size of the tile
def land_h(x,y):
    """terrain height: sea floor west, beach, rolling jungle, hills to the east; a river valley carved along RIV"""
    if x< -6: return -1.6+0.25*noise.noise(Vector((x*0.2,y*0.2,1)))
    b=sm((x+6)/4.0)*0.6
    h=b+sm((x-2)/16.0)**1.6*7.0+0.9*noise.noise(Vector((x*0.18,y*0.18,3)))*sm((x+2)/6)
    d=min((Vector((x,y))-p).length for p in RIVP)
    h-=1.4*max(0.0,1.0-d/2.2)*sm((x+5)/3)            # river valley
    lk=(Vector((x,y))-Vector((9,-7))).length; h-=1.6*max(0,1-lk/3.6)          # lake bowl
    return h
RIVP=[Vector(p) for p in catmull([Vector((18,6,0)),Vector((13,3.5,0)),Vector((8,4.5,0)),Vector((3,1.5,0)),Vector((-2,1.0,0)),Vector((-7,0.3,0))],8)]
RIVP=[Vector((p.x,p.y)) for p in RIVP]
def terrain():
    n=150; bm=bmesh.new(); G={}
    for i in range(n+1):
        for j in range(int(n*HY/HX)+1):
            x=-HX+2*HX*i/n; y=-HY+2*HY*j/int(n*HY/HX); G[(i,j)]=bm.verts.new((x,y,land_h(x,y)))
    nj=int(n*HY/HX)
    for i in range(n):
        for j in range(nj):
            f=bm.faces.new((G[(i,j)],G[(i+1,j)],G[(i+1,j+1)],G[(i,j+1)]))
            cx=-HX+2*HX*(i+0.5)/n; cz=G[(i,j)].co.z
            f.material_index=2 if cx<-2.5 else (1 if cx<-1.5 else 0)
    def skirt(vs):
        for a,b in zip(vs[:-1],vs[1:]):
            lo_a=bm.verts.new((a.co.x,a.co.y,-1.75)); lo_b=bm.verts.new((b.co.x,b.co.y,-1.75))
            f=bm.faces.new((a,b,lo_b,lo_a)); f.material_index=3
    skirt([G[(i,0)] for i in range(n+1)]); skirt([G[(i,nj)] for i in range(n+1)]); skirt([G[(n,j)] for j in range(nj+1)])
    o=from_bm(bm,"terrain",[GRASS,WETS,SAND,SIDE],True)
    for (x,y,w,d) in ((0,-HY,2*HX,0.3),(0,HY,2*HX,0.3),(-HX,0,0.3,2*HY),(HX,0,0.3,2*HY)):
        box("side",(x,y,-3.95),(w,d,4.4),SIDE,0.05)
    box("base",(0,0,-6.1),(2*HX,2*HY,0.4),SIDE,0.1)
    return o
SEAWALL=simple("waterwall",(0.10,0.45,0.60),0.05,0.0,trans=0.85,ior=1.33)
def sea(t):
    s=ocean_surface(2*HX,t); s.scale=(0.35,2*HY/(2*HX),0.35); s.location=(-HX+0.35*HX,0,-0.05)
    # transparent-looking sea walls on the open edges so the tile reads as a slice of ocean
    for (x,y,w,d) in ((-HX+7,-HY,14,0.25),(-HX+7,HY,14,0.25),(-HX,0,0.25,2*HY)):
        box("seawall",(x,y,-1.0),(w,d,2.0),SEAWALL,0.02)
    return s
def river(t,flow=0.0,grains=0):
    pts=[Vector((p.x,p.y,land_h(p.x,p.y)+0.18)) for p in RIVP]
    for p in pts: p.z=max(p.z,-0.02)
    o=sweep(pts,0.95,0,20,False,"river",(RIVW,None)); o.scale=(1,1,0.08); o.location=(0,0,0)
    o.data.transform(Matrix.Translation((0,0,0))); o.scale=(1,1,1)
    bm=bmesh.new()
    for k in range(len(pts)-1):
        a,b=pts[k],pts[k+1]; dv=(b-a); dv.z=0; dv.normalize(); sd=Vector((-dv.y,dv.x,0))*1.0
        v=[bm.verts.new(a+sd),bm.verts.new(b+sd),bm.verts.new(b-sd),bm.verts.new(a-sd)]; bm.faces.new(v)
    bpy.data.objects.remove(o); rv=from_bm(bm,"river",[RIVW],True)
    if grains:
        rr=random.Random(5); bmg=bmesh.new(); mi=[]
        for i in range(grains):
            u=(rr.random()+flow)%1.0; k=min(len(pts)-2,int(u*(len(pts)-1))); f=u*(len(pts)-1)-k
            p=pts[k].lerp(pts[k+1],f); dv=(pts[k+1]-pts[k]); dv.z=0; dv.normalize(); p+=Vector((-dv.y,dv.x,0))*rr.uniform(-0.7,0.7)+Vector((0,0,0.04))
            g=bmesh.ops.create_icosphere(bmg,subdivisions=2,radius=rr.uniform(0.03,0.07))
            for v in g["verts"]: v.co+=p
            mi.append(rr.randrange(4))
        go=from_bm(bmg,"grains",MIN,True)
    return rv
def lake():
    sph((9,-7,-0.25),3.3,LAKEW,(1,1,0.04),64)
def palm(c,h,seed,lean=(0.4,0.1)):
    rr=random.Random(seed); BK=nmat("palmbark%d"%seed,[(0.3,(0.28,0.20,0.12)),(0.7,(0.45,0.34,0.20))],scale=14.0,bump=0.9)
    top=Vector(c)+Vector((lean[0]*h,lean[1]*h,h))
    sweep(catmull([Vector(c),Vector(c)+Vector((lean[0]*h*0.2,lean[1]*h*0.2,h*0.5)),top],6),0.11*h/4,0,14,False,"palmtrunk",(BK,None),rfun=lambda j,k: 1.0-0.35*j/12)
    FR=simple("frond%d"%seed,(0.10,0.30,0.06),0.6,0.4)
    for k in range(9):
        a=2*math.pi*k/9+rr.uniform(-0.2,0.2); L_=h*rr.uniform(0.5,0.65)
        sp=[top+Vector((math.cos(a)*L_*f,math.sin(a)*L_*f,L_*(0.35*f-0.75*f*f))) for f in (0,0.25,0.5,0.75,1.0)]
        bm=bmesh.new(); pts=catmull(sp,4)
        for i in range(len(pts)-1):
            a0,a1=pts[i],pts[i+1]; dv=(a1-a0).normalized(); sd=dv.cross(Vector((0,0,1))).normalized()
            w0=0.28*h/4*math.sin(math.pi*min(1,(i+0.5)/len(pts)))+0.02; w1=0.28*h/4*math.sin(math.pi*min(1,(i+1.5)/len(pts)))+0.02
            for s_ in (1,-1):        # leaflets: a toothed blade on each side of the rib
                q=[bm.verts.new(a0),bm.verts.new(a1),bm.verts.new(a1+sd*s_*w1+Vector((0,0,-0.1*w1))),bm.verts.new(a0+sd*s_*w0*0.7+Vector((0,0,-0.1*w0)))]; bm.faces.new(q)
        from_bm(bm,"frond",[FR],True)
    for k in range(3): sph(top+Vector((rr.uniform(-0.15,0.15),rr.uniform(-0.15,0.15),-0.15)),0.12*h/4,simple("coconut",(0.20,0.13,0.06),0.6,0.4),(1,1,1),16)
def gull(c,s=1.0,yaw=0.0,flap=0.0):
    E=bpy.data.objects.new("gull",None); link(E); E.location=c; E.rotation_euler=(0,0,yaw)
    WH=simple("gullw",(0.86,0.86,0.84),0.6,0.4); GR=simple("gullg",(0.42,0.45,0.50),0.6,0.4); YL=simple("gully",(0.85,0.62,0.10),0.4,0.2)
    ps=[sph((0,0,0.36*s),0.22*s,WH,(1.6,0.75,0.8),24),sph((0.34*s,0,0.50*s),0.12*s,WH,(1.1,0.95,1),20)]
    bpy.ops.mesh.primitive_cone_add(radius1=0.035*s,radius2=0.005*s,depth=0.16*s,location=(0.50*s,0,0.44*s),rotation=(0,math.pi/2,0)); ps.append(bpy.context.object); put(ps[-1],YL)
    for sg in (1,-1):
        w=sph((-0.05*s,sg*0.18*s,0.40*s),0.16*s,GR,(1.9,0.5,0.18),16); w.rotation_euler=(sg*math.radians(15+60*flap),0,0); ps.append(w)
        sph((0.40*s,sg*0.06*s,0.50*s),0.022*s,simple("gulleye",(0.02,0.02,0.02),0.2,0.0),(1,1,1),8)
        sweep([Vector((0.02*s,sg*0.07*s,0.22*s)),Vector((0.03*s,sg*0.08*s,-0.02*s))],0.015*s,0,8,False,"leg",(YL,None))
    sph((-0.36*s,0,0.34*s),0.12*s,GR,(1.4,0.6,0.25),12)
    for o in ps: o.parent=E
    return E
def shaker(c,s=1.0,tilt=0.0):
    E=bpy.data.objects.new("shaker",None); link(E); E.location=c; E.rotation_euler=(0,tilt,0)
    GL=simple("glassshaker",(0.85,0.90,0.92),0.03,0.0,trans=1.0,ior=1.45); MT=simple("shakercap",(0.70,0.70,0.72),0.18,0.2,metal=1.0)
    a=lathe("shakerglass",[(0.0,0.0),(0.9*s,0.0),(1.0*s,0.15*s),(0.95*s,2.4*s),(0.85*s,2.6*s),(0.0,2.6*s)],GL,seg=48)
    b=lathe("shakercapm",[(0.0,2.55*s),(0.88*s,2.55*s),(0.88*s,3.1*s),(0.6*s,3.35*s),(0.0,3.4*s)],MT,seg=48)
    sa=lathe("shakersalt",[(0.0,0.08*s),(0.86*s,0.08*s),(0.84*s,1.5*s),(0.0,1.7*s)],NA,seg=48)
    for o in (a,b,sa): o.parent=E
    return E
def jungle(seed=1,n=26):
    rr=random.Random(seed)
    for k in range(n):
        x=rr.uniform(0,18); y=rr.uniform(-12,12)
        if min((Vector((x,y))-p).length for p in RIVP)<2.0 or (Vector((x,y))-Vector((9,-7))).length<4.0: continue
        z=land_h(x,y); BK=nmat("bark",[(0.2,(0.12,0.08,0.05)),(0.8,(0.28,0.19,0.11))],scale=8.0,bump=0.8)
        hh=rr.uniform(1.6,2.6); sweep([Vector((x,y,z-0.1)),Vector((x,y,z+hh*0.7))],0.09,0,10,False,"trunk",(BK,None))
        for j in range(3): foliage((x+rr.uniform(-0.4,0.4),y+rr.uniform(-0.4,0.4),z+hh*0.8+rr.uniform(0,0.6)),rr.uniform(0.6,0.95),seed*1000+k*10+j,260,1.0)
def rocks_by_river(n=24,seed=3):
    rr=random.Random(seed)
    for k in range(n):
        p=RIVP[rr.randrange(len(RIVP)//3,len(RIVP)*2//3)]; a=rr.uniform(0,6.28); r=rr.uniform(1.0,2.0)
        x,y=p.x+math.cos(a)*r,p.y+math.sin(a)*r; stone((x,y,land_h(x,y)+0.05),rr.uniform(0.12,0.45),k,ROCKM)
def world(t=0.0,riverflow=0.0,grains=0,trees=True):
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.10,0.18,0.30,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.7
    sky_grad([(0.0,(0.62,0.78,0.92)),(0.3,(0.32,0.55,0.86)),(1.0,(0.10,0.24,0.60))],1.0,900)
    terrain(); sea(t); river(t,riverflow,grains); lake(); rocks_by_river()
    if trees: jungle()
    for k,(x,y) in enumerate(((-4.2,-11),(-3.2,-2.0),(-3.8,4.5),(-3.4,8.5),(-2.6,-12.4))): palm((x,y,land_h(x,y)-0.05),3.6+0.4*(k%2),k,(0.25,0.08*(k-2)))
    sun=light('SUN',(0,0,10),4.0,(1.0,0.93,0.82)); sun.data.angle=math.radians(2)
    return sun
def side_sun(sun,cam,tgt,elev=48):
    """put the sun ~95 deg off the camera axis, raised `elev` degrees, so everything has a lit side and a shadow side"""
    v=Vector(cam)-Vector(tgt); v.z=0; v.normalize(); az=math.atan2(v.y,v.x)+math.radians(95)
    d=Vector((math.cos(az)*math.cos(math.radians(elev)),math.sin(az)*math.cos(math.radians(elev)),math.sin(math.radians(elev))))
    sun.rotation_euler=d.to_track_quat('Z','Y').to_euler()

# ============================ SCENES ============================
if SC in (1,2,4,7,11):
    sun=world(T,T*0.5,{7:600,11:500,2:0}.get(SC,0))
    if SC==1:      # hook: low glide along the beach toward the waves, a gull on the sand turns its head
        e=sm(T); C=(Vector((0.5-1.5*e,-9.0+1.5*e,5.0-0.8*e)),Vector((-6.5,0.8,0.0)),28); FST=8.0
    elif SC==2:    # top view of the river mouth; a giant salt shaker tips and pours a stream of salt into the river
        tilt=math.radians(100+20*math.sin(T*6))*sm(T/0.3)
        shaker((-3.5,0.8,7.5),1.3,-tilt)
        rr=random.Random(8); bmS=bmesh.new()
        if T>0.2:
            for k in range(400):
                f=rr.random(); p=Vector((-3.5-3.4*math.sin(tilt)*1.0+rr.gauss(0,0.15),0.8+rr.gauss(0,0.15),6.8-6.6*f))
                g=bmesh.ops.create_cube(bmS,size=rr.uniform(0.03,0.07))
                for v in g["verts"]: v.co+=p
            from_bm(bmS,"saltstream",[NA],False)
        e=sm(T); C=(Vector((-4.0+2*e,-14+2*e,20-2*e)),Vector((-3.5,1.0,1.5)),32); FST=12.0
    elif SC==4:    # wide: clouds drift from the sea over the land and rain on the hills
        for k in range(4):
            cx=-14+k*3.0+16*sm(T); cloud((cx,-4+k*2.5,8.5+0.4*k),2.3,k)
            if cx>2 and T>0.3:
                rr=random.Random(k); bmR=bmesh.new()
                for i in range(140):
                    x=cx+rr.uniform(-2.2,2.2); y=-4+k*2.5+rr.uniform(-1,1); z0=rr.uniform(land_h(x,y),7.4)
                    g=bmesh.ops.create_cone(bmR,cap_ends=True,segments=6,radius1=0.035,radius2=0.0,depth=0.6)
                    for v in g["verts"]: v.co+=Vector((x,y,z0))
                from_bm(bmR,"rain",[simple("waterrain",(0.70,0.82,0.92),0.1,0.0,trans=0.6,ior=1.33)],False)
        e=sm(T); C=(Vector((-16+9*e,-34+6*e,9+8*e)),Vector((1,0,2.5)),30); FST=40.0
    elif SC==7:    # top view following the river: mineral grains ride the current into the sea
        p=RIVP[int((len(RIVP)-1)*(0.25+0.6*sm(T)))]
        C=(Vector((p.x+1.0,p.y-6.5,9.5)),Vector((p.x-0.6,p.y,0.3)),34); FST=12.0
    else:          # 11: follow the river down to the sea
        p=RIVP[int((len(RIVP)-1)*(0.1+0.8*sm(T)))]
        cx,cy=p.x+3.5,p.y-5.0; C=(Vector((cx,cy,max(land_h(cx,cy),land_h(p.x,p.y))+4.2)),Vector((p.x-2.0,p.y,land_h(p.x-2.0,p.y)+0.2)),30); FST=6.0
    side_sun(sun,C[0],C[1],46 if SC!=2 else 60)

elif SC==3:      # sea surface close-up under the sun, warm vapour curls rising
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.35,0.55,0.85,1)
    sky_grad([(0.0,(0.85,0.82,0.75)),(0.25,(0.45,0.62,0.90)),(1.0,(0.14,0.30,0.70))],1.0,900)
    ocean_surface(60,T)
    su=sph((0,260,140),22,sunmat(),(1,1,1),64); su.visible_shadow=False
    sun=light('SUN',(0,0,10),4.0,(1.0,0.90,0.75)); sun.data.angle=math.radians(2)
    for k in range(9): steam((-4+k*1.0,3+(k%3)*1.5,0.1+0.5*T),1.1,3.0+1.5*T,seed=k+T)
    e=sm(T); C=(Vector((0.0,-6+2*e,1.6+1.4*e)),Vector((0,6,2.2+1.5*e)),26); FST=6.0
    side_sun(sun,C[0],C[1],38)

elif SC==5:      # one big raindrop falling through a dusk sky; small gas molecules drift in and dissolve
    sky_grad([(0.0,(0.55,0.42,0.70)),(0.5,(0.30,0.24,0.55)),(1.0,(0.12,0.10,0.30))],1.0,300)
    DR=simple("waterdrop",(0.85,0.93,0.98),0.02,0.0,trans=1.0,ior=1.33)
    d=sph((0,0,0),1.0,DR,(1,1,1.15),96)
    bm=d.data;
    for v in bm.vertices:
        if v.co.z>0: v.co.x*=1-0.35*v.co.z; v.co.y*=1-0.35*v.co.z     # teardrop top
    rr=random.Random(4); CB=simple("carbon",(0.08,0.08,0.09),0.3,0.2); OX=simple("oxygen",(0.80,0.10,0.08),0.3,0.2)
    for k in range(9):
        a=rr.uniform(0,6.28); r=3.4-2.6*sm((T-k*0.05)/0.8); z=rr.uniform(-1.5,1.8)
        c=Vector((math.cos(a)*r,math.sin(a)*r*0.6,z)); ax=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized()
        sph(c,0.16,CB,(1,1,1),16); sph(c+ax*0.27,0.14,OX,(1,1,1),16); sph(c-ax*0.27,0.14,OX,(1,1,1),16)
    for k in range(18):        # streak of other drops behind
        sph((rr.uniform(-6,6),rr.uniform(4,10),rr.uniform(-4,6)),rr.uniform(0.08,0.2),DR,(1,1,1.6),16)
    key=light('AREA',(-5,-3,4),900,(1.0,0.85,0.7),2.0); aim(key,(0,0,0)); aim(light('AREA',(4,3,2),300,(0.6,0.7,1.0),3.0),(0,0,0))
    C=(Vector((0.4,-7.5,0.6-0.8*T)),Vector((0,0,-0.2*T)),40); FST=7.0

elif SC==6:      # macro: drops hit a rock by a stream; orange and white grains wash off into the water
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.30,0.45,0.60,1)
    sky_grad([(0.0,(0.62,0.72,0.80)),(1.0,(0.20,0.34,0.55))],1.0,200)
    g=ground(40,nmat("mud",[(0.3,(0.22,0.15,0.08)),(0.7,(0.36,0.26,0.14))],scale=6.0,bump=0.7),0.08,0.8,(0,0,0),6)
    st=stone((0,0,0.2),0.9,7,ROCKM)
    rr=random.Random(9)
    for k in range(14): stone((rr.uniform(-3,3),rr.uniform(-1,3),0.05),rr.uniform(0.1,0.3),20+k,ROCKM)
    bm=bmesh.new()
    for i in range(2):
        pass
    sph((0.6,-2.2,-0.05),2.4,RIVW,(1.8,0.6,0.03),48)                # stream in front
    DR=simple("waterdrop",(0.85,0.93,0.98),0.02,0.0,trans=1.0,ior=1.33)
    for k in range(10):
        z=4-6*((T*1.6+k*0.13)%1.0); sph((rr.uniform(-0.7,0.7),rr.uniform(-0.5,0.4),max(0.95,z)),0.09,DR,(1,1,1.4),16)
    bmg=bmesh.new(); mi=[]
    for k in range(160):       # grains washed off the rock flowing down into the stream
        f=(rr.random()+T*0.8)%1.0; a=rr.uniform(-0.9,0.9)
        p=Vector((0.6*math.sin(a)+rr.gauss(0,0.1),-0.3-1.6*f,1.0*(1-f)**1.5+0.02))
        gg=bmesh.ops.create_icosphere(bmg,subdivisions=2,radius=rr.uniform(0.02,0.045))
        for v in gg["verts"]: v.co+=p
        mi.append(rr.randrange(4))
    o=from_bm(bmg,"grains",MIN,True)
    for f_,k in zip(o.data.polygons,[]): pass
    counter_light()
    C=(Vector((2.6,-4.6,1.6)),Vector((0,-0.6,0.6)),40); FST=3.0

elif SC in (8,9,10):  # underwater (10: salt grains rain down and a white layer builds on the floor): sand floor, swaying seaweed, fish; coloured grains get eaten, white + green grains stay and snap into a salt cube
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.02,0.18,0.28,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.8
    sky_grad([(0.0,(0.02,0.16,0.24)),(0.5,(0.04,0.30,0.42)),(1.0,(0.20,0.58,0.70))],0.8,120)
    ground(80,SAND,0.15,0.6,(0,0,0),6)
    rr=random.Random(12); SW=[simple("weed%d"%i,c,0.5,0.3) for i,c in enumerate([(0.10,0.35,0.10),(0.25,0.45,0.08),(0.45,0.30,0.08)])]
    for k in range(26):
        x,y=rr.uniform(-8,8),rr.uniform(1,12); hh=rr.uniform(1.5,4.0); ph=rr.uniform(0,6)
        pts=[Vector((x+0.3*math.sin(ph+T*3+f*2)*f,y,hh*f)) for f in (0,0.25,0.5,0.75,1.0)]
        sweep(catmull(pts,4),rr.uniform(0.05,0.1),0,6,False,"weed",(SW[k%3],None),rfun=lambda j,kk: 1.0-0.7*j/16)
    for k in range(8): stone((rr.uniform(-7,7),rr.uniform(0,10),0.1),rr.uniform(0.2,0.6),40+k,ROCKM)
    FS=[simple("fish%d"%i,c,0.35,0.3) for i,c in enumerate([(0.85,0.45,0.08),(0.15,0.40,0.80),(0.90,0.80,0.15)])]
    def fish(c,s,yaw,m,wag):
        E=bpy.data.objects.new("fish",None); link(E); E.location=c; E.rotation_euler=(0,0,yaw)
        b=sph((0,0,0),0.5*s,m,(1.0,0.38,0.55),24); t=sph((-0.62*s,0,0),0.28*s,m,(0.5,0.05,0.6),12); t.rotation_euler=(0,0,0.4*math.sin(wag))
        e1=sph((0.32*s,0.15*s,0.08*s),0.06*s,simple("fisheye",(0.02,0.02,0.02),0.1,0.0),(1,1,1),8)
        e2=sph((0.32*s,-0.15*s,0.08*s),0.06*s,simple("fisheye",(0.02,0.02,0.02),0.1,0.0),(1,1,1),8)
        for o in (b,t,e1,e2): o.parent=E
    for k in range(7): fish((rr.uniform(-5,5)+2*T*(1 if k%2 else -1),rr.uniform(2,8),rr.uniform(1,4)),rr.uniform(0.7,1.2),0.0 if k%2 else math.pi,FS[k%3],T*20+k)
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
    if SC==10:
        lay=0.03+0.20*sm(T); bb=ground(30,nmat("saltbed",[(0.3,(0.70,0.70,0.68)),(0.7,(0.86,0.86,0.84))],scale=30.0,bump=0.4),0.06,1.0,(0,4,lay),5)
        bmS=bmesh.new(); r3=random.Random(13)
        for k in range(500):
            f=(r3.random()+T*0.7)%1.0; p=Vector((r3.uniform(-5,5),r3.uniform(0,9),lay+5.5*(1-f)))
            g=bmesh.ops.create_cube(bmS,size=r3.uniform(0.04,0.08))
            for v in g["verts"]: v.co+=p; v.co.rotate(Euler((0,0,0))) 
        from_bm(bmS,"saltsink",[NA],False)
    sun=light('SUN',(0,0,10),3.0,(0.85,0.95,1.0)); sun.data.angle=math.radians(4)
    if SC==10: C=(Vector((-5.5+1.5*T,-2.5,1.2+0.8*T)),Vector((0,4.0,0.6)),30)
    else: C=(Vector((-6+2*T,-3,2.0)),Vector((0,4.5,1.8)),30) if SC==8 else (Vector((2.2-1.2*T,-1.0,2.6)),Vector((0,1.52,1.5)),36); FST=5.0
    side_sun(sun,C[0],C[1],62)

# ============================ camera, render ============================
finish()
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
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
