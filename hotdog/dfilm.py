# Hot dog: is it a sandwich? (line A, script v2 approved 17.12). Food dioramas on the channel table; SCN = shot 1..10, CT = 0..1.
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
GLOSS_OK=GLOSS_OK+("sausm","mustard","ketch","cupglass","tahini","brass","gold","flame")
T=CT; SC=SCN; C=None; FST=float(os.environ.get("FST","5.0"))
import sys; sys.path.insert(0,os.path.join(here,'..','humans')); import hload, hmotion
HL=os.path.join(here,'..','humans','lib'); MC=os.path.join(here,'..','humans','mocap')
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
def text3d(body,c,size,mat,rot=(math.pi/2,0,0),font='rubik-la.ttf',ext=0.12):
    cu=bpy.data.curves.new("txt",'FONT'); cu.body=body; cu.font=bpy.data.fonts.load(os.path.join(here,'..','popcorn',font),check_existing=True)
    cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size; cu.extrude=ext; cu.bevel_depth=0.02
    t=bpy.data.objects.new("txt",cu); link(t); t.location=c; t.rotation_euler=rot; t.data.materials.append(mat); return t
def back(t): t=max(0,min(1,t)); c=1.70158; return 1+(c+1)*(t-1)**3+c*(t-1)**2

# ============================ materials ============================
BUN=nmat("bunm",[(0.25,(0.40,0.19,0.06)),(0.6,(0.58,0.32,0.11)),(0.9,(0.70,0.44,0.18))],scale=18.0,rough=0.7,bump=0.6)
CRUMB=nmat("crumbm",[(0.3,(0.86,0.76,0.56)),(0.8,(0.94,0.86,0.68))],scale=70.0,rough=0.9,bump=1.0)
SAUS=nmat("sausm",[(0.3,(0.28,0.07,0.03)),(0.8,(0.44,0.13,0.05))],scale=25.0,rough=0.45,bump=0.4)
MUST=simple("mustardm",(0.92,0.70,0.05),0.4,0.3)
KETCH=simple("ketchm",(0.62,0.04,0.03),0.35,0.3)
LETT=nmat("lettm",[(0.3,(0.22,0.48,0.10)),(0.8,(0.46,0.70,0.22))],scale=20.0,rough=0.6,bump=0.8)
CHEESE=nmat("cheesem",[(0.3,(0.92,0.68,0.12)),(0.8,(0.98,0.80,0.25))],scale=20.0,rough=0.6,bump=0.3)
TOM=nmat("tomm",[(0.3,(0.62,0.06,0.04)),(0.8,(0.80,0.14,0.08))],scale=20.0,rough=0.5,bump=0.3)
HAM=nmat("hamm",[(0.3,(0.78,0.42,0.40)),(0.8,(0.88,0.56,0.52))],scale=30.0,rough=0.6,bump=0.5)
LAMB=nmat("lambm",[(0.3,(0.34,0.16,0.08)),(0.8,(0.50,0.26,0.14))],scale=30.0,rough=0.7,bump=0.8)
MATZ=nmat("matzm",[(0.15,(0.32,0.20,0.10)),(0.35,(0.74,0.60,0.40)),(0.9,(0.86,0.76,0.56))],scale=90.0,rough=0.9,bump=1.0)
PLATE=simple("platew",(0.62,0.60,0.56),0.35,0.3)
FELT=nmat("feltm",[(0.3,(0.06,0.24,0.12)),(0.8,(0.10,0.34,0.18))],scale=80.0,rough=0.95,bump=0.6)
CARD=simple("cardw",(0.90,0.88,0.82),0.6,0.2)
WAX=nmat("waxm",[(0.3,(0.86,0.80,0.66)),(0.8,(0.94,0.90,0.78))],scale=20.0,rough=0.6,bump=0.3)
FLAME=simple("flamem",(1.0,0.7,0.3),0.5,0.1,emit=(1.0,0.56,0.18),es=30.0)
BRASS=simple("brassm",(0.62,0.46,0.20),0.35,0.4,metal=1.0)
PAPER=nmat("paperm",[(0.3,(0.78,0.74,0.64)),(0.8,(0.88,0.85,0.76))],scale=40.0,rough=0.85,bump=0.2)
COVERB=nmat("coverb",[(0.3,(0.28,0.06,0.06)),(0.8,(0.42,0.10,0.08))],scale=20.0,rough=0.6,bump=0.4)
INK=simple("inkm",(0.06,0.06,0.07),0.6,0.1)
GOLD=simple("goldt",(0.80,0.60,0.20),0.3,0.4,metal=1.0)
WOODD=nmat("wooddk",[(0.3,(0.20,0.10,0.05)),(0.8,(0.34,0.18,0.09))],scale=6.0,rough=0.6,bump=0.6)
FALM=nmat("falm",[(0.2,(0.20,0.11,0.04)),(0.6,(0.40,0.24,0.08)),(0.9,(0.50,0.34,0.12))],scale=40.0,rough=0.85,bump=1.4)
PITA=nmat("pitam",[(0.25,(0.62,0.46,0.26)),(0.7,(0.84,0.70,0.48)),(0.95,(0.90,0.80,0.60))],scale=14.0,rough=0.85,bump=0.6)
TAHINI=simple("tahinim",(0.86,0.78,0.62),0.4,0.3)
CUCU=nmat("cucum",[(0.3,(0.16,0.36,0.08)),(0.8,(0.56,0.74,0.36))],scale=20.0,rough=0.5,bump=0.3)
GREENM=simple("okgreen",(0.10,0.62,0.22),0.5,0.2,emit=(0.05,0.5,0.15),es=0.6)
REDM=simple("noredm",(0.80,0.06,0.05),0.5,0.2,emit=(0.7,0.03,0.02),es=0.6)
BREAD=nmat("breadm",[(0.3,(0.48,0.26,0.10)),(0.8,(0.64,0.40,0.18))],scale=20.0,rough=0.8,bump=0.6)

