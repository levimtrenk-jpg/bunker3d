# Cranes: "how do they get a crane down from a finished building?" (line A, reel remake B). SCN = line 1..12, CT = 0..1.
# A model city on our giant table (pine-green set): the tower, its climbing crane, then a smaller crane, a tiny one, and the lift.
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



SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","6.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)
GLOSS_OK=GLOSS_OK+("glass","paint","steel","jack","cable","dash")
YEL=simple("paintyellow",(0.95,0.66,0.04),0.45,0.3)
REDC=simple("paintred",(0.78,0.08,0.06),0.45,0.3)
BLUC=simple("paintblue",(0.08,0.30,0.80),0.45,0.3)
STEEL=simple("steelgrey",(0.42,0.43,0.45),0.4,0.3,metal=0.8)
CONC=nmat("concrete",[(0.3,(0.52,0.51,0.48)),(0.8,(0.66,0.65,0.61))],scale=8.0,rough=0.85,bump=0.6,bscale=150.0)
GLASS=simple("glassblue",(0.22,0.45,0.62),0.08,0.05,metal=0.6)
DIRT=nmat("dirtlot",[(0.3,(0.30,0.22,0.14)),(0.8,(0.45,0.34,0.22))],scale=6.0,rough=0.95,bump=1.0,bscale=120.0)
ASPH=nmat("asphalt",[(0.3,(0.12,0.12,0.13)),(0.8,(0.20,0.20,0.21))],scale=20.0,rough=0.9,bump=0.7,bscale=300.0)
FAC=nmat("facade",[(0.3,(0.62,0.58,0.52)),(0.8,(0.76,0.72,0.66))],scale=5.0,rough=0.8,bump=0.4)
WINDK=simple("windowdark",(0.06,0.09,0.12),0.2,0.05,metal=0.3)
CABLE=simple("cableblack",(0.05,0.05,0.05),0.5,0.0)
JACK=simple("jackblue",(0.10,0.35,0.90),0.35,0.2,metal=0.4)
CHROME=simple("chromerod",(0.8,0.8,0.82),0.15,0.0,metal=1.0)
VEST=simple("vestorange",(1.0,0.42,0.05),0.6,0.2); HELM=simple("helmetyel",(1.0,0.85,0.1),0.4,0.2); SKINW=simple("skinworker",(0.80,0.58,0.45),0.6,0.2); JEANS=simple("workjeans",(0.12,0.16,0.28),0.8,0.3)
DASH=simple("dashred",(1.0,0.1,0.05),0.4,0.0,emit=(1.0,0.1,0.05),es=2.0)
FL=1.0; BW=10.0; GZ=0.25           # floor height, building width, ground top

class Acc:
    """one mesh per material: thin beams added into a bmesh (keeps lattice cranes light)"""
    def __init__(s,name,m): s.bm=bmesh.new(); s.name=name; s.m=m
    def beam(s,p0,p1,w,d=None):
        p0=Vector(p0); p1=Vector(p1); v=p1-p0; L_=v.length
        if L_<1e-6: return
        q=v.normalized().to_track_quat('Z','Y'); M=Matrix.Translation((p0+p1)/2)@q.to_matrix().to_4x4()@Matrix.Diagonal((w,d or w,L_,1.0))
        bmesh.ops.create_cube(s.bm,size=1.0,matrix=M)
    def cube(s,c,sz,rz=0.0):
        M=Matrix.Translation(Vector(c))@Matrix.Rotation(rz,4,'Z')@Matrix.Diagonal((sz[0],sz[1],sz[2],1.0)); bmesh.ops.create_cube(s.bm,size=1.0,matrix=M)
    def done(s):
        if len(s.bm.verts)==0: s.bm.free(); return None
        return from_bm(s.bm,s.name,[s.m],smooth_=False)

def mast(A,x,y,z0,z1,w=1.0,t=0.09):
    """square lattice mast from z0 to z1"""
    n=max(1,int(round((z1-z0)/w))); h=(z1-z0)/n; c=[(x-w/2,y-w/2),(x+w/2,y-w/2),(x+w/2,y+w/2),(x-w/2,y+w/2)]
    for (cx,cy) in c: A.beam((cx,cy,z0),(cx,cy,z1),t)
    for i in range(n+1):
        z=z0+i*h
        for k in range(4): A.beam((*c[k],z),(*c[(k+1)%4],z),t*0.8)
    for i in range(n):
        za=z0+i*h; zb=za+h
        for k in range(4):
            a=c[k]; b=c[(k+1)%4]
            if i%2==0: A.beam((*a,za),(*b,zb),t*0.6)
            else: A.beam((*b,za),(*a,zb),t*0.6)

