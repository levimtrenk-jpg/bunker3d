# Toast: "why does toast always land butter side down?" (line A). SCN = shot, CT = 0..1.
# Our set: the giant wooden table (top z=0, floor z=-18). The teen sits on a stool at it, 35x scale, so the table reads as his low table.
#  1 the teen at the table, his elbow nudges the plate, the buttered toast slides off and lands butter-down (splat)
#  2 the experiment: a floor covered with toasts, a counter rolls to 21,000, two out of three show the butter-down crust
#  3 close on the table edge: the toast tips over the edge around the edge line, starting to turn
#  4 side view slow motion: ghost copies along the fall, a dashed path, a half-circle gauge filling to 180 degrees
#  5 low on the floor: it lands butter-down, the butter squashes out
#  6 a 3 m tower beside the table with a measuring tape: from up there the toast turns a full circle and lands butter-up
#  7 back on the teen: he looks down at the toast, then at the table
#  8 the dark patch of dead bundles spreads; 9 back on the bus: he turns the volume up even more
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

GLOSS_OK=GLOSS_OK+("butter","plate","glaze","ghost","gauge","dash")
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

# ============================ toast ============================
TS=4.2; TT=0.55          # slice size and thickness (35x of 12 cm, 1.6 cm)
CRUMB=nmat("crumb",[(0.20,(0.62,0.36,0.12)),(0.45,(0.84,0.60,0.30)),(0.80,(0.93,0.78,0.50))],scale=7.0,rough=0.85,bump=1.0,bscale=160.0)   # pale golden crumb with darker toasted patches: reads apart from the wood
_cb=CRUMB.node_tree.nodes["Principled BSDF"]; _cb.inputs["Subsurface Weight"].default_value=0.15; _cb.inputs["Subsurface Radius"].default_value=(0.6,0.35,0.15)
CRUST=nmat("crust",[(0.3,(0.30,0.14,0.05)),(0.7,(0.42,0.22,0.08))],scale=14.0,rough=0.7,bump=0.8,bscale=120.0)
BUTTER=nmat("butter",[(0.3,(0.95,0.80,0.30)),(0.8,(1.0,0.88,0.42))],scale=3.0,rough=0.28,bump=0.35,bscale=30.0)
_bb=BUTTER.node_tree.nodes["Principled BSDF"]; _bb.inputs["Subsurface Weight"].default_value=0.5; _bb.inputs["Subsurface Radius"].default_value=(1.0,0.8,0.3); _bb.inputs["Coat Weight"].default_value=0.3
def slice_outline(n=48):
    """bread slice outline (x across, y up): straight sides and bottom, a domed top that overhangs a little"""
    pts=[]
    for i in range(n):
        u=i/n; a=2*math.pi*u
        x=math.cos(a); y=math.sin(a)
        x=math.copysign(abs(x)**0.35,x); y=math.copysign(abs(y)**(0.35 if y<0 else 0.8),y)
        if y>0: x*=1.0+0.08*y; y=y*1.05
        pts.append((x*TS/2,y*TS/2))
    return pts
def toast(name,butter=True,bitten=False,squash=0.0):
    """one toast slice in local space: centre at origin, butter on +Z face; crust round the rim, crumb faces"""
    bm=bmesh.new(); out=slice_outline(); r=random.Random(len(name))
    top=[bm.verts.new((x+0.03*noise.noise(Vector((x,y,1))),y,TT/2)) for x,y in out]
    bot=[bm.verts.new((x,y,-TT/2)) for x,y in out]
    ft=bm.faces.new(top); fb=bm.faces.new(bot[::-1]); ft.material_index=0; fb.material_index=0
    n=len(out)
    for i in range(n):
        f=bm.faces.new((bot[i],bot[(i+1)%n],top[(i+1)%n],top[i])); f.material_index=1
    bmesh.ops.inset_region(bm,faces=[ft],thickness=0.18,depth=-0.05)
    bmesh.ops.inset_region(bm,faces=[fb],thickness=0.18,depth=-0.05)
    o=from_bm(bm,name,[CRUMB,CRUST],True,0)
    md=o.modifiers.new("b","BEVEL"); md.width=0.08; md.segments=2
    if butter:
        # a soft irregular pat of butter melted into a thin layer
        bm2=bmesh.new(); k=40; ring=[]
        for i in range(k):
            a=2*math.pi*i/k; rr=TS*0.30*(1+0.18*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,3.1)))+0.6*squash)
            ring.append(bm2.verts.new((rr*math.cos(a)+0.1,rr*math.sin(a)-0.15,TT/2+0.02)))
        f2=bm2.faces.new(ring); bmesh.ops.extrude_face_region(bm2,geom=[f2])
        for v in bm2.verts:
            if v.co.z>TT/2+0.01 and v not in ring: pass
        bmesh.ops.translate(bm2,verts=[v for v in bm2.verts if v not in ring],vec=(0,0,0.10*(1-squash)))
        b_=from_bm(bm2,name+"butter",[BUTTER],True,0); md2=b_.modifiers.new("b","BEVEL"); md2.width=0.05; md2.segments=3
        sub=b_.modifiers.new("s","SUBSURF"); sub.levels=1; sub.render_levels=2
        b_.parent=o
    return o
