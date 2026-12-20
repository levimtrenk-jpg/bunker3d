# Umbrella -> car: "you only had an umbrella... and built a car" (line A). SCN = line of the script (1..11), CT = 0..1.
# A small rainy street on our giant table; the teen at 5x stands in it. One contraption grows round him, a stage per line.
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

GLOSS_OK=GLOSS_OK+("plastic","glass","wet","chrome","lamp","puddle","rain","paint")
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


FLOORZ=-18.0
SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)
U=5.0                     # 1 m = 5 units (teen at 5x)
GZ=0.35                   # street surface height on the table
# ---------------- materials ----------------
ASPH=nmat("wetasphalt",[(0.3,(0.05,0.05,0.06)),(0.8,(0.13,0.13,0.14))],scale=30.0,rough=0.35,bump=0.9,bscale=260.0)
CURB=nmat("curbstone",[(0.3,(0.42,0.41,0.39)),(0.8,(0.56,0.55,0.52))],scale=6.0,rough=0.8,bump=0.7,bscale=120.0)
PUD=simple("puddlewater",(0.02,0.03,0.04),0.02,0.0,coat=1.0)
CANOPY=nmat("umbrellacloth",[(0.3,(0.55,0.04,0.05)),(0.8,(0.72,0.08,0.08))],scale=40.0,rough=0.6,bump=0.4,bscale=300.0)
RIB=simple("chromerib",(0.75,0.75,0.78),0.25,0.0,metal=1.0)
def plastic_mat(fog):
    m,nt,b=NM("plasticwall%d"%int(fog*100))
    b.inputs["Base Color"].default_value=(0.92,0.94,0.96,1); b.inputs["Roughness"].default_value=0.05+0.6*fog
    b.inputs["Transmission Weight"].default_value=1.0-0.75*fog; b.inputs["IOR"].default_value=1.35; b.inputs["Alpha"].default_value=0.35+0.6*fog
    return m
GLASS=simple("glasswin",(0.85,0.92,0.95),0.04,0.0); GLASS.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value=1.0
TARP=nmat("tarppanel",[(0.3,(0.38,0.40,0.30)),(0.8,(0.48,0.50,0.38))],scale=50.0,rough=0.85,bump=0.6,bscale=200.0)
RUBBER=simple("tirerubber",(0.03,0.03,0.03),0.75,0.0)
RIM=simple("chromerim",(0.70,0.70,0.72),0.2,0.0,metal=1.0)
ENG=nmat("enginepaint",[(0.3,(0.10,0.12,0.14)),(0.8,(0.18,0.20,0.22))],scale=20.0,rough=0.45,bump=0.5)
WOOD=nmat("woodboard",[(0.3,(0.36,0.22,0.12)),(0.8,(0.52,0.34,0.18))],scale=6.0,rough=0.7,bump=0.6)
LAMP=simple("lampglow",(1.0,0.95,0.8),0.2,0.0,emit=(1.0,0.92,0.75),es=8.0)
RAIN=simple("raindrop",(0.8,0.88,1.0),0.1,0.0,emit=(0.75,0.85,1.0),es=0.25); RAIN.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.45
def street(night=False):
    box("road",(0,0,GZ/2),(60,22,GZ),ASPH,0.05)
    for y in (-11.6,11.6): box("curb",(0,y,GZ+0.25),(60,1.4,0.9),CURB,0.15)
    r=random.Random(4)
    for i in range(9):
        sph(Vector((r.uniform(-26,26),r.uniform(-9,9),GZ+0.01)),r.uniform(0.8,2.0),PUD,(1.7,1.0,0.01),32)
    for k in range(-9,10): box("lane",(k*3.2,0,GZ+0.005),(1.6,0.25,0.02),simple("lanepaint",(0.85,0.82,0.70),0.6,0.0),0.0)
    px=-22; sweep([Vector((px,12.5,GZ)),Vector((px,12.5,GZ+22)),Vector((px+3,12.5,GZ+23.5))],0.25,0,12,False,"lamppost",(simple("postpaint",(0.12,0.13,0.14),0.4,0.3,metal=0.6),None))
    lp=Vector((px+3.4,12.5,GZ+23.1)); sph(lp,0.7,LAMP if night else simple("lampoff",(0.9,0.9,0.85),0.3,0.0),(1,1,0.5),16)
    if night: aim(light('SPOT',tuple(lp),9000,(1.0,0.80,0.55),2.0),(px+4,8,0))