def crane(x,y,z0,ztop,slew=0.0,jib=14.0,cj=5.0,paint=None,s=1.0,hook=None,name="cr",jib_frac=1.0,mast_on=True,cab=True):
    """a tower crane: lattice mast z0..ztop, slewing unit, cab, jib (length*jib_frac), counter-jib with weights, A-frame and pendants.
       hook=(r along jib, drop) puts a trolley and a hook cable. Returns the hook point."""
    P=paint or YEL; A=Acc(name+"_lat",P); B=Acc(name+"_box",P); W_=Acc(name+"_cw",CONC); K=Acc(name+"_cab",simple("cabwhite",(0.92,0.92,0.90),0.5,0.2)); Cb=Acc(name+"_cb",CABLE)
    w=1.0*s
    if mast_on: mast(A,x,y,z0,ztop,w,0.09*s)
    R=Matrix.Rotation(slew,3,'Z'); o=Vector((x,y,ztop))
    def P_(dx,dy,dz): return o+R@Vector((dx*s,dy*s,dz*s))
    B.cube(P_(0,0,0.25),(1.3*s,1.3*s,0.5*s),slew)
    if cab: K.cube(P_(0.0,-0.95,0.9),(0.9*s,0.7*s,1.0*s),slew)
    jl=jib*jib_frac
    if jl>0.5:
        # triangular jib: two bottom chords and a top chord
        for (dy,dz) in ((-0.35,0.5),(0.35,0.5)): A.beam(P_(0.6,dy,dz),P_(jl,dy,dz),0.08*s)
        A.beam(P_(0.6,0,1.3),P_(jl,0,1.0),0.08*s)
        nseg=int(jl/0.9)
        for i in range(nseg+1):
            xx=0.6+(jl-0.6)*i/max(1,nseg); zt=1.3-0.3*i/max(1,nseg)
            A.beam(P_(xx,-0.35,0.5),P_(xx,0.35,0.5),0.05*s); A.beam(P_(xx,-0.35,0.5),P_(xx,0,zt),0.05*s); A.beam(P_(xx,0.35,0.5),P_(xx,0,zt),0.05*s)
    # counter-jib + weights
    A.beam(P_(-0.6,-0.35,0.55),P_(-cj,-0.35,0.55),0.1*s); A.beam(P_(-0.6,0.35,0.55),P_(-cj,0.35,0.55),0.1*s)
    for i in range(int(cj)): A.beam(P_(-1-i,-0.35,0.55),P_(-1-i,0.35,0.55),0.06*s)
    for i in range(3): W_.cube(P_(-cj+0.5+0.55*i,0,0.25),(0.5*s,1.0*s,1.1*s),slew)
    # A-frame and pendant lines
    A.beam(P_(-0.4,-0.4,0.5),P_(0,0,3.2),0.1*s); A.beam(P_(-0.4,0.4,0.5),P_(0,0,3.2),0.1*s); A.beam(P_(0.4,0,0.5),P_(0,0,3.2),0.1*s)
    if jl>0.5: Cb.beam(P_(0,0,3.2),P_(jl*0.7,0,1.1),0.03*s)
    Cb.beam(P_(0,0,3.2),P_(-cj+0.3,0,0.6),0.03*s)
    hp=None
    if hook and jl>0.5:
        r_,drop=hook; r_=min(r_,jl-0.5)
        tp=P_(r_,0,0.45); B.cube(tp,(0.6*s,0.8*s,0.25*s),slew)
        hp=tp-Vector((0,0,drop)); Cb.beam(tp+Vector((0.05,0,0)),hp+Vector((0.05,0,0)),0.025*s); Cb.beam(tp-Vector((0.05,0,0)),hp-Vector((0.05,0,0)),0.025*s)
        B.cube(hp,(0.25*s,0.35*s,0.4*s))
    for a in (A,B,W_,K,Cb): a.done()
    return hp

