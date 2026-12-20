# Phone charging overnight: "your phone isn't really charging all night" (line A). SCN = line 1..8, CT = 0..1.
# A small bedroom on our giant table at night; a giant cut-away battery; a packed train carriage; the morning.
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
U=5.0           # 1 m = 5 units (people at 5x on the table)
GLOSS_OK=GLOSS_OK+("phone","screen","glass","chrome","lens","alu","lith","glow","moon","clock","bell","foil","pole","plug","cable","sky","knob","win")
NIGHT=SC in (1,5,6,7)
if NIGHT: os.environ.setdefault('STG','0.08')
def lerp(a,b,t): return a+(b-a)*t
def crv(P,n=6):
    """Catmull-Rom through the control points, so cables and haze bend smoothly"""
    P=[Vector(p) for p in P]; Q=[P[0]]+P+[P[-1]]; out=[]
    for i in range(1,len(Q)-2):
        p0,p1,p2,p3=Q[i-1],Q[i],Q[i+1],Q[i+2]
        for k in range(n):
            t=k/n; t2=t*t; t3=t2*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-1]); return out
def woodmat(name,cols,s=5.0,sx=0.12,rough=0.5,bump=0.12):
    """wood with real grain: noise stretched along x"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping")
    mp.inputs["Scale"].default_value=(s*sx,s,s); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=12.0,Roughness=0.62); L(nt,mp.outputs["Vector"],n.inputs["Vector"])
    cr=ramp(nt,cols); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=0.25
    bm=N(nt,"ShaderNodeBump",Strength=bump,Distance=0.01); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
# ---------------- materials ----------------
WOOD=woodmat("woodfurn",[(0.25,(0.20,0.11,0.05)),(0.55,(0.36,0.21,0.10)),(0.8,(0.46,0.29,0.15))])
FLOORW=woodmat("floorboards",[(0.25,(0.17,0.10,0.05)),(0.55,(0.30,0.19,0.10)),(0.8,(0.40,0.27,0.15))],s=3.0,sx=0.08,rough=0.6)
WALL=nmat("bedroomwall",[(0.3,(0.50,0.55,0.60)),(0.8,(0.56,0.61,0.66))],scale=4.0,rough=0.92,bump=0.08,bscale=300.0)
RUG=nmat("rugwool",[(0.3,(0.20,0.24,0.32)),(0.8,(0.30,0.34,0.44))],scale=40.0,rough=0.95,bump=0.9,bscale=900.0)
SHEET=nmat("sheetcotton",[(0.3,(0.70,0.73,0.78)),(0.8,(0.82,0.84,0.88))],scale=30.0,rough=0.9,bump=0.35,bscale=600.0)
BLANKET=nmat("blanketknit",[(0.3,(0.16,0.28,0.42)),(0.8,(0.24,0.38,0.54))],scale=60.0,rough=0.95,bump=0.8,bscale=900.0)
PILLOWM=nmat("pillowcotton",[(0.3,(0.80,0.82,0.85)),(0.8,(0.90,0.91,0.93))],scale=30.0,rough=0.9,bump=0.3,bscale=600.0)
ALU=simple("phonealu",(0.12,0.12,0.13),0.3,0.1,bscale=900.0,metal=0.85)
GLASSB=simple("phoneglass",(0.005,0.006,0.008),0.04,0.0,coat=1.0)
CABLE=nmat("cablewhite",[(0.3,(0.80,0.80,0.78)),(0.8,(0.88,0.88,0.86))],scale=80.0,rough=0.45,bump=0.1)
PLASTW=simple("plugwhite",(0.86,0.86,0.84),0.45,0.1)
WHT=simple("screenwhite",(1,1,1),0.3,0.0,emit=(0.95,0.97,1.0),es=1.6)
GRN=simple("screengreen",(0.2,1,0.3),0.3,0.0,emit=(0.25,1.0,0.35),es=1.8)
YELB=simple("screenbolt",(1,0.85,0.2),0.3,0.0,emit=(1.0,0.82,0.15),es=2.0)
CATH=nmat("cathode",[(0.3,(0.10,0.13,0.20)),(0.8,(0.20,0.25,0.36))],scale=14.0,detail=12.0,rough=0.85,bump=1.0,bscale=260.0)
GRAPH_S=0.0
SEPM=nmat("separator",[(0.3,(0.80,0.82,0.84)),(0.8,(0.92,0.93,0.94))],scale=50.0,rough=0.7,bump=0.4)
FOIL=simple("foilcopper",(0.78,0.42,0.22),0.3,0.1,metal=1.0); FOILA=simple("foilalu",(0.75,0.76,0.78),0.3,0.1,metal=1.0)
LITH=simple("lithion",(1.0,0.80,0.35),0.25,0.0,emit=(1.0,0.70,0.22),es=4.0)
LITHG=simple("lithgrey",(0.30,0.29,0.28),0.6,0.1)
POUCH=simple("pouchalu",(0.55,0.56,0.60),0.35,0.25,bscale=300.0,metal=0.8)
TRAINW=nmat("trainwall",[(0.3,(0.70,0.72,0.73)),(0.8,(0.80,0.82,0.83))],scale=8.0,rough=0.55,bump=0.1)
TRAINF=nmat("trainfloor",[(0.3,(0.18,0.19,0.21)),(0.8,(0.26,0.27,0.29))],scale=30.0,rough=0.8,bump=0.6)
SEATB=nmat("trainseat",[(0.3,(0.10,0.18,0.42)),(0.8,(0.16,0.26,0.55))],scale=60.0,rough=0.95,bump=1.0)
POLEY=simple("trainpole",(0.86,0.64,0.12),0.3,0.1,metal=0.7)
def txt(body,c,size,m,rot=(0,0,0),he=False):
    o=text3d(body[::-1] if he else body,Vector(c),size,m,rot=rot,font="rubik-he.ttf" if he else "rubik-la.ttf",ext=0.0)
    o.data.bevel_depth=0.0; o.data.extrude=0.0; return o
# ---------------- the phone ----------------
PH_W,PH_H,PH_D=0.075*U,0.155*U,0.008*U
def phone_at(c,rot,pct=62,clock="23:40",charging=True,bright=1.0,paused=False,M=None):
    """a modern phone lying screen up: aluminium frame, black glass, camera bump, lock screen with time and battery.
       rot = rotation about z (or a full world matrix M). Returns (root, screen centre, port point, port direction)."""
    root=bpy.data.objects.new("phoneroot",None); link(root); root.location=c; root.rotation_euler=(0,0,rot)
    if M is not None: root.matrix_world=M
    objs=[]
    objs.append(box("phonebody",(0,0,PH_D/2),(PH_W,PH_H,PH_D),ALU,0.012*U))
    objs.append(box("phonefront",(0,0,PH_D+0.0004*U),(PH_W*0.985,PH_H*0.99,0.0008*U),GLASSB,0.010*U))
    sm_=nmat("screenwall%d"%int(bright*10),[(0.2,(0.02,0.02,0.06)),(0.8,(0.05,0.06,0.16))],scale=1.2,rough=0.2,bump=0.0,emit=(0.10,0.14,0.40),es=0.55*bright)
    objs.append(box("phonescreen",(0,0,PH_D+0.0009*U),(PH_W*0.93,PH_H*0.955,0.0003*U),sm_,0.008*U))
    zt=PH_D+0.00125*U
    if bright>0.05:
        objs.append(txt(clock,(0,PH_H*0.26,zt),0.026*U,WHT))
        col=GRN if pct>=80 else WHT
        objs.append(txt("%d%%"%pct,(0.004*U,-PH_H*0.05,zt),0.014*U,col))
        bw=0.034*U; bh=0.007*U; by_=-PH_H*0.13
        for (dx,dy,sx,sy) in ((0,bh/2,bw,0.0007*U),(0,-bh/2,bw,0.0007*U),(-bw/2,0,0.0007*U,bh),(bw/2,0,0.0007*U,bh),(bw/2+0.0015*U,0,0.0012*U,bh*0.45)):
            objs.append(box("batframe",(dx,by_+dy,zt),(sx,sy,0.0002*U),WHT,0.0))
        f=bw*pct/100*0.9
        objs.append(box("batfill",(-bw/2+0.0012*U+f/2,by_,zt),(f,bh*0.70,0.0002*U),col,0.0))
        if charging:
            bolt=[(0.0022,0.0065),(-0.003,-0.0004),(0.0006,-0.0004),(-0.0022,-0.0065)]
            objs.append(sweep([Vector((-0.019*U+x*U,-PH_H*0.05+y*U,zt)) for x,y in bolt],0.0008*U,0,6,False,"bolt",(YELB,None)))
        if paused:
            for dx in (-0.0017,0.0017): objs.append(box("pausebar",(-0.020*U+dx*U,-PH_H*0.05,zt),(0.0012*U,0.006*U,0.0002*U),GRN,0.0))
    objs.append(box("cambump",(-PH_W*0.25,PH_H*0.36,-0.001*U),(0.030*U,0.030*U,0.002*U),ALU,0.006*U))
    for yy in (0.10,0.03): objs.append(box("sidebtn",(PH_W/2+0.0005*U,PH_H*yy,PH_D/2),(0.001*U,0.012*U,0.003*U),ALU,0.0005*U))
    objs.append(box("port",(0,-PH_H/2-0.0002*U,PH_D/2),(0.009*U,0.001*U,0.0025*U),simple("portblack",(0.01,0.01,0.01),0.5,0.0),0.0008*U))
    for o in objs: o.parent=root
    bpy.context.view_layer.update(); mw=root.matrix_world
    return root,mw@Vector((0,0,PH_D)),mw@Vector((0,-PH_H/2,PH_D/2)),(mw.to_3x3()@Vector((0,-1,0))).normalized()
def cable(P,glow=0.0):
    """USB-C plug at P[0] (pointing along P[0]->P[1]), a smooth cable through the control points, wall charger at the end"""
    P=[Vector(p) for p in P]; d=(P[1]-P[0]).normalized()
    o=box("usbplug",tuple(P[0]+d*0.011*U),(0.009*U,0.022*U,0.0055*U),PLASTW,0.002*U); o.rotation_euler=(0,0,math.atan2(d.y,d.x)-math.pi/2)
    pts=crv([P[0]+d*0.022*U]+P[1:],8)
    sweep(pts,0.0022*U,0,10,False,"cable",(CABLE,None))
    if glow>0:
        G=simple("cableglow",(0.5,0.8,1.0),0.3,0.0,emit=(0.35,0.75,1.0),es=8.0*glow)
        n=len(pts)
        for k in range(5):     # pulses of light running from the charger to the phone
            u=((T*1.6+k/5)%1.0); i=min(n-2,int((1-u)*(n-1))); f=(1-u)*(n-1)-i
            s_=sph(pts[i].lerp(pts[i+1],f),0.0034*U,G,(1,1,1),10); bpy.context.object.visible_shadow=False
    return pts
def wall_charger(c):
    c=Vector(c); WP=simple("socketwhite",(0.88,0.88,0.86),0.5,0.1)
    box("socketplate",tuple(c),(0.40,0.05,0.40),WP,0.04)
    box("charger",tuple(c+Vector((0,-0.12,0))),(0.24,0.20,0.26),PLASTW,0.05)
    return c+Vector((0,-0.12,-0.13))
# ---------------- the bedroom on the table ----------------
BED=Vector((0,2.0,0)); WALLY=12.9; WC=Vector((5.2,WALLY,6.6))
def bedroom(teen="sleep",pillow=True,moon=0.0,morning=0.0):
    rw,rh=26.0,15.0
    box("roomfloor",(0,4,0.05),(rw,18,0.1),FLOORW,0.02)
    box("rug",(-1.0,4.0,0.12),(8.0,6.5,0.05),RUG,0.2)
    hx0,hx1,hz0,hz1=WC.x-2.6,WC.x+2.6,WC.z-2.6,WC.z+2.6
    for (x0,x1,z0,z1) in ((-rw/2,hx0,0,rh),(hx1,rw/2,0,rh),(hx0,hx1,0,hz0),(hx0,hx1,hz1,rh)):
        box("backwall",((x0+x1)/2,WALLY+0.15,(z0+z1)/2),(x1-x0,0.3,z1-z0),WALL,0.0)
    box("sidewall",(rw/2,4,rh/2),(0.3,18,rh),WALL,0.02)
    box("skirting",(0,WALLY-0.04,0.35),(rw,0.12,0.6),simple("skirtwhite",(0.82,0.82,0.80),0.5,0.2),0.02)
    # outside the window: sky, a few far buildings with lit windows, the moon
    skyc=lerp(Vector((0.012,0.025,0.075)),Vector((1.0,0.72,0.45)),morning)
    sky=simple("nightsky",(0,0,0),0.5,0.0,emit=tuple(skyc),es=1.0+1.2*morning)
    box("skyplane",(WC.x,WALLY+6.0,WC.z),(14.0,0.05,12.0),sky,0.0)
    r=random.Random(3); BW=simple("farbldg",(0.02,0.02,0.03),0.9,0.0)
    LW=simple("farwin",(1,0.8,0.5),0.5,0.0,emit=(1.0,0.75,0.40),es=2.5*(1-morning))
    for k in range(6):
        bx_=WC.x-5+k*2.0+r.uniform(-0.3,0.3); bh_=r.uniform(3.0,6.5); bw_=r.uniform(1.2,1.9)
        box("farb",(bx_,WALLY+4.5,WC.z-3.5+bh_/2),(bw_,0.5,bh_),BW,0.0)
        for j in range(24):
            if r.random()<0.3: box("farw",(bx_+r.uniform(-bw_/2+0.15,bw_/2-0.15),WALLY+4.24,WC.z-3.2+r.uniform(0,bh_-0.5)),(0.09,0.02,0.12),LW,0.0)
    if morning<0.5:
        mx=lerp(WC.x-1.9,WC.x+1.9,moon); mz=WC.z+0.2+0.8*math.sin(math.pi*moon)
        sph(Vector((mx,WALLY+3.5,mz)),0.42,simple("moon",(0.9,0.92,0.95),0.5,0.0,emit=(0.85,0.90,1.0),es=5.0),(1,0.1,1),32)
    FR=simple("winframe",(0.85,0.85,0.83),0.45,0.2)
    for (dx,dz,sx,sz) in ((0,2.55,5.4,0.25),(0,-2.55,5.4,0.25),(-2.55,0,0.25,5.4),(2.55,0,0.25,5.4),(0,0,0.14,5.0),(0,0.3,5.0,0.12)):
        box("wframe",tuple(WC+Vector((dx,0.05,dz))),(sx,0.3,sz),FR,0.03)
    box("wsill",tuple(WC+Vector((0,-0.25,-2.72))),(5.8,0.6,0.16),FR,0.04)
    CUR=nmat("curtainfab",[(0.3,(0.22,0.16,0.24)),(0.8,(0.32,0.22,0.32))],scale=20.0,rough=0.95,bump=0.8)
    for sx in (-1,1):
        bm=bmesh.new(); nx,nz=24,20; G=[]
        for i in range(nx+1):
            row=[]
            for j in range(nz+1):
                u=i/nx; v=j/nz
                row.append(bm.verts.new((WC.x+sx*(2.75+1.3*u),WALLY-0.35+0.18*math.sin(u*math.pi*7),0.3+v*(rh-0.6))))
            G.append(row)
        for i in range(nx):
            for j in range(nz): bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
        o=from_bm(bm,"curtain",[CUR]); o.modifiers.new("s","SOLIDIFY").thickness=0.05
    box("curtainrod",(WC.x,WALLY-0.35,rh-0.3),(9.0,0.1,0.1),simple("rodchrome",(0.7,0.7,0.72),0.3,0.0,metal=1.0),0.04)
    # bed: frame, mattress, sheet, pillow
    bx,by=BED.x,BED.y; L_,W_=10.5,5.0; z_m=2.4
    box("bedframe",(bx,by+L_/2,0.75),(W_+0.4,L_+0.4,1.0),WOOD,0.12)
    box("headboard",(bx,WALLY-0.22,2.7),(W_+0.6,0.4,4.0),WOOD,0.18)
    for sx in (-1,1):
        for sy in (0,1): box("bedleg",(bx+sx*(W_/2),by+sy*L_,0.2),(0.4,0.4,0.4),WOOD,0.05)
    box("mattress",(bx,by+L_/2,1.8),(W_,L_,1.2),SHEET,0.3)
    pz=z_m+0.32
    if pillow: pillow_at(Vector((bx,by+L_-1.25,pz)))
    ns=Vector((bx+W_/2+2.0,WALLY-1.3,0))
    box("nightstand",tuple(ns+Vector((0,0,1.4))),(2.4,2.2,2.8),WOOD,0.08)
    box("drawerfront",tuple(ns+Vector((0,-1.11,1.95))),(2.2,0.04,0.9),WOOD,0.04)
    box("drawerline",tuple(ns+Vector((0,-1.12,1.45))),(2.2,0.02,0.03),simple("drawerdark",(0.06,0.04,0.02),0.7,0.2),0.0)
    sph(ns+Vector((0,-1.17,1.95)),0.1,simple("knobbrass",(0.75,0.55,0.25),0.3,0.1,metal=1.0),(1,0.6,1),12)
    top=ns+Vector((0,0,2.81))
    sock=wall_charger(Vector((ns.x+1.75,WALLY-0.03,1.0)))
    return dict(top=top,ns=ns,bed=BED,zm=z_m,pz=pz,L=L_,W=W_,sock=sock)
def pillow_at(c,sx=3.3,sy=1.7,sz=0.62,rz=0.0):
    o=box("pillow",tuple(c),(sx*1.32,sy*1.32,sz*1.25),PILLOWM,0.0); o.rotation_euler=(0,0,rz)
    ss=o.modifiers.new("ss","SUBSURF"); ss.levels=3; ss.render_levels=3
    d=o.modifiers.new("d","DISPLACE"); tx=bpy.data.textures.new("pilt",'CLOUDS'); tx.noise_scale=0.6; d.texture=tx; d.strength=0.06
    return o
def nightstand_cable(R,port,pdir):
    """port -> out of the phone's bottom -> curls right -> over the back edge -> down to the wall charger"""
    t=R['top']; z=t.z+0.011; ns=R['ns']
    P=[port,port+pdir*0.35+Vector((0,0,0.012)),port+pdir*0.45+Vector((0.45,0,0)),Vector((ns.x+0.85,ns.y+0.2,z)),Vector((ns.x+0.95,ns.y+1.0,z)),
       Vector((ns.x+1.0,ns.y+1.17,t.z-0.1)),Vector((ns.x+1.2,ns.y+1.25,1.6)),R['sock']+Vector((0,0,-0.25)),R['sock']]
    for p in P[1:5]: p.z=z
    return P
