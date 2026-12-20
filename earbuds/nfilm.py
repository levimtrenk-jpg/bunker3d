# Noise-cancelling earbuds: "they don't block noise, they add noise" (line A). SCN = line 1..10, CT = 0..1.
# Everything is a diorama on our giant table (pine-green set); people are the humans library at 5x.
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Euler, noise
here=os.path.dirname(os.path.abspath(__file__))
_m=open(os.path.join(here,'..','monster','mfilm.py')).read()
_m=_m.replace("here=os.path.dirname(os.path.abspath(__file__))","here=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','monster')")
_pre=_m[:_m.index("# ============================ materials")]
_pre=_pre.replace("xo,yo=xi*(1+0.08*ext),yi+RY*0.90*ext","xo,yo=xi*(1+0.05*ext),yi+RY*0.64*ext")          # Levi 20.12: brim was too long and flat
_pre=_pre.replace("z=0.004*L-v*ext*0.13*L-0.08*L*(u*u)*v*ext","z=0.004*L-v*ext*0.17*L-0.16*L*(u*u)*v*ext")
exec(_pre)
here=os.path.dirname(os.path.abspath(__file__))
GLOSS_OK=GLOSS_OK+("earbud","ring","glow","wave","screen","win","sigp","eyeb")
SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)

GLOSS_OK=GLOSS_OK+("glass","chrome","lamp","sea","paint","brass","gold","stamp")
def rig_of(PE):
    for o in PE.children_recursive:
        if o.type=='ARMATURE': return o
def head_frame(rig):
    bpy.context.view_layer.update(); pb=rig.pose.bones['head']; mw=rig.matrix_world
    h=mw@pb.head; t=mw@pb.tail; up=(t-h).normalized(); L=(t-h).length
    lft=(mw@rig.pose.bones['upperarm_l'].head)-(mw@rig.pose.bones['upperarm_r'].head)
    fw=lft.cross(up).normalized(); fw=(fw-up*fw.dot(up)).normalized(); sd=up.cross(fw).normalized()   # sd = his left
    return h,up,fw,sd,L
def arm_to(rig,side,elbow_l,hand_l,tag):
    """aim an arm straight at rig-local points (metres of this character): empties parented to the rig, full influence"""
    for bn,p in (("upperarm_"+side,elbow_l),("lowerarm_"+side,hand_l)):
        e_=bpy.data.objects.new("%s_%s_%s"%(tag,bn,rig.name),None); link(e_); e_.parent=rig; e_.location=Vector(p)
        con=rig.pose.bones[bn].constraints.new('DAMPED_TRACK'); con.target=e_; con.track_axis='TRACK_Y'
    bpy.context.view_layer.update()
def stage_on():
    exec(open(os.path.join(here,"..","common","stage.py")).read(),globals())
    _l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
    build_stage(W,S,mat,put,light)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.35'))
def cylc(c,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=h,location=tuple(c)); put(bpy.context.object,m); return bpy.context.object
FTOP=-18.0   # floor level of our set (table top is z=0)



SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)
U=5.0
GLOSS_OK=GLOSS_OK+("wave","plast","bud","led","sky","pcb","chipb","pin","tube","fil","lens","metal")
FAB=nmat("seatfabric",[(0.3,(0.05,0.08,0.18)),(0.8,(0.09,0.13,0.26))],scale=80.0,rough=0.85,bump=0.9,bscale=400.0)
PLAS=nmat("cabinplast",[(0.3,(0.80,0.80,0.78)),(0.8,(0.90,0.90,0.88))],scale=20.0,rough=0.55,bump=0.25,bscale=250.0)
CARPET=nmat("carpet",[(0.3,(0.10,0.12,0.18)),(0.8,(0.16,0.18,0.26))],scale=60.0,rough=0.95,bump=1.0,bscale=500.0)
BUD=simple("budplast",(0.93,0.93,0.91),0.32,0.15)
TIP=simple("budtip",(0.80,0.80,0.80),0.7,0.2)
BLK=simple("plastblack",(0.03,0.03,0.035),0.45,0.2)
METL=simple("metalsilver",(0.70,0.70,0.72),0.3,0.1,metal=1.0)
GOLDT=simple("pcbgold",(0.95,0.72,0.30),0.3,0.1,metal=1.0)
PCB=nmat("pcbgreen",[(0.3,(0.02,0.18,0.08)),(0.8,(0.04,0.26,0.12))],scale=30.0,rough=0.5,bump=0.3)
OLDW=nmat("oldwood",[(0.3,(0.25,0.15,0.08)),(0.8,(0.38,0.24,0.12))],scale=6.0,rough=0.8,bump=0.8)
PAPER=nmat("paper",[(0.3,(0.88,0.85,0.76)),(0.8,(0.96,0.93,0.84))],scale=30.0,rough=0.9,bump=0.2)
INK=simple("ink",(0.05,0.05,0.08),0.6,0.0)
RED=simple("stampred",(0.75,0.05,0.05),0.5,0.0)
def wmat(name,col,es=1.4): return simple("wave"+name,col,0.4,0.0,emit=col,es=es)
WRED=wmat("red",(1.0,0.18,0.08)); WBLUE=wmat("blue",(0.15,0.55,1.0)); WWHITE=wmat("white",(1.0,1.0,1.0),2.0); WYEL=wmat("yel",(1.0,0.75,0.10))