# ============================ props ============================
def plate(c,r=6.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=0.35,location=(c[0],c[1],c[2]+0.18)); put(bpy.context.object,PLATE); bevel(bpy.context.object,0.12)
    bpy.ops.mesh.primitive_torus_add(major_radius=r*0.92,minor_radius=0.22,location=(c[0],c[1],c[2]+0.36)); put(bpy.context.object,PLATE)
    return c[2]+0.36
def hotdog(c,yaw=0.0,openk=0.25,saus=1.0,mustard=True,s=1.0,mfrac=1.0):
    """a hot dog: split roll hinged at the bottom (openk opens it), sausage dropping in (saus 0 above .. 1 seated), mustard zigzag"""
    M=Matrix.Rotation(yaw,3,'Z'); P=lambda x,y,z: Vector(c)+M@Vector((x*s,y*s,z*s))
    L=9.0
    for sg in (-1,1):
        rx=sg*(0.22+0.55*openk)
        o=blob((0,0,0),(L/2*s,0.92*s,0.95*s),BUN,4+sg,0.04,40); o.location=P(0,sg*(0.80+0.45*openk),0.95); o.rotation_euler=(rx,0,yaw)
        i_=blob((0,0,0),(L/2*0.93*s,0.22*s,0.62*s),CRUMB,8+sg,0.06,32); i_.location=P(0,sg*(0.30+0.50*openk),1.30); i_.rotation_euler=(rx,0,yaw)
    blob(tuple(P(0,0,0.35)),(L/2*0.96*s,0.75*s,0.32*s),BUN,12,0.03,32)            # the hinge: still joined at the bottom
    zs=1.25+6.0*(1-saus)**2
    sweep([P(-L/2-0.3,0,zs),P(0,0,zs+0.08),P(L/2+0.3,0,zs)],0.55*s,0,24,False,"sausage",(SAUS,None),rfun=lambda j,k:1.0 if 0<j<k-1 else 0.55)
    if mustard and saus>0.99:
        pts=[P(-L/2+0.4+k*0.5,(0.32 if k%2 else -0.32),zs+0.56) for k in range(max(2,int(17*mfrac)))]
        sweep(catmull(pts,4),0.11*s,0,8,False,"mustard",(MUST,None))