def alarm_clock(c,shake=0.0):
    c=Vector(c); j=Vector((0.02*math.sin(T*260),0,0.01*abs(math.sin(T*300))))*shake; r=0.3
    RED=simple("clockred",(0.55,0.06,0.05),0.3,0.25)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=0.22,location=tuple(c+j+Vector((0,0,r+0.08))),rotation=(math.pi/2,0,0)); o=bpy.context.object; put(o,RED); bevel(o,0.04,3)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r*0.86,depth=0.02,location=tuple(c+j+Vector((0,-0.115,r+0.08))),rotation=(math.pi/2,0,0)); put(bpy.context.object,simple("clockface",(0.93,0.92,0.88),0.35,0.0))
    INK=simple("tickink",(0.04,0.04,0.04),0.5,0.0); cc=c+j+Vector((0,-0.13,r+0.08))
    for a in range(12):
        t_=a*math.pi/6; box("tick",tuple(cc+Vector((0.21*math.cos(t_),0,0.21*math.sin(t_)))),(0.02,0.01,0.02),INK,0.0)
    for ang,ln in ((math.radians(90-6.5*30),0.13),(math.radians(90-30*6),0.19)):   # about 6:30
        box("hand",tuple(cc+Vector((math.cos(ang)*ln/2,-0.005,math.sin(ang)*ln/2))),(ln,0.008,0.018),INK,0.0); bpy.context.object.rotation_euler=(0,-ang,0)
    BEL=simple("bellchrome",(0.85,0.85,0.88),0.2,0.0,metal=1.0)
    for sx in (-1,1):
        sph(c+j+Vector((sx*0.2,0.0,2*r+0.12+0.03*shake*math.sin(T*400*sx))),0.12,BEL,(1,1,0.65),20)
        sweep([c+j+Vector((sx*0.18,0,0.12)),c+j+Vector((sx*0.26,0,0.0))],0.025,0,8,False,"clockleg",(BEL,None))
