import os
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
exec(open(os.path.join(HERE,'..','common','stage.py')).read())
import bpy, bmesh, math, random
from mathutils import Vector
random.seed(11)
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=-0.55
T=float(os.environ.get("TS","0"))
build_stage(W,S,mat,put,light)
# one clear light direction for every scene: warm key from the upper-left-front, weak cool fill from the right, dim top pool
for o in bpy.data.objects:
    if o.type!='LIGHT': continue
    d=o.data
    if d.type=='SPOT': d.energy*=0.22
    elif o.location.x<-20: d.size=14; d.energy*=1.25      # key: smaller source = defined shadows
    elif o.location.x>20: d.energy*=0.45                  # fill
    else: d.energy*=0.7                                   # rim

# ---------- materials (table scale: top surface is z=0) ----------
white=mat("w",(0.62,0.6,0.56),0.28,coat=0.6,noise=0.03,nscale=300)
steel=mat("st",(0.55,0.56,0.58),0.3,metal=1.0,noise=0.05,nscale=200)
dsteel=mat("dst",(0.22,0.23,0.25),0.4,metal=1.0,noise=0.08,nscale=150)
red=mat("red",(0.85,0.04,0.04),0.22,coat=1.0,noise=0.03,nscale=300)
blue=mat("blue",(0.05,0.3,1.0),0.22,coat=1.0,noise=0.03,nscale=300)
copper=mat("cu",(0.95,0.45,0.2),0.25,metal=1.0,noise=0.12,nscale=120)
conc=mat("conc",(0.42,0.4,0.38),0.85,noise=0.35,nscale=40)
glassd=mat("gl",(0.02,0.04,0.07),0.05,coat=1.0,metal=0.3)
stripe=mat("stp",(0.04,0.4,0.9),0.3,coat=0.8)
glowC=mat("gC",(0.3,0.85,1.0),0.2,emit=(0.3,0.85,1.0),es=3)
glowO=mat("gO",(1.0,0.55,0.1),0.2,emit=(1.0,0.6,0.15),es=3)
glowY=mat("gY",(1.0,0.85,0.3),0.2,emit=(1.0,0.8,0.25),es=12)
tealM=mat("teal",(0.05,0.55,0.6),0.3,coat=0.5,emit=(0.1,0.8,0.85),es=0.4)
filM=mat("fil",(0.04,0.04,0.045),0.4,metal=1.0)