def rain(n=500,box_=((-30,-14,0),(30,14,30)),T=0.0,seed=1,hole=None):
    r=random.Random(seed)
    for i in range(n):
        x=r.uniform(box_[0][0],box_[1][0]); y=r.uniform(box_[0][1],box_[1][1]); z0=r.uniform(0,1)
        z=box_[0][2]+((z0-T*3.0)%1.0)*(box_[1][2]-box_[0][2])
        if hole and (x/hole[0])**2+(y/hole[1])**2<1.0 and z<hole[2]: continue
        o=sweep([Vector((x+0.15,y,z+1.3)),Vector((x,y,z))],0.018,0,5,False,"rain",(RAIN,None)); o.visible_shadow=False
def ripples(T,n=25,seed=3):
    r=random.Random(seed); m=simple("ripplering",(0.75,0.82,0.9),0.2,0.0,emit=(0.6,0.7,0.85),es=0.12)
    for i in range(n):
        x=r.uniform(-26,26); y=r.uniform(-10,10); u=(T*2.5+r.random())%1.0
        bpy.ops.mesh.primitive_torus_add(major_radius=0.2+1.1*u,minor_radius=0.015*(1-u)+0.004,location=(x,y,GZ+0.02),major_segments=32,minor_segments=6)
        put(bpy.context.object,m); bpy.context.object.visible_shadow=False
TEEN_EXTRA=[]; STEER=[]; STEER_C=[]
def teen(loc,yaw=90,frame=20,hands="umbrella"):
    before=set(bpy.data.objects)
    PE=human("boy",loc,yaw=yaw,s=U,frame=frame,suffix="teen",outfit=True); rig=rig_of(PE)
    TEEN_EXTRA[:]=[o for o in bpy.data.objects if o not in before and o.parent is None and o is not PE]   # cap etc. live in world space
    if hands=="umbrella": arm_to(rig,'r',(-0.30,-0.12,1.12),(-0.16,-0.30,1.32),"umb")
    elif hands=="wheel":
        for sd_,sx in (('l',1),('r',-1)): arm_to(rig,sd_,(sx*0.26,-0.25,1.05),(sx*0.18,-0.50,1.20),"whl")
    bpy.context.view_layer.update(); return PE,rig
def hand_r(rig): return rig.matrix_world@rig.pose.bones['hand_r'].tail
def wheel_at(c,r=1.8,spin=0.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=r*0.72,minor_radius=r*0.28,location=tuple(c),rotation=(math.pi/2,0,0),major_segments=48,minor_segments=16); put(bpy.context.object,RUBBER)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r*0.5,depth=0.5,location=tuple(c),rotation=(math.pi/2,0,0)); put(bpy.context.object,RIM)
    for k in range(5):
        a=spin+k*2*math.pi/5; d=Vector((math.cos(a),0,math.sin(a)))
        sweep([c+Vector((0,-0.3,0)),c+d*r*0.45+Vector((0,-0.3,0))],0.08,0,6,False,"spoke",(RIM,None))