def teen_sleep(R):
    feet=Vector((R['bed'].x,R['bed'].y+2.7,R['zm']+0.30))
    PE=human("boy",tuple(feet),yaw=0,s=U,frame=20,suffix="sleep",tilt=(-math.pi/2+0.06,0,0)); rig=rig_of(PE)
    bpy.context.view_layer.update(); h,up,fw,sd,Lh=head_frame(rig)
    bm=bmesh.new(); nx,ny=24,30; G=[]
    x0,x1=R['bed'].x-R['W']/2-0.25,R['bed'].x+R['W']/2+0.25; y0,y1=R['bed'].y-0.1,h.y-1.9
    for i in range(nx+1):
        row=[]
        for j in range(ny+1):
            x=x0+(x1-x0)*i/nx; y=y0+(y1-y0)*j/ny
            body=0.85*math.exp(-((x-R['bed'].x)/1.35)**2)*(0.55+0.45*min(1,(y-y0)/(y1-y0)*1.4))
            edge=max(abs(x-R['bed'].x)-R['W']/2,0)
            z=R['zm']+0.45+body-2.4*edge*edge+0.08*noise.noise(Vector((x*0.6,y*0.6,0)))
            row.append(bm.verts.new((x,y,z)))
        G.append(row)
    for i in range(nx):
        for j in range(ny): bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
    o=from_bm(bm,"blanket",[BLANKET]); o.modifiers.new("s","SOLIDIFY").thickness=0.18; o.modifiers.new("ss","SUBSURF").levels=1
    return PE,rig,h
