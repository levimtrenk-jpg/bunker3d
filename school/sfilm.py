# School: "why does school feel like a prison?" (line A). SCN = line 1..8, CT = 0..1.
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
FLW=nmat("classfloor",[(0.3,(0.42,0.30,0.18)),(0.8,(0.58,0.44,0.28))],scale=3.0,rough=0.6,bump=0.5,bscale=150.0)
WALL=nmat("classwall",[(0.3,(0.80,0.78,0.70)),(0.8,(0.88,0.86,0.78))],scale=4.0,rough=0.9,bump=0.3,bscale=150.0)
DESK=nmat("deskwood",[(0.3,(0.48,0.32,0.17)),(0.8,(0.64,0.46,0.26))],scale=5.0,rough=0.55,bump=0.5)
STEEL=simple("chromeleg",(0.55,0.56,0.58),0.35,0.0,metal=1.0)
BOARD=nmat("chalkboard",[(0.3,(0.07,0.16,0.11)),(0.8,(0.11,0.22,0.15))],scale=8.0,rough=0.85,bump=0.3)
OLD=nmat("oldwood",[(0.3,(0.25,0.15,0.08)),(0.8,(0.38,0.24,0.12))],scale=6.0,rough=0.8,bump=0.8)
PAPER=nmat("paper",[(0.3,(0.90,0.88,0.82)),(0.8,(0.97,0.95,0.90))],scale=30.0,rough=0.9,bump=0.2)
INK=simple("ink",(0.05,0.05,0.08),0.6,0.0)
RED=simple("stampred",(0.75,0.05,0.05),0.5,0.0)
GOLD=simple("goldcrown",(0.95,0.70,0.20),0.25,0.0,metal=1.0)
CAPE=nmat("capered",[(0.3,(0.22,0.01,0.03)),(0.8,(0.36,0.03,0.06))],scale=60.0,rough=0.75,bump=0.8,bscale=300.0)
def desk(c,yaw=0.0,old=False):
    m=OLD if old else DESK
    box("desktop",tuple(c+Vector((0,0,3.7))),(3.4,2.4,0.18),m,0.05,rot=(0,0,yaw))
    for dx in (-1.5,1.5):
        for dy in (-1.0,1.0):
            p=c+Vector((dx*math.cos(yaw)-dy*math.sin(yaw),dx*math.sin(yaw)+dy*math.cos(yaw),0))
            sweep([p,p+Vector((0,0,3.6))],0.07,0,6,False,"leg",(OLD if old else STEEL,None))
    # chair behind it (+y)
    ch=c+Vector((-1.8*math.sin(yaw),1.8*math.cos(yaw),0))
    box("seat",tuple(ch+Vector((0,0,2.2))),(2.0,1.8,0.15),m,0.04,rot=(0,0,yaw))
    box("back",tuple(ch+Vector((0,0.85,3.4))),(2.0,0.12,2.2),m,0.04,rot=(0,0,yaw))
    for dx in (-0.85,0.85):
        for dy in (-0.75,0.75): sweep([ch+Vector((dx,dy,0)),ch+Vector((dx,dy,2.2))],0.06,0,6,False,"cleg",(OLD if old else STEEL,None))