def wave(p0,p1,amp,cyc,phase,m,r=0.07,upv=(0,0,1),n=140,taper=0.08,jag=None,name="wave"):
    """a glowing sound wave: a tube from p0 to p1 that swings up and down (sine, or a jagged speech wave)"""
    p0=Vector(p0); p1=Vector(p1); upv=Vector(upv).normalized(); pts=[]
    for i in range(n+1):
        u=i/n; en=sm(u/taper)*sm((1-u)/taper) if taper>0 else 1.0
        y=jag(u) if jag else math.sin(2*math.pi*cyc*u+phase)
        pts.append(p0.lerp(p1,u)+upv*amp*en*y)
    return sweep(pts,r,0,8,False,name,(m,None))

def cabin(win=True):
    """a slice of an airliner cabin on the table: carpet floor, curved wall with an oval window at -x, ceiling lights"""
    box("cabfloor",(0,1,0.2),(18,16,0.4),CARPET,0.05)
    bm=bmesh.new(); R=10.5; cx,cz=2.5,0.4; rings=[]
    for i in range(41):
        a=math.radians(92+90*i/40); ring=[]
        for y in (-6.5,8.5):
            ring.append(bm.verts.new((cx+R*math.cos(a),y,cz+R*math.sin(a)))); 
        rings.append(ring)
    for i in range(40): bm.faces.new((rings[i][0],rings[i+1][0],rings[i+1][1],rings[i][1]))
    wl=from_bm(bm,"cabwall",[PLAS]); sl=wl.modifiers.new("t","SOLIDIFY"); sl.thickness=0.35
    wc=None
    if win:
        WF=simple("winframe",(0.70,0.70,0.68),0.5,0.2)
        for wy in (-3.8,-0.3,3.2):
            p_=Vector((cx+R*math.cos(math.radians(162)),wy,cz+R*math.sin(math.radians(162))))
            if abs(wy+0.3)<0.01: wc=p_
            bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.0,depth=3,location=tuple(p_),rotation=(0,math.radians(72),0)); hole=bpy.context.object
            hole.scale=(1.25,0.85,1.0)
            bo=wl.modifiers.new("w","BOOLEAN"); bo.object=hole; bo.operation='DIFFERENCE'; hole.hide_render=True
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0,minor_radius=0.13,location=tuple(p_+Vector((0.2,0,0.06))),rotation=(0,math.radians(72),0)); fr=bpy.context.object; fr.scale=(1.25,0.85,1.0); put(fr,WF)
    aim(light('AREA',(-1,-2,9.5),900,(1.0,0.92,0.82),5),(0,0,3))
    return wc

def seat(c,yaw=0.0):
    """an airline seat at seat-top centre c (floor under it), facing -y"""
    x,y,z=c
    box("seatcush",(x,y,z-0.35),(2.7,2.6,0.7),FAB,0.25)
    box("seatback",(x,y+1.45,z+2.6),(2.7,0.6,5.0),FAB,0.25,rot=(math.radians(-8),0,0))
    box("headrest",(x,y+1.25,z+5.2),(2.3,0.5,1.0),simple("headcover",(0.88,0.88,0.86),0.8,0.4),0.2)
    for dx in (-1.55,1.55):
        box("armrest",(x+dx,y+0.3,z+0.75),(0.35,2.6,0.3),PLAS,0.1)
        box("armleg",(x+dx,y+0.3,z/2-0.2),(0.3,0.3,z-0.6),METL,0.05)
    box("seatbase",(x,y,0.75),(2.4,2.0,0.3),METL,0.05)

