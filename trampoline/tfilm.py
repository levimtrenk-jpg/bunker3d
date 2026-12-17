# Trampoline: "how you invented it" build video (line A, script v2 approved 17.12).
# Everything is a diorama on the channel's wooden table (pine-green studio); people are the humans library at 5x.
# SCN picks the shot, CT (0..1) its time.
#  1 hook: a toy circus ring, the boy stands at the barrier looking up           2 an acrobat drops from the trapeze into the safety net and is thrown back up
#  3 the net again from low, the acrobat bouncing higher, the boy in front        4 garage: canvas stretched over two wooden beams, the boy tests it
#  5 bedroom: the bed taken apart, canvas laced to its frame                       6 workshop: angle-iron frame, thick canvas, rubber straps cut from tyre tubes, the coach
#  7 it bounces: the boy jumps, one rubber strap snaps                             8 steel springs all round: close-up of a spring stretching as the bed dips
# 10 a pool with a diving board, the word trampolin over it                         11 reveal: a modern trampoline in a backyard, the boy bouncing high
# 12 a pilot in a helmet bouncing, a toy plane above                              13 a man and a kangaroo bouncing, the kangaroo kicks
# 14 three kids on one trampoline, two collide                                     15 the backyard trampoline, camera pulls back
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Euler, Quaternion, noise
here=os.path.dirname(os.path.abspath(__file__))
_h=open(os.path.join(here,'..','hummus','hfilm.py')).read()
_h=_h.replace("here=os.path.dirname(os.path.abspath(__file__))","here=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hummus')")
exec(_h[:_h.index("\nif SC==1:")])
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
for _n in ("gel_mat","cushion","smoke"):
    if _n not in globals(): exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0))
GLOSS_OK=GLOSS_OK+("water","chrome","pooltile")
T=CT; SC=SCN; C=None; FST=float(os.environ.get("FST","5.0"))
import sys; sys.path.insert(0,os.path.join(here,'..','humans')); import hload, hmotion
HL=os.path.join(here,'..','humans','lib'); MC=os.path.join(here,'..','humans','mocap')

# ============================ materials ============================
WOOD=nmat("woodbeam",[(0.3,(0.36,0.22,0.12)),(0.8,(0.52,0.34,0.18))],scale=6.0,rough=0.75,bump=0.6)
WOODL=nmat("woodlight",[(0.3,(0.58,0.42,0.26)),(0.8,(0.72,0.56,0.36))],scale=8.0,rough=0.7,bump=0.5)
CANV=nmat("canvas",[(0.3,(0.56,0.50,0.38)),(0.8,(0.68,0.62,0.48))],scale=60.0,rough=0.9,bump=0.7)
IRON=nmat("ironang",[(0.25,(0.08,0.07,0.07)),(0.6,(0.20,0.12,0.08)),(0.9,(0.24,0.23,0.22))],scale=9.0,rough=0.55,bump=0.6)
RUB=nmat("rubberm",[(0.3,(0.06,0.06,0.06)),(0.8,(0.13,0.12,0.11))],scale=30.0,rough=0.8,bump=0.5)
STEEL=simple("chromesp",(0.70,0.71,0.72),0.28,0.3,metal=1.0)
MAT=nmat("tmat",[(0.3,(0.04,0.04,0.05)),(0.8,(0.10,0.10,0.11))],scale=80.0,rough=0.85,bump=0.5)
PAD=nmat("tpad",[(0.3,(0.08,0.34,0.66)),(0.8,(0.14,0.44,0.80))],scale=20.0,rough=0.75,bump=0.3)
LEG=simple("tlegm",(0.20,0.22,0.24),0.4,0.3,metal=0.8)
NETM=simple("netm",(0.62,0.52,0.36),0.8,0.1)
RED=nmat("circred",[(0.3,(0.62,0.06,0.07)),(0.8,(0.78,0.12,0.12))],scale=14.0,rough=0.8,bump=0.3)
WHT=nmat("circwht",[(0.3,(0.84,0.80,0.70)),(0.8,(0.94,0.91,0.82))],scale=14.0,rough=0.8,bump=0.3)
SAWD=nmat("sawdust",[(0.3,(0.42,0.30,0.16)),(0.8,(0.56,0.42,0.24))],scale=40.0,rough=0.95,bump=0.9)
GRASS=nmat("grassm",[(0.3,(0.16,0.32,0.08)),(0.8,(0.28,0.46,0.14))],scale=50.0,rough=0.9,bump=1.0)
BLADE=simple("bladem",(0.20,0.42,0.10),0.8,0.1)
TILEP=nmat("pooltile",[(0.3,(0.56,0.66,0.70)),(0.8,(0.70,0.80,0.84))],scale=30.0,rough=0.5,bump=0.4)
WATER=simple("waterp",(0.20,0.62,0.74),0.12,0.4,emit=(0.10,0.40,0.50),es=0.35)
FUR=nmat("kangfur",[(0.3,(0.36,0.21,0.12)),(0.8,(0.50,0.32,0.19))],scale=60.0,rough=0.95,bump=1.0)
FURL=nmat("kangbelly",[(0.3,(0.70,0.56,0.40)),(0.8,(0.82,0.70,0.54))],scale=60.0,rough=0.95,bump=1.0)
BLK=simple("eyeblk",(0.02,0.02,0.02),0.3,0.4)
CONCR=nmat("concr",[(0.3,(0.30,0.28,0.26)),(0.8,(0.40,0.38,0.35))],scale=20.0,rough=0.9,bump=0.8)
PLASTER=nmat("wallpl",[(0.3,(0.46,0.52,0.58)),(0.8,(0.56,0.62,0.68))],scale=12.0,rough=0.9,bump=0.6)