def lamp_night(R,k=1.0,morning=0.0):
    aim(light('AREA',(WC.x-1.0,WALLY+3.0,WC.z+2.0),2600*k*(1-morning),(0.55,0.66,1.0),3.5),(1.5,6.0,1.0))     # moonlight through the window
    aim(light('AREA',(-10,-8,13),260*k,(0.45,0.52,0.80),12),(1,7,2))                                        # dim blue room fill
    if morning>0:
        aim(light('AREA',(WC.x-1.0,WALLY+3.0,WC.z+2.5),14000*morning,(1.0,0.78,0.52),4.0),(0.5,6.0,1.0))
        aim(light('AREA',(-10,-8,13),2200*morning,(0.85,0.85,0.95),12),(1,7,2))
def screen_glow(p,k=1.0,col=(0.55,0.68,1.0)):
    l=light('POINT',tuple(p+Vector((0,0,0.25))),9.0*k,col,0.12); return l
# ---------------- the battery, cut open (standing up: cathode below, anode above) ----------------
SEPZ=7.6; SHEETS=12
def gaps_z(sw=0.0):
    sp=0.56*(1+0.08*sw); return [SEPZ+0.45+k*sp for k in range(SHEETS)],sp
def battery_model(q,stress=0.0,grey=0.0,seed=1,jitter=0.0,sw=0.0):
    zs,sp=gaps_z(sw); top=zs[-1]+0.4
    box("pouchback",(0,1.75,(0.3+top)/2+0.2),(9.6,0.2,top+0.5),POUCH,0.1)
    for sx in (-1,1): box("pouchside",(sx*4.75,0,(0.3+top)/2+0.2),(0.2,3.6,top+0.5),POUCH,0.08)
    box("pouchbottom",(0,0,0.3),(9.6,3.6,0.25),POUCH,0.08)
    box("foilal",(0,0,0.55),(9.2,3.3,0.12),FOILA,0.02)
    box("cathode",(0,0,(0.62+SEPZ-0.12)/2),(9.2,3.3,SEPZ-0.12-0.62),CATH,0.04)
    box("separator",(0,0,SEPZ),(9.3,3.4,0.16),SEPM,0.02)
    GR=nmat("graphite",[(0.3,(0.04,0.04,0.045)),(0.8,(0.12,0.12,0.13))],scale=10.0,detail=12.0,rough=0.45,bump=0.8,bscale=260.0,
            emit=(0.9,0.10,0.03),es=0.18*stress)
    for k,z in enumerate(zs):
        o=box("graphsheet",(0,0,z+sp/2-0.04),(9.2,3.3,0.30),GR,0.05)
        if sw>0: o.rotation_euler=(0,0.018*sw*(1 if k%2 else -1)*(1+0.5*math.sin(k*2.1)),0)
    box("foilcu",(0,0,top),(9.2,3.3,0.12),FOIL,0.02)
    box("tabcu",(2.5,0,top+0.7),(1.0,0.4,1.4),FOIL,0.04); box("tabal",(-2.5,0,top+0.7),(1.0,0.4,1.4),FOILA,0.04)
    r=random.Random(seed); n=230
    for i in range(n):
        cp=Vector((r.uniform(-4.2,4.2),r.uniform(-1.62,-1.30),r.uniform(1.0,SEPZ-0.5)))
        ap=Vector((r.uniform(-4.2,4.2),r.uniform(-1.62,-1.30),r.choice(zs)))
        t0=(i/n)*0.82; u=sm((q-t0)/0.18)
        p=cp.lerp(ap,u)+Vector((0.4*math.sin(math.pi*u)*(1 if i%2 else -1),0,0))
        if jitter>0 and u>0.99: p+=Vector((math.sin(T*90+i*1.7),0,math.cos(T*80+i))) *0.045*jitter
        m=LITHG if (grey>0 and u>0.99 and r.random()<0.16*grey) else LITH
        sph(p,0.15,m,(1,1,1),12)