def contraption(st,hand=None,spin=0.0,night=False,wipe=0.0,lift=0.0):
    """everything built round the teen so far; st = stage 0..9 (fractions grow the next part). Car faces +x."""
    L_,W_,H_=20.0,10.0,10.5
    base=GZ+lift
    R=3.0+3.8*sm(st-1)                                    # umbrella canopy radius: widens in stage 1
    top=base+H_
    # canopy (dome) + ribs + pole
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=48,ring_count=24,location=(0,0,top-0.5)); cp=bpy.context.object
    cp.scale=(R*(1+0.45*sm(st-2)),R,1.6+0.6*sm(st-2)); put(cp,CANOPY)
    bm=bmesh.new(); bm.from_mesh(cp.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-0.02],context='VERTS'); bm.to_mesh(cp.data); bm.free()
    sx_=R*(1+0.45*sm(st-2))
    for k in range(8):
        a=k*math.pi/4; pts=[Vector((sx_*math.cos(a)*u,R*math.sin(a)*u,top-0.5+(1.6+0.6*sm(st-2))*math.sqrt(max(0,1-u*u))+0.03)) for u in [j/10 for j in range(11)]]
        sweep(pts,0.06,0,6,False,"rib",(RIB,None))
    if st<6.5 and hand is not None:
        hx,hy,hz=hand.x,hand.y,hand.z
        sweep([Vector((0,0,top+1.2)),Vector((0,0,top-0.6)),Vector((hx,hy,hz+0.4))],0.09,0,8,False,"pole",(RIB,None))
        sweep([Vector((hx,hy,hz+0.4)),Vector((hx,hy,hz-0.5)),Vector((hx+0.45,hy,hz-0.8)),Vector((hx+0.75,hy,hz-0.5))],0.15,0,8,False,"handle",(simple("handlewood",(0.25,0.12,0.05),0.5,0.0),None))
    # walls: clear plastic hanging from the rim, fogging up in stage 3, windows cut in stage 4
    hw=(H_-0.8)*sm(st-2)
    if hw>0.05:
        fog=sm((st-3)/0.6)*(1-0.0) if st<4 else 1.0
        wm=plastic_mat(fog) if st<4 else TARP
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1,depth=hw,end_fill_type='NOTHING',location=(0,0,top-0.5-hw/2)); w=bpy.context.object
        w.scale=(sx_*0.97,R*0.97,1); put(w,wm); sol=w.modifiers.new("t","SOLIDIFY"); sol.thickness=0.08
        if st>=4:
            k_=sm(st-4)
            for (cx,cy,ww,hh,zc) in ((sx_*0.9,0,2.2*k_,4.6*k_,7.4),(0,-R*0.95,7.0*k_,3.2*k_,6.6),(0,R*0.95,7.0*k_,3.2*k_,6.6)):
                if ww<0.05: continue
                cut=box("wincut",(cx,cy,base+zc),(ww if cy else 3.0,3.0 if cy else ww*2.6,hh),GLASS,0.1)
                bo=w.modifiers.new("b","BOOLEAN"); bo.operation='DIFFERENCE'; bo.object=cut; cut.hide_render=True
                pane=box("pane",(cx,cy,base+zc),((ww if cy else 0.06),(0.06 if cy else ww*2.6),hh),GLASS,0.0)
                pane.visible_shadow=False
        # rain drops on the glass/plastic
        r=random.Random(9)
        for i in range(60 if st<5 else 30):
            a=r.uniform(-1.2,1.2); z=r.uniform(top-0.5-hw,top-1)
            sph(Vector((sx_*0.99*math.cos(a)+0.05,R*0.99*math.sin(a),z)),r.uniform(0.05,0.13),simple("waterdrop",(0.9,0.95,1.0),0.02,0.0,coat=1.0),(1,1,1.4),8)
    # wiper: a stick over the front window
    if st>=4.6:
        a=math.radians(-60+120*(0.5+0.5*math.sin(wipe*6.28)))
        pv=Vector((sx_*0.98,0,base+4.4)); tip=pv+Vector((0,math.sin(a),math.cos(a)))*3.6
        sweep([pv,tip],0.08,0,8,False,"wiper",(simple("wiperblack",(0.03,0.03,0.03),0.5,0.0),None))
    # floor board + wheels
    if st>=5:
        k_=sm((st-5)/0.6)
        box("floorboard",(0,0,base+0.25),(sx_*1.9,R*1.9,0.5),WOOD,0.08)
        for (wx,wy) in ((-sx_*0.62,-R*0.98),(sx_*0.62,-R*0.98),(-sx_*0.62,R*0.98),(sx_*0.62,R*0.98)):
            wheel_at(Vector((wx,wy*(0.85+0.15*k_),GZ+1.8*max(k_,0.05))),1.8*max(k_,0.05),spin)
    # engine at the back + exhaust
    if st>=6.4:
        k_=sm((st-6.4)/0.5)
        eb=box("engine",(-sx_*0.85-1.6*k_,0,base+2.2),(3.2*k_+0.01,4.2,3.2),ENG,0.25)
        for j in range(5): box("fin%d"%j,(-sx_*0.85-1.6*k_,-1.6+0.8*j,base+3.9),(3.0*k_+0.01,0.15,0.5),RIB,0.03)
        ex=Vector((-sx_*0.85-3.2*k_,1.4,base+1.0)); sweep([ex+Vector((1,0,0)),ex],0.25,0,10,False,"exhaust",(RIB,None))
        if SC>=7:
            for j in range(6):
                u=((T*1.5+j/6)%1.0); sm_=simple("exsmoke%d"%j,(0.6,0.6,0.62),0.9,0.0); sm_.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=0.28*(1-u)
                sph(ex+Vector((-1.5-6*u,1.2*u+0.6*math.sin(j*2.1),2.2*u+0.4*math.cos(j*1.3))),0.35+1.2*u,sm_,(1,1,1),12)
    # steering wheel
    if st>=7.2:
        k_=sm((st-7.2)/0.4); _b4=set(bpy.data.objects)
        c_=Vector((3.0,0,base+6.0))
        bpy.ops.mesh.primitive_torus_add(major_radius=1.1*k_+0.01,minor_radius=0.14,location=tuple(c_),rotation=(0,math.radians(65),0)); put(bpy.context.object,simple("steerblack",(0.04,0.04,0.04),0.45,0.0))
        sweep([c_,c_+Vector((1.4,0,-1.5))],0.12,0,8,False,"column",(RIB,None))
        STEER[:]=[o for o in bpy.data.objects if o not in _b4]; STEER_C[:]=[c_.copy()]
    # headlights
    if st>=8.2:
        k_=sm((st-8.2)/0.3)
        for yy in (-R*0.55,R*0.55):
            p=Vector((sx_*0.98+0.4,yy,base+2.6))
            bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.7,depth=0.5,location=tuple(p),rotation=(0,math.pi/2,0)); put(bpy.context.object,RIB)
            sph(p+Vector((0.3,0,0)),0.6,simple("headlamp",(1,1,0.95),0.1,0.0,emit=(1.0,0.95,0.8),es=0.5+25*k_*(1 if night else 0.2)),(0.4,1,1),16)
            if night and k_>0.05: aim(light('SPOT',tuple(p+Vector((0.6,0,0))),25000*k_,(1.0,0.92,0.78),0.6),tuple(p+Vector((20,0,-2))))
    return sx_,R,base