def place(o,loc,rot):
    """rot = (x,y,z) euler of the slice; the slice lies flat with butter up at rot (0,0,0)"""
    o.location=loc; o.rotation_euler=rot; return o
PLATE=simple("plateceramic",(0.93,0.92,0.89),0.18,0.0,coat=0.8)
def plate(c):
    bm=bmesh.new(); prof=[(0.0,0.0),(2.6,0.0),(3.1,0.05),(3.9,0.38),(4.05,0.42),(3.95,0.30),(3.0,0.14),(0.0,0.14)]
    o=None
    import bpy as _b
    verts=[(x,0,z) for x,z in prof]
    me=bpy.data.meshes.new("plate"); me.from_pydata(verts,[(i,i+1) for i in range(len(verts)-1)],[]); o=bpy.data.objects.new("plate",me); link(o)
    sc=o.modifiers.new("sc","SCREW"); sc.steps=64; sc.render_steps=64; sc.use_merge_vertices=True
    o.location=c; o.data.materials.append(PLATE)
    for p in o.data.polygons: p.use_smooth=True
    return o
FLOORZ=-18.0
STEEL=simple("knifesteel",(0.80,0.80,0.82),0.22,0.0,metal=1.0)
def knife(c,yaw):
    k=box("knifeblade",tuple(c),(0.9,7.0,0.08),STEEL,0.04,rot=(0,0,yaw))
    h=box("knifehandle",tuple(c+Vector((-5.2*math.sin(yaw)*-1,-5.2*math.cos(yaw),0.15))),(1.1,4.0,0.5),simple("knifeh",(0.10,0.08,0.07),0.5,0.0),0.2,rot=(0,0,yaw))
def crumbs(c,n=40,rad=3.5,seed=3):
    r=random.Random(seed)
    for i in range(n):
        a=r.uniform(0,6.3); d=rad*r.random()**0.6
        sph(Vector((c.x+d*math.cos(a),c.y+d*math.sin(a),c.z+0.05)),r.uniform(0.07,0.2),CRUMB if i%3 else CRUST,(1,r.uniform(0.6,1),0.6),8)
EDGEY=-20.0     # front edge of our table (toward the camera)
def fall_pose(u,z0=0.0,z1=FLOORZ,turns=0.5,ex=0.0):
    """toast tipping off the front edge. u 0 = lying flat with its middle just past the edge, 1 = on the floor after `turns`.
    First 22%: it pivots on the edge line (outer side going down); then it falls freely, still spinning the same way.
    returns (centre, x-rotation); rotation +a tips the outer (-y) side down."""
    piv=Vector((ex,EDGEY,z0)); d=0.12*TS; h=TT/2
    def on_edge(a): return piv+Vector((0,-d*math.cos(a)-h*math.sin(a),-d*math.sin(a)+h*math.cos(a)))
    A0=math.radians(52)
    if u<0.22:
        a=A0*(u/0.22)**1.7; return on_edge(a),a
    v=(u-0.22)/0.78
    a=A0+(turns*2*math.pi-A0)*v
    c0=on_edge(A0); land=Vector((ex,EDGEY-2.6,z1+TT/2))
    return Vector((c0.x,c0.y+(land.y-c0.y)*v,c0.z+(land.z-c0.z)*v*v)),a
def sit_teen(loc,yaw=0,frame=20):
    PE=human("boy",loc,yaw=yaw,s=35.0,bvh='13_01',a=1822,frame=frame,suffix="teen",outfit=True)
    return PE,rig_of(PE)

SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)
def key_lights(c,k=1.0):
    aim(light('AREA',tuple(c+Vector((-30,-28,34))),14000*k,(1.0,0.86,0.68),18),tuple(c))
    aim(light('AREA',tuple(c+Vector((34,-20,10))),2600*k,(0.70,0.80,1.0),22),tuple(c))
    aim(light('AREA',tuple(c+Vector((10,30,22))),7000*k,(1.0,0.74,0.48),10),tuple(c))
stage_on()
TOASTP=Vector((-25.0,EDGEY+2.6,0.16))     # toast centre on the plate near the front edge
if SC==1:
    PE,rig=sit_teen((-38,-11,FLOORZ+0.50*35-19.95-9.0),yaw=90)     # on a stool past the left end of our table, facing along it; sits low so the table is at his chest
    for sd_,sx in (('l',1),('r',-1)): arm_to(rig,sd_,(sx*0.24,-0.28,0.86),(sx*0.14,-0.60,0.87),"table")   # forearms resting on the table
    STOOL=nmat("stoolw",[(0.3,(0.30,0.16,0.07)),(0.8,(0.46,0.27,0.13))],scale=8.0,rough=0.7,bump=0.6)
    pv=rig.matrix_world@rig.pose.bones['pelvis'].head; st=pv.z-0.10*35          # a low wooden stool under him
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=6.5,depth=1.6,location=(pv.x+0.8,pv.y,st-0.8)); put(bpy.context.object,STOOL)
    for k in range(4):
        a_=k*math.pi/2+math.pi/4; base=Vector((pv.x+0.8+5.4*math.cos(a_),pv.y+5.4*math.sin(a_),FLOORZ))
        sweep([base,Vector((pv.x+0.8+4.4*math.cos(a_),pv.y+4.4*math.sin(a_),st-1.4))],0.55,0,10,False,"stoolleg",(STOOL,None))
    u=sm((T-0.22)/0.70); push=sm(T/0.25)
    plate(Vector((-25.0,EDGEY+5.0-1.2*push,0.0)))
    if T<0.22: place(toast("toast1"),TOASTP+Vector((0,-2.0*push,0)),(0,0,0))
    else:
        c,a=fall_pose(u,ex=TOASTP.x); place(toast("toast1"),c,(a,0,0))
    knife(Vector((-21.5,EDGEY+6.5,0.12)),0.4); crumbs(Vector((-24,EDGEY+3.5,0.0)),18,2.5,7)
    if T>0.85: crumbs(Vector((TOASTP.x,EDGEY-2.6,FLOORZ)),30,3.8,9)
    cup=simple("mugglaze",(0.75,0.22,0.15),0.25,0.0,coat=0.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.6,depth=3.6,location=(-20,EDGEY+10,1.8)); put(bpy.context.object,cup)
    dn=sm((T-0.45)/0.45)    # the camera tips down after the falling toast
    C=(Vector((-6,-50,10))+Vector((-3,7,-3))*e+Vector((0,-6,-8))*dn,Vector((-30,EDGEY+4,4-5*e)).lerp(Vector((-25,EDGEY-3,FLOORZ+1)),dn),40); FST=3.0
    aim(light('AREA',(-10,-45,14),5000,(1.0,0.90,0.78),16),(-28,EDGEY,0))
    key_lights(Vector((-28,EDGEY,0)))
elif SC==2:     # the experiment: toasts all over the floor, two out of three butter-down
    r=random.Random(5); n=150
    for i in range(n):
        x=r.uniform(-60,60); y=r.uniform(-80,-24); down=(i%3)!=0
        o=toast("t%d"%i,squash=0.6 if down else 0.0); place(o,Vector((x,y,FLOORZ+TT/2+0.02)),(math.pi if down else 0,0,r.uniform(0,6.3)))
    for k in range(5):     # a few still in the air, spinning down onto the pile
        rr_=random.Random(40+k); x=rr_.choice((-1,1))*rr_.uniform(17,34); y=rr_.uniform(-70,-38); ph=(T*1.6+k*0.21)%1.0
        place(toast("air%d"%k),Vector((x,y,FLOORZ+2+34*(1-ph)**2)),(math.pi*ph*1.2+rr_.uniform(0,1),rr_.uniform(-0.3,0.3),rr_.uniform(0,6)))
    cnt=int(21000*sm(T/0.45)); cnt=min(21000,int(round(cnt/7))*7)
    NUM=simple("goldnum",(0.96,0.74,0.22),0.3,0.4,metal=0.5)
    text3d("{:,}".format(cnt),(0,-46,FLOORZ+26),10.0,simple("goldnum",(0.98,0.78,0.25),0.3,0.4,metal=0.4,emit=(1.0,0.75,0.25),es=0.6),rot=(1.25,0,0),ext=0.8)
    C=(Vector((0,-112,32))+Vector((0,8,-4))*e,Vector((0,-48,FLOORZ+8)),34); FST=6.0
    key_lights(Vector((0,-50,FLOORZ)),1.4)