def classroom(old=False,bars=1.0):
    """a room with the front wall at -y open to the camera: floor, back wall with the board, window wall at -x"""
    box("floor",(0,2,0.15),(34,30,0.3),OLD if old else FLW,0.05)
    box("backwall",(0,17,8),(34,0.6,16),WALL,0.05)
    box("cork",(-3,16.6,9),(10,0.2,5),nmat("corkb",[(0.3,(0.55,0.38,0.22)),(0.8,(0.70,0.52,0.32))],scale=40.0,rough=0.9,bump=0.8),0.1)
    rr=random.Random(2)
    for i in range(7): box("note%d"%i,(-6.5+i*1.2,16.45,9+rr.uniform(-1.6,1.6)),(1.0,0.05,1.3),PAPER,0.0,rot=(0,rr.uniform(-0.2,0.2),0))
    if not old:
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.2,depth=0.3,location=(11,16.6,13),rotation=(math.pi/2,0,0)); put(bpy.context.object,simple("clockface",(0.95,0.95,0.92),0.4,0.0))
        for k in range(12):
            a=k*math.pi/6; box("tick",(11+1.0*math.sin(a),16.4,13+1.0*math.cos(a)),(0.08,0.05,0.25),INK,0.0,rot=(0,a,0))
    # window wall with bar-like frames: their shadows fall across the room
    box("winwall_lo",(-17,2,2.5),(0.6,30,5),WALL,0.05); box("winwall_hi",(-17,2,14.5),(0.6,30,3),WALL,0.05)
    for y in (-13,-1,11): box("winpier",(-17,y,8),(0.6,4,16),WALL,0.05)
    FR=simple("winframe",(0.18,0.18,0.20),0.5,0.2,metal=0.4)
    for y0 in (-7,5):
        for k in range(-3,4): box("bar",(-17,y0+k*1.1,8.5),(0.35,0.18,8),FR,0.02)
        for z in (5.5,8.5,11.5): box("rail",(-17,y0,z),(0.35,8,0.18),FR,0.02)
    sun=light('SUN',(-45,4,30),11.0*bars+0.5,(1.0,0.90,0.72),0.6); aim(sun,(0,2,0))      # low sun through the window bars
    aim(light('AREA',(10,-30,20),4000,(0.85,0.90,1.0),20),(0,4,4))
def rows(old=False,skip=None):
    for r_ in range(3):
        for c_ in range(3):
            if skip and (r_,c_) in (skip if isinstance(skip,list) else [skip]): continue
            desk(Vector((-8+8*c_,-6+7*r_,0.3)),0.0,old)
def seated(seat,frame=20,man=False,yaw=0):
    """sit him on the chair whose seat-top centre is `seat`: place, measure the pelvis, shift so it rests just above the seat"""
    before=set(bpy.data.objects)
    PE=human("man" if man else "boy",tuple(seat),yaw=yaw,s=U,bvh='13_01',a=1822,frame=frame,suffix="seat",outfit=not man); rig=rig_of(PE)
    extra=[o for o in bpy.data.objects if o not in before and o.parent is None and o is not PE]
    for sd_,sx in (('l',1),('r',-1)): arm_to(rig,sd_,(sx*0.24,-0.22,0.80),(sx*0.13,-0.50,0.84),"desk")    # forearms on the desk
    bpy.context.view_layer.update()
    pv=rig.matrix_world@rig.pose.bones['pelvis'].head
    d=Vector((seat.x-pv.x,seat.y+0.15-pv.y,seat.z+0.45-pv.z))
    PE.location+=d
    for o in extra: o.location+=d
    bpy.context.view_layer.update(); return PE,rig
stage_on()

SEATZ=0.3+2.2+0.075
def bell(c,ring=0.0):
    BR=simple("brassbell",(0.85,0.62,0.22),0.25,0.0,metal=1.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0,location=tuple(c),segments=32,ring_count=16); b=bpy.context.object; b.scale=(1,0.6,1); put(b,BR)
    sph(c+Vector((0.9*math.sin(ring*40),-0.5,-0.2)),0.25,STEEL,(1,1,1),12)
if SC==1:      # today's classroom: rows of desks, the bell rings, bar shadows from the window frames across the floor
    classroom(); rows(skip=(1,1)); desk(Vector((0,1,0.3)))
    seated(Vector((0,2.8,SEATZ)))
    bell(Vector((6,16.3,13)),ring=T)
    C=(Vector((12,-26,16)).lerp(Vector((5,-17,11)),e),Vector((-3,1,2)),30); FST=6.0