def seated(seat_,frame=20,man=False,yaw=0,arms="lap"):
    before=set(bpy.data.objects)
    PE=human("man" if man else "boy",tuple(seat_),yaw=yaw,s=U,bvh='13_01',a=1822,frame=frame,suffix="man" if man else "teen",outfit=not man); rig=rig_of(PE)
    extra=[o for o in bpy.data.objects if o not in before and o.parent is None and o is not PE]
    if arms=="lap":
        for sd_,sx in (('l',1),('r',-1)): arm_to(rig,sd_,(sx*0.24,-0.14,0.76),(sx*0.10,-0.38,0.60),"lap")
    elif arms=="desk":
        for sd_,sx in (('l',1),('r',-1)): arm_to(rig,sd_,(sx*0.24,-0.22,0.80),(sx*0.13,-0.50,0.84),"desk")
    bpy.context.view_layer.update()
    pv=rig.matrix_world@rig.pose.bones['pelvis'].head
    fw0=Vector((math.sin(math.radians(yaw)),-math.cos(math.radians(yaw)),0))
    d=Vector((seat_[0]-pv.x,seat_[1]-pv.y,seat_[2]+0.45-pv.z))-fw0*0.15
    PE.location+=d
    for o in extra: o.location+=d
    bpy.context.view_layer.update(); return PE,rig

def ears(rig):
    """world positions of his two ear openings and the head frame"""
    h,up,fw,sd,L=head_frame(rig)
    c=h+up*L*0.45-fw*L*0.05
    return c+sd*L*0.47, c-sd*L*0.47, (h,up,fw,sd,L)      # left ear, right ear

def earbud(at,out,s=0.12,glow=0.0):
    """a white earbud sitting in an ear: `out` points away from the head"""
    out=Vector(out).normalized()
    o=sph(at+out*s*0.35,s,BUD,(1,1,1),20)
    q=out.to_track_quat('Z','Y'); o.rotation_euler=q.to_euler(); o.scale=(1.0,1.15,0.85)
    st=sweep([at+out*s*0.8,at+out*s*0.9+Vector((0,0,-s*3.2))],s*0.30,0,10,False,"budstem",(BUD,None))
    if glow>0: sph(at+out*s*1.3+Vector((0,0,s*0.3)),s*0.18,simple("budled",(0.2,1,0.4),0.4,0.0,emit=(0.2,1.0,0.4),es=6*glow),(1,1,1),10)

def teen_in_seat(frame=20):
    seat((0,0,2.6)); PE,rig=seated(Vector((0,0,2.6)),frame=frame)
    l,r,hf=ears(rig); earbud(l,hf[3]); earbud(r,-hf[3])
    return PE,rig,l,r,hf

def engine(c,spin):
    """jet engine on a stub of wing; axis along y, intake facing -y"""
    c=Vector(c)
    lathe("nacelle",[(2.4,-4.5),(2.75,-4.0),(2.8,-1.0),(2.5,2.5),(1.6,4.6),(1.5,4.6),(2.3,2.5),(2.55,-1.0),(2.5,-4.0),(2.2,-4.4)],simple("nacellepaint",(0.85,0.86,0.88),0.35,0.2,metal=0.3),loc=tuple(c)).rotation_euler=(math.pi/2,0,0)
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=0.7,radius2=0.0,depth=1.4,location=tuple(c+Vector((0,-3.8,0))),rotation=(math.pi/2,0,0)); put(bpy.context.object,METL)
    for k in range(18):
        a=spin+k*2*math.pi/18
        box("fanblade",tuple(c+Vector((1.25*math.cos(a),-3.6,1.25*math.sin(a)))),(1.9,0.08,0.45),simple("fanmetal",(0.35,0.36,0.38),0.35,0.1,metal=1.0),0.02,rot=(math.radians(25),-a,0))
    box("pylon",tuple(c+Vector((0,0.5,2.9))),(0.6,5.0,1.4),PLAS,0.1)
    box("wing",tuple(c+Vector((1.5,1.5,2.7))),(14,6,0.45),simple("wingpaint",(0.80,0.81,0.83),0.4,0.2,metal=0.2),0.15,rot=(0,math.radians(-6),0))