elif SC==3:     # close on the edge: the toast tips around the edge line
    u=0.22*e
    c,a=fall_pose(u,ex=0.0); place(toast("toast3"),c,(a,0,0))
    EDGE=simple("edgeglow",(1.0,0.85,0.3),0.4,0.0,emit=(1.0,0.75,0.25),es=4.0*sm(T/0.3))
    sweep([Vector((-6,EDGEY-0.02,0.02)),Vector((6,EDGEY-0.02,0.02))],0.06,0,12,False,"edgeline",(EDGE,None))
    C=(Vector((6,EDGEY-9,6.5))+Vector((-2,1,-1))*e,Vector((0,EDGEY+0.5,-0.6)),46); FST=1.6
    aim(light('AREA',(4,EDGEY-12,10),2500,(1.0,0.92,0.80),8),(0,EDGEY,0))
    key_lights(Vector((0,EDGEY,0)),0.6)
elif SC==4:     # side view, slow motion: ghosts along the fall, a dashed path, the half-circle gauge to 180 degrees
    us=[0.0,0.25,0.45,0.62,0.78,0.92]
    GHOST=simple("ghosttoast",(0.90,0.80,0.60),0.5,0.0); GHOST.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.28
    now=0.12+0.86*e
    for k,u_ in enumerate(us):
        if u_>now: break
        c,a=fall_pose(u_); o=toast("g%d"%k,butter=True); place(o,c,(a,0,0)); o.data.materials[0]=GHOST; o.data.materials[1]=GHOST
    c,a=fall_pose(now); place(toast("live4"),c,(a,0,0))
    DASH=simple("dashline",(1,1,1),0.3,0.0,emit=(1,1,1),es=2.0)
    for j in range(0,40,2):
        if j/40>now: break
        p0,_=fall_pose(j/40); p1,_=fall_pose((j+1)/40); sweep([p0+Vector((3,0,0)),p1+Vector((3,0,0))],0.07,0,8,False,"dash",(DASH,None))
    ang=min(180,abs(math.degrees(a)))
    GA=simple("gaugearc",(1.0,0.82,0.25),0.3,0.0,emit=(1.0,0.75,0.2),es=3.0)
    pts=[Vector((1,EDGEY-6.8+3.0*math.cos(math.radians(t_)),-8+3.0*math.sin(math.radians(t_)))) for t_ in [ang*j/30 for j in range(31)]]
    if ang>2: sweep(pts,0.35,0,10,False,"gaugeA",(GA,None))
    text3d("%d°"%int(ang),(1,EDGEY-6.8,-8),1.7,simple("gaugetxt",(1,1,1),0.3,0.0,emit=(1,1,1),es=2.0),rot=(math.pi/2,0,math.pi/2),ext=0.15)
    C=(Vector((26,EDGEY-5,-6))+Vector((-3,0,-2))*e,Vector((0,EDGEY-3,-6-4*e)),34); FST=8.0
    aim(light('AREA',(30,EDGEY-10,4),6000,(1.0,0.90,0.75),14),(0,EDGEY-3,-8))
    key_lights(Vector((0,EDGEY,-8)),1.0)