elif SC==2:    # back to 1763: old benches, a king with a crown stamps the decree
    classroom(old=True,bars=0.4); rows(old=True)
    PE=human("man",(7,-5,0.3),yaw=-35,s=U,frame=20,suffix="king"); rig=rig_of(PE); bpy.context.view_layer.update()
    hd=rig.matrix_world@rig.pose.bones['head'].tail
    bpy.ops.mesh.primitive_torus_add(major_radius=0.55,minor_radius=0.12,location=tuple(hd+Vector((0,0,-0.12)))); put(bpy.context.object,GOLD)
    for k in range(6):
        a=k*math.pi/3; p=hd+Vector((0.55*math.cos(a),0.55*math.sin(a),-0.07))
        bpy.ops.mesh.primitive_cone_add(radius1=0.15,radius2=0.0,depth=0.6,location=tuple(p+Vector((0,0,0.3)))); put(bpy.context.object,GOLD)
    sh_=rig.matrix_world@rig.pose.bones['spine_03'].head if 'spine_03' in rig.pose.bones else hd-Vector((0,0,1.5))
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=1.7,radius2=0.9,depth=sh_.z-0.3,location=(sh_.x,sh_.y,0.3+(sh_.z-0.3)/2),end_fill_type='NOTHING'); rb=bpy.context.object; put(rb,CAPE)
    rb.modifiers.new("s","SOLIDIFY").thickness=0.06
    # a royal cape over the shoulders, open at the front so the jacket reads as a doublet, with an ermine collar
    nk=rig.matrix_world@rig.pose.bones['neck_01'].head if 'neck_01' in rig.pose.bones else hd-Vector((0,0,0.6))
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=1.75,radius2=0.62,depth=nk.z-0.4,location=(nk.x,nk.y,0.4+(nk.z-0.4)/2),end_fill_type='NOTHING'); cp=bpy.context.object
    import bmesh as _bm; bm_=_bm.new(); bm_.from_mesh(cp.data)
    fw=Vector((-0.58,-0.81,0)).normalized()
    _bm.ops.delete(bm_,geom=[f for f in bm_.faces if Vector((f.calc_center_median().x,f.calc_center_median().y,0)).normalized().dot(fw)>0.55],context='FACES')
    bm_.to_mesh(cp.data); bm_.free(); put(cp,CAPE); cp.modifiers.new("s","SOLIDIFY").thickness=0.08
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62,minor_radius=0.2,location=tuple(nk)); put(bpy.context.object,simple("ermine",(0.92,0.90,0.86),0.9,0.0))
    hr=rig.matrix_world@rig.pose.bones['hand_r'].tail
    sweep([hr+Vector((0,0,-1.2)),hr+Vector((0,0,2.6))],0.09,0,8,False,"sceptre",(GOLD,None)); sph(hr+Vector((0,0,2.8)),0.3,GOLD,(1,1,1),16)
    desk(Vector((3,-9,0.3)),0.0,old=True)
    # the decree on a wooden easel facing us: the year big on it
    for dx in (-1.6,1.6): sweep([Vector((2+dx,-6.5,0.3)),Vector((2+dx*0.6,-6.1,8.5))],0.12,0,6,False,"easel",(OLD,None))
    box("decree",(2,-6.6,6.4),(4.2,0.05,3.2),PAPER,0.02,rot=(-0.12,0,0))
    text3d("1763",(2,-6.75,6.8),1.3,INK,rot=(math.pi/2-0.12,0,0),ext=0.03)
    for j in range(3): box("dl%d"%j,(2,-6.72,5.9-0.5*j),(3.0,0.02,0.1),INK,0.0,rot=(-0.12,0,0))
    st_=sm((T-0.3)/0.2)*(1-sm((T-0.6)/0.2)); sz=4.2+2.5*(1-st_)
    box("stampbase",(4.0,-9.3,sz),(1.4,1.0,0.35),OLD,0.05); box("stampink",(4.0,-9.3,sz-0.2),(1.3,0.9,0.06),RED,0.0)
    sweep([Vector((4.0,-9.3,sz+0.2)),Vector((4.0,-9.3,sz+1.6))],0.22,0,10,False,"stamphandle",(OLD,None))
    if T>0.5: box("stampmark",(4.0,-9.3,4.13),(1.2,0.8,0.01),RED,0.0)
    if T<0.45: C=(Vector((-8,-26,13)).lerp(Vector((-4,-23,11)),T/0.45),Vector((4,-6,5)),34); FST=6.0
    else:                    # cut in close on the decree as the stamp comes down
        u=(T-0.45)/0.55; C=(Vector((-2,-17,9)).lerp(Vector((0,-15,8)),u),Vector((2.6,-7,5.4)),42); FST=3.0