def sandwich(c,yaw=0.0,top=1.0,s=1.0,filling=True):
    """a classic sandwich: two square slices with lettuce, cheese, tomato and ham between; top 0 lifted .. 1 down"""
    M=Matrix.Rotation(yaw,3,'Z'); P=lambda x,y,z: Vector(c)+M@Vector((x*s,y*s,z*s))
    def slice_(z):
        o=box("crust",tuple(P(0,0,z)),(5.0*s,5.0*s,0.7*s),BREAD,0.35*s,rot=(0,0,yaw))
        box("crumb",tuple(P(0,0,z)),(4.7*s,4.7*s,0.74*s),CRUMB,0.3*s,rot=(0,0,yaw))
    slice_(0.35)
    zz=0.8
    if filling:
        for k in range(4): blob(tuple(P(-1.2+k*0.8,0.4*math.sin(k),zz)),(1.6*s,1.4*s,0.12*s),LETT,20+k,0.25,24)
        box("cheese",tuple(P(0.2,-0.2,zz+0.2)),(4.6*s,4.6*s,0.12*s),CHEESE,0.02,rot=(0,0,yaw+0.3))
        for k in range(3): blob(tuple(P(-1.1+k*1.1,0.3,zz+0.4)),(1.5*s,1.4*s,0.14*s),HAM,30+k,0.15,24)
        for k in range(3):
            bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.9*s,depth=0.18*s,location=tuple(P(-1.4+k*1.4,-1.0,zz+0.6))); put(bpy.context.object,TOM)
        zz+=0.9
    slice_(zz+0.35+5.0*(1-top)**2)
def card(c,rz,face=True,suit=0):
    """a playing card: white face with a big suit symbol and a corner rank (DejaVu font has the suit glyphs)"""
    box("card",c,(1.3,1.9,0.03),CARD,0.08,rot=(0,0,rz))
    if face:
        m=REDM if suit%2 else INK; q=Matrix.Rotation(rz,3,'Z'); sy="♠♥♣♦"[suit%4]; rk="AKQJ1098"[suit%8]
        DJ='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
        for txt,dxy,sz in ((sy,(0,0),0.95),(rk,(-0.38,0.62),0.42),(rk,(0.38,-0.62),0.42)):
            cu=bpy.data.curves.new("cardt",'FONT'); cu.body=txt; cu.font=bpy.data.fonts.load(DJ,check_existing=True); cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=sz; cu.extrude=0.005
            t=bpy.data.objects.new("cardt",cu); link(t); t.location=Vector(c)+q@Vector((dxy[0],dxy[1],0.025)); t.rotation_euler=(0,0,rz); t.data.materials.append(m)
def candle(c,h=5.0,t=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=1.0,depth=0.4,location=(c[0],c[1],c[2]+0.2)); put(bpy.context.object,BRASS)
    sweep([Vector((c[0],c[1],c[2]+0.4)),Vector((c[0],c[1],c[2]+1.6))],0.18,0,12,False,"cstem",(BRASS,None))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.35,depth=h,location=(c[0],c[1],c[2]+1.6+h/2)); put(bpy.context.object,WAX)
    f=blob((c[0]+0.05*math.sin(t*20),c[1],c[2]+1.6+h+0.45),(0.16,0.16,0.42),FLAME,3,0.05,16)
    L_=light('POINT',(c[0],c[1],c[2]+1.6+h+0.6),180,(1.0,0.62,0.30),0.3)
def matzah(c,w=4.6,d=4.6,rz=0.0,rx=0.0):
    o=box("matzah",c,(w,d,0.22),MATZ,0.08,rot=(rx,0,rz))
    q=Euler((rx,0,rz)).to_matrix()
    for k in range(7):
        y=-d/2+0.4+k*(d-0.8)/6
        for j in range(9): sph(tuple(Vector(c)+q@Vector((-w/2+0.35+j*(w-0.7)/8,y,0.11))),0.06,simple("burnt",(0.18,0.10,0.05),0.9,0.1),(1,1,0.4),6)
def check3d(c,s=1.0,mat=None):
    sweep([Vector((c[0]-1.6*s,c[1],c[2]+0.2*s)),Vector((c[0]-0.4*s,c[1],c[2]-1.1*s)),Vector((c[0]+2.0*s,c[1],c[2]+1.8*s))],0.38*s,0,12,False,"check",(mat or GREENM,None))
def x3d(c,s=1.0):
    for a in (1,-1): sweep([Vector((c[0]-1.6*s,c[1],c[2]+a*1.6*s)),Vector((c[0]+1.6*s,c[1],c[2]-a*1.6*s))],0.38*s,0,12,False,"xmark",(REDM,None))