elif SC==5:     # low on the floor: the landing, butter squashes out
    sq=sm((T-0.35)/0.3)
    if T<0.4: c,a=fall_pose(0.85+0.15*T/0.4)
    else: c,a=fall_pose(1.0)
    o=toast("toast5",squash=sq); place(o,c,(a,0,0.2))
    if sq>0.05:
        crumbs(Vector((c.x,c.y,FLOORZ)),45*1,4.5,11)
        SM=BUTTER
        o2=sph(Vector((c.x+0.4,c.y-0.3,FLOORZ+0.02)),TS*0.62*sq,SM,(1.25,1.0,0.025),32)
    C=(Vector((8,EDGEY-13,FLOORZ+4.0))+Vector((-2,2,-1))*e,Vector((0,EDGEY-3,FLOORZ+0.5)),40); FST=1.8
    aim(light('AREA',(6,EDGEY-12,FLOORZ+10),3000,(1.0,0.92,0.80),8),(0,EDGEY-3,FLOORZ))
    key_lights(Vector((0,EDGEY-3,FLOORZ)),0.7)
elif SC==6:     # a 3 m tower: the toast turns a full circle and lands butter-up
    TWR=nmat("towerwood",[(0.3,(0.40,0.24,0.12)),(0.8,(0.55,0.35,0.18))],scale=6.0,rough=0.6,bump=0.6)
    H=105.0; tx=-40.0
    box("tower",(tx,EDGEY+9,FLOORZ+H/2),(20,20,H),TWR,0.3)
    TAPE=simple("tapeyellow",(0.98,0.80,0.10),0.4,0.1)
    box("tape",(tx+6.5,EDGEY-1.2,FLOORZ+H/2),(2.6,0.3,H),TAPE,0.05)
    for k in range(0,4):
        z=FLOORZ+k*35; box("tick%d"%k,(tx+6.5,EDGEY-1.45,z),(3.4,0.2,0.35),simple("tick",(0.05,0.05,0.05),0.5,0.0),0.0)
        text3d("%d"%k,(tx+10.5,EDGEY-1.4,z+2.0),3.4,simple("tickn",(0.05,0.05,0.05),0.5,0.0),rot=(math.pi/2,0,0),ext=0.1)
    text3d("m",(tx+10.5,EDGEY-1.4,FLOORZ+H-6),3.4,simple("tickn2",(0.05,0.05,0.05),0.5,0.0),rot=(math.pi/2,0,0),ext=0.1)
    def tall_pose(u):
        c,a=fall_pose(u,z0=FLOORZ+H-18.0+18.0,z1=FLOORZ,turns=1.0,ex=0.0)
        return c+Vector((tx,-1,0)),a
    c,a=tall_pose(e); place(toast("toast6"),c,(a,0,0))
    fc=c
    C=(Vector((tx+24,EDGEY-46,fc.z+16)),Vector((tx,EDGEY-3,fc.z-3)),40); FST=10.0
    aim(light('AREA',(tx+20,EDGEY-40,fc.z+20),9000,(1.0,0.90,0.75),18),(tx,EDGEY-3,fc.z))
    key_lights(Vector((tx,EDGEY,FLOORZ+40)),1.8)
elif SC==7:     # back on the teen: he looks down at the toast, then up at the table
    PE,rig=sit_teen((-38,-11,FLOORZ+0.50*35-19.95-9.0),yaw=90,frame=20+int(T*20))
    for sd_,sx in (('l',1),('r',-1)): arm_to(rig,sd_,(sx*0.24,-0.28,0.86),(sx*0.14,-0.60,0.87),"table")
    STOOL=nmat("stoolw",[(0.3,(0.30,0.16,0.07)),(0.8,(0.46,0.27,0.13))],scale=8.0,rough=0.7,bump=0.6)
    pv=rig.matrix_world@rig.pose.bones['pelvis'].head; st=pv.z-0.10*35          # a low wooden stool under him
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=6.5,depth=1.6,location=(pv.x+0.8,pv.y,st-0.8)); put(bpy.context.object,STOOL)
    for k in range(4):
        a_=k*math.pi/2+math.pi/4; base=Vector((pv.x+0.8+5.4*math.cos(a_),pv.y+5.4*math.sin(a_),FLOORZ))
        sweep([base,Vector((pv.x+0.8+4.4*math.cos(a_),pv.y+4.4*math.sin(a_),st-1.4))],0.55,0,10,False,"stoolleg",(STOOL,None))
    c,a=fall_pose(1.0,ex=TOASTP.x); place(toast("toast7",squash=1.0),c,(a,0,0))
    h=rig.matrix_world@rig.pose.bones['head'].head
    C=(h+Vector((24,-14,0))+Vector((-4,3,0))*e,h+Vector((0,-2,-4+3*e)),46); FST=3.0
    key_lights(h,1.0)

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