stage_on(); NIGHT=SC in (9,)
street(night=NIGHT)
STG={1:(0,0),2:(1,1),3:(2,1),4:(3,1.5),5:(4.6,0.39),6:(5,1),7:(6,1),8:(7,1),9:(8,1),10:(9,0),11:(9,0)}
s0,ds=STG[SC]; st=s0+ds*T
lift=2.2*sm((st-5)/0.6)
hands="umbrella" if st<6.5 else "wheel"
PE,rig=teen((0.6,0,GZ+lift+(0.5 if st>=5 else 0.0)),yaw=90,frame=20,hands=hands)
if hands=="umbrella":      # stand him so the umbrella in his hand is right under the middle of the canopy
    h_=hand_r(rig); dx,dy=-h_.x,-h_.y
else: dx,dy=-1.5,0.0
PE.location.x+=dx; PE.location.y+=dy
for o in TEEN_EXTRA: o.location.x+=dx; o.location.y+=dy
bpy.context.view_layer.update()
sx_,R_,base=contraption(st,hand=hand_r(rig) if hands=="umbrella" else None,spin=-T*12 if SC in (8,10) else 0.0,night=NIGHT,wipe=T*2.2,lift=lift)
rain(420 if SC!=11 else 200,T=T,seed=SC,hole=(sx_*1.0,R_*1.0,base+10.5) if st>=2.6 else None)
ripples(T,seed=SC)
if NIGHT:
    W.node_tree.nodes["Background"].inputs[1].default_value=0.12
    for o in bpy.data.objects:
        if o.type=='MESH' and max(o.dimensions)>900: o.hide_render=True     # the studio dome: night falls
        if o.type=='LIGHT' and o.data.type!='SPOT': o.data.energy*=0.12