def pita_falafel(c,yaw=0.0,s=1.0):
    """a pita pocket standing up, falafel balls, salad and tahini peeking out of the top"""
    M=Matrix.Rotation(yaw,3,'Z'); P=lambda x,y,z: Vector(c)+M@Vector((x*s,y*s,z*s))
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=1.0)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>0.02],context='VERTS')
    for v in bm.verts: v.co=Vector((v.co.x*3.4*s,v.co.y*0.9*s,v.co.z*3.0*s))
    me=bpy.data.meshes.new("pita"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("pita",me); link(o); o.data.materials.append(PITA)
    o.location=P(0,0,3.2); o.rotation_euler=(0,0,yaw); o.modifiers.new("sol",'SOLIDIFY').thickness=0.25*s; o.modifiers.new("sub",'SUBSURF').levels=1
    blob(tuple(P(0,0,3.15)),(3.1*s,0.7*s,0.3*s),CRUMB,42,0.05,24)
    rd=random.Random(3)
    for k in range(5): blob(tuple(P(-1.8+k*0.9,rd.uniform(-0.3,0.3),3.6+rd.uniform(-0.1,0.3))),(0.62*s,0.62*s,0.58*s),FALM,50+k,0.18,24)
    for k in range(4): blob(tuple(P(-1.6+k*1.1,0.5,3.8)),(0.7*s,0.35*s,0.12*s),LETT,60+k,0.3,16)
    for k in range(3):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.42*s,depth=0.14*s,location=tuple(P(-1.0+k*1.0,-0.5,4.1)),rotation=(1.2,0,yaw)); put(bpy.context.object,CUCU)
    sweep(catmull([P(-1.8+k*0.45,0.35*math.sin(k*1.7),4.3+0.15*math.sin(k)) for k in range(9)],4),0.13*s,0,8,False,"tahini",(TAHINI,None))