elif SC==3:    # the system: a curriculum book for every grade, a state exam, a teacher in training
    box("book",(0,0,0.6),(16,11,1.2),simple("bookcover",(0.25,0.08,0.06),0.6,0.0),0.2)
    ang=math.radians(170*e)
    for k,(sx) in enumerate((-1,1)):
        box("page%d"%k,(sx*4.0,0,1.3),(7.8,10.6,0.12),PAPER,0.05)
    for j in range(8): box("line%d"%j,(4.0,-4+j*1.0,1.38),(6.0,0.12,0.02),INK,0.0)
    text3d("1"[::-1],(-4.5,3.5,1.4),1.8,INK,rot=(0,0,0),ext=0.02)
    ex=box("exam",(11,-7,0.1+0.5*(1-e)),(6,8,0.06),PAPER,0.02,rot=(0,0,0.25))
    CHK=simple("checkred",(0.8,0.05,0.05),0.5,0.0)
    for j in range(4):
        if T>0.25+0.15*j: sweep([Vector((9.4+0.1*j,-9.5+1.6*j,0.2)),Vector((9.9,-10+1.6*j,0.2)),Vector((10.8,-8.8+1.6*j,0.2))],0.09,0,6,False,"check",(CHK,None))
    C=(Vector((2,-18,24)).lerp(Vector((1,-14,20)),e),Vector((4,-3,0)),34); FST=10.0
elif SC==4:    # 1843: a small ship crosses the sea on our table, a man in a top hat on deck
    SEA=nmat("seawater",[(0.3,(0.02,0.12,0.22)),(0.8,(0.05,0.25,0.38))],scale=2.0,rough=0.15,bump=1.2,bscale=8.0)
    box("sea",(0,0,0.3),(60,36,0.6),SEA,0.1)
    for k in range(30):
        rr_=random.Random(k); wx=rr_.uniform(-28,28); wy=rr_.uniform(-16,16)
        sph(Vector((wx,wy,0.62)),rr_.uniform(0.6,1.4),simple("seafoam",(0.85,0.92,0.95),0.5,0.0),(2.2,0.25,0.06),12)
    x=-14+26*e
    HULL=nmat("hullwood",[(0.3,(0.25,0.14,0.07)),(0.8,(0.38,0.22,0.11))],scale=6.0,rough=0.7,bump=0.6)
    bm=bmesh.new(); secs=[]
    for i in range(13):
        u=i/12; X=x-7+14*u; w=2.4*math.sin(math.pi*min(1,u*1.15))**0.6+0.05; d=1.9*(0.6+0.4*math.sin(math.pi*u))
        ring=[]
        for j in range(9):
            a_=math.pi*j/8; ring.append(bm.verts.new((X,-w*math.cos(a_),2.9-d*math.sin(a_)*(0.8+0.2*math.sin(a_)))))
        secs.append(ring)
    for i in range(12):
        for j in range(8): bm.faces.new((secs[i][j],secs[i+1][j],secs[i+1][j+1],secs[i][j+1]))
    hl=from_bm(bm,"hull",[HULL],True,0); hl.modifiers.new("s","SOLIDIFY").thickness=0.2
    box("deck",(x,0,2.85),(13,4.2,0.2),OLD,0.05)
    for mx in (-3,3): sweep([Vector((x+mx,0,2.9)),Vector((x+mx,0,15))],0.18,0,8,False,"mast",(OLD,None))
    SAIL=nmat("sailcloth",[(0.3,(0.85,0.82,0.74)),(0.8,(0.94,0.92,0.85))],scale=30.0,rough=0.9,bump=0.5)
    for mx in (-3,3):
        bpy.ops.mesh.primitive_plane_add(size=1,location=(x+mx+0.3,0,9),rotation=(math.pi/2,0,math.pi/2)); sl=bpy.context.object; sl.scale=(4.2,5.5,1); put(sl,SAIL)
        sl.data.update(); bpy.context.view_layer.objects.active=sl
        for v in sl.data.vertices: pass
        sb=sl.modifiers.new("sub","SUBSURF"); sb.levels=3; sb.subdivision_type='SIMPLE'
        dsp=sl.modifiers.new("w","SIMPLE_DEFORM"); dsp.deform_method='BEND'; dsp.angle=0.6; dsp.deform_axis='Z'
        sl.modifiers.new("t","SOLIDIFY").thickness=0.05
    PE=human("man",(x+4,0.5,3.0),yaw=-90,s=U*0.55,frame=20,suffix="mann"); rig=rig_of(PE); bpy.context.view_layer.update()
    hd=rig.matrix_world@rig.pose.bones['head'].tail
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.4,depth=1.0,location=tuple(hd+Vector((0,0,0.5)))); put(bpy.context.object,INK)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.7,depth=0.06,location=tuple(hd+Vector((0,0,0.05)))); put(bpy.context.object,INK)
    text3d("1843",(x+2,-9,1.2),2.0,simple("numwhite",(0.95,0.95,0.92),0.4,0.0),rot=(1.2,0,0),ext=0.15)
    C=(Vector((x+18,-30,10)),Vector((x,0,5)),34); FST=10.0
    aim(light('AREA',(-20,-25,35),20000,(1.0,0.90,0.75),20),(0,0,0))