def ground(lot=True):
    box("cityplate",(0,0,0.12),(60,40,0.25),ASPH,0.05)
    box("lot",(0,0,GZ+0.01),(16,16,0.05),DIRT if lot else CONC,0.02)
    for x in (-23,-15): box("sidewalk",(x+4,0,GZ+0.08),(0.8,40,0.15),CONC,0.02)
    for i in range(14): box("lane",(-10.5,-18+i*3,GZ+0.02),(0.18,1.4,0.02),simple("lanewhite",(0.9,0.9,0.85),0.6,0.0),0.0)
    rr=random.Random(7); CC=[(0.75,0.1,0.08),(0.1,0.25,0.6),(0.9,0.9,0.88),(0.15,0.15,0.16),(0.85,0.6,0.1)]
    for i in range(7):     # small cars on the street, trees on the pavement: the city is alive
        y=-17+i*5.3+rr.uniform(-1,1); x=-12.2 if i%2 else -8.8; col=CC[i%5]
        box("carbody",(x,y,GZ+0.35),(1.1,2.2,0.5),simple("carpaint%d"%i,col,0.35,0.2),0.15)
        box("carcab",(x,y-0.1,GZ+0.75),(1.0,1.2,0.4),WINDK,0.12)
    for i in range(6):
        x=-15.6 if i%2 else -7.0; y=-16+i*6.5
        cylc(Vector((x,y,GZ+0.6)),0.12,1.2,simple("trunk",(0.30,0.20,0.12),0.8,0.5))
        sph(Vector((x,y,GZ+1.6)),0.8,nmat("leaves",[(0.3,(0.10,0.28,0.08)),(0.8,(0.20,0.42,0.12))],scale=12.0,rough=0.8,bump=0.9),(1,1,1.1),14)
def neighbours():
    rr=random.Random(3)
    for (x,y,w,d,h) in ((-22,8,8,8,14),(-21,-9,7,9,9),(17,10,9,8,18),(18,-8,8,7,11),(4,17,10,6,8)):
        box("nb",(x,y,GZ+h/2),(w,d,h),FAC,0.05)
        for k in range(int(h)-1):
            box("nbwin",(x,y,GZ+0.9+k*1.0),(w+0.04,d+0.04,0.42),WINDK,0.0)
def building(nf,cut=False,glass=True,top_hole=True,frame_only=0):
    """floors 0..nf: concrete slabs, glass between, a core hole for the mast at the centre"""
    G=Acc("glasswall",GLASS); S_=Acc("slabs",CONC); Cl=Acc("cols",STEEL)
    for i in range(int(nf)):
        z=GZ+i*FL
        # slab with a 1.6 square hole in the middle (four pieces)
        hw=BW/2; hh=0.8
        for (cx,cy,sx,sy) in ((-(hw+hh)/2,0,hw-hh,BW),((hw+hh)/2,0,hw-hh,BW),(0,-(hw+hh)/2,2*hh,hw-hh),(0,(hw+hh)/2,2*hh,hw-hh)):
            S_.cube((cx,cy,z+FL-0.05),(sx,sy,0.1))
        if i>=int(nf)-frame_only or not glass:
            for (cx,cy) in ((-hw+0.3,-hw+0.3),(hw-0.3,-hw+0.3),(hw-0.3,hw-0.3),(-hw+0.3,hw-0.3),(0,-hw+0.3),(0,hw-0.3),(-hw+0.3,0),(hw-0.3,0)):
                Cl.cube((cx,cy,z+FL/2),(0.22,0.22,FL))
        else:
            for (cx,cy,sx,sy) in ((0,hw-0.05,BW,0.1),(-hw+0.05,0,0.1,BW),(hw-0.05,0,0.1,BW)) + (() if cut else ((0,-hw+0.05,BW,0.1),)):
                G.cube((cx,cy,z+FL/2-0.05),(sx,sy,FL-0.1))
            for k in range(1,5):
                f=-hw+k*BW/5
                for (mx,my,sx2,sy2) in ((f,hw+0.02,0.08,0.08),(f,-hw-0.02,0.08,0.08),(hw+0.02,f,0.08,0.08),(-hw-0.02,f,0.08,0.08)):
                    if cut and my<-hw: continue
                    Cl.cube((mx,my,z+FL/2),(sx2,sy2,FL))
    for a in (G,S_,Cl): a.done()
def beams_bundle(c,n=4,rz=0.0):
    for i in range(n): box("steelbeam",(c[0],c[1],c[2]+i*0.22),(3.2,0.22,0.2),simple("rustbeam",(0.45,0.20,0.10),0.6,0.4),0.0,rot=(0,0,rz))