def receipt(c,lines,length=10.0,t=1.0):
    """a paper receipt coming out of a small register, printed lines (Latin)"""
    box("register",(c[0],c[1]+1.6,c[2]+1.6),(6.5,4.0,3.2),simple("regm",(0.20,0.22,0.24),0.5,0.3),0.4)
    box("regslot",(c[0],c[1]-0.42,c[2]+2.5),(5.0,0.3,0.3),INK,0.05)
    L=length*t
    bm=bmesh.new(); n=40
    for i in range(n+1):
        u=i/n; z=c[2]+2.5-u*min(L,2.5); y=c[1]-0.5-max(0,u*L-2.5)*1.0
        bm.verts.new((c[0]-2.0,y,z if u*L<2.5 else c[2]+0.05)); bm.verts.new((c[0]+2.0,y,z if u*L<2.5 else c[2]+0.05))
    bm.verts.ensure_lookup_table()
    for i in range(n): bm.faces.new((bm.verts[2*i],bm.verts[2*i+1],bm.verts[2*i+3],bm.verts[2*i+2]))
    me=bpy.data.meshes.new("receipt"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("receipt",me); link(o); o.data.materials.append(PAPER)
    o.modifiers.new("s",'SOLIDIFY').thickness=0.04
    yend=c[1]-0.5-max(0,L-2.5)
    for k,(txt,col) in enumerate(lines):
        y=c[1]-1.3-k*0.95
        if y<yend+0.4: continue
        text3d(txt,(c[0],y,c[2]+0.11),0.52,col,rot=(0,0,0),ext=0.01)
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
def _spr(x):
    """spring 0 -> 1 with a little overshoot (x ~ seconds-ish units)"""
    return 0.0 if x<=0 else 1-math.exp(-5*x)*math.cos(10*x)
def bottle(c,col,tilt=0.0,squeeze=0.0,yaw=0.0):
    """a squeeze bottle of mustard or ketchup, tipped by tilt (rad) around its nozzle side"""
    q=Euler((0,tilt,yaw)).to_matrix(); P=lambda x,y,z: tuple(Vector(c)+q@Vector((x,y,z)))
    o=blob(P(0,0,0),(1.0*(1+0.15*squeeze),1.0,2.6),simple("bot%d"%int(col[0]*9),col,0.35,0.4),5,0.02,28); o.rotation_euler=(0,tilt,yaw)
    sweep([Vector(P(0,0,2.5)),Vector(P(0,0,3.6))],0.38,0,16,False,"botcap",(simple("botcap",(0.9,0.9,0.88),0.4,0.3),None),rfun=lambda j,k:1.0-0.5*j/max(1,k-1))
def napkin(c,rz=0.0): box("napkin",c,(4.0,4.0,0.12),nmat("napm",[(0.3,(0.70,0.18,0.16)),(0.8,(0.84,0.30,0.24))],scale=6.0,rough=0.95,bump=0.5),0.05,rot=(0,0,rz))
def fork(c,rz=0.0):
    q=Matrix.Rotation(rz,3,'Z'); P=lambda x,y: Vector(c)+q@Vector((x,y,0.08))
    sweep([P(0,-3.5),P(0,1.0)],0.12,0,8,False,"forkh",(STEEL2,None))
    for k in range(4): sweep([P(-0.36+k*0.24,1.0),P(-0.36+k*0.24,2.4)],0.05,0,6,False,"tine",(STEEL2,None))
STEEL2=simple("chromefk",(0.72,0.72,0.74),0.3,0.4,metal=1.0)
CLOTH=nmat("clothm",[(0.3,(0.30,0.42,0.56)),(0.8,(0.40,0.52,0.66))],scale=14.0,rough=0.95,bump=0.5)

if SC==1:            # the sausage drops into the roll (close), then mustard squeezes on in a zigzag (orbit)
    napkin((-9,-3,0.06),0.3); fork((9.5,-2,0.0),-0.2)
    zp=plate((0,0,0.0),7.5)
    if T<0.45:
        u=T/0.45; dropk=_spr(u*1.2)
        hotdog((0,0,zp),yaw=0.15,saus=dropk,mustard=False,openk=0.45-0.2*dropk)
        C=(Vector((7,-8,6)),Vector((0,0,1.6)),42); FST=3.0
    else:
        u=(T-0.45)/0.55
        hotdog((0,0,zp),yaw=0.15,mfrac=u)
        x_=-4.5+9*u; bottle((x_*math.cos(0.15),x_*math.sin(0.15),zp+6.5),(0.92,0.68,0.06),tilt=2.6,squeeze=0.5+0.5*math.sin(T*30))
        C=(Vector((11*math.sin(0.7-1.1*e),-11*math.cos(0.7-1.1*e),11.0-1.5*e)),Vector((0,0,1.6)),40); FST=3.5
    aim(light('AREA',(-8,-10,14),1400,(1.0,0.88,0.72),6),(0,0,1))
elif SC==2:          # the sandwich stacks itself slice by slice next to the hot dog, the camera slides from one to the other
    box("cloth",(0,0,0.04),(40,30,0.08),CLOTH,0.02)
    zp=plate((0,0,0.0),11)
    hotdog((-4.5,0,zp),yaw=0.25); sandwich((5.0,0,zp),yaw=-0.3,top=_spr(T*1.6))
    bottle((-1,7,0.0+2.6),(0.62,0.04,0.03)); bottle((1.6,7.5,2.6),(0.92,0.68,0.06))
    C=(Vector((-6+12*e,-18,11)),Vector((-3+6*e,0,1.4)),36); FST=4.0
    aim(light('AREA',(-8,-10,14),1400,(1.0,0.88,0.72),6),(0,0,1))
elif SC==3:          # the Earl's card table: candles (wide) - a hand of cards fans out (close) - meat and bread stack into a sandwich (close) - the Earl behind it
    box("ctab",(0,0,2.2),(26,16,4.4),WOODD,0.3); box("felt",(0,0,4.45),(24,14,0.12),FELT,0.1)
    for sx in (-1,1):
        for sy in (-1,1): sweep([Vector((sx*12,sy*7,0)),Vector((sx*12,sy*7,4.3))],0.5,0,12,False,"tleg",(WOODD,None))
    zt=4.52; rd=random.Random(4)
    fan=_spr((T-0.25)*3) if T>0.25 else 0.0
    for k in range(7):
        an=(-0.6+1.2*k/6)*fan; card((-6+2.0*math.sin(an),-2.5+2.0*(1-math.cos(an)),zt+0.02+k*0.01),an,True,k)
    for k in range(9): bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.6,depth=0.15,location=(-9+rd.uniform(-1,1),3+rd.uniform(-1,1),zt+0.08+0.16*(k%4))); put(bpy.context.object,GOLD)
    candle((-10,5,zt),t=T); candle((10,5,zt),t=T+0.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.9,depth=2.2,location=(8.5,-4,zt+1.1)); put(bpy.context.object,simple("cupglass",(0.55,0.10,0.12),0.1,0.4,trans=0.6,ior=1.4))
    zp=plate((4,-1,zt),4.5)
    st=_spr((T-0.5)*2.5) if T>0.5 else 0.0
    sandwich((4,-1,zp),yaw=0.2,top=st,s=0.8,filling=False)
    for k in range(3): blob((4-0.9+k*0.9,-1,zp+0.85+3*(1-_spr((T-0.4-0.05*k)*3)) if T>0.4 else zp+3.85),(1.3,1.6,0.16),HAM,70+k,0.15,24)
    human("man",(-3.5,9.0,0.0),yaw=10,frame=20,suffix="earl")
    aim(light('AREA',(6,-12,16),900,(1.0,0.84,0.62),6),(0,0,2)); counter_light(0.6,0.8,0.3)
    if T<0.25: C=(Vector((9-6*e,-21,14)),Vector((0,3,7.0)),32); FST=6.0
    elif T<0.5: C=(Vector((-6,-11,9)),Vector((-6,-2,4.6)),40); FST=3.0
    elif T<0.8: C=(Vector((7,-8,8)),Vector((4,-1,5.5)),40); FST=3.0
    else: C=(Vector((5,-15,10)),Vector((2,3,8.0)),34); FST=5.0