elif SC==5:    # the model spreads: small schoolhouses pop up across a map
    SEA=simple("mapsea",(0.10,0.28,0.45),0.6,0.0)
    box("mapbase",(0,0,0.2),(56,32,0.4),SEA,0.1)
    LAND=nmat("mapland",[(0.3,(0.45,0.55,0.30)),(0.8,(0.60,0.68,0.40))],scale=3.0,rough=0.8,bump=0.6)
    r=random.Random(3)
    for (cx,cy,rx,ry,sd_) in ((-16,4,7,8,1),(-12,-9,4,6,2),(4,6,6,5,3),(6,-6,4,7,4),(18,6,8,6,5),(20,-10,4,3,6)):
        bm=bmesh.new(); ring=[]
        for j in range(64):
            a_=2*math.pi*j/64; f=1+0.28*noise.noise(Vector((math.cos(a_)*1.5+sd_,math.sin(a_)*1.5,sd_)))+0.12*noise.noise(Vector((math.cos(a_)*4+sd_,math.sin(a_)*4,2*sd_)))
            ring.append(bm.verts.new((cx+rx*f*math.cos(a_),cy+ry*f*math.sin(a_),0.42)))
        fc=bm.faces.new(ring); bmesh.ops.extrude_face_region(bm,geom=[fc]); bmesh.ops.translate(bm,verts=[v for v in bm.verts if v not in ring],vec=(0,0,0.35))
        ld=from_bm(bm,"land",[LAND],True,0); bv=ld.modifiers.new("b","BEVEL"); bv.width=0.15; bv.segments=2
    HOUSE=nmat("schoolred",[(0.3,(0.55,0.18,0.12)),(0.8,(0.70,0.26,0.18))],scale=10.0,rough=0.7,bump=0.6)
    spots=[(-16,6),(-14,0),(-11,-9),(3,7),(6,4),(6,-5),(17,8),(20,4),(20,-10),(-18,9)]
    for i,(sx_,sy_) in enumerate(spots):
        k=sm((T-0.05*i)/0.15)
        if k<0.02: continue
        box("school%d"%i,(sx_,sy_,0.77+0.9*k),(3.2*k,2.4*k,1.8*k),HOUSE,0.05)
        sweep([Vector((sx_+1.2*k,sy_,0.77+1.8*k)),Vector((sx_+1.2*k,sy_,0.77+4.2*k))],0.06,0,6,False,"flagpole",(STEEL,None))
        box("flag%d"%i,(sx_+1.9*k,sy_,0.77+3.8*k),(1.3*k,0.05,0.8*k),simple("flagw",(0.9,0.9,0.95),0.6,0.0),0.0)
        bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=2.3*k,radius2=0,depth=1.4*k,location=(sx_,sy_,0.77+1.8*k+0.7*k),rotation=(0,0,math.pi/4)); put(bpy.context.object,simple("roofgrey",(0.25,0.25,0.27),0.6,0.0))
    C=(Vector((0,-30,50)).lerp(Vector((0,-26,44)),e),Vector((0,-1,0)),30); FST=14.0
    aim(light('AREA',(-20,-25,35),20000,(1.0,0.90,0.75),25),(0,0,0))