def cyl(loc,r,h,m,rot=(0,0,0),seg=48):
    bpy.ops.mesh.primitive_cylinder_add(location=loc,radius=r,depth=h,vertices=seg,rotation=rot); o=bpy.context.object
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def sph(loc,sc,m,seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=sc
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def tubeP(pts,rad,m):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=5
    sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    sp.order_u=min(4,len(pts)); sp.use_endpoint_u=True
    o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def arrow(base,dirv,length,m,r=0.18):
    d=Vector(dirv).normalized(); sh=length*0.62; rot=d.to_track_quat('Z','Y').to_euler()
    cyl(tuple(Vector(base)+d*sh/2),r,sh,m,rot,24)
    bpy.ops.mesh.primitive_cone_add(location=tuple(Vector(base)+d*(sh+(length-sh)/2)),radius1=r*2.4,radius2=0,depth=length-sh,vertices=24,rotation=rot)
    put(bpy.context.object,m)
def letter(ch,loc,size=1.0,rot=(0,0,0)):
    try:
        bpy.ops.object.text_add(location=loc,rotation=rot); o=bpy.context.object
        o.data.body=ch; o.data.size=size; o.data.extrude=0.04; o.data.align_x='CENTER'; o.data.align_y='CENTER'
        o.data.materials.append(mat("ltr",(0.95,0.95,0.95),0.35,coat=0.4)); return o
    except Exception: return None

def bar_magnet(x,y,L=8.0,w=3.0,h=2.4,redleft=False,z=0.0,rot=(0,0,0)):
    """lying bar magnet, long axis X. z = rest height of the bottom. returns end x of red/blue"""
    e=bpy.data.objects.new("mag",None); bpy.context.collection.objects.link(e); e.location=(x,y,z+h/2); e.rotation_euler=rot
    a,b=(red,blue) if redleft else (blue,red)
    for s,m in ((-1,a),(1,b)):
        o=box("mg",(0,0,0),(L/2-0.02,w,h),m,0.16); o.location=(s*L/4,0,0); o.parent=e
    o=box("seam",(0,0,0),(0.1,w+0.05,h+0.05),steel,0.02); o.parent=e
    for s,ch in ((-1,'S' if not redleft else 'N'),(1,'N' if not redleft else 'S')):
        t=letter(ch,(s*L/4,0,h/2+0.03),size=w*0.55)
        if t: t.parent=e
    return e

def filings(poles,xr,yr,n=900,z=0.0,avoid=()):
    """iron filings on the table following the field of point poles [(x,y,q),...]; positions are fixed per seed"""
    rng=random.Random(5)
    me=bpy.data.meshes.new("fil"); bm=bmesh.new()
    for _ in range(n*3):
        x=rng.uniform(*xr); y=rng.uniform(*yr); thr=rng.random(); jit=rng.uniform(-0.25,0.25); Ls=rng.uniform(0.7,1.2)
        if any(x0<x<x1 and y0<y<y1 for (x0,x1,y0,y1) in avoid): continue
        fx=fy=0.0
        for (px,py,q) in poles:
            dx,dy=x-px,y-py; d2=dx*dx+dy*dy+0.4; d=d2**0.5; fx+=q*dx/(d2*d); fy+=q*dy/(d2*d)
        m=math.hypot(fx,fy)+1e-9
        k=min(1.0,m*40)                       # strong field = aligned, weak = random scatter
        if thr>min(1,m*30): continue
        ang=math.atan2(fy,fx)*k+(1-k)*(thr*6.28)+jit*(1-k*0.7)
        ux,uy=math.cos(ang),math.sin(ang)
        L=0.34*Ls; hw=0.03; px_,py_=-uy,ux
        vs=[]
        for (cx,cy) in ((x-ux*L,y-uy*L),(x+ux*L,y+uy*L)):
            for dz in (0.0,0.055):
                for sgn in (-1,1): vs.append(bm.verts.new((cx+px_*hw*sgn,cy+py_*hw*sgn,z+dz)))
        for f in [(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)]: bm.faces.new([vs[i] for i in f])
    bm.to_mesh(me); o=bpy.data.objects.new("filings",me); bpy.context.collection.objects.link(o); o.data.materials.append(filM); return o

def spark_ring(c,n,r,m=glowY):
    for k in range(n):
        a=random.random()*6.28; rr=r*random.uniform(0.4,1.0)
        sph((c[0]+rr*math.cos(a),c[1]+random.uniform(-0.3,0.3),c[2]+rr*abs(math.sin(a))*1.2),(0.09,0.09,0.09),m,8)


ZF0,ZF1=5.4,6.4
def toy(x,y,m,sz=1.3,rz=0.3):
    box("toy",(x,y,sz/2),(sz,sz,sz),m,0.2,rot=(0,0,rz))
yel=mat("yel",(0.95,0.62,0.05),0.3,coat=0.8)
def beam(y0=-17.0,L=36.0,coils=False,lit=()):
    box("flange",(0,y0+L/2,(ZF0+ZF1)/2),(9.4,L,ZF1-ZF0),steel,0.07)
    box("stem",(0,y0+L/2,(ZF0+0.4)/2),(2.0,L,ZF0-0.4),steel,0.06)
    box("plinth",(0,y0+L/2,0.25),(5.6,L,0.5),dsteel,0.1)
    for k in range(int(L/6)+1):   # bolts on the plinth, both sides
        for sx in (-1,1): cyl((sx*2.2,y0+0.8+k*6,0.56),0.22,0.14,steel,seg=6)
    if coils:
        n=int(L/2.6)
        for k in range(n):
            yy=y0+1.3+k*2.6
            for sx in (-1,1):
                c=box("pc",(sx*4.95,yy,(ZF0+ZF1)/2),(0.5,1.7,0.8),red if k%2==0 else blue,0.08)
                for j in range(5): box("pw",(sx*4.95,yy-0.68+j*0.34,(ZF0+ZF1)/2),(0.62,0.16,0.92),copper,0.05)
                if k in lit: box("glow",(sx*5.25,yy,(ZF0+ZF1)/2),(0.06,1.9,1.0),glowC if k%2==0 else glowO,0.02)
def emag(cx,y0,L,zt,h=2.2):
    """electromagnet: red/blue core, copper windings on both sides. zt = top of the core"""
    box("coreN",(cx,y0+L/2,zt-h*0.25),(1.9,L,h*0.5),red,0.06)
    box("coreS",(cx,y0+L/2,zt-h*0.75),(1.9,L,h*0.5),blue,0.06)
    for sx in (-1,1):
        for col in (0,1):
            for j in range(6):
                cyl((cx+sx*(1.15+col*0.36),y0+L/2,zt-0.2-j*0.36),0.17,L-0.04,copper,(math.pi/2,0,0),16)
def vehicle(y0,L,gap,side_mag=False):
    zt=ZF0-gap; h=2.2; sb=zt-h          # shelf top
    bb=zt+2.15                           # body bottom
    for s in (-1,1):
        box("shelf",(s*3.75,y0+L/2,sb-0.45),(4.5,L,0.9),white,0.18)
        box("wall",(s*5.75,y0+L/2,(sb-0.9+bb)/2),(0.9,L,bb-sb+0.9),white,0.18)
        emag(s*3.6,y0+0.02,L-0.04,zt,h)
        if side_mag:
            box("sm",(s*6.3,y0+L*0.3,ZF0+0.5),(0.4,2.0,0.9),red,0.08); box("sm",(s*6.3,y0+L*0.3+2.0,ZF0+0.5),(0.4,2.0,0.9),blue,0.08)
    box("body",(0,y0+L/2,bb+2.1),(12.4,L,4.2),white,0.55)
    box("trim",(0,y0+L/2,bb+0.5),(12.46,L-0.6,0.22),stripe,0.05)
    for k in range(int(L/2.4)):
        for s in (-1,1): box("win",(s*6.2,y0+1.3+k*2.4,bb+2.7),(0.08,1.5,1.1),glassd,0.12)
    return zt,sb,bb
def cutcam(d=20,z=7.2,x=4.0,tz=4.8,lens=32): return camera(Vector((x,-17-d,z)),Vector((0,-17,tz)),lens=lens,fstop=4.5)
def guideway(x0,x1,y=0.0,RZ=4.2):
    box("gway",((x0+x1)/2,y,RZ+0.7),(x1-x0,2.8,1.4),conc,0.1)
    box("gtop",((x0+x1)/2,y,RZ+1.45),(x1-x0,2.2,0.12),steel,0.02)
    xx=x0+0.3
    while xx<x1-0.2:
        box("coil",(xx,y,RZ+1.56),(0.5,2.0,0.1),copper,0.02); xx+=0.75
    for px in range(int(x0)+2,int(x1),9):
        box("pillar",(px,y,RZ/2),(1.3,1.8,RZ),conc,0.12); box("pbase",(px,y,0.15),(2.3,2.8,0.3),conc,0.05)
def make_train(x0,y,zc,L=24.0):
    Lb=L; nose=9.6
    prof=[(0.0,0),(1.4,0.02),(1.5,0.3),(1.5,Lb),(1.45,Lb+2),(1.28,Lb+4),(1.0,Lb+6),(0.65,Lb+8),(0.28,Lb+9.2),(0.0,Lb+nose)]
    o=lathe("body",prof,white,loc=(x0,y,zc),sx=0.85,sy=1.0,seg=96); o.rotation_euler=(0,math.pi/2,0)
    for s in (-1,1):
        for k in range(int(Lb/1.9)):
            box("winf",(x0+1.45+k*1.9,y+s*1.44,zc+0.28),(1.5,0.07,0.7),dsteel,0.12)
            box("win",(x0+1.45+k*1.9,y+s*1.465,zc+0.28),(1.3,0.06,0.52),glassd,0.1)
        for dx in (6.2,12.4,18.6):
            box("door",(x0+dx,y+s*1.49,zc-0.05),(0.05,0.04,1.5),dsteel,0.0); box("door2",(x0+dx+0.85,y+s*1.49,zc-0.05),(0.05,0.04,1.5),dsteel,0.0)
            box("dwin",(x0+dx+0.42,y+s*1.48,zc+0.3),(0.5,0.05,0.5),glassd,0.08)
        box("str",(x0+Lb/2+1,y+s*1.49,zc-0.42),(Lb+2,0.06,0.2),stripe,0.03)
        box("str2",(x0+Lb/2+1,y+s*1.49,zc-0.62),(Lb+2,0.06,0.07),red,0.02)
        # bogie that wraps AROUND the guideway (this is what makes it a maglev)
        box("skirt",(x0+Lb/2+0.5,y+s*1.48,zc-1.25),(Lb+1,0.16,1.5),white,0.08)
        box("claw",(x0+Lb/2+0.5,y+s*1.25,zc-1.95),(Lb+1,0.5,0.16),dsteel,0.05)
        for k in range(int(Lb/3)):
            box("mag",(x0+1.6+k*3,y+s*1.2,zc-1.82),(1.6,0.34,0.14),red if k%2 else blue,0.04)
        sph((x0+Lb+7.6,y+s*0.45,zc-0.05),(0.3,0.16,0.12),glowY,12)
    for k in range(4): box("ac",(x0+3+k*5.6,y,zc+1.3),(2.6,1.1,0.22),dsteel,0.08)
    sph((x0+Lb+4.2,y,zc+0.55),(1.7,0.85,0.42),glassd,24)
    box("nstr",(x0+Lb+3.0,y,zc-0.42),(4.0,2.3,0.14),stripe,0.05)
def tree(x,y,sc=1.0):
    g=mat("leaf",(0.08,0.36,0.12),0.6,noise=0.4,nscale=30); tr=mat("trunk",(0.3,0.17,0.08),0.7,noise=0.3,nscale=40)
    cyl((x,y,0.6*sc),0.16*sc,1.2*sc,tr,seg=12); cyl((x,y,0.04),0.5*sc,0.08,tr,seg=20)
    for k,(r,zz) in enumerate(((0.95,1.5),(0.75,2.15),(0.5,2.8))):
        bpy.ops.mesh.primitive_cone_add(location=(x,y,zz*sc),radius1=r*sc,radius2=0.05,depth=1.1*sc,vertices=20); put(bpy.context.object,g)
def house(x,y,rz=0.0,col=(0.75,0.3,0.2)):
    box("hs",(x,y,0.9),(2.2,1.8,1.8),mat("hw",(0.85,0.8,0.7),0.7,noise=0.2,nscale=60),0.06,rot=(0,0,rz))
    bpy.ops.mesh.primitive_cone_add(location=(x,y,2.3),radius1=1.75,radius2=0.1,depth=1.0,vertices=4,rotation=(0,0,rz+math.pi/4)); put(bpy.context.object,mat("roof",col,0.6,noise=0.3,nscale=50))
def railway_props():
    for (x,y,sc) in ((-14,-6,1.2),(-9,-8,0.9),(6,-7,1.1),(15,-9,1.3),(-20,9,1.2),(-3,9,1.0),(12,10,1.25),(22,8,0.9)): tree(x,y,sc)
    house(1,-10,0.3); house(-17,11,-0.2,(0.2,0.35,0.6)); house(18,11,0.5)

SC=int(os.environ.get("SCN","1"))
if SC==1:   # two magnets pushed together: they repel
    L=7.0; w=3.0; h=2.4; g=1.8
    bar_magnet(-g/2-L/2,0,L,w,h,redleft=False); bar_magnet(g/2+L/2,0,L,w,h,redleft=True)
    poles=[(-g/2-L,0,-1),(-g/2,0,1),(g/2,0,1),(g/2+L,0,-1)]
    filings(poles,(-14,14),(-8,8),1800,avoid=[(-g/2-L-0.1,-g/2+0.1,-w/2-0.1,w/2+0.1),(g/2-0.1,g/2+L+0.1,-w/2-0.1,w/2+0.1)])
    for yy in (-0.9,0,0.9):
        k=1-abs(yy)*0.3
        for sgn in (-1,1):
            xn=sgn*g/2; xs=sgn*(g/2+L)
            tubeP([(xn,yy,h*0.55),(xn,yy*1.8,h+2.6*k),(xn+sgn*L*0.5,yy*1.8,h+3.8*k),(xs-sgn*0.2,yy*1.4,h+2.0*k),(xs,yy,h*0.55)],0.06,glowC)
    arrow((-g/2-0.4,-w/2-1.3,1.2),(-1,0,0),2.6,glowO,0.16); arrow((g/2+0.4,-w/2-1.3,1.2),(1,0,0),2.6,glowO,0.16)
    toy(-11,6,yel); toy(10,7,stripe,1.2,0.8); toy(12.5,5.2,red,1.0,0.2)
    camera(Vector((-15,-17,9.5)),Vector((0.5,0,1.6)),lens=30,fstop=4.0)
elif SC in (2,3):   # 2: magnet under the heavy block should lift it   3: it flips and slams down
    bar_magnet(0,0,9,3.2,2.2,redleft=False)
    if SC==2:
        bar_magnet(0,0,9,3.2,2.2,redleft=False,z=5.0,rot=(math.pi,0,0))
        box("block",(0,0,9.6),(12,7,4.6),white,0.6); box("btrim",(0,0,7.5),(12.06,7.06,0.25),stripe,0.05)
        for sx in (-3,0,3):
            for sy in (-0.9,0.9): arrow((sx,sy,2.5),(0,0,1),2.2,glowC,0.1)
        light('AREA',(-6,-14,1.5),2600,(1,0.92,0.8),size=7,rot=(math.radians(82),0,math.radians(-20)))
        camera(Vector((-13,-21,8.5)),Vector((0,0,5.2)),lens=30,fstop=4.0)
    else:
        e=bar_magnet(1.2,0,9,3.2,2.2,redleft=True,z=2.3,rot=(math.radians(8),math.radians(-14),math.radians(14)))
        bpy.ops.mesh.primitive_cube_add(location=(2.2,0.3,7.6),rotation=(math.radians(10),math.radians(-16),math.radians(14)))
        o=bpy.context.object; o.scale=(6,3.5,2.3); bevel(o,0.6); put(o,white)
        for k in range(14): sph((random.uniform(-4,4),random.uniform(-2.2,-1.2),random.uniform(2.2,3.4)),(0.09,0.09,0.09),glowY,8)
        arrow((-6.5,0,10.5),(0.2,0,-1),3.2,glowO,0.18); arrow((9.5,0,9.5),(-0.3,0,-1),3.2,glowO,0.18)
        camera(Vector((-12,-22,8.5)),Vector((0.8,0,4.6)),lens=30,fstop=4.0)
    toy(-10,5,yel); toy(9.5,7,stripe,1.2,0.7); toy(-7.5,8,red,1.0,0.5)
elif SC==4:   # hang the vehicle from a steel beam instead
    beam(); vehicle(-6,11,0.55)
    toy(-12,-8,yel); toy(11,-4,stripe,1.2,0.6); toy(-10,6,red,1.0,0.2)
    camera(Vector((-19,-27,12)),Vector((0,-1,5.6)),lens=30,fstop=4.5)
elif SC==5:   # cutaway: electromagnets under the flange pull up
    beam(); zt,sb,bb=vehicle(-17,10,0.55)
    for s in (-1,1): arrow((s*3.6,-17.25,zt-2.0),(0,0,1),2.6,glowO,0.2)
    toy(-10,-15,yel); toy(10,-12,stripe,1.2,0.6)
    cutcam()
elif SC==6:   # too close: pulls harder, slams into the beam
    beam(); zt,sb,bb=vehicle(-17,10,0.02)
    for s in (-1,1):
        arrow((s*3.6,-17.25,zt-2.2),(0,0,1),3.2,glowO,0.3); spark_ring((s*3.6,-17.2,ZF0),16,1.6)
    toy(-10,-15,yel); toy(10,-12,stripe,1.2,0.6)
    cutcam(d=17,z=6.6,tz=5.0)
elif SC==7:   # too far: pull is weak, it drops
    beam(); zt,sb,bb=vehicle(-17,10,1.9)
    for s in (-1,1): arrow((s*3.6,-17.25,zt-1.4),(0,0,1),1.1,glowC,0.1)
    arrow((7.6,-17.25,bb+2.0),(0,0,-1),2.4,glowO,0.22)
    toy(-10,-15,yel); toy(10,-12,stripe,1.2,0.6)
    cutcam(d=18,z=6.4,tz=4.4)
elif SC==8:   # sensor measures the gap
    beam(); zt,sb,bb=vehicle(-17,10,0.55)
    for s in (-1,1):
        box("sens",(s*1.75,-16.4,zt-0.75),(0.9,1.3,1.0),tealM,0.1); cyl((s*1.75,-17.06,zt-0.75),0.22,0.06,glowC,(math.pi/2,0,0),20); box("slens",(s*1.75,-16.4,zt-0.27),(0.4,0.5,0.08),glassd,0.02)
        box("sarm",(s*2.35,-16.4,zt-0.9),(0.6,0.5,0.3),dsteel,0.05)
        for dx in (-0.12,0,0.12): tubeP([(s*1.75+dx,-16.4,zt-0.22),(s*1.75+dx,-16.4,ZF0)],0.025,glowC)
    box("d1",(-2.6,-17.3,ZF0-0.275),(0.06,0.06,0.55),glowY); box("d2",(-2.6,-17.3,ZF0),(0.7,0.06,0.06),glowY); box("d3",(-2.6,-17.3,zt),(0.7,0.06,0.06),glowY)
    light('AREA',(-5,-24,4),1500,(1,0.93,0.82),size=6,rot=(math.radians(85),0,math.radians(-12)))
    camera(Vector((-7,-33,7.5)),Vector((-0.8,-17,4.6)),lens=31,fstop=4.5)
elif SC==9:   # it floats
    beam(); zt,sb,bb=vehicle(-6,11,0.55)
    for s in (-1,1): box("gapglow",(s*3.6,-0.5,ZF0-0.27),(1.6,10.6,0.06),glowC,0.02)
    toy(-12,-8,yel); toy(14,-16,stripe,1.2,0.6); toy(13,4,red,1.0,0.3)
    camera(Vector((21,-27,4.6)),Vector((0,-1,6.6)),lens=30,fstop=4.0)
elif SC in (10,11):   # 10: magnets along the track pull it forward   11: switch poles fast -> it moves
    yv=-12 if SC==10 else 0
    k0=int((yv+11+17-1.3)/2.6)+1
    beam(coils=True,lit=(k0,k0+1) if SC==10 else (k0,k0+1,k0+2,k0+3))
    vehicle(yv,11,0.55,side_mag=True)
    arrow((8.5,yv+12,ZF0+0.5),(0,1,0),4.0 if SC==10 else 6.0,glowO,0.25)
    if SC==11:
        for k in range(7): box("streak",(random.uniform(-6,6),yv-2.5-random.uniform(0,5),random.uniform(4,11)),(0.06,random.uniform(2,5),0.06),glowC,0.02)
    toy(16,-17,yel); toy(-12,-3,stripe,1.2,0.6); toy(13,8,red,1.0,0.3)
    camera(Vector((19,-26,9.5)),Vector((1.5,yv+8,6.2)),lens=30,fstop=4.0)
elif SC in (12,13):   # reveal: this is a real maglev train
    RZ=4.2
    guideway(-34,34,2.0,RZ); railway_props()
    if SC==12:
        make_train(-20+T*0.8,2.0,RZ+1.6+1.28+0.35)
        box("lit",(-6,2.0,RZ+1.62),(2.4,2.2,0.08),glowC,0.01)
        camera(Vector((22,-17,6.4)),Vector((7,2,7.6)),lens=30,fstop=3.5)
    else:
        make_train(-12.0+T*1.2,2.0,RZ+1.6+1.28+0.35)
        camera(Vector((-24,-26,10)),Vector((2,2,7.2)),lens=30,fstop=4.5)
elif SC==20:   # ---------- 14 s sample timeline (TS = seconds) ----------
    t=T
    def ss(a,b,x):
        x=max(0.0,min(1.0,(x-a)/(b-a))); return x*x*(3-2*x)
    def lerp(a,b,k): return Vector(a)*(1-k)+Vector(b)*k
    if t<4.15:    # A: push two like poles together, they spring apart
        L=7.0; w=3.0; h=2.4
        if t<2.5: g=9.0-7.9*ss(0.2,2.2,t)+0.08*math.sin(t*40)*ss(2.0,2.4,t)
        else: g=1.1+5.2*(1-math.exp(-(t-2.5)*4.5)*math.cos((t-2.5)*8))
        bar_magnet(-g/2-L/2,0,L,w,h,redleft=False); bar_magnet(g/2+L/2,0,L,w,h,redleft=True)
        poles=[(-g/2-L,0,-1),(-g/2,0,1),(g/2,0,1),(g/2+L,0,-1)]
        filings(poles,(-16,16),(-8,8),1500,avoid=[(-g/2-L-0.15,-g/2+0.15,-w/2-0.15,w/2+0.15),(g/2-0.15,g/2+L+0.15,-w/2-0.15,w/2+0.15)])
        kk=0.55+0.45*ss(1.2,2.4,t)
        for yy in (-0.9,0,0.9):
            k=(1-abs(yy)*0.3)*kk
            for sgn in (-1,1):
                xn=sgn*g/2; xs=sgn*(g/2+L)
                tubeP([(xn,yy,h*0.55),(xn,yy*1.8,h+2.6*k),(xn+sgn*L*0.5,yy*1.8,h+3.8*k),(xs-sgn*0.2,yy*1.4,h+2.0*k),(xs,yy,h*0.55)],0.06,glowC)
        if t<2.4:
            for sgn in (-1,1): arrow((sgn*(g/2+L+3.4),0,1.2),(-sgn,0,0),2.6,glowO,0.2)
        elif t>2.55:
            a_=min(1.0,(t-2.55)*4)
            for sgn in (-1,1): arrow((sgn*(g/2+0.2),-w/2-1.3,1.2),(sgn,0,0),2.8*a_+0.2,glowO,0.18)
        toy(-13,6.5,yel); toy(12,7,stripe,1.2,0.8); toy(14.5,5.2,red,1.0,0.2)
        k=ss(0,4.15,t); camera(lerp((-19,-27,13.0),(-9,-27,10.0),k),Vector((0.0,0,-2.2)),lens=27,fstop=4.0)
    else:         # B: one magnet under something heavy -> it should lift.  C: it flips and slams. every time.
        h=2.2; HOV=5.0
        bx=-24+24*ss(4.25,5.2,t)
        rise=10.0*(1-ss(5.1,6.5,t))
        bob=0.22*math.sin((t-6.5)*4.2)*ss(6.5,7.0,t)
        wob=ss(8.7,10.6,t)
        # flip + slam (first at 10.7-12.0, replay at 13.0-13.85)
        yaw=math.pi*ss(10.7,11.55,t); hop=1.1*math.sin(math.pi*max(0,min(1,(t-10.7)/0.85)))
        drop=(HOV-h)*ss(11.7,11.95,t)
        if t>=12.95:
            up=ss(12.95,13.3,t); yaw=math.pi*(1-up)+math.pi*ss(13.35,13.65,t); hop=0.8*math.sin(math.pi*max(0,min(1,(t-13.35)/0.3)))
            drop=(HOV-h)*(1-up)+(HOV-h)*ss(13.62,13.82,t)
        hit=max(math.exp(-(t-11.95)*7) if t>=11.95 else 0, math.exp(-(t-13.82)*7) if t>=13.82 else 0)
        eb=bar_magnet(bx,0,9,3.2,h,redleft=False)
        eb.location.z+=hop; eb.rotation_euler=(0.10*wob*math.sin(t*13)*(1 if t<10.7 else 0),0,yaw+0.07*wob*math.sin(t*17)*(1 if t<10.7 else 0))
        grp=bpy.data.objects.new("grp",None); bpy.context.collection.objects.link(grp)
        et=bar_magnet(0,0,9,3.2,h,redleft=False,z=HOV,rot=(math.pi,0,0)); et.parent=grp
        o=box("block",(0,0,9.6),(12,7,4.6),white,0.6); o.parent=grp
        o=box("btrim",(0,0,7.5),(12.06,7.06,0.25),stripe,0.05); o.parent=grp
        for sx in (-4.2,4.2):
            o=box("rib",(sx,-3.52,9.6),(0.5,0.06,3.2),dsteel,0.02); o.parent=grp
        grp.location=(0,0,rise+bob-drop+0.25*hit*math.sin(t*60)); gone=(drop>0.5)
        grp.rotation_euler=(0.05*wob*math.sin(t*9)*(0 if gone else 1),0.07*wob*math.sin(t*11+1)*(0 if gone else 1)+0.03*hit,0)
        if 6.7<t<10.6 or 13.3<t<13.4:
            for sx in (-3,0,3):
                for sy in (-0.9,0.9): arrow((sx,sy,2.45),(0,0,1),1.6+0.5*math.sin(t*6+sx),glowC,0.1)
        if hit>0.12:
            rr=random.Random(3); e=1-hit
            for k in range(22):
                a_=rr.random()*6.28; r_=6.5+e*5*rr.random()
                sph((r_*math.cos(a_)*0.9,-3.6+rr.random()*1.0-e*2,1.0+e*4*rr.random()),(0.1,0.1,0.1),glowY,8)
        toy(-11,6,yel); toy(10.5,7.5,stripe,1.2,0.7); toy(-8,9,red,1.0,0.5); toy(13,-4,yel,1.0,1.1)
        light('AREA',(-6,-16,1.5),1100,(1,0.92,0.8),size=14,rot=(math.radians(82),0,math.radians(-20)))
        sh=Vector((0.35*hit*math.sin(t*70),0,0.3*hit*math.cos(t*55)))
        if t<8.6:
            k=ss(4.15,8.6,t); camera(lerp((-14,-22,9.0),(-9.5,-23,7.6),k),Vector((0,0,5.4)),lens=29,fstop=4.0)
        elif t<12.95:
            k=ss(8.6,12.95,t); camera(lerp((13,-21,7.6),(9,-19,6.2),k)+sh,Vector((0,0,4.6-0.8*ss(11.5,12.2,t))),lens=30,fstop=4.0)
        else:
            k=ss(12.95,14.2,t); camera(lerp((-3,-23,5.2),(0,-21,4.8),k)+sh,Vector((0,0,4.2)),lens=30,fstop=4.0)
else:
    raise SystemExit("unknown SCN")
S.cycles.samples=SMP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
import numpy as np
im=Image.open(OUT).convert('RGB'); a=np.asarray(im).astype(np.float32)/255
h,w,_=a.shape; yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2))
a=a*(1-0.38*np.clip(r-0.35,0,1)**1.6)[...,None]
g=np.random.default_rng(3).normal(0,0.012,(h,w,1)); a=np.clip(a+g,0,1)
Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2)).save(OUT)