elif SC==4:          # the Seder table: plate, wine, candles, the Haggadah (wide) - matzah, bitter lettuce and lamb wrap together (close)
    box("cloth",(0,0,0.04),(40,30,0.08),simple("whitecl",(0.80,0.79,0.76),0.95,0.1),0.02)
    zp=plate((0,0,0.0),10.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1.3,depth=3.2,location=(-8,7,1.7)); put(bpy.context.object,simple("cupglass",(0.55,0.08,0.12),0.1,0.4,trans=0.6,ior=1.4))
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1.15,depth=2.4,location=(-8,7,1.4)); put(bpy.context.object,simple("wine",(0.30,0.02,0.05),0.2,0.4))
    candle((-11,-6,0.08),t=T); candle((11,7,0.08),t=T+0.3)
    box("hagg",(9,-6,0.5),(5,6.5,0.9),COVERB,0.1,rot=(0,0,-0.3)); text3d("HAGGADAH",(9,-6,0.98),0.55,GOLD,rot=(0,0,-0.3),ext=0.02)
    for k in range(3): matzah((-6.5,-4+k*0.05,0.8+k*0.25),3.8,3.8,0.3+0.1*k)
    k1=_spr((T-0.2)*3) if T>0.2 else 0.0; k2=_spr((T-0.4)*3) if T>0.4 else 0.0; k3=_spr((T-0.6)*3) if T>0.6 else 0.0
    matzah((1.5,0,zp+0.12),4.4,4.4,0.1)
    for k in range(3): blob((1.0+k*0.6,0.2*k,zp+0.45+5*(1-k1)),(1.5,1.2,0.14),LETT,80+k,0.3,24)
    for k in range(2): blob((1.4+k*0.8,-0.3,zp+0.72+5*(1-k2)),(1.2,1.0,0.22),LAMB,90+k,0.2,24)
    matzah((1.5,0,zp+1.1+5.5*(1-k3)),4.4,4.4,0.15,rx=0.4*(1-k3))
    for k in range(4): blob((6.5+0.3*k,4+0.4*k,zp+0.3),(1.4,0.9,0.14),LETT,95+k,0.3,20)
    aim(light('AREA',(-8,-12,15),1300,(1.0,0.88,0.70),6),(0,0,1))
    if T<0.22: C=(Vector((12-6*e,-22,16)),Vector((0,0,1.6)),32); FST=6.0
    else: C=(Vector((7-4*e,-9,7)),Vector((1.4,0,1.6)),40); FST=3.0