def worker(c,rz=0.0,s=0.45,carry=False):
    c=Vector(c)
    for dx in (-0.12,0.12): box("wleg",(c.x+dx*s/0.45,c.y,c.z+0.35*s/0.45),(0.13*s/0.45,0.15*s/0.45,0.7*s/0.45),JEANS,0.03,rot=(0,0,rz))
    box("wbody",(c.x,c.y,c.z+0.95*s/0.45),(0.42*s/0.45,0.26*s/0.45,0.55*s/0.45),VEST,0.06,rot=(0,0,rz))
    sph(c+Vector((0,0,1.38*s/0.45)),0.15*s/0.45,SKINW,(1,1,1),12); sph(c+Vector((0,0,1.47*s/0.45)),0.17*s/0.45,HELM,(1,1,0.6),12)
    if carry: box("wpart",(c.x,c.y-0.25*s/0.45,c.z+1.0*s/0.45),(0.9*s/0.45,0.12,0.12),YEL,0.01,rot=(0,0,rz))
def sunlight():
    sun=light('SUN',(30,-30,60),3.2,(1.0,0.95,0.85),0.8); aim(sun,(0,0,0))
    aim(light('AREA',(-30,-40,40),9000,(0.80,0.88,1.0),30),(0,0,10))

stage_on(); sunlight()
NF=28; TOPZ=GZ+NF*FL
def orbit(a_deg,r,z,tg,lens):
    a=math.radians(a_deg); return (Vector((tg[0]+r*math.sin(a),tg[1]-r*math.cos(a),z)),Vector(tg),lens)
if SC==1:      # the finished glass tower with the yellow crane on its roof; the camera circles it
    ground(lot=False); neighbours(); building(NF)
    crane(0,0,TOPZ-4,TOPZ+8,slew=0.6+0.2*T,jib=17,hook=(9,2.5))
    C=orbit(-40+40*e,46,26,(0,0,TOPZ-5),35); FST=12.0
elif SC==2:    # rewind: the floors drop away one by one until the lot is empty
    ground(); neighbours(); nf=int(NF*(1-e)); 
    if nf>0: building(nf)
    if nf>2: crane(0,0,GZ+max(0,nf-4),GZ+nf*FL+5,slew=0.8-0.6*e,jib=17)
    C=orbit(0-25*e,58-14*e,30-18*e,(0,0,max(6,(TOPZ-6)*(1-e))),35); FST=12.0
elif SC==3:    # it starts on the ground: the crane on the lot lifts a bundle of steel; the first floors go up as a frame
    ground(); neighbours(); nf=1+int(3*e)
    building(nf,glass=False)
    hp=crane(0,0,GZ,GZ+13,slew=-0.9+1.5*e,jib=12,hook=(7,6.5-3*math.sin(math.pi*T)))
    if hp: beams_bundle(hp-Vector((0,0,0.6)),3,rz=-0.9+1.5*e)
    beams_bundle(Vector((-6,-9,GZ+0.1)),4); worker(Vector((-4,-9,GZ)),0.4); worker(Vector((-7.5,-8,GZ)),-0.5)
    C=orbit(-30+20*e,32,8,(0,0,7),32); FST=8.0
elif SC==4:    # the floors help lift the crane: red collars lock the mast to the top floor
    ground(); neighbours(); nf=6
    building(nf,glass=False,frame_only=nf)
    ztop=GZ+nf*FL
    crane(0,0,GZ+2,ztop+8,slew=0.3,jib=12)
    k_=sm((T-0.35)/0.35)
    for (zc,kk) in ((ztop-0.1,k_),(ztop-3.1,1.0)):
        off=1.6*(1-kk)
        for sx in (-1,1):
            box("collar",(sx*(0.75+off),0,zc),(0.18,1.7,0.35),REDC,0.03); box("collar",(0,sx*(0.75+off),zc),(1.7,0.18,0.35),REDC,0.03)
    C=(Vector((-9,-15,ztop+4)).lerp(Vector((-6,-11,ztop+2.5)),e),Vector((0,0,ztop+0.5)),35); FST=4.0