elif SC==6:    # "made to produce obedient workers": the classroom on a conveyor belt with gears, then the MYTH stamp
    BELT=simple("beltrubber",(0.08,0.08,0.09),0.7,0.0)
    box("belt",(0,0,1.0),(46,8,0.6),BELT,0.1)
    for k in range(-5,6):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.7,depth=8.4,location=(k*4.2,0,0.6),rotation=(math.pi/2,0,0)); put(bpy.context.object,STEEL)
    off=(T*8)%8
    for k in range(-3,4):
        desk(Vector((k*8+off-4,0,1.3)),0.0)
    G=simple("gearsteel",(0.45,0.46,0.48),0.35,0.0,metal=1.0)
    for (gx,gz,rr_,sp) in ((-14,9,4,1),(-6,11,2.6,-1.6),(8,10,3.5,1.2)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=rr_,depth=0.8,location=(gx,6,gz),rotation=(math.pi/2,T*sp*3,0)); put(bpy.context.object,G)
        for t_ in range(14):
            a=t_*2*math.pi/14+T*sp*3
            box("tooth",(gx+(rr_+0.3)*math.cos(a),6,gz+(rr_+0.3)*math.sin(a)),(0.7,0.8,0.7),G,0.05,rot=(0,-a,0))
    k=sm((T-0.6)/0.12)
    if k>0.01:
        st=(text3d("MYTH",(0,-5,4+8*(1-k)),3.4*(1.4-0.4*k),RED,rot=(1.3,0,0.1),font="rubik-la.ttf",ext=0.3) if os.environ.get("EN") else text3d("סותימ"[::-1][::-1],(0,-5,4+8*(1-k)),4.0*(1.4-0.4*k),RED,rot=(1.3,0,0.1),font="rubik-he.ttf",ext=0.3))   # EN=1: English version
    C=(Vector((4,-34,16)).lerp(Vector((0,-28,13)),e),Vector((0,0,5)),34); FST=10.0
    aim(light('AREA',(-20,-25,35),18000,(1.0,0.90,0.75),25),(0,0,0))
elif SC==7:    # Mann's warning: a letter, the word "obedience" gets crossed out
    box("letter",(0,0,0.1),(14,18,0.06),PAPER,0.02,rot=(0,0,0.08))
    for j in range(9): box("ln%d"%j,(0.8,6-j*1.4,0.15),(9.5 if j%3 else 7,0.14,0.02),INK,0.0,rot=(0,0,0.08))
    w=(text3d("OBEDIENCE",(0,-6.5,0.2),1.45,INK,rot=(0,0,0.08),font="rubik-la.ttf",ext=0.05) if os.environ.get("EN") else text3d("תויצ"[::-1][::-1],(0,-6.5,0.2),2.4,INK,rot=(0,0,0.08),font="rubik-he.ttf",ext=0.05))
    k=sm((T-0.35)/0.3)
    if k>0.01: box("strike",(-2.2+2.2*k,-6.3,0.4),(4.4*k+0.01,0.35,0.08),RED,0.03,rot=(0,0,0.08))
    text3d("1844",(4.2,7.5,0.2),1.2,INK,rot=(0,0,0.08),ext=0.04)
    C=(Vector((3,-18,22)).lerp(Vector((1,-14,17)),e),Vector((0,-3,0)),36); FST=8.0
    aim(light('AREA',(-15,-20,30),12000,(1.0,0.92,0.80),15),(0,0,0))
elif SC==8:    # back in today's classroom: the bar shadows slowly fade
    classroom(bars=1.0-0.85*e); rows(skip=[(1,1),(0,1)]); desk(Vector((0,1,0.3)))
    seated(Vector((0,2.8,SEATZ)),frame=20+int(T*10))
    aim(light('AREA',(0,-20,18),3000+6000*e,(1.0,0.92,0.82),18),(0,2,4))
    C=(Vector((0,-14,8)).lerp(Vector((0,-9,7)),e),Vector((0,2.5,6)),40); FST=3.0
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