def stopwatch(c,ang,s=1.0):
    c=Vector(c)
    o=cylc(c,1.6*s,0.5*s,simple("swface",(0.96,0.96,0.94),0.4,0.1)); o.rotation_euler=(math.pi/2,0,0)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.68*s,minor_radius=0.16*s,location=tuple(c),rotation=(math.pi/2,0,0)); put(bpy.context.object,METL)
    box("swcrown",tuple(c+Vector((0,0,1.95*s))),(0.45*s,0.45*s,0.45*s),METL,0.1)
    for k in range(12):
        a=k*math.pi/6; box("swtick",tuple(c+Vector((1.32*s*math.sin(a),-0.27*s,1.32*s*math.cos(a)))),(0.06*s,0.03,0.28*s),INK,0.0,rot=(0,a,0))
    box("swhand",tuple(c+Vector((0.6*s*math.sin(ang),-0.3*s,0.6*s*math.cos(ang)))),(0.07*s,0.05,1.25*s),RED,0.02,rot=(0,ang,0))

def vtube(c,s=1.0,glow=1.0):
    """an old vacuum tube: glass bulb, grey plates inside, orange glowing filament, black base with pins"""
    c=Vector(c)
    cylc(c+Vector((0,0,0.35*s)),0.55*s,0.7*s,BLK)
    lathe("tubeglass",[(0.5*s,0.7*s),(0.62*s,1.0*s),(0.66*s,2.4*s),(0.6*s,2.9*s),(0.38*s,3.25*s),(0.0,3.35*s)],simple("tubeglass",(0.95,0.95,0.92),0.05,0.0,trans=1.0),loc=tuple(c))
    box("tubeplate",tuple(c+Vector((0,0,1.9*s))),(0.5*s,0.1*s,1.1*s),simple("tubeplate",(0.35,0.35,0.37),0.4,0.2,metal=0.8),0.01)
    sweep([c+Vector((-0.12*s,0.05*s,1.3*s)),c+Vector((-0.12*s,0.05*s,2.5*s)),c+Vector((0.12*s,0.05*s,2.5*s)),c+Vector((0.12*s,0.05*s,1.3*s))],0.025*s,0,6,False,"filament",(simple("tubefil",(1,0.5,0.1),0.4,0.0,emit=(1.0,0.45,0.08),es=12*glow),None))
    aim(light('POINT',tuple(c+Vector((0,-0.3,2.0*s))),60*glow*s,(1.0,0.55,0.2),0.2),tuple(c))

stage_on()
if SC in (1,2,8,10) or (SC==5 and T>=0.62):
    wc=cabin()
if SC==1:      # hook: he sits in his seat with earbuds; the engine's red wave comes in, then his earbud answers with a blue one
    PE,rig,l,r,hf=teen_in_seat()
    ph=-T*14
    wave(wc+Vector((0.6,0,0)),r+Vector((-0.2,0,0)),0.35,3.5,ph,WRED,r=0.06,upv=(0,0,1),name="wred")
    k_=sm((T-0.55)/0.25)
    if k_>0: wave(r+Vector((-0.25,0,0)),r.lerp(wc,0.55*k_)+Vector((0,0,0)),0.35,3.5*0.55*k_+0.01,ph+math.pi,WBLUE,r=0.06,name="wblue")
    if k_>0: earbud(r,-hf[3],glow=k_)
    C=(Vector((-3.8,-8.5,7.6)).lerp(Vector((-2.6,-4.6,7.0)),e),r.lerp(Vector((-3,0,5.5)),0.3),35); FST=2.2
elif SC==2:    # the plane: a jet engine hums outside the window, a steady red wave rolls from it into the cabin
    PE,rig,l,r,hf=teen_in_seat(frame=24)
    engine((-15,-1,3.2),spin=T*9)
    ph=-T*16
    wave(Vector((-13,-1.5,3.4)),wc+Vector((0.3,0,0)),0.45,5,ph,WRED,r=0.08,name="wred")
    wave(wc+Vector((0.4,0,0)),r+Vector((-0.2,0,0)),0.35,3,ph,WRED,r=0.06,name="wred2")
    aim(light('AREA',(-20,-14,14),5000,(0.85,0.90,1.0),10),(-12,0,3))
    C=(Vector((-27,-22,11)).lerp(Vector((-21,-24,9.5)),e),Vector((-9,0,4)).lerp(Vector((-7,0,4.5)),e),30); FST=6.0