elif SC==5:          # the dictionary: the cover swings open (wide), the word rises from the page (close), the two kinds of sandwich float up spinning
    box("bookbase",(0,0,0.9),(18,12,1.8),PAPER,0.3); box("bookcov",(0,0,0.12),(18.6,12.6,0.24),COVERB,0.2)
    op=_spr(T*3)
    piv=Vector((0,0,1.9)); bpy.ops.mesh.primitive_cube_add(location=(0,0,0)); cv=bpy.context.object; cv.scale=(4.6,6.3,0.12)
    put(cv,COVERB); cv.location=piv+Vector((-4.6*math.cos(math.pi*(1-op)),0,4.6*math.sin(math.pi*(1-op)))); cv.rotation_euler=(0,-math.pi*(1-op),0)
    for sg in (-1,1): box("bpage",(sg*4.4,0,1.86),(8.6,11.4,0.1),PAPER,0.05,rot=(0,sg*-0.04,0))
    rise=_spr((T-0.3)*3) if T>0.3 else 0.0
    text3d("sandwich",(-4.4,3.9,1.98+2.0*rise),1.6,INK,rot=(0.9*rise,0,0),ext=0.08)
    for k in range(9):
        for sg in (-1,1): box("pline",(sg*4.4,2.0-k*0.9,1.93),(7.0,0.18,0.02),simple("plinem",(0.30,0.30,0.32),0.8,0.1),0.0)
    up=_spr((T-0.55)*2.5) if T>0.55 else 0.0
    if up>0.02: sandwich((-5,-3,2.0+5*up),yaw=0.3+3*T,s=0.7*up); hotdog((5,-3,2.0+5*up),yaw=-0.3-3*T,openk=0.4,s=0.75*up)
    aim(light('AREA',(6,-12,16),1300,(1.0,0.88,0.72),6),(0,0,2))
    if T<0.3: C=(Vector((3,-28,24)),Vector((0,-1,3.0)),32); FST=7.0
    elif T<0.55: C=(Vector((-4.4,-6,9)),Vector((-4.4,3.0,3.5)),36); FST=3.0
    else: C=(Vector((0,-22,14)),Vector((0,-2,5.5)),32); FST=6.0
elif SC==6:          # the roll opens like a book, still joined on one side (close on the hinge), the sausage drops in, a green tick bounces in
    zp=plate((0,0,0.0),8.0); napkin((-8,4,0.06),0.5)
    op=sm(T/0.35)*(1-sm((T-0.55)/0.25))
    hotdog((0,0,zp),yaw=0.0,openk=0.25+0.9*op,saus=_spr((T-0.6)*3) if T>0.6 else 0.0)
    if T>0.8: check3d((0,0,8.0),1.1*_spr((T-0.8)*4))
    aim(light('AREA',(-8,-12,14),1300,(1.0,0.88,0.72),6),(0,0,1))
    if T<0.5: C=(Vector((9.5,-2.5,3.0)),Vector((0,0,1.2)),45); FST=2.6
    else: C=(Vector((6.0,-10,10+2*e)),Vector((0,0,1.4+3.5*e)),40); FST=4.0
elif SC==7:          # the hot dog council: the gavel slams twice, the hot dog jumps on its plate, a red X stamps down
    box("bench",(0,6,3.0),(20,5,6.0),WOODD,0.3); box("benchtop",(0,6,6.1),(21,5.6,0.3),WOOD,0.1)
    for k in range(5): box("panel",(-8+k*4,3.45,3.0),(3.4,0.12,4.8),WOOD,0.2)
    box("plaque",(0,3.3,5.0),(9,0.2,1.6),GOLD,0.1)
    text3d("HOT DOG COUNCIL",(0,3.15,5.0),0.75,INK,ext=0.02)
    for sx in (-1,1): sweep([Vector((sx*12,8,0)),Vector((sx*12,8,14))],0.12,0,8,False,"flagp",(BRASS,None)); box("flag",(sx*12+sx*1.4,8,12.5),(2.6,0.06,1.8),(RED if False else simple("flagb",(0.10,0.22,0.52),0.8,0.1)),0.02)
    hits=[0.18,0.42]; g=0.0; jump=0.0
    for hk in hits:
        if T>hk-0.12: g=max(g,sm((T-(hk-0.12))/0.12)*(1-sm((T-hk-0.05)/0.10)))
        if T>hk: jump=max(jump,2.0*math.exp(-(T-hk)*12)*abs(math.sin((T-hk)*30)))
    zp=plate((0,-3,0.0),6.0); hotdog((0,-3,zp+jump),yaw=0.1)
    a_=1.1-1.1*g
    piv=Vector((5.5,6,6.3)); head=piv+Vector((-4.5*math.cos(a_),0,4.5*math.sin(a_)))
    sweep([piv,head],0.22,0,12,False,"gavelh",(WOOD,None))
    sweep([head+Vector((0,-1.2,0)),head+Vector((0,1.2,0))],0.75,0,24,False,"gavel",(WOODD,None))
    if T>0.55: x3d((0,-3,8.0+6*(1-_spr((T-0.55)*4))),1.0)
    aim(light('AREA',(-8,-14,16),1400,(1.0,0.88,0.72),6),(0,2,3))
    if T<0.5: C=(Vector((5-6*e,-20,9)),Vector((0,1,4.5)),32); FST=4.5
    else: C=(Vector((3,-14,7)),Vector((0,-2,4.0)),36); FST=4.0