key=(1.0 if not NIGHT else 0.07)
aim(light('AREA',(-30,-30,40),16000*key,(0.80,0.88,1.0),20),(0,0,4))        # cool overcast key
aim(light('AREA',(30,25,20),6000*key,(1.0,0.80,0.60),14),(0,0,4))           # warm rim from behind
aim(light('AREA',(20,-35,10),3000*key,(0.85,0.90,1.0),20),(0,0,4))
if SC==2:      # wet feet: a puddle under him and splashes round his shoes
    sph(Vector((0.4,-0.3,GZ+0.01)),2.4,PUD,(1.5,1.0,0.01),32)
    r=random.Random(int(T*30)); DR=simple("splashdrop",(0.85,0.92,1.0),0.05,0.0,coat=1.0)
    for i in range(26):
        a=r.uniform(0,6.3); d=r.uniform(0.6,2.0); hgt=r.uniform(0.1,1.0)
        sph(Vector((0.4+d*math.cos(a),-0.3+d*math.sin(a),GZ+hgt)),r.uniform(0.05,0.12),DR,(1,1,1.3),8)
if SC==8 and T>0.55:        # brakes: sparks at the wheels
    SP=simple("sparkglow",(1,0.7,0.2),0.3,0.0,emit=(1.0,0.65,0.2),es=12.0); r=random.Random(int(T*40))
    for (wx,wy) in ((-sx_*0.62,-R_*0.98),(sx_*0.62,-R_*0.98)):
        for i in range(14):
            d=Vector((-r.uniform(0.5,3.5),r.uniform(-0.6,0.6),r.uniform(0.1,1.4)))
            sweep([Vector((wx,wy,GZ+0.2)),Vector((wx,wy,GZ+0.2))+d],0.03,0,4,False,"spark",(SP,None))
# cameras, one move per line
CAMS={1:((-14,-24,9),(-6,-20,8),(1,0,7),34),
      2:((6,-14,2.0),(4,-16,6),(1,0,2.5),30),
      3:((24,-26,8),(18,-28,12),(0,0,6),34),
      4:((26,-6,7),(22,-4,8),(0,0,7),38),
      5:((20,-8,8),(17,-6,8),(4,0,7),40),
      6:((-4,-30,4),(4,-28,3),(0,0,3),34),
      7:((-34,-18,6),(-30,-24,9),(-6,0,4),34),
      8:((10,-30,6),(28,-26,5),(4,0,4),32),
      9:((34,-14,5),(30,-20,7),(8,0,4),36),
      10:((16,-22,10),(34,-56,22),(0,0,5),34),
      11:((-5.5,2.6,12.6),(-4.5,2.0,12.2),(9,-0.5,9.8),28)}
if SC==11 and STEER:     # close-up from inside: the wheel sits right in his hands (hands grip the rim at 9 and 3)
    hl=rig.matrix_world@rig.pose.bones['hand_l'].tail; hr_=rig.matrix_world@rig.pose.bones['hand_r'].tail
    off=(hl+hr_)/2+Vector((0.35,0,-0.15))-STEER_C[0]
    for o in STEER: o.location+=off
    bpy.context.view_layer.update()
if SC==11:
    il=light('AREA',(-2,0,base+9.0),700,(1.0,0.85,0.65),3); aim(il,(2,0,base+7)); il.visible_transmission=False; il.visible_glossy=False
    aim(light('AREA',(10,-6,base+12),1500,(1.0,0.90,0.80),4),(1,0,base+9))     # soft light on his face through the windscreen      # warm light inside: he is dry
if NIGHT: os.environ.setdefault('EXP','-0.6')
c0,c1,tg,lens=CAMS[SC]; C=(Vector(c0).lerp(Vector(c1),e),Vector(tg),lens); FST=4.0 if SC!=11 else 2.0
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