elif SC==5:    # cut-away: the arm stays put while blue hydraulic jacks push the steel mast up through the hole in the slabs
    ground(); nf=8
    building(nf,cut=True,glass=False)
    ztop=GZ+nf*FL; lift=2.0*e
    crane(0,0,GZ+1+lift,ztop+7,slew=0.0,jib=12,mast_on=False)
    A=Acc("mastcut",YEL); mast(A,0,0,GZ+1+lift,ztop+7,1.0,0.09); A.done()
    for sx in (-1,1):
        zb=ztop-2*FL+0.1; ext=0.6+1.6*e
        box("jackbody",(sx*0.85,-0.2,zb+0.5),(0.35,0.35,1.0),JACK,0.05)
        sweep([Vector((sx*0.85,-0.2,zb+1.0)),Vector((sx*0.85,-0.2,zb+1.0+ext))],0.09,0,12,False,"jackrod",(CHROME,None))
        box("jackhead",(sx*0.7,-0.2,zb+1.0+ext),(0.5,0.4,0.15),JACK,0.03)
    for zc in (ztop-0.1,ztop-2.1): 
        for sx in (-1,1): box("collar",(sx*0.75,0,zc),(0.18,1.7,0.35),REDC,0.03); box("collar",(0,sx*0.75,zc),(1.7,0.18,0.35),REDC,0.03)
    aim(light('AREA',(0,-14,ztop-2),2500,(1.0,0.95,0.88),6),(0,0,ztop-2))
    C=(Vector((3,-13,ztop-1.5)).lerp(Vector((1.5,-10,ztop-1)),e),Vector((0,0,ztop-2.2)),32); FST=3.0
elif SC==6:    # time-lapse: the cab and arm climb the mast, floor after floor; the tower grows under it
    ground(); neighbours(); nf=8+int((NF-8)*e)
    building(nf,frame_only=2)
    ztop=GZ+nf*FL
    crane(0,0,max(GZ,ztop-5),ztop+5,slew=0.5+3.0*T,jib=17,hook=(8,3))
    C=(Vector((-38,-42,10+20*e)),Vector((0,0,6+16*e)),35); FST=12.0
elif SC==7:    # why not lower it through the hole? the long arm against the small hole: a red dashed outline shows it can't pass
    ground(lot=False); neighbours(); building(NF)
    crane(0,0,TOPZ-4,TOPZ+8,slew=0.0,jib=17)
    k_=sm((T-0.3)/0.4)
    for (a,b) in (((-0.8,-0.8),(0.8,-0.8)),((0.8,-0.8),(0.8,0.8)),((0.8,0.8),(-0.8,0.8)),((-0.8,0.8),(-0.8,-0.8))):
        for i in range(6):
            u0=i/6; u1=u0+0.08
            pa=Vector((a[0]+(b[0]-a[0])*u0,a[1]+(b[1]-a[1])*u0,TOPZ+0.05)); pb=Vector((a[0]+(b[0]-a[0])*u1,a[1]+(b[1]-a[1])*u1,TOPZ+0.05))
            box("dash",(pa+pb)/2,((pb-pa).length+0.05 if abs(pb.x-pa.x)>0.01 else 0.14,(pb-pa).length+0.05 if abs(pb.y-pa.y)>0.01 else 0.14,0.12),DASH,0.0)
    if k_>0:   # a red ghost of the crane slides down toward the hole: the arm jams on the roof
        dz=(8.6)*k_
        box("ghostjib",(8.5,0,TOPZ+9.1-dz),(17,0.9,0.9),simple("ghostred",(1.0,0.2,0.1),0.5,0.0,emit=(1.0,0.2,0.1),es=0.8),0.05)
        if T>0.75:
            for rz in (45,-45): box("xmark",(3.0,0,TOPZ+1.2),(2.4,0.25,0.25),DASH,0.0,rot=(0,math.radians(rz),0))
    C=(Vector((8,-24,TOPZ+11)).lerp(Vector((6,-20,TOPZ+9)),e),Vector((4,0,TOPZ+3)),35); FST=8.0
elif SC==8:    # and it never had to: every floor was built underneath it
    ground(lot=False); neighbours(); building(NF)
    crane(0,0,TOPZ-4,TOPZ+8,slew=0.4,jib=17)
    C=(Vector((-6,-16,TOPZ+5)).lerp(Vector((-30,-52,22)),e),Vector((0,0,TOPZ+1)).lerp(Vector((0,0,TOPZ-8)),e),35); FST=10.0
elif SC==9:    # the big crane lifts a smaller red crane's parts onto the roof; workers bolt it together
    ground(lot=False); neighbours(); building(NF)
    k_=e
    hp=crane(0,0,TOPZ-4,TOPZ+8,slew=-0.5,jib=17,hook=(6,3.5+2*(1-k_)))
    rx,ry=-3.0,-3.0
    if k_>0.15: crane(rx,ry,TOPZ,TOPZ+0.5+3.5*sm((k_-0.15)/0.5),slew=0.4,jib=7*sm((k_-0.4)/0.5),cj=2.5,paint=REDC,s=0.55,name="red",cab=k_>0.6)
    worker(Vector((rx+1.5,ry-1.0,TOPZ)),0.5,s=0.4); worker(Vector((rx-1.2,ry-1.3,TOPZ)),-0.4,s=0.4)
    C=(Vector((-14,-17,TOPZ+9)).lerp(Vector((-11,-14,TOPZ+7)),e),Vector((-1.5,-1.5,TOPZ+2.5)),35); FST=5.0