elif SC==8:          # New York's tax: the register prints (close on the slot), the receipt rolls out to "= SANDWICH" (top), the city lights blink behind
    for k in range(9):
        h=6+((k*37)%9)*1.6; box("tower",(-14+k*3.5,14,h/2),(3.0,3.0,h),simple("towm%d"%k,(0.26+0.03*(k%3),0.28,0.32),0.7,0.2),0.1)
        for j in range(int(h/1.2)):
            on=((k*7+j*3+int(T*12))%5)!=0
            box("win",(-14+k*3.5,12.45,0.8+j*1.2),(2.2,0.05,0.5),simple("winl%d"%on,(1.0,0.86,0.55),0.5,0.1,emit=(1.0,0.8,0.45),es=1.0 if on else 0.05),0.0)
    receipt((0,4,0.0),[("NEW YORK",INK),("1 HOT DOG",INK),("= SANDWICH",REDM),("TAX  8.875%",INK),("THANK YOU",INK)],length=9.0,t=sm(T/0.75))
    for k in range(4): box("key",(-1.8+k*1.2,3.6,3.3-0.15*(int(T*10+k)%3==0)),(0.9,0.9,0.3),simple("keym",(0.85,0.85,0.82),0.6,0.2),0.1)
    zp=plate((-7,-2,0.0),4.5); hotdog((-7,-2,zp),yaw=0.4,s=0.7)
    aim(light('AREA',(6,-12,16),1300,(1.0,0.88,0.72),6),(0,0,1))
    if T<0.4: C=(Vector((3,-6,5.5)),Vector((0,2,2.5)),40); FST=3.0
    else: C=(Vector((1,-9,15)),Vector((0,-2.5,0.5)),34); FST=4.0
elif SC in (9,10):   # 9: a falafel pita skids in beside the hot dog, falafel balls hop into it; 10: they turn to face each other, the camera pulls back
    box("cloth",(0,0,0.04),(44,30,0.08),CLOTH,0.02)
    zp=plate((-5.0,0,0.0),5.5)
    sl=_spr(T*2.2) if SC==9 else 1.0
    face=sm(T/0.5) if SC==10 else 0.0
    hotdog((-5.0,0,zp),yaw=0.3-0.5*face)
    zp2=plate((5.0+12*(1-sl),0,0.0),4.2); pita_falafel((5.0+12*(1-sl),0,zp2),yaw=-0.1+0.4*face)
    if SC==9:
        for k in range(3):
            u=max(0,min(1,(T-0.45-0.12*k)/0.25)); x0=10; x1=5.0-1.2+1.2*k
            blob((x0+(x1-x0)*u,-1.5+1.5*u,zp2+3.6+4*math.sin(u*math.pi)),(0.62,0.62,0.58),FALM,120+k,0.18,24) if u<1 else None
    else:
        for k in range(8):
            an=k*0.8+T*3; sph((0+1.5*math.cos(an),-1,6+1.2*math.sin(an)),0.25,simple("spark",(1.0,0.82,0.2),0.5,0.2,emit=(1.0,0.75,0.2),es=4.0),(1,1,1),8)
    aim(light('AREA',(-8,-12,15),1400,(1.0,0.88,0.72),6),(0,0,2))
    if SC==9: C=(Vector((2+3*e,-19,10)),Vector((1,0,2.4)),34); FST=4.0
    else: C=(Vector((0.5,-19-14*e,10+9*e)),Vector((0.5,0,2.4)),34); FST=4.0+8*e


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
S.view_settings.exposure=float(os.environ.get("EXP","-1.0"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