def lab_lights(k=1.0):
    aim(light('AREA',(-9,-14,15),3200*k,(1.0,0.95,0.88),9),(0,0,7)); aim(light('AREA',(10,-6,10),900*k,(0.70,0.80,1.0),8),(0,0,7))
    aim(light('AREA',(0,9,16),1600*k,(0.8,0.85,1.0),8),(0,0,7))
def train_car(n_people,squeeze=0.0):
    box("tfloor",(0,2.5,0.15),(22,6.4,0.3),TRAINF,0.05)
    box("tback",(0,5.6,5.5),(22,0.3,10.8),TRAINW,0.1)
    box("troof",(0,2.5,10.8),(22,6.6,0.4),TRAINW,0.2)
    for sx in (-1,1): box("tend",(sx*11,2.5,5.5),(0.3,6.6,10.8),TRAINW,0.1)
    WN=simple("tunnelwin",(0.02,0.02,0.03),0.05,0.0,emit=(0.03,0.04,0.06),es=0.5)
    FR=simple("tframe",(0.30,0.32,0.35),0.4,0.0,metal=0.6)
    for k in (-3,-1,1,3):
        box("twin",(k*2.6,5.44,6.6),(2.0,0.05,2.2),WN,0.15); box("twfr",(k*2.6,5.42,6.6),(2.2,0.04,2.4),FR,0.15)
    for k in (-2,0,2): box("tdoor",(k*2.6,5.42,4.4),(1.9,0.05,7.6),simple("tdoorg",(0.55,0.57,0.60),0.4,0.0,metal=0.4),0.1); box("tdoorline",(k*2.6,5.40,4.4),(0.04,0.04,7.6),FR,0.0)
    for k in (-3,-1,1,3): box("tseat",(k*2.6,4.6,2.1),(2.2,1.3,0.45),SEATB,0.15); box("tseatb",(k*2.6,5.2,3.2),(2.2,0.3,1.9),SEATB,0.15)
    for k in (-6.5,-2,2,6.5): sweep([Vector((k,1.6,0.3)),Vector((k,1.6,10.6))],0.09,0,12,False,"tpole",(POLEY,None))
    sweep([Vector((-10.5,2.6,9.4)),Vector((10.5,2.6,9.4))],0.07,0,10,False,"trail",(POLEY,None))
    STR=simple("tstrap",(0.92,0.92,0.90),0.5,0.0)
    for k in range(-8,9,2):
        sweep([Vector((k,2.6,9.4)),Vector((k,2.6,8.8))],0.03,0,6,False,"strap",(STR,None)); bpy.ops.mesh.primitive_torus_add(major_radius=0.18,minor_radius=0.04,location=(k,2.6,8.6),rotation=(math.pi/2,0,0)); put(bpy.context.object,STR)
    for k in range(-4,5): box("tlight",(k*2.4,2.5,10.58),(1.6,0.5,0.06),simple("tglow",(1,1,1),0.3,0.0,emit=(1.0,0.97,0.9),es=5.0),0.0)
    r=random.Random(5); spots=[]
    for row,y in enumerate((1.0,2.3,3.5)):
        for i in range(8): spots.append(Vector((-6.8+i*1.95+r.uniform(-0.25,0.25)+0.9*(row%2),y+r.uniform(-0.2,0.2),0.3)))
    order=sorted(range(len(spots)),key=lambda i:abs(spots[i].x)+0.8*abs(spots[i].y-2.3))
    people=["man","woman","boy","girl"]; bvhs=[("82_08",30),("40_10",60),("82_08",90)]
    for k in range(min(n_people,len(spots))):
        p=spots[order[k]].copy(); p.x*=1.0-0.45*squeeze
        b_,a_=bvhs[k%3]
        human(people[k%4],tuple(p),yaw=r.uniform(-50,50)+(180 if r.random()<0.25 else 0),s=U*r.uniform(0.86,0.98),bvh=b_,a=a_,frame=10+k*7+int(T*20),suffix="t%d"%k)