elif SC==10:   # the red crane takes the yellow one apart and lowers each piece to the ground on its cable
    ground(lot=False); neighbours(); building(NF)
    rx,ry=-3.0,-3.0
    crane(0,0,TOPZ-4,TOPZ+8,slew=0.0,jib=17*(1-0.7*e),cab=True)
    drop=2+ (TOPZ-2)*e
    hp=crane(rx,ry,TOPZ,TOPZ+4,slew=-2.3,jib=7,cj=2.5,paint=REDC,s=0.55,name="red",hook=(6,drop))
    if hp: box("jibpiece",tuple(hp-Vector((0,0,0.7))),(3.0,0.8,0.8),YEL,0.05)
    for i in range(int(3*e)): box("pilepiece",(-10,-12+1.0*i,GZ+0.4),(3.0,0.8,0.8),YEL,0.05)
    hpz=(hp.z if hp else TOPZ-4); C=(Vector((-15,-22,TOPZ+5)).lerp(Vector((-17,-25,TOPZ-6)),e),Vector((-5,-5,hpz+0.5*(TOPZ+2-hpz))),32); FST=10.0
elif SC==11:   # and the little red one? an even smaller blue crane takes it apart
    ground(lot=False); building(NF)
    rx,ry=-3.0,-3.0
    crane(rx,ry,TOPZ,TOPZ+4,slew=-2.3,jib=7*(1-0.6*e),cj=2.5,paint=REDC,s=0.55,name="red")
    k_=sm(T/0.3)
    crane(1.8,-1.2,TOPZ,TOPZ+0.3+2.6*k_,slew=3.6,jib=4.2*k_,cj=1.5,paint=BLUC,s=0.4,name="blue",hook=(3.4,1.4) if k_>0.9 else None)
    worker(Vector((1.0,-4.2,TOPZ)),0.3,s=0.4)
    C=(Vector((5,-12,TOPZ+5)).lerp(Vector((3,-9.5,TOPZ+3.5)),e),Vector((-0.5,-3,TOPZ+1.6)),35); FST=3.5
elif SC==12:   # the last one: workers carry the pieces by hand into the lift, and the lift goes down
    ground(lot=False); building(NF)
    # glass lift shaft on the building's front face
    for (dx,dy) in ((-0.9,-0.8),(0.9,-0.8),(-0.9,0.8),(0.9,0.8)): box("liftpost",(3.0+dx,-BW/2-0.9+dy,GZ+(NF*FL+1.6)/2),(0.12,0.12,NF*FL+1.6),STEEL,0.01)
    for k in range(0,NF+1,2):
        for dy in (-0.8,0.8): box("liftrail",(3.0,-BW/2-0.9+dy,GZ+k*FL),(1.9,0.1,0.1),STEEL,0.01)
    box("roofhouse",(3.0,-3.8,TOPZ+0.9),(2.2,1.6,1.8),CONC,0.05)
    lz=TOPZ+0.2-(NF*FL)*sm((T-0.45)/0.5)
    box("liftcar",(3.0,-BW/2-0.9,lz+0.75),(1.4,1.2,1.5),simple("liftsteel",(0.75,0.75,0.78),0.3,0.1,metal=0.9),0.03)
    if T<0.5:
        u=T/0.5
        worker(Vector((0.5+1.5*u,-3.2,TOPZ)),0.0,s=0.4,carry=True); worker(Vector((-1.0+1.5*u,-2.6,TOPZ)),0.0,s=0.4,carry=True)
        for i in range(2): box("bluepart",(-2+0.8*i,-2,TOPZ+0.15),(0.9,0.15,0.15),BLUC,0.01)
        C=(Vector((-2,-12,TOPZ+4)).lerp(Vector((0,-10.5,TOPZ+3.2)),sm(u)),Vector((1.5,-3,TOPZ+0.8)),35); FST=4.0
    else:
        u=(T-0.5)/0.5
        box("carpart",(3.0,-BW/2-0.9,lz+0.4),(0.9,0.15,0.15),BLUC,0.01)
        C=(Vector((-7,-16,lz+2.5)),Vector((3,-BW/2-0.9,lz+0.8)),35); FST=6.0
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