elif SC==3:    # a giant earbud cut open on the table: the small microphone on the outside listens to the red hum
    base=Vector((0,0,0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=3.0,location=(0,0,6.0),segments=64,ring_count=32); sh=bpy.context.object; sh.scale=(1.2,1.0,0.9)
    bm_=bmesh.new(); bm_.from_mesh(sh.data); bmesh.ops.delete(bm_,geom=[v for v in bm_.verts if v.co.y<-0.05],context='VERTS'); bm_.to_mesh(sh.data); bm_.free()
    put(sh,BUD); sh.modifiers.new("t","SOLIDIFY").thickness=0.18
    for p_ in sh.data.polygons: p_.use_smooth=True
    sweep([Vector((0.4,0,3.6)),Vector((0.9,0,0.4))],1.0,0,32,False,"budstem",(BUD,None))
    lathe("budtip",[(0.2,0),(1.6,0.2),(1.9,1.0),(1.5,1.9),(0.9,2.1)],TIP,loc=(-3.3,0,6.0)).rotation_euler=(0,math.radians(-90),0)
    cylc(Vector((3.3,-0.2,7.0)),0.55,0.5,BLK).rotation_euler=(0,math.pi/2,0)
    for i in range(7):
        a=i*2*math.pi/7; sph(Vector((3.58,-0.2+0.28*math.cos(a),7.0+0.28*math.sin(a))),0.07,METL,(1,1,1),8)
    box("innerchip",(0.4,0,5.6),(1.6,1.2,0.25),PCB,0.03)
    box("innerchipb",(0.4,0,5.78),(0.8,0.6,0.15),BLK,0.02)
    lathe("speaker",[(0.2,0.0),(1.3,0.5),(1.5,0.6)],simple("speakercone",(0.12,0.12,0.13),0.6,0.4),loc=(-1.6,0,6.0)).rotation_euler=(0,math.radians(-90),0)
    cylc(Vector((-0.9,0,6.0)),0.6,0.8,METL).rotation_euler=(0,math.pi/2,0)
    sweep([Vector((3.0,-0.2,7.0)),Vector((0.9,0,5.8))],0.05,0,6,False,"wire",(simple("wirecopper",(0.85,0.45,0.2),0.35,0.1,metal=1.0),None))
    blink=0.5+0.5*math.sin(T*40)
    sph(Vector((3.1,-0.9,7.8)),0.12,simple("micled",(1,0.2,0.1),0.4,0.0,emit=(1,0.2,0.1),es=8*blink),(1,1,1),10)
    ph=-T*16; wave(Vector((14,-2,7.6)),Vector((3.8,-0.2,7.0)),0.6,4,ph,WRED,r=0.09,name="wred")
    aim(light('AREA',(8,-12,14),3000,(1.0,0.95,0.88),8),(0,0,6))
    aim(light('AREA',(-8,6,10),1500,(0.8,0.88,1.0),8),(0,0,6))
    a=math.radians(-45+75*e); C=(Vector(((12-2.5*e)*math.sin(a),-(12-2.5*e)*math.cos(a),9.0-0.8*e)),Vector((1.0,0,6.2)),35); FST=4.5
elif SC==4:    # the chip: the red wave goes in, a blue wave comes out flipped (every peak becomes a dip)
    box("pcb",(0,0,0.25),(16,10,0.5),PCB,0.1)
    rr=random.Random(4)
    for k in range(10):
        for sx in (-1,1):
            ln=rr.uniform(2.0,5.0); box("trace",(sx*(2.5+ln/2),-1.8+0.4*k,0.52),(ln,0.12,0.03),GOLDT,0.0)
            ln=rr.uniform(1.0,2.4); box("trace",(-1.8+0.4*k,sx*(2.5+ln/2),0.52),(0.12,ln,0.03),GOLDT,0.0)
    box("chipb",(0,0,0.85),(4.2,4.2,0.7),simple("chipblack",(0.04,0.04,0.045),0.5,0.4),0.08)
    for k in range(10):
        for sx in (-1,1):
            box("pinl",(sx*2.25,-1.8+0.4*k,0.6),(0.5,0.16,0.12),METL,0.01)
            box("pinf",(-1.8+0.4*k,sx*2.25,0.6),(0.16,0.5,0.12),METL,0.01)
    box("chipdot",(-1.5,-1.5,1.21),(0.3,0.3,0.01),simple("chipdotg",(0.2,0.2,0.2),0.6,0.0),0.0)
    for i in range(6): cylc(Vector((rr.uniform(-7,-3.5),rr.uniform(-4,4),0.9)),0.35,0.8,simple("capacitor",(0.15,0.25,0.55),0.4,0.2))
    ph=-T*14
    wave(Vector((-13,0,2.2)),Vector((-2.3,0,2.2)),0.9,3,ph,WRED,r=0.10,name="wred")
    k_=sm((T-0.15)/0.3)
    wave(Vector((2.3,0,2.2)),Vector((2.3,0,2.2)).lerp(Vector((13,0,2.2)),k_)+Vector((0.01,0,0)),0.9,3*k_+0.01,ph+math.pi+2*math.pi*3*(2.3+13)/(15.3)*0,WBLUE,r=0.10,name="wblue")
    pulse=0.5+0.5*math.sin(T*30); aim(light('POINT',(0,0,2.2),300*pulse,(0.3,0.7,1.0),0.5),(0,0,0))
    aim(light('AREA',(6,-14,14),3500,(1.0,0.95,0.88),8),(0,0,1))
    a=math.radians(-35+70*e); C=(Vector((16*math.sin(a),-16*math.cos(a),13.5)),Vector((0,0,1.4)),34); FST=4.0
elif SC==5:    # in the ear canal the red and the blue wave meet and wipe each other out: a flat white line; then his face relaxes
    if T<0.62:
        u=T/0.62; k_=sm((u-0.25)/0.45)
        SK=nmat("canalskin",[(0.3,(0.70,0.38,0.32)),(0.8,(0.85,0.52,0.45))],scale=12.0,rough=0.6,bump=0.6,bscale=200.0)
        CUT=simple("canalcut",(0.62,0.30,0.26),0.7,0.3)
        pts=[Vector((-12+i*1.0,0,6+0.6*math.sin(i*0.35))) for i in range(21)]
        sweep(pts,3.4,2.9,48,True,"canal",(SK,CUT))
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=2.9,depth=0.12,location=(8.0,0,6+0.6*math.sin(20*0.35)),rotation=(0,math.pi/2,0)); dr=bpy.context.object
        put(dr,simple("eardrum",(0.85,0.70,0.62),0.5,0.2,trans=0.3)); dr.scale=(1,1,1); dr.location.x+=0.15*math.sin(T*80)*(1-k_)
        ph=-T*18; amp=1.1*(1-k_)
        if amp>0.02:
            wave(Vector((-12,0.3,6.2)),Vector((7.5,0.3,6.2)),amp,4,ph,WRED,r=0.10,name="wred")
            wave(Vector((-12,0.6,6.2)),Vector((7.5,0.6,6.2)),amp,4,ph+math.pi,WBLUE,r=0.10,name="wblue")
        if k_>0: wave(Vector((-12,0.45,6.2)),Vector((-12,0.45,6.2)).lerp(Vector((7.5,0.45,6.2)),k_),0.0,1,0,WWHITE,r=0.09,taper=0.0,name="wflat")
        aim(light('AREA',(0,-14,14),2500,(1.0,0.92,0.85),10),(0,0,6))
        aim(light('AREA',(-14,-4,8),800,(0.8,0.88,1.0),6),(0,0,6))
        C=(Vector((-8,-15,10)).lerp(Vector((-2,-12,8.5)),sm(u)),Vector((-1,0,6.0)).lerp(Vector((2,0,6.0)),sm(u)),30); FST=4.0
    else:
        u=(T-0.62)/0.38
        PE,rig,l,r,hf=teen_in_seat(frame=40)
        h,up,fw,sd,Lh=hf
        aim(light('AREA',tuple(h+fw*4+Vector((-2,0,2))),400,(1.0,0.85,0.70),3),tuple(h))
        C=(h+fw*5.5+up*0.4+sd*1.2+fw*(-0.6*sm(u)),h+up*Lh*0.3,45); FST=2.0