def heat_haze(c,k=1.0,n=6):
    m=simple("hazeglow",(1.0,0.55,0.25),0.5,0.0,emit=(1.0,0.45,0.15),es=0.7*k); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.10*k
    for i in range(n):
        x=c.x+(i-(n-1)/2)*0.32; ph=T*7+i*1.3
        P=crv([Vector((x+0.07*math.sin(ph+z*2.6),c.y+0.05*math.cos(ph+z),c.z+z)) for z in [j*0.3 for j in range(7)]],4)
        o=sweep(P,0.006,0,6,False,"haze",(m,None)); o.visible_shadow=False
stage_on()
def tmin(h0,m0,h1,m1,u):
    a=h0*60+m0; b=h1*60+m1+(24*60 if h1<h0 else 0); t=int(a+(b-a)*u)%(24*60); return "%02d:%02d"%(t//60,t%60)
def aim_local(rig,side,elbow_w,hand_w,frame,tag):
    inv=rig.matrix_world.inverted(); arm_to(rig,side,inv@elbow_w,inv@hand_w,tag)
if SC==1:      # night: the teen asleep, the phone charging on the nightstand; the camera drifts slowly in to the phone
    R=bedroom(); teen_sleep(R)
    pr,scr,port,pd=phone_at(R['top']+Vector((-0.15,-0.25,0)),rot=math.radians(-16),pct=62,clock=tmin(23,40,23,41,T))
    cable(nightstand_cable(R,port,pd),glow=1.0); screen_glow(scr)
    alarm_clock(R['top']+Vector((-0.75,0.55,0)))
    lamp_night(R)
    C=(Vector((10.5,0.5,7.0)).lerp(Vector((6.9,8.0,4.6)),e),Vector((1.8,10.6,3.0)).lerp(R['top']+Vector((-0.2,0,0.1)),e),30); FST=4.0
elif SC==2:    # inside the battery: cut open, the lithium beads waiting in the bottom layer
    battery_model(0.02); lab_lights()
    C=(Vector((-2.6,-20,10.5)).lerp(Vector((-1.4,-17.5,9.2)),e),Vector((0,0,7.4)),36); FST=6.0
elif SC==3:    # charging: the beads cross the separator into the graphite; then the same idea as people squeezing into one carriage
    if T<0.42:
        u=T/0.42; battery_model(0.04+0.55*sm(u)); lab_lights()
        C=(Vector((1.5,-18.5,9.0)).lerp(Vector((2.2,-17.5,10.5)),sm(u)),Vector((0,0,8.0)),36); FST=6.0
    else:
        u=(T-0.42)/0.58; train_car(4+int(5*sm(u*1.3)),squeeze=sm(u))
        aim(light('AREA',(-6,-14,11),2600,(1.0,0.95,0.88),10),(0,2.5,5)); aim(light('AREA',(10,-6,8),700,(0.70,0.80,1.0),8),(0,2.5,5))
        C=(Vector((-1.2,-14.5,5.2)).lerp(Vector((0,-12.0,5.0)),sm(u)),Vector((0,2.6,4.8)),32); FST=6.0
elif SC==4:    # full to the end: the graphite swells and bends, glows hot, a few beads go grey (the battery tires a little faster)
    s_=sm(T/0.45); battery_model(1.0,stress=s_,grey=sm((T-0.4)/0.45),jitter=1.0,sw=s_); lab_lights(0.9)
    C=(Vector((2.5,-15.5,13.5)).lerp(Vector((2.0,-13.5,12.6)),e),Vector((0,0,11.0)),36); FST=5.0
elif SC==5:    # hot: the phone under his pillow on the bed, orange heat glows out from under it
    R=bedroom(pillow=False); PE,rig,h=teen_sleep(R)
    pc=Vector((R['bed'].x+0.40,R['bed'].y+R['L']-1.10,R['zm']+0.02))
    pr,scr,port,pd=phone_at(pc,rot=math.radians(100),pct=88,clock="00:15",bright=0.6)
    t=R['top']
    cable([port,port+pd*0.35,Vector((R['W']/2+0.1,pc.y+0.3,R['zm']+0.05)),Vector((R['W']/2+0.35,pc.y+0.5,R['zm']-0.6)),Vector((R['W']/2+0.6,WALLY-0.6,0.4)),R['sock']+Vector((0,0,-0.3)),R['sock']])
    pillow_at(Vector((R['bed'].x+0.15,R['bed'].y+R['L']-1.25,R['pz']+0.04)),rz=0.06)
    k=sm(T/0.55)
    for dx,dy in ((0.9,-0.2),(1.7,0.25),(1.2,0.6)):
        light('POINT',(pc.x+dx-0.9,pc.y+dy,R['zm']+0.12),(3+22*k),(1.0,0.38,0.10),0.25)
    heat_haze(Vector((pc.x+0.2,pc.y-0.2,R['pz']+0.45)),k)
    lamp_night(R)
    C=(Vector((6.2,5.2,5.6)).lerp(Vector((5.4,6.2,5.0)),e),Vector((0.4,10.9,2.8)),28); FST=3.6
elif SC==6:    # the phone is smart: it reaches 100, the bolt goes out and the light in the cable stops
    R=bedroom()
    pct=int(round(96+4*sm((T-0.12)/0.45))); full=pct>=100
    pr,scr,port,pd=phone_at(R['top']+Vector((-0.15,-0.25,0)),rot=math.radians(-16),pct=pct,clock="01:52",charging=not full)
    cable(nightstand_cable(R,port,pd),glow=0.0 if full else 1.0); screen_glow(scr)
    alarm_clock(R['top']+Vector((-0.75,0.55,0)))
    lamp_night(R)
    p=R['top']+Vector((-0.15,-0.25,0))
    C=(p+Vector((-0.55,-1.75,1.55)).lerp(Vector((-0.45,-1.45,1.35)),e),p+Vector((0.02,0.02,0)),42); FST=2.4
elif SC==7:    # it learns when you wake: holds at 80 most of the night (moon crosses the window), fills the rest just before the alarm
    mo=sm((T-0.80)/0.2)*0.7
    R=bedroom(moon=min(1,T/0.8),morning=mo); teen_sleep(R)
    if T<0.78: pct=80; clock=tmin(23,40,6,15,T/0.78); paused=True; ch=False
    else:      u=(T-0.78)/0.2; pct=min(100,int(80+20*sm(u))); clock=tmin(6,15,6,30,min(1,u)); paused=False; ch=pct<100
    pr,scr,port,pd=phone_at(R['top']+Vector((-0.15,-0.25,0)),rot=math.radians(-16),pct=pct,clock=clock,charging=ch,paused=paused)
    cable(nightstand_cable(R,port,pd),glow=1.0 if ch else 0.0); screen_glow(scr)
    alarm_clock(R['top']+Vector((-0.75,0.55,0)),shake=sm((T-0.95)/0.04))
    lamp_night(R,1.0,mo)
    C=(Vector((4.3,7.6,4.9)).lerp(Vector((4.3,8.1,4.8)),e),Vector((4.6,12.0,4.15)),28); FST=4.0
elif SC==8:    # morning: he sits on the edge of the bed with the phone at 100
    R=bedroom(morning=1.0)
    PS=human("boy",(0,0,0),yaw=90,s=U,bvh='13_01',a=1822,frame=20,suffix="sit"); rig=rig_of(PS)
    bpy.context.view_layer.update(); pv=rig.matrix_world@rig.pose.bones['pelvis'].head
    PS.location+=Vector((R['W']/2-0.55,R['bed'].y+R['L']-4.2,R['zm']+0.35))-pv; bpy.context.view_layer.update()
    pv=rig.matrix_world@rig.pose.bones['pelvis'].head
    for sd_,sy in (('l',1),('r',-1)):
        aim_local(rig,sd_,pv+Vector((0.55,sy*0.85,1.05)),pv+Vector((1.55,sy*0.18,1.85)),0,"hold")
    bpy.context.view_layer.update()
    a=rig.matrix_world@rig.pose.bones['hand_l'].tail; b=rig.matrix_world@rig.pose.bones['hand_r'].tail; hc=(a+b)/2
    nrm=Vector((-0.82,0,0.57)); tp=Vector((0.57,0,0.82)); xx=tp.cross(nrm)
    Mx=Matrix((xx,tp,nrm)).transposed().to_4x4(); Mx.translation=hc+Vector((0.05,0,0.05))-nrm*PH_D*0.5
    phone_at(hc,0,pct=100,clock="06:31",charging=False,M=Mx)
    alarm_clock(R['top']+Vector((-0.75,0.55,0)))
    lamp_night(R,1.0,1.0)
    C=(Vector((10.5,3.2,6.6)).lerp(Vector((9.6,4.0,6.0)),e),Vector((2.4,8.6,4.6)),32); FST=4.0
if os.environ.get('CHK'): exec(open(os.environ['CHK']).read())
finish()
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.02; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.05"))
if SC==3: S.cycles.texture_limit_render='1024'; S.render.use_simplify=True; S.render.simplify_subdivision_render=1
S.view_settings.exposure=float(os.environ.get("EXP","-0.55"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else: bpy.ops.render.render(write_still=True); post()