# ============================ helpers ============================
def human(name,loc,yaw=0.0,s=5.0,bvh='82_08',a=30,b=None,suffix=None,frame=1,zoff=0.0,tilt=(0,0,0),air=None):
    """a humans-library character at 5x on the table; bvh window a..b (120 fps source), posed at output frame"""
    rig=hload.load_character(name,lib=HL,location=(0,0,0),yaw=0.0,scale=1.0,suffix=suffix)
    hmotion.apply_bvh(rig,os.path.join(MC,bvh+'.bvh'),frame_start=1,src_start=a,src_end=b or a+480,in_place=True)
    S.frame_set(int(frame))
    if air is not None:                                   # trampoline pose: arms swing up in the air, knees bend at landing
        import hacts; f=int(frame); w=max(0.0,min(1.0,air))
        for sd,sx in (('l',1),('r',-1)):
            eo,ho=hacts.aim_arm(rig,sd,(sx*0.36,-0.05+0.1*w,1.38+0.42*w),(sx*(0.46+0.1*w),-0.18,1.20+0.95*w),f-2,f-1,f+1,f+2,tag="air")
        kb=28*(1-w)+6
        for bn,ax,dg in (('thigh_l','x',-kb),('thigh_r','x',-kb),('calf_l','x',kb*1.8),('calf_r','x',kb*1.8)):
            hacts.add_rot(rig,bn,ax,dg,f-2,f-1,f+1,f+2,f-1,f+1)
        S.frame_set(f)
    PE=bpy.data.objects.new((suffix or name)+"root",None); link(PE); PE.location=(loc[0],loc[1],loc[2]+zoff); PE.scale=(s,s,s); PE.rotation_euler=(tilt[0],tilt[1],tilt[2]+math.radians(yaw))
    for o in list(rig.users_collection[0].objects):
        if o.parent is None: o.parent=PE
    return PE
def hop(t,period=0.8,h=1.0):
    """bounce height for time t (s): a parabola per period, 0 at landing"""
    u=(t/period)%1.0; return h*4*u*(1-u)
def bounce_frame(t,period=0.8):
    """frame in the 49_02 hop window matching the bounce phase (crouch at landing, stretch in the air)"""
    u=(t/period)%1.0; return 1+int(4+u*22)          # one 92-source-frame hop ~23 output frames
def netgrid(c,w,d,n,sag_at=None,sag=0.0,name="net",post=True):
    """a rope safety net: grid with a dip at sag_at, wireframe ropes; four posts with ropes to the corners"""
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=n,y_segments=int(n*d/w),size=0.5)
    for v in bm.verts:
        x=v.co.x*w; y=v.co.y*d*1.0; z=0.0
        if sag_at is not None:
            r=math.hypot(x-sag_at[0],y-sag_at[1]); z-=sag*math.exp(-(r*r)/(w*w*0.06))
        z-=0.6*(1-(2*x/w)**2)*(1-(2*y/d)**2)*0.6
        v.co=Vector((x+c[0],y+c[1],z+c[2]))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); link(o)
    md=o.modifiers.new("w",'WIREFRAME'); md.thickness=0.11; md.use_even_offset=True; o.data.materials.append(NETM)
    if post:
        for sx in (-1,1):
            for sy in (-1,1):
                p=Vector((c[0]+sx*w*0.58,c[1]+sy*d*0.58,0)); sweep([p,p+Vector((0,0,c[2]+1.5))],0.22,0,16,False,"npost",(WOODL,None))
                sweep([Vector((c[0]+sx*w*0.5,c[1]+sy*d*0.5,c[2])),p+Vector((0,0,c[2]+1.2))],0.05,0,8,False,"nrope",(NETM,None))
    return o
def coil(a,b,r,turns,wire,name="spring"):
    """a steel coil spring from a to b, with hooks at both ends"""
    a=Vector(a); b=Vector(b); ax=(b-a); L=ax.length; z=ax.normalized()
    xx=z.cross(Vector((0,0,1))) if abs(z.z)<0.9 else z.cross(Vector((1,0,0))); xx.normalize(); yy=z.cross(xx)
    pts=[a]; m=int(turns*14)
    for k in range(m+1):
        u=k/m; an=u*turns*2*math.pi; pts.append(a+z*(L*(0.12+0.76*u))+xx*(r*math.cos(an))+yy*(r*math.sin(an)))
    pts.append(b); sweep(pts,wire,0,8,False,name,(STEEL,None))