elif SC==6:    # thousands of times a second: a stopwatch hand races while the red and blue waves flicker and cancel
    stopwatch(Vector((0,0,5.5)),T*60,s=2.6)
    box("swstand",(0,0.4,1.0),(2.5,1.5,2.0),OLDW,0.2)
    ph=-T*90
    for j,zz in enumerate((9.5,10.4)):
        wave(Vector((-12,-1,zz)),Vector((12,-1,zz)),0.55,9,ph+(0 if j==0 else math.pi),WRED if j==0 else WBLUE,r=0.07,name="wfl%d"%j)
        if j==1: pass
    aim(light('AREA',(5,-14,14),3500,(1.0,0.95,0.88),8),(0,0,5))
    C=(Vector((-6,-24,9)).lerp(Vector((-1.5,-15,7.5)),e),Vector((0,0,6)),32); FST=4.5
elif SC==7:    # steady noise works best: an air conditioner hums a smooth red wave, the blue cancels it into a flat line
    box("acwall",(0,6,7),(26,0.6,14),simple("wallpaint",(0.84,0.82,0.76),0.85,0.3),0.05)
    box("ac",(-5,4.6,10.0),(10,2.6,3.2),PLAS,0.35); box("acbottom",(-5,3.4,8.6),(9.6,0.6,0.6),simple("acgrey",(0.75,0.75,0.73),0.5,0.2),0.2)
    for k in range(8): box("acslat",(-5,3.3,8.75+0.0*k),(9.4,0.3,0.12),simple("acslat",(0.7,0.7,0.68),0.5,0.2),0.02,rot=(math.radians(30),0,0)) if k==0 else None
    for k in range(7): box("acvent",(-9.2+k*1.4,3.25,10.9),(0.9,0.05,0.12),simple("acvent",(0.55,0.55,0.55),0.6,0.2),0.01)
    sph(Vector((-1.0,3.25,11.0)),0.1,simple("acled",(0.2,1,0.4),0.4,0.0,emit=(0.2,1.0,0.4),es=5),(1,1,1),8)
    ph=-T*14; k_=sm((T-0.25)/0.35)
    wave(Vector((-5,3.0,8.6)),Vector((1.6,-2.2,3.4)),0.5,3.5,ph,WRED,r=0.08,name="wred")
    if k_>0:
        wave(Vector((1.6,-2.5,3.4)),Vector((1.6,-2.5,3.4)).lerp(Vector((-5,2.7,8.6)),0.6*k_),0.5,3.5*0.6*k_+0.01,-ph,WBLUE,r=0.08,name="wblue")
        wave(Vector((1.6,-1.9,2.7)),Vector((1.6,-1.9,2.7)).lerp(Vector((-5,3.3,7.9)),0.6*k_),0.0,1,0,WWHITE,r=0.06,taper=0.0,name="wflat")
        sph(Vector((2.4,-2.2,3.4)),1.0,BUD,(1,1.15,0.85),24); sweep([Vector((2.6,-2.2,2.8)),Vector((2.9,-2.2,0.4))],0.33,0,12,False,"budstem",(BUD,None))
    aim(light('AREA',(4,-14,14),3000,(1.0,0.95,0.88),9),(0,2,7))
    C=(Vector((-5,-19,8.5)).lerp(Vector((-1.5,-17,7.5)),e),Vector((-1.5,0.5,6.0)),30); FST=5.0
elif SC==8:    # speech changes too fast: the man next to him talks, a jagged yellow wave; the blue can't keep up and some gets through
    PE,rig,l,r,hf=teen_in_seat(frame=22)
    seat((3.4,0,2.6)); PM,rm=seated(Vector((3.4,0,2.6)),frame=30,man=True,yaw=-25)
    hm,upm,fwm,sdm,Lm=head_frame(rm); mouth=hm+upm*Lm*0.05+fwm*Lm*0.55
    rr=random.Random(int(T*12))
    vals=[rr.uniform(-1,1) for _ in range(40)]
    def jag(u):
        x=u*39; i=int(x); f=x-i; return vals[i]*(1-f)+vals[min(39,i+1)]*f
    rr2=random.Random(int(T*12)-3)
    vals2=[rr2.uniform(-1,1) for _ in range(40)]
    def jag2(u):
        x=u*39; i=int(x); f=x-i; return -(vals2[i]*(1-f)+vals2[min(39,i+1)]*f)
    wave(mouth,l+Vector((0.2,0,0)),0.45,1,0,WYEL,r=0.06,jag=jag,name="wyel")
    wave(l+Vector((0.25,0,0.15)),l.lerp(mouth,0.55)+Vector((0,0,0.15)),0.35,1,0,WBLUE,r=0.045,jag=jag2,name="wblue")
    aim(light('AREA',(6,-10,10),1200,(1.0,0.92,0.85),5),(1.5,0,6))
    C=(Vector((1.8,-10.5,7.6)).lerp(Vector((1.6,-8.0,7.2)),e),(l+mouth)/2,30); FST=2.6