def tramp(c,R=8.0,dip=0.0,springs=True,pads=True,legs=True,frame_h=4.0,net=False):
    """a modern round trampoline: steel ring on legs, springs, black bed dipping by dip, blue pad over the springs"""
    zc=c[2]+frame_h
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=0.22,major_segments=96,minor_segments=12,location=(c[0],c[1],zc)); put(bpy.context.object,LEG)
    Rb=R*0.80
    bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,radius=Rb,segments=72)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=6,use_grid_fill=True)
    for v in bm.verts:
        r=math.hypot(v.co.x,v.co.y)/Rb; v.co.z=-dip*(1-min(1,r)**2)
    me=bpy.data.meshes.new("bed"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("bed",me); link(o); o.location=(c[0],c[1],zc-0.05)
    o.modifiers.new("sol",'SOLIDIFY').thickness=0.06; o.data.materials.append(MAT)
    if springs:
        for k in range(48):
            an=k*2*math.pi/48; coil((c[0]+Rb*math.cos(an),c[1]+Rb*math.sin(an),zc-0.05),(c[0]+(R-0.1)*math.cos(an),c[1]+(R-0.1)*math.sin(an),zc),0.10,9,0.03,"tspring")
    if pads:
        bpy.ops.mesh.primitive_torus_add(major_radius=(R+Rb)/2,minor_radius=(R-Rb)/2+0.15,major_segments=96,minor_segments=16,location=(c[0],c[1],zc+0.1)); p=bpy.context.object; p.scale=(1,1,0.28); put(p,PAD)
    if legs:
        for k in range(6):
            an=k*2*math.pi/6+0.3; p=Vector((c[0]+R*math.cos(an),c[1]+R*math.sin(an),zc))
            sweep(catmull([p,p+Vector((0.4*math.cos(an),0.4*math.sin(an),-frame_h*0.5)),Vector((p.x,p.y,c[2]+0.05))],6),0.18,0,12,False,"tleg",(LEG,None))
    return zc-dip
def grass_patch(c,w,d,seed=1,n=900):
    box("lawn",(c[0],c[1],c[2]+0.3),(w,d,0.6),GRASS,0.3)
    rd=random.Random(seed)
    for i in range(n):
        x=c[0]+rd.uniform(-w/2,w/2)*0.97; y=c[1]+rd.uniform(-d/2,d/2)*0.97; h=rd.uniform(0.25,0.6)
        sweep([Vector((x,y,c[2]+0.55)),Vector((x+rd.uniform(-0.12,0.12),y+rd.uniform(-0.12,0.12),c[2]+0.55+h))],0.025,0,4,False,"blade",(BLADE,None))
def fence(x0,x1,y,h=6.0):
    for k in range(int((x1-x0)/1.2)+1):
        x=x0+k*1.2; box("picket",(x,y,h/2),(1.0,0.18,h),WOODL,0.08)
    for z in (h*0.3,h*0.75): box("rail",((x0+x1)/2,y+0.18,z),(x1-x0,0.14,0.5),WOODL,0.05)
def text3d(body,c,size,mat,rot=(math.pi/2,0,0),font='rubik-la.ttf',ext=0.12):
    cu=bpy.data.curves.new("txt",'FONT'); cu.body=body; cu.font=bpy.data.fonts.load(os.path.join(here,'..','popcorn',font),check_existing=True)
    cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size; cu.extrude=ext; cu.bevel_depth=0.02
    t=bpy.data.objects.new("txt",cu); link(t); t.location=c; t.rotation_euler=rot; t.data.materials.append(mat); return t
def kangaroo(c,s=1.0,yaw=0.0,kick=0.0,zoff=0.0):
    """a toy kangaroo: small head with long snout and tall ears, short arms, big hind thighs, long feet, thick tail; kick swings the feet forward"""
    P=lambda x,y,z: Vector(c)+Matrix.Rotation(yaw,3,'Z')@Vector((x*s,y*s,z*s+zoff))
    k=kick
    blob(tuple(P(0,0.4,3.1)),(1.45*s,1.6*s,1.5*s),FUR,3,0.06,30)                  # hips
    blob(tuple(P(0,-0.25,4.9)),(1.0*s,1.0*s,1.35*s),FUR,4,0.05,28)               # chest
    blob(tuple(P(0,-0.75,4.6)),(0.7*s,0.45*s,1.1*s),FURL,5,0.04,24)              # pale belly
    blob(tuple(P(0,-0.55,6.55)),(0.48*s,0.55*s,0.5*s),FUR,6,0.04,24)             # neck
    blob(tuple(P(0,-0.85,7.25)),(0.55*s,0.62*s,0.55*s),FUR,7,0.04,24)            # head
    blob(tuple(P(0,-1.55,7.05)),(0.30*s,0.62*s,0.32*s),FUR,8,0.03,20)            # snout
    sph(tuple(P(0,-2.15,7.12)),0.16*s,BLK,(1.2,0.8,0.9),12)
    for sx in (-1,1):
        sph(tuple(P(sx*0.33,-1.28,7.48)),0.11*s,BLK,(1,1,1),12)
        blob(tuple(P(sx*0.34,-0.55,8.25)),(0.17*s,0.10*s,0.62*s),FUR,9+sx,0.03,16)
        sweep([P(sx*0.7,-0.85,5.6),P(sx*0.85,-1.35,4.9),P(sx*0.6,-1.55,4.5)],0.16*s,0,10,False,"karm",(FUR,None))
        blob(tuple(P(sx*1.05,0.2,2.6)),(0.62*s,1.35*s,1.1*s),FUR,11+sx,0.05,24)    # thigh
        knee=P(sx*1.0,-0.3-0.8*k,1.4+0.6*k); foot=P(sx*0.85,-1.3-2.2*k,0.35+1.9*k)
        sweep(catmull([P(sx*1.05,0.6,2.2),knee,foot],8),0.36*s,0,12,False,"kleg",(FUR,None))
        blob(tuple(foot+Vector((0,-0.9*s,-0.1*s))),(0.30*s,1.25*s,0.22*s),FUR,13+sx,0.03,16)
    sweep(catmull([P(0,1.5,2.6),P(0,2.8,1.3),P(0,4.4,0.35)],10),0.55*s,0,14,False,"ktail",(FUR,None),rfun=lambda j,k:max(0.25,1.0-0.075*j))

# ============================ the set ============================
exec(open(os.path.join(here,"..","common","stage.py")).read())
def stage_on():
    _l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
    build_stage(W,S,mat,put,light)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.35'))
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.name.split('.')[0] in ('Cylinder','Cone','Cube') and max(o.dimensions)<20:
            if abs(o.location.x)<24 and abs(o.location.y)<24: bpy.data.objects.remove(o)
stage_on(); counter_light()
rr=random.Random(SC*7+1); e=sm(T)

def crowd(rows=3,seed=2,a0=0.12,a1=0.88,r0=16.8):
    """toy spectators on benches behind the kerb: rounded bodies and heads in mixed colours, bobbing and clapping"""
    rd=random.Random(seed); cols=[(0.62,0.16,0.14),(0.16,0.32,0.56),(0.80,0.62,0.16),(0.20,0.46,0.26),(0.50,0.24,0.50),(0.70,0.40,0.20)]
    skins=[(0.86,0.64,0.50),(0.70,0.48,0.34),(0.50,0.33,0.22),(0.92,0.74,0.60)]
    for r in range(rows):
        R_=r0+r*1.9; z0=1.2+r*1.5
        sweep([Vector((R_*math.cos(math.pi*(a0-0.02+(a1-a0+0.04)*j/30)),4+R_*0.78*math.sin(math.pi*(a0-0.02+(a1-a0+0.04)*j/30)),z0-0.4)) for j in range(31)],0.45,0,10,False,"benchr",(WOOD,None))
        for k in range(26):
            an=math.pi*(a0+(a1-a0)*k/25)+rd.uniform(-0.03,0.03); x=R_*math.cos(an); y=4+R_*math.sin(an)*0.78
            if abs(x)<11 and y>8: continue
            bob=0.25*abs(math.sin(T*9+k*1.7+r))
            blob((x,y,z0+0.9+bob),(0.55,0.45,0.85),simple("crowd%d"%(k%6),cols[(k+r)%6],0.8,0.1),k,0.05,14)
            sph((x,y,z0+2.05+bob),0.42,simple("skin%d"%(k%4),skins[(k*3+r)%4],0.7,0.1),(1,1,1.05),14)
def circus_ring(net_sag=0.0,sag_at=(0,0),swing=None,full_roof=False):
    """a toy circus on the table: sawdust ring with a red-white kerb, striped tent wall and roof, trapeze rig, the net, bunting"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=15,depth=0.4,location=(0,4,0.2)); put(bpy.context.object,SAWD)
    for k in range(32):
        an=k*2*math.pi/32; box("kerb",(15.2*math.cos(an),4+15.2*math.sin(an),0.7),(3.0,0.9,1.4),RED if k%2 else WHT,0.2,rot=(0,0,an+math.pi/2))
    for k in range(18):
        an=math.pi*(0.05+0.9*k/17); box("tentw",(22*math.cos(an),4+22*math.sin(an)*0.9,9),(4.1,0.3,18),RED if k%2 else WHT,0.1,rot=(0,0,an+math.pi/2))
    bpy.ops.mesh.primitive_cone_add(vertices=96,radius1=23.0,radius2=0.02,depth=13.2,location=(0,6.5,24.4),end_fill_type='NOTHING')   # canvas just outside the ribs: no sky through the roof
    rc=bpy.context.object; rc.scale=(1,0.92,1); rc.name="roofcanvas"; put(rc,RED)
    import bmesh; bm=bmesh.new(); bm.from_mesh(rc.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y*0.92+6.5<(-99 if full_roof else 2.0)],context='VERTS'); bm.to_mesh(rc.data); bm.free()   # back half only, so front cameras see in
    for k in range(16):                                                   # roof panels sloping in toward the king pole
        an=math.pi*(0.02+0.96*k/15); p0=Vector((22*math.cos(an),4+19.8*math.sin(an),18)); p1=Vector((0,10,30))
        sweep([p0,p1],0.6,0,6,False,"roofrib",(RED if k%2 else WHT,None))
    for sx in (-1,1):
        sweep([Vector((sx*9,10,0.4)),Vector((sx*9,10,24))],0.3,0,16,False,"mast",(WOODL,None))
        sweep([Vector((sx*9,10,24)),Vector((0,10,27))],0.08,0,8,False,"guy",(NETM,None))
    for k in range(14):                                                    # bunting flags on a rope between the masts
        u=k/13; p=Vector((-9+18*u,9.8,23.2-2.0*4*u*(1-u))); bpy.ops.mesh.primitive_cone_add(vertices=3,radius1=0.55,depth=0.9,location=(p.x,p.y,p.z-0.5),rotation=(math.pi,0,0)); put(bpy.context.object,(RED,WHT,simple("bunty",(0.95,0.75,0.15),0.6,0.2))[k%3])
    sweep([Vector((-9,9.8,23.2))]+[Vector((-9+18*k/12,9.8,23.2-2.0*4*(k/12)*(1-k/12))) for k in range(1,12)]+[Vector((9,9.8,23.2))],0.04,0,6,False,"bunt",(NETM,None))
    a=swing or 0.0; top=Vector((0,10,27)); bar=top+Vector((0,-6*math.sin(a),-6*math.cos(a)))
    sweep([bar+Vector((-3,0,0)),bar+Vector((3,0,0))],0.12,0,12,False,"trapbar",(STEEL,None))
    for sx in (-1,1): sweep([bar+Vector((sx*3,0,0)),top+Vector((sx*3,0,0))],0.05,0,8,False,"traprope",(NETM,None))
    crowd()
    return netgrid((0,6,4.2),14,10,26,sag_at=sag_at,sag=net_sag),bar

if SC==1:      # hook: the boy walks to the ring barrier (wide), then a low close-up of his face looking up, a spotlight sweeping
    circus_ring(swing=0.5*math.sin(T*5))
    if T<0.5:
        human("boy",(2-2*e,-11.5,0.4),yaw=180,bvh='16_15',a=12,b=412,frame=1+int(T*50))
        C=(Vector((6-4*e,-31+4*e,7)),Vector((0,-6+6*e,7+3*e)),30); FST=5.0
    else:
        human("boy",(0,-11.5,0.4),yaw=180,frame=20)
        crowd(rows=3,seed=5,a0=1.12,a1=1.88,r0=21.5)
        for k in range(14): an=math.pi*(1.06+0.88*k/13); box("tentw2",(28*math.cos(an),4+28*math.sin(an)*0.95,9),(6.4,0.3,18),RED if k%2 else WHT,0.1,rot=(0,0,an+math.pi/2))
        C=(Vector((6.5-1.0*e,-8.0,5.2)),Vector((-0.5,-11.0,7.6)),42); FST=2.8
    _L=light('SPOT',(14*math.sin(T*2.5),-6,34),2600,(1.0,0.90,0.72),0.6); aim(_L,(0,6*math.cos(T*2),6)); _L.data.spot_size=0.7
elif SC in (2,3):  # 2: on the swinging trapeze (wide) - lets go and falls (low, looking up) - thrown back up by the net; 3: the boy watches, the acrobat bouncing higher
    t=T*(7.0 if SC==2 else 3.4)
    if SC==2 and T<0.30:
        sw=0.6*math.sin(t*3.2); net,bar=circus_ring(swing=sw)
        human("man",(bar.x,bar.y,bar.z-8.9),yaw=0,frame=20,suffix="acro",air=1.0,tilt=(sw,0,0))
        C=(Vector((12,-24,14)),Vector((0,8,18)),30); FST=6.0
    else:
        t0=(T-0.30)*7.0 if SC==2 else t+3
        if SC==2 and t0<1.2: zt=22-17.8*(t0/1.2)**2
        else: zt=4.2+hop(t0-(1.2 if SC==2 else 0),1.6,11 if SC==2 else 14)
        sag=max(0,1.8-(zt-4.2)*0.6) if zt<7 else 0.0
        net,bar=circus_ring(net_sag=sag,sag_at=(0,0),swing=0.3,full_roof=(SC==2 and T<0.62))
        human("man",(0,6,zt-sag+0.1),yaw=0,frame=20,suffix="acro",air=min(1,(zt-4.2)/6),tilt=(0.4*math.sin(t0*2),0,0))
        if SC==3: human("boy",(-3,-9,0.4),yaw=175,frame=10)
        if SC==2 and T<0.62: C=(Vector((5,-6,1.8)),Vector((1.0,8,11.5)),24); FST=6.0
        elif SC==2: C=(Vector((14-6*e,-22,9)),Vector((0,6,8)),30); FST=5.0
        else: C=(Vector((-1.5,-15,5.5)),Vector((0,6,6+10*e)),30); FST=4.0
    _L=light('SPOT',(0,-4,34),2600,(1.0,0.90,0.72),0.6); aim(_L,(0,6,8)); _L.data.spot_size=0.9
elif SC==4:    # garage: he drags the canvas over two beams (low, side), then tests it with hops (front)
    box("floorg",(0,0,0.15),(30,22,0.3),CONCR,0.1)
    for k in range(9): box("gboard",(-14+k*3.5,10,8),(3.4,0.4,16),WOOD,0.1)
    box("shelf",(-8,9.2,9),(8,1.4,0.4),WOOD,0.05)
    for k in range(5): sph((-11+k*1.5,9.2,9.8),0.5,simple("can%d"%k,(0.2+0.06*k,0.22,0.24),0.6,0.4,metal=0.6),(1,1,1.4),16)
    for k in range(6): sweep([Vector((-2+k*1.2,9.6,13)),Vector((-2+k*1.2,9.6,11))],0.06,0,6,False,"tool",(STEEL,None))
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8,minor_radius=0.6,location=(11,7,0.9)); put(bpy.context.object,RUB)
    box("bike",(11,7,2.8),(0.2,4.5,0.2),RED,0.05)
    for sy in (-1,1): box("beam",(0,sy*3.2,1.6),(13,1.1,1.1),WOOD,0.1)
    for sx in (-1,1):
        for sy in (-1,1): box("block",(sx*5.5,sy*3.2,0.7),(1.4,1.4,1.4),WOODL,0.1)
    if T<0.45:
        k_=sm(T/0.4); box("canvasbed",(-12+12*k_,0,2.1),(12,6.2,0.12),CANV,0.05)
        human("boy",(-8+12*k_ if k_<0.99 else 4.5,-4.2,0.3),yaw=-90,bvh='16_15',a=12,b=412,frame=1+int(T*40))
        C=(Vector((12,-14,4.5)),Vector((-1,0,2.8)),30); FST=4.0
    else:
        t=(T-0.45)*2.7*1.8; h=hop(t,0.9,1.6); dip=max(0,0.7-h*1.2)
        box("canvasbed",(0,0,2.1-dip*0.5),(12,6.2,0.12),CANV,0.05)
        human("boy",(0,0,2.15-dip*0.5),yaw=15,frame=20,zoff=h,air=h/1.6)
        C=(Vector((6-4*e,-19,6)),Vector((0,0,4.5)),32); FST=5.0
    aim(light('AREA',(-8,-10,16),1500,(1.0,0.88,0.70),6),(0,0,3))
elif SC==5:    # bedroom: the mattress slides off, pillows fly (wide), he jumps on the bare frame (close)
    box("floorb",(0,0,0.15),(30,22,0.3),WOODL,0.1); box("wallb",(0,10.5,9),(30,0.6,18),simple("wallblue",(0.20,0.30,0.42),0.85,0.1),0.1)
    box("poster",(-7,10.1,11),(4,0.1,5.5),simple("posterm",(0.80,0.30,0.18),0.8,0.1),0.05); box("window",(7,10.1,11),(6,0.1,5),simple("windowm",(0.55,0.75,0.95),0.2,0.3,emit=(0.5,0.7,0.95),es=0.8),0.05)
    box("rug",(0,-2,0.32),(14,9,0.06),nmat("rugm",[(0.3,(0.50,0.16,0.14)),(0.8,(0.66,0.30,0.20))],scale=12.0,rough=0.95,bump=0.6),0.03)
    for sy in (-1,1): box("bedrail",(0,sy*3.4,1.9),(12.6,0.6,0.9),WOOD,0.08)
    for sx in (-1,1): box("bedend",(sx*6.3,0,1.9),(0.6,7.4,0.9),WOOD,0.08)
    for sx in (-1,1):
        for sy in (-1,1): box("bedleg",(sx*6.2,sy*3.3,0.9),(0.7,0.7,1.8),WOOD,0.08)
    box("headb",(-6.8,0,4.0),(0.5,7.6,5.0),WOOD,0.2)
    MATT=nmat("mattm",[(0.3,(0.62,0.60,0.56)),(0.8,(0.74,0.72,0.68))],scale=30.0,rough=0.9,bump=0.4)
    if T<0.4:
        k_=sm(T/0.35); cushion((0+6*k_,0+9.2*k_,2.8+1.7*k_),(11.8,6.6-5.0*k_,1.4+6.1*k_),MATT)
        for i in range(2): cushion((-4.5+i*0+4*k_,-1.5+i*3+2*k_*i,3.8+5*math.sin(k_*math.pi)),(2.2,1.4,0.8),simple("pillow",(0.86,0.84,0.80),0.9,0.1))
        C=(Vector((-12+4*e,-19,10)),Vector((0,1,4)),30); FST=5.0
    else:
        cushion((5,9.2,4.5),(11,1.6,7.5),MATT)
        t=(T-0.4)*5.0; h=hop(t,0.9,1.3); dip=max(0,0.6-h)
        box("canvas2",(0,0,2.3-dip*0.4),(12,6.6,0.1),CANV,0.04)
        for k in range(16):
            x=-5.6+k*0.75
            for sy in (-1,1): sweep([Vector((x,sy*3.3,2.3)),Vector((x,sy*3.75,1.95)),Vector((x+0.3,sy*3.6,1.5))],0.05,0,6,False,"lace",(NETM,None))
        human("boy",(1,0,2.35-dip*0.4),yaw=15,frame=20,zoff=h,air=h/1.3)
        C=(Vector((4,-14,5)),Vector((1,0,5.5)),34); FST=4.0
    aim(light('AREA',(8,-10,15),1100,(1.0,0.90,0.74),6),(0,0,3))
elif SC in (6,7):  # workshop. 6: iron bars drop into a frame - canvas unrolls - straps hooked one by one (close), the coach helps; 7: he bounces, a strap snaps (close)
    box("floorw",(0,0,0.15),(34,24,0.3),CONCR,0.1)
    for k in range(10): box("wboard",(-16+k*3.5,11,8),(3.4,0.4,16),WOOD,0.1)
    box("bench",(-12,8,2.4),(8,3,0.4),WOOD,0.05); box("vice",(-13,8,3.1),(1.2,1.2,1.0),simple("vicem",(0.24,0.36,0.52),0.5,0.4,metal=0.6),0.1)
    for k in range(5): box("pipe",(-14+k*0.7,9.5,4.5),(0.3,0.3,6),IRON,0.05,rot=(0.2,0,0))
    W2,D2,H2=14.0,9.0,3.2
    drop=sm(T/0.25) if SC==6 else 1.0; zd=H2+9*(1-drop)
    for sy in (-1,1): box("ironx",(0,sy*D2/2,zd),(W2,0.5,0.5),IRON,0.04); box("ironxl",(0,sy*(D2/2+0.22),zd-0.25),(W2,0.08,0.5),IRON,0.02)
    for sx in (-1,1): box("irony",(sx*W2/2,0,H2),(0.5,D2,0.5),IRON,0.04)
    for sx in (-1,1):
        for sy in (-1,1): box("ironleg",(sx*W2/2,sy*D2/2,H2/2),(0.45,0.45,H2),IRON,0.03)
    t=T*(3.0 if SC==7 else 1.0); h=hop(t,1.0,2.5) if SC==7 else 0.0; dip=max(0,0.9-h*0.5) if SC==7 else 0.0
    bw,bd=W2-3.0,D2-3.0; zb=H2-0.1-dip
    unroll=sm((T-0.25)/0.25) if SC==6 else 1.0
    if unroll>0.01:
        box("canvas3",(-bw/2+bw*unroll/2,0,zb),(bw*unroll,bd,0.12),CANV,0.04)
        if unroll<0.99: sweep([Vector((-bw/2+bw*unroll,-bd/2,zb+0.45)),Vector((-bw/2+bw*unroll,bd/2,zb+0.45))],0.45,0,24,False,"roll",(CANV,None))
    nstrap=28 if SC==7 else int(28*sm((T-0.5)/0.45))
    snap=SC==7 and T>0.55; ns=0
    for side in range(4):
        for k in range(7):
            ns+=1
            if ns>nstrap: continue
            u=(k+0.5)/7
            if side<2: a=Vector((-bw/2+u*bw,(1 if side else -1)*bd/2,zb)); b=Vector((a.x,(1 if side else -1)*D2/2,H2+0.1))
            else: a=Vector(((1 if side==3 else -1)*bw/2,-bd/2+u*bd,zb)); b=Vector(((1 if side==3 else -1)*W2/2,a.y,H2+0.1))
            if snap and side==0 and k==3:
                wob=math.sin((T-0.55)*60)*math.exp(-(T-0.55)*8)
                sweep(catmull([b,b+Vector((0.4*wob,-0.6,-0.9)),b+Vector((0.3+0.6*wob,-0.4,-1.8))],6),0.12,0,8,False,"strapbroke",(RUB,None)); continue
            mid=(a+b)*0.5; d_=(b-a); ln=d_.length; ang=math.atan2(d_.y,d_.x); box("strap",(mid.x,mid.y,mid.z),(ln,0.55,0.07),RUB,0.02,rot=(0,-math.atan2(d_.z,math.hypot(d_.x,d_.y)),ang))
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=2.0,minor_radius=0.7,location=(11,6-k*0.2,0.9+k*1.4),rotation=(0,0,0.3*k)); put(bpy.context.object,RUB)
    if SC==6:
        human("man",(-9.5,3.5,0.3),yaw=-30,bvh='80_14',a=200,frame=1+int(T*80),suffix="coach")
        human("boy",(9.5,-5.5,0.3),yaw=40,frame=30)
        if T<0.25: C=(Vector((-14+4*e,-24,16)),Vector((0,0,4)),30)
        elif T<0.5: C=(Vector((-12,-12,9)),Vector((-1,0,3.0)),32)
        else: C=(Vector((-10.5,-9.5,6.5)),Vector((-5.2,-3.8,3.0)),40)
    else:
        human("boy",(0,0,zb+0.05),yaw=15,frame=20,zoff=h,air=min(1,h/2.5))
        if T<0.55: C=(Vector((6,-22+3*e,8)),Vector((0,-1,5)),30)
        else: C=(Vector((-1.5,-10.5,4.5)),Vector((-1.2,-4.2,3.0)),40)
    aim(light('AREA',(-9,-12,18),1500,(1.0,0.88,0.70),7),(0,0,3)); FST=5.5
elif SC==8:    # steel springs: a spring snaps on (close), the bed dips under his feet and the springs stretch, he shoots up (wide, from below)
    t=T*6.9; h=hop(t,1.2,5.0); dip=max(0,1.6-h*0.8)
    grass_patch((0,0,0.0),40,28,n=700)
    zs=tramp((0,0,0.4),R=8.0,dip=dip,pads=False)
    if T>=0.3: human("boy",(0,0,zs),yaw=10,frame=20,zoff=h,air=min(1,h/2.5))
    aim(light('AREA',(-8,-12,16),2600,(1.0,0.88,0.70),7),(5,-4,4))
    if T<0.3: C=(Vector((3.5-3*e,-12.5,10.5)),Vector((0,-6.6,4.2)),45); FST=3.5
    elif T<0.65: C=(Vector((5-3*e,-24,9)),Vector((0,0,7)),30); FST=6.0
    else: C=(Vector((-6,-10,2.0)),Vector((0,0,12+4*e)),24); FST=6.0
elif SC==10:   # a pool: the boy bounces on the diving board and dives, the word rises letter by letter
    box("poolrim",(0,2,0.8),(28,18,1.6),TILEP,0.2)
    rip=0.0
    box("water",(0,2,1.45),(25,15,0.3),WATER,0.05)
    box("poolbot",(0,2,0.9),(25,15,0.2),simple("poolblue",(0.30,0.62,0.72),0.5,0.2),0.05)
    box("deck",(0,-10,0.8),(28,6,1.6),WOOD,0.2)
    box("dbase",(-4,-10.5,2.4),(2.4,2.0,1.6),WHT,0.2)
    bend=0.4*math.sin(T*18)*(1-T)
    bpy.ops.mesh.primitive_cube_add(location=(-0.5,-6.5,3.4)); db=bpy.context.object; db.scale=(1.1,4.8,0.12); db.rotation_euler=(0.04+bend*0.05,0,0)
    put(db,nmat("boardm",[(0.3,(0.86,0.78,0.58)),(0.8,(0.95,0.90,0.74))],scale=18.0,rough=0.6,bump=0.4)); bevel(db,0.05)
    if T<0.6: human("boy",(-0.5,-4.5+3*sm((T-0.3)/0.3),3.5+hop(T*3.6,0.9,1.5)-3*sm((T-0.45)/0.15)),yaw=180,frame=20,air=0.7,tilt=(-1.2*sm((T-0.35)/0.25),0,0))
    else:
        for k in range(3):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.8+3.5*(T-0.6)+1.2*k,minor_radius=0.08,location=(-0.5,1.5,1.62)); put(bpy.context.object,simple("ripple",(0.85,0.95,1.0),0.2,0.4))
    word="trampolín"; nl=int(len(word)*sm((T-0.2)/0.6))+1
    text3d(word[:nl],(0,2,8+0.4*math.sin(T*3)),3.0,simple("txty",(1.0,0.78,0.18),0.5,0.2,emit=(1.0,0.7,0.15),es=0.6),rot=(math.pi/2,0,0))
    aim(light('AREA',(6,-14,18),2600,(1.0,0.92,0.78),8),(0,0,3))
    C=(Vector((3-3*e,-21,17-4*e)),Vector((0,-1,4.5)),30); FST=6.0
elif SC in (11,15):  # 11 reveal: the boy bounces and does a front flip (wide - low hero angle); 15: empty yard, ball, camera pulls back
    grass_patch((0,0,0.0),44,30,n=1400); fence(-21,21,14)
    for k in range(5):                                                         # a little garden: bushes and a tree by the fence
        blob((-18+k*9,11.5,1.6),(2.4,1.6,1.9),simple("bush%d"%k,(0.14+0.03*k,0.30,0.10),0.9,0.1),k,0.25,20)
    sweep([Vector((15,10,0)),Vector((15,10,9))],0.6,0,12,False,"trunk",(WOOD,None)); blob((15,10,12),(4.2,3.8,3.6),simple("crown",(0.16,0.36,0.12),0.9,0.1),9,0.3,28)
    t=T*(5.1 if SC==11 else 3.3); h=hop(t,1.7,7.0) if SC==11 else 0.0; dip=max(0,1.4-h*0.7) if SC==11 else 0.3
    zs=tramp((0,0,0.6),R=9.0,dip=dip)
    if SC==11:
        u=(t/1.7)%1.0; flip=2*math.pi*sm((u-0.15)/0.7) if int(t/1.7)==1 else 0.0
        human("boy",(0,0,zs),yaw=10,frame=20,zoff=h,air=min(1,h/3),tilt=(flip,0,0))
        if T<0.5: C=(Vector((14-6*e,-30,10)),Vector((0,0,9)),30); FST=7.0
        else: C=(Vector((-5,-17,6.5)),Vector((0,0,12)),24); FST=7.0
    else:
        bz=hop(t,1.1,4.0); sph((2,1,zs+0.9+bz),0.9,simple("ballr",(0.85,0.15,0.12),0.5,0.2),(1,1,1),24)
        C=(Vector((4,-26-22*e,12+16*e)),Vector((0,0,4)),32); FST=8.0+14*e
    aim(light('SUN',(0,0,30),2.2,(1.0,0.90,0.74)),(-8,-10,-20))
elif SC==12:   # a pilot bouncing and turning in the air, a toy plane loops above
    box("hangarfl",(0,0,0.15),(34,24,0.3),CONCR,0.1)
    for k in range(6): box("hangw",(-15+k*6,12,9),(5.8,0.4,18),simple("hangm",(0.42,0.46,0.42),0.7,0.3,metal=0.4),0.05)
    box("stripe",(0,11.7,4),(34,0.1,1.2),simple("yel",(0.9,0.7,0.1),0.6,0.1),0.0)
    t=T*2.5; h=hop(t,1.2,6.0); dip=max(0,1.4-h*0.7)
    zs=tramp((0,0,0.4),R=8.0,dip=dip,legs=True)
    PE=human("man",(0,0,zs),yaw=10+360*sm((T-0.3)/0.4),frame=20,zoff=h,air=min(1,h/2.5),suffix="pilot")
    an=T*4.0; px,py,pz=10*math.cos(an),4+6*math.sin(an),20+2*math.sin(an*2)
    q=Euler((0,-0.3,an+math.pi/2)).to_matrix()
    def PP(x,y,z): return tuple(Vector((px,py,pz))+q@Vector((x,y,z)))
    sweep([Vector(PP(-2.6,0,0)),Vector(PP(2.4,0,0))],0.55,0,24,False,"pfus",(RED,None)); sph(PP(2.5,0,0),0.55,RED,(0.6,1,1),20)
    box("pwing",PP(0.6,0,0.25),(1.6,8.0,0.16),WHT,0.08,rot=(0,-0.3,an+math.pi/2)); box("pwing2",PP(0.6,0,1.45),(1.4,7.0,0.14),WHT,0.08,rot=(0,-0.3,an+math.pi/2))
    box("ptail",PP(-2.4,0,0.7),(0.9,0.12,1.3),WHT,0.05,rot=(0,-0.3,an+math.pi/2))
    aim(light('AREA',(-8,-12,18),2600,(1.0,0.88,0.70),7),(0,0,6))
    C=(Vector((8-6*e,-26,10)),Vector((0,0,10)),30); FST=6.0
elif SC==13:   # the man and the kangaroo bouncing (wide), the kangaroo kicks and the man tumbles off the side (closer)
    grass_patch((0,0,0.0),40,28,n=900)
    for k in range(4): blob((-16+k*10,11,1.8),(2.8,1.8,2.2),simple("bushk%d"%k,(0.16,0.32,0.10),0.9,0.1),k+3,0.25,20)
    t=T*3.8; h=hop(t,1.2,4.0); dip=max(0,1.2-h*0.5)
    zs=tramp((0,0,0.6),R=10.0,dip=dip)
    kick=sm((T-0.55)/0.10)*(1-sm((T-0.85)/0.1)); fly=sm((T-0.6)/0.3)
    human("man",(-3-9*fly,0,zs+3*math.sin(fly*math.pi)),yaw=-20,frame=20,zoff=h*(1-fly),air=min(1,h/2.5),tilt=(0,-1.3*fly,0))
    kangaroo((3.6,0.5,zs),s=1.0,yaw=-0.5,kick=kick,zoff=hop(t+0.4,1.2,4.5))
    aim(light('SUN',(0,0,30),2.2,(1.0,0.90,0.74)),(-8,-10,-20))
    if T<0.55: C=(Vector((2+3*e,-28,9)),Vector((0.5,0,8)),30)
    else: C=(Vector((-2,-20,6)),Vector((-2,0,7)),30)
    FST=7.0
elif SC==14:   # three kids on one trampoline: they bounce (wide), two crash heads (close), one bounces off the edge (wide)
    grass_patch((0,0,0.0),44,30,n=1100); fence(-21,21,14)
    t=T*6.7; dip=1.2
    zs=tramp((0,0,0.6),R=10.0,dip=dip)
    meet=sm((T-0.30)/0.2); off=sm((T-0.6)/0.25)
    human("boy",(-3.2+1.4*meet-9*off,0,zs-2.0*off),yaw=-20,frame=20,zoff=hop(t,1.1,4.0)*(1-off),air=hop(t,1.1,1.0),tilt=(0,-0.9*off,0))
    human("girl",(3.2-1.4*meet,0.4,zs),yaw=30,frame=20,zoff=hop(t,1.1,4.0),air=hop(t,1.1,1.0),suffix="girl1")
    human("boy",(0,4,zs),yaw=5,frame=20,zoff=hop(t+0.5,1.1,3.0),air=hop(t+0.5,1.1,1.0),suffix="boy2")
    if 0.48<T<0.62:
        for k in range(6): an=k*1.05+T*8; sph((-0.4+1.2*math.cos(an),-0.3,zs+hop(t,1.1,4.0)+9.3+0.5*math.sin(an)),0.22,simple("star",(1.0,0.85,0.2),0.5,0.2,emit=(1.0,0.8,0.2),es=4.0),(1,1,1),8)
    aim(light('SUN',(0,0,30),2.2,(1.0,0.90,0.74)),(-8,-10,-20))
    if T<0.45 or T>0.65: C=(Vector((-6+8*e,-28,11)),Vector((0,1,7)),30); FST=7.0
    else: C=(Vector((0.5,-11,10)),Vector((0,0,10)),36); FST=4.0


# ============================ camera, render ============================
if os.environ.get('CHK'): exec(open(os.environ['CHK']).read())
finish()
if RIG: studio_rig(C[0],C[1],*RIG)
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.05; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.05"))
import time as _t; _T0=_t.time()
S.view_settings.exposure=float(os.environ.get("EXP","-0.6"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