elif SC==9:    # the 1930s: a German physicist at an old desk files the idea; no chip back then, only big glowing tubes
    box("oldfloor",(0,2,0.15),(28,22,0.3),OLDW,0.05)
    box("oldwall",(0,11,8),(28,0.6,16),simple("oldwallpaper",(0.55,0.48,0.36),0.9,0.5),0.05)
    box("odesk",(0,0,3.6),(12,6,0.4),OLDW,0.1)
    for dx in (-5.5,5.5):
        for dy in (-2.5,2.5): box("odeskleg",(dx,dy,1.8),(0.4,0.4,3.4),OLDW,0.05)
    box("ochair",(0,4.6,2.2),(3,3,0.4),OLDW,0.1); box("ochairback",(0,6.0,4.4),(3,0.3,4.2),OLDW,0.1)
    PM,rm=seated(Vector((0,4.4,2.6)),frame=25,man=True,yaw=0,arms="desk")
    hm,upm,fwm,sdm,Lm=head_frame(rm)
    gl=hm+upm*Lm*0.30+fwm*Lm*0.80
    for sx in (-1,1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.16,minor_radius=0.025,location=tuple(gl+sdm*sx*0.2),rotation=(math.pi/2,0,0)); put(bpy.context.object,simple("glassframe",(0.08,0.06,0.04),0.4,0.2,metal=0.6))
    box("patent",(0.6,-0.6,3.82),(4.2,5.4,0.03),PAPER,0.0,rot=(0,0,0.12))
    sweep([Vector((-1.0+0.1*i,-0.6+0.4*math.sin(i*0.7),3.86)) for i in range(32)],0.04,0,6,False,"patentwave",(INK,None))
    for j in range(4): box("pline",(0.8,-2.4-0.0*j+0.35*j+1.8*0,3.85),(3.0,0.06,0.01),INK,0.0,rot=(0,0,0.12)) if j<0 else None
    for j in range(5): box("pline",(0.7+0.12*0,-2.0+0.35*j-1.0,3.85),(3.0,0.06,0.01),INK,0.0,rot=(0,0,0.12))
    sk=sm((T-0.25)/0.15)*(1-sm((T-0.45)/0.15)); sz=3.95+1.8*(1-sk)
    box("stampbase",(1.8,0.6,sz),(1.2,0.9,0.3),OLDW,0.05); box("stampink",(1.8,0.6,sz-0.17),(1.1,0.8,0.05),RED,0.0)
    if T>0.4: box("stampmark",(1.8,0.6,3.85),(1.0,0.7,0.01),RED,0.0)
    box("rack",(-4.0,-1.2,4.0),(4.5,1.6,0.4),OLDW,0.05)
    for k in range(4): vtube(Vector((-5.6+k*1.05,-1.2,4.2)),s=0.85,glow=0.6+0.4*math.sin(T*20+k))
    sweep([Vector((3.6,1.5,3.8)),Vector((3.8,1.5,7.0)),Vector((2.6,0.8,8.0))],0.08,0,8,False,"lamparm",(METL,None))
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=0.8,radius2=0.3,depth=0.9,location=(2.4,0.7,7.6)); put(bpy.context.object,simple("lampgreen",(0.05,0.25,0.12),0.3,0.1))
    aim(light('SPOT',(2.4,0.7,7.4),600,(1.0,0.82,0.55),0.3),(1,-0.5,3.8))
    aim(light('AREA',(-6,-14,14),2200,(1.0,0.90,0.75),8),(0,0,4))
    if T<0.5:
        u=T/0.5; C=(Vector((-3,-8.5,8.4)).lerp(Vector((-1.2,-7.0,8.0)),sm(u)),Vector((0.2,2.5,6.6)),35); FST=3.0
    else:
        u=(T-0.5)/0.5; C=(Vector((-6.5,-7.5,6.2)).lerp(Vector((-4.0,-7.2,5.9)),sm(u)),Vector((-4.3,-1.2,5.6)),40); FST=2.0
elif SC==10:   # payoff: back in his seat, eyes on the window, the camera pulls back; the blue and red still dance into a flat line
    PE,rig,l,r,hf=teen_in_seat(frame=40)
    ph=-T*10
    wave(wc+Vector((0.6,0,0)),r.lerp(wc,0.45),0.3,2.5,ph,WRED,r=0.05,name="wred")
    wave(r+Vector((-0.2,0,0.05)),r.lerp(wc,0.45)+Vector((0,0,0.05)),0.3,2.5*0.45/0.45,ph+math.pi,WBLUE,r=0.05,name="wblue")
    wave(r+Vector((-0.2,-0.05,0)),r+Vector((-1.6,-0.05,0)),0.0,1,0,WWHITE,r=0.035,taper=0.0,name="wflat")
    C=(Vector((-4.0,-4.0,6.8)).lerp(Vector((-2,-17,10)),e),r.lerp(Vector((-2,0,4.5)),e),32); FST=3.0
if os.environ.get('CHK'): exec(open(os.environ['CHK']).read())
finish()
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.05; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.05"))
S.cycles.volume_step_rate=float(os.environ.get("VSR","4")); S.cycles.volume_max_steps=64; S.cycles.volume_bounces=0
S.view_settings.exposure=float(os.environ.get("EXP","-0.55"))     # toast sets read too dim at -1.0
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else: bpy.ops.render.render(write_still=True); post()
