import bpy, bmesh, math, os, random
from mathutils import Vector
here=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(here,'..','onion','oscene3.py')).read().split("# ============================ materials ============================")[0])
import re
_src=open(os.path.join(here,'..','onion','oscene3.py')).read()
for _n in ("simple","wood_mat","smooth","post"):
    _m=re.search(r"^def %s\(.*?(?=^\S)"%_n,_src,re.S|re.M); exec(_m.group(0).replace("p*0.42","p*0.72"))
WOOD=wood_mat("wood")
T=CT
exec(open(os.path.join(here,"..","common","stage.py")).read())

def grid_mat():
    """teal cutting mat: fine + coarse printed grid, slight rubber grain"""
    m,nt,b=NM("mat"); tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    def lines(scale,w):
        fx=math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',math_(nt,'FRACT',math_(nt,'MULTIPLY',sx.outputs["X"],vb=scale)),vb=0.5))
        fy=math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',math_(nt,'FRACT',math_(nt,'MULTIPLY',sx.outputs["Y"],vb=scale)),vb=0.5))
        return math_(nt,'GREATER_THAN',math_(nt,'MAXIMUM',fx,fy),vb=0.5-w)
    g=math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',lines(4.0,0.012),vb=0.55),lines(0.8,0.006))
    mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,g,mx.inputs[0]); mx.inputs[6].default_value=(0.020,0.20,0.19,1); mx.inputs[7].default_value=(0.10,0.42,0.40,1)
    L(nt,mx.outputs[2],b.inputs["Base Color"])
    n=N(nt,"ShaderNodeTexNoise",Scale=260.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.004); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.55; return m
def weave_mat(name,c1,c2,scale=70.0):
    """plain-weave cotton: crossing warp/weft threads with real relief"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    u=math_(nt,'MULTIPLY',sx.outputs["X"],vb=scale); v=math_(nt,'MULTIPLY',sx.outputs["Y"],vb=scale)
    su=math_(nt,'ABSOLUTE',math_(nt,'SINE',math_(nt,'MULTIPLY',u,vb=math.pi))); sv=math_(nt,'ABSOLUTE',math_(nt,'SINE',math_(nt,'MULTIPLY',v,vb=math.pi)))
    chk=math_(nt,'MODULO',math_(nt,'ADD',math_(nt,'FLOOR',u),math_(nt,'FLOOR',v)),vb=2.0)
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',su,chk),math_(nt,'MULTIPLY',sv,math_(nt,'SUBTRACT',va=1.0,b=chk)))
    fz=N(nt,"ShaderNodeTexNoise",Scale=500.0,Detail=4.0); L(nt,tc.outputs["Object"],fz.inputs["Vector"])
    tw=math_(nt,'ABSOLUTE',math_(nt,'SINE',math_(nt,'MULTIPLY',math_(nt,'ADD',u,v),vb=math.pi*0.5)))
    wr=N(nt,"ShaderNodeTexNoise",Scale=5.0,Detail=6.0); L(nt,tc.outputs["Object"],wr.inputs["Vector"])
    hh=math_(nt,'ADD',math_(nt,'ADD',math_(nt,'MULTIPLY',h,vb=0.6),math_(nt,'MULTIPLY',tw,vb=0.6)),math_(nt,'ADD',math_(nt,'MULTIPLY',fz.outputs["Fac"],vb=0.3),math_(nt,'MULTIPLY',wr.outputs["Fac"],vb=0.35)))
    cr=ramp(nt,[(0.25,c1),(0.95,c2)]); L(nt,math_(nt,"MULTIPLY",hh,vb=0.5),cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.9,Distance=0.006); L(nt,hh,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.85; b.inputs["Sheen Weight"].default_value=0.05; return m
def rope_mat(name,col):
    """twisted sewing thread: diagonal plies + fuzz"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["UV"],sx.inputs[0])
    ph=math_(nt,'ADD',math_(nt,'MULTIPLY',sx.outputs["X"],vb=900.0),math_(nt,'MULTIPLY',sx.outputs["Y"],vb=6.2832*3))
    s=math_(nt,'ABSOLUTE',math_(nt,'SINE',ph))
    fz=N(nt,"ShaderNodeTexNoise",Scale=900.0,Detail=3.0); L(nt,tc.outputs["Object"],fz.inputs["Vector"])
    h=math_(nt,'ADD',s,math_(nt,'MULTIPLY',fz.outputs["Fac"],vb=0.35))
    cr=ramp(nt,[(0.0,(col[0]*0.35,col[1]*0.35,col[2]*0.35)),(0.6,col),(1.0,(min(1,col[0]*1.3),min(1,col[1]*1.3),min(1,col[2]*1.3)))]); L(nt,h,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=1.0,Distance=0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.7; b.inputs["Sheen Weight"].default_value=0.08; return m
def steel_m():
    m,nt,b=NM("needle"); b.inputs["Base Color"].default_value=(0.86,0.87,0.9,1); b.inputs["Metallic"].default_value=1.0
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(900.0,900.0,3.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=2.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.08; rr.inputs["To Max"].default_value=0.22; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"]); return m
MAT=grid_mat(); CLOTH=weave_mat("cloth",(0.002,0.006,0.03),(0.02,0.05,0.19),52.0); THREAD=rope_mat("thr",(0.55,0.07,0.005)); STEEL=steel_m()
EDGE=weave_mat("edge",(0.005,0.015,0.06),(0.04,0.09,0.25),160.0)

def thread(pts,r=0.028,m=None):
    cu=bpy.data.curves.new("th",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for p,c in zip(sp.points,pts): p.co=(*c,1)
    sp.use_endpoint_u=True; sp.order_u=3; cu.bevel_depth=r; cu.bevel_resolution=6; cu.resolution_u=14; cu.use_fill_caps=True
    o=bpy.data.objects.new("th",cu); bpy.context.collection.objects.link(o); o.data.materials.append(m or THREAD); return o
def needle(tip,L_=2.4,r=0.05):
    """machine needle: long taper to a sharp point, eye near the tip, long groove above it, thick shank on top"""
    prof=[(0.0,0.0),(r*0.25,0.05),(r*0.7,0.16),(r,0.30),(r,L_*0.62),(r*1.15,L_*0.66),(r*2.2,L_*0.70),(r*2.2,L_),(0.0,L_)]
    o=lathe("needle",prof,STEEL,loc=tip)
    # eye: a small dark slot through the blade + groove strip
    box("eye",(tip[0],tip[1]-r*0.6,tip[2]+0.36),(r*0.55,r*1.2,0.12),simple("eyem",(0.02,0.02,0.02),0.6,0.0),r*0.25)
    box("groove",(tip[0],tip[1]-r*0.93,tip[2]+0.36+L_*0.17),(r*0.4,r*0.2,L_*0.30),simple("grv",(0.25,0.26,0.28),0.3,0.0,metal=1.0),0.0)
    return o

BLUE=rope_mat("thb",(0.62,0.52,0.30)); BRASS=simple("brass",(0.85,0.62,0.22),0.22,0.25,260,metal=1.0)
DARK=simple("darkm",(0.06,0.06,0.07),0.35,0.3,200,metal=0.9); WHITE=simple("white",(0.62,0.60,0.54),0.22,0.12,40,coat=0.7)
RED=simple("redp",(0.75,0.08,0.05),0.3,0.2,80,coat=0.5); FRAME=wood_mat("framew",(0.05,0.02,0.01),(0.16,0.07,0.03),(0.30,0.15,0.07))
K=3.2; H=1.6; OFF=Vector((0.0,-7.0,H*K+0.02))
def Wp(p): return Vector(p)*K+OFF
def cam(p,t,lens=35,fstop=5.6): p=Vector(t)+(Vector(p)-Vector(t))*1.4; camera(Wp(p),Wp(t),lens=lens,fstop=fstop)
def cyl(a,b,r,m,v=24):
    a=Vector(a); b=Vector(b); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2,vertices=v); o=bpy.context.object
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); smooth(o)
    for p in o.data.polygons:
        if abs(p.normal.z)>0.9: p.use_smooth=False
    return put(o,m)
Y0=-0.55
def fabric(x1=2.5,frame=True,xo=0.0):
    x0=-2.5; w=x1-x0
    box("fabric",((x0+x1)/2+xo,0,-0.035),(w,2.2,0.07),CLOTH,0.012)
    if frame:      # wooden stretcher frame on four turned legs: the cloth is held taut and the underside stays open
        for sy in (-1,1): box("fr",(xo,sy*1.2,-0.03),(5.5,0.22,0.2),FRAME,0.04)
        for sx in (-1,1): box("fr",(sx*2.64+xo,0,-0.03),(0.22,2.62,0.2),FRAME,0.04)
        for sx in (-1,1):
            for sy in (-1,1):
                lathe("leg",[(0.0,0.0),(0.13,0.0),(0.14,0.06),(0.08,0.16),(0.07,0.75),(0.10,0.9),(0.07,1.05),(0.09,1.46),(0.0,1.46)],FRAME,loc=(sx*2.64+xo,sy*1.2,-H))
                bpy.ops.mesh.primitive_cylinder_add(radius=0.03,depth=0.02,location=(sx*2.64+xo,sy*1.2,0.075),vertices=16); put(bpy.context.object,BRASS)
    # things lying on the cloth: pins pushed in, two buttons, a thimble on the frame
    for i,(px,py,a_) in enumerate(((-1.9,0.45,0.5),(-1.6,0.62,1.1),(-1.3,0.4,0.2))):
        if px+xo>x1+xo-0.2: continue
        d=Vector((math.cos(a_)*0.5,math.sin(a_)*0.5,0.22)); p0=Vector((px+xo,py,0.0)); cyl(p0-d*0.2,p0+d,0.008,STEEL,8)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045,location=p0+d); put(smooth(bpy.context.object),RED)
    for i,(px,py) in enumerate(((-2.1,0.8),(-0.7,0.75))):
        lathe("fbtn%d"%i,[(0.0,0.0),(0.12,0.0),(0.14,0.025),(0.12,0.05),(0.05,0.035),(0.0,0.035)],simple("fbtnm%d"%i,((0.7,0.5,0.2),(0.6,0.1,0.06))[i],0.25,0.2,80,coat=0.6),loc=(px+xo,py,0.0))
    if frame: lathe("thimble2",[(0.0,0.26),(0.10,0.26),(0.12,0.2),(0.13,0.0),(0.12,0.0),(0.105,0.2),(0.0,0.23)],BRASS,loc=(1.9+xo,1.2,0.07))
def top_stitches(n,x_end,dx=0.5,z=0.0,y=Y0,sgn=1):
    """finished stitches ending at the hole at x_end; sgn=-1 draws the underside row"""
    pts=[]; x0=x_end-n*dx
    for i in range(n):
        x=x0+i*dx; pts+=[(x,y,z-sgn*0.07),(x,y,z-sgn*0.07),(x+dx*0.06,y,z+sgn*0.01),(x+dx*0.2,y,z+sgn*0.03),(x+dx*0.8,y,z+sgn*0.03),(x+dx*0.94,y,z+sgn*0.01)]
    return pts
def holes(n,x_end,dx=0.5):
    for i in range(n+1):
        bpy.ops.mesh.primitive_torus_add(location=(x_end-i*dx,Y0,0.001),major_radius=0.045,minor_radius=0.014); put(bpy.context.object,EDGE)
def mneedle(x,tipz,bar=True):
    needle((x,Y0,tipz))
    if bar:
        cyl((x,Y0,tipz+2.3),(x,Y0,tipz+6.0),0.13,STEEL); box("clamp",(x,Y0,tipz+2.35),(0.34,0.34,0.3),DARK,0.04)
        cyl((x+0.17,Y0,tipz+2.35),(x+0.34,Y0,tipz+2.35),0.05,STEEL,12)
    return (x,Y0-0.03,tipz+0.36)
def up_thread(x,eye,top=5.0):
    return [(eye[0]-0.03,eye[1]-0.03,eye[2]-0.04),(eye[0]+0.04,eye[1]+0.06,eye[2]+0.03),(x+0.085,Y0+0.04,eye[2]+0.5),(x+0.085,Y0+0.04,eye[2]+1.6),(x+0.1,Y0+0.04,top)]
def arm_skeleton(xn):
    """bare skeleton of the machine: a column and an overhead beam that carry needle bar, tension discs, take-up lever and spool"""
    cx=2.2; cyy=1.75
    lathe("colbase",[(0.0,0.0),(0.5,0.0),(0.52,0.06),(0.3,0.16),(0.0,0.16)],DARK,loc=(cx,cyy,-H))
    cyl((cx,cyy,-H+0.1),(cx,cyy,4.3),0.17,STEEL); cyl((cx,cyy,4.15),(xn,cyy,4.15),0.15,STEEL); cyl((xn,cyy,4.15),(xn,Y0,4.15),0.13,STEEL)
    for p in ((cx,cyy,4.15),(xn,cyy,4.15),(xn,Y0,4.15)): bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2,location=p); put(smooth(bpy.context.object),DARK)
def spool(loc):
    lathe("spool",[(0.0,0.0),(0.24,0.0),(0.24,0.04),(0.10,0.07),(0.10,0.62),(0.24,0.65),(0.24,0.69),(0.0,0.69)],WOOD,loc=loc)
    lathe("spoolth",[(0.105,0.08),(0.20,0.10),(0.20,0.60),(0.105,0.615)],THREAD,loc=loc)
def bobbin(c,thread_m=None,r=0.26,d=0.2):
    """bobbin seen from the front (axis along y): blue thread wound between two steel flanges with holes"""
    o=lathe("bobth",[(0.07,-d/2+0.02),(r*0.9,-d/2+0.03),(r*0.9,d/2-0.03),(0.07,d/2-0.02)],thread_m or BLUE,loc=c); o.rotation_euler=(math.pi/2,0,0)
    for s_ in (-1,1):
        f=lathe("bobfl",[(0.05,0.0),(r,0.0),(r,0.02),(0.05,0.02)],STEEL,loc=(c[0],c[1]+s_*d/2,c[2])); f.rotation_euler=(math.pi/2,0,0)
    for k in range(3):
        a=k*2.094+0.5; cyl((c[0]+0.13*math.cos(a),c[1]-d/2-0.025,c[2]+0.13*math.sin(a)),(c[0]+0.13*math.cos(a),c[1]-d/2-0.012,c[2]+0.13*math.sin(a)),0.035,DARK,12)
    cyl((c[0],c[1]-d/2-0.03,c[2]),(c[0],c[1]+d/2+0.03,c[2]),0.045,STEEL,16)
def circle_pts(c,r,a0,a1,n,y):
    return [(c[0]+r*math.cos(a0+(a1-a0)*i/(n-1)),y,c[2]+r*math.sin(a0+(a1-a0)*i/(n-1))) for i in range(n)]
def rotary_hook(c,ang=0.0):
    """rotating hook: brass ring with a pointed beak and a gap, dark drive cup behind"""
    o=lathe("cup",[(0.0,0.0),(0.46,0.0),(0.48,0.05),(0.48,0.22),(0.44,0.22),(0.42,0.06),(0.0,0.06)],DARK,loc=(c[0],c[1]+0.32,c[2])); o.rotation_euler=(math.pi/2,0,0)
    pts=circle_pts(c,0.40,ang+0.5,ang+5.6,40,c[1]-0.02)
    cu=bpy.data.curves.new("hk",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,(p,q) in enumerate(zip(sp.points,pts)): p.co=(*q,1); p.radius=0.25+0.75*min(1.0,i/8.0)        # tapers to a sharp beak
    cu.bevel_depth=0.055; cu.bevel_resolution=5; cu.use_fill_caps=True
    ob=bpy.data.objects.new("hk",cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(BRASS)
    cyl((c[0],c[1]+0.3,c[2]),(c[0],c[1]+1.6,c[2]),0.07,STEEL,16)
    return pts[0]
def tension(xn):
    for k,dy in enumerate((0.0,0.07)):
        o=lathe("tens",[(0.0,0.0),(0.2,0.0),(0.22,0.02),(0.12,0.05),(0.0,0.05)],STEEL,loc=(xn+1.0,Y0-0.25-dy,3.0)); o.rotation_euler=(math.pi/2,0,0)
    cyl((xn+1.0,Y0-0.42,3.0),(xn+1.0,1.75,3.0),0.04,STEEL,12); o=lathe("knob",[(0.0,0.0),(0.1,0.0),(0.12,0.1),(0.0,0.12)],RED,loc=(xn+1.0,Y0-0.38,3.0)); o.rotation_euler=(math.pi/2,0,0)
def lever(xn,up=1.0):
    """take-up lever: pivots on the beam, eyelet at its end; up=1 pulled to the top"""
    piv=Vector((xn+0.75,Y0-0.12,3.75)); a=math.radians(200-55*up); end=piv+Vector((math.cos(a)*0.95,0,-math.sin(a)*0.95*-1 if False else math.sin(a)*0.95))
    cyl(piv+Vector((0,-0.06,0)),piv+Vector((0,2.2,0)),0.06,STEEL,16); box("lev",(piv+end)/2,(0.95,0.07,0.13),BRASS,0.02,rot=(0,-math.atan2(end.z-piv.z,end.x-piv.x),0))
    bpy.ops.mesh.primitive_torus_add(location=end,rotation=(math.pi/2,0,0),major_radius=0.085,minor_radius=0.028); put(smooth(bpy.context.object),STEEL)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1,location=piv+Vector((0,-0.08,0))); put(smooth(bpy.context.object),DARK)
    return tuple(end)
def presser(xn):
    cyl((xn+0.38,Y0+0.25,0.45),(xn+0.38,Y0+0.25,4.1),0.07,STEEL,16)
    box("pf_ank",(xn+0.38,Y0+0.12,0.32),(0.16,0.4,0.34),STEEL,0.03)
    for sy in (-1,1): box("pf_toe",(xn+0.02,Y0+sy*0.12,0.055),(1.0,0.12,0.05),STEEL,0.02)
    box("pf_heel",(xn+0.42,Y0,0.075),(0.34,0.44,0.09),STEEL,0.03)
def plate_and_dogs(xn,lift=1.0):
    box("plate",(xn+0.15,Y0+0.05,-0.11),(1.5,1.1,0.07),STEEL,0.015); cyl((xn+0.5,Y0+0.2,-0.14),(xn+0.5,Y0+0.2,-H),0.12,DARK)
    lathe("pbase",[(0.0,0.0),(0.34,0.0),(0.36,0.05),(0.2,0.12),(0.0,0.12)],DARK,loc=(xn+0.5,Y0+0.2,-H))
    for k,(px,py) in enumerate(((0.75,0.5),(0.75,-0.4),(-0.45,0.5))): cyl((xn+px,Y0+py,-0.076),(xn+px,Y0+py,-0.07),0.045,DARK,16)       # plate screws
    for sy in (-1,1):
        box("slot",(xn+0.12,Y0+sy*0.3,-0.073),(0.9,0.13,0.012),DARK,0.0)
        zb=-0.13+0.12*lift; box("dogbar",(xn+0.12,Y0+sy*0.3,zb-0.06),(0.82,0.1,0.12),STEEL,0.005)
        for k in range(10):
            bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=0.07,radius2=0.0,depth=0.09,location=(xn-0.24+0.08*k,Y0+sy*0.3,zb+0.045),rotation=(0,0.4,math.pi/4)); put(bpy.context.object,STEEL)
def machine(xn):
    """the finished sewing machine: bed, column, arm, head, handwheel, dials, spool"""
    box("bed",(0.2,0.1,-0.42),(5.6,2.4,0.7),WHITE,0.12); box("bedtrim",(0.2,0.1,-0.76),(5.7,2.5,0.08),DARK,0.03)
    box("col",(2.35,0.25,1.45),(1.1,1.5,3.1),WHITE,0.16); box("arm",(0.55,0.25,2.55),(4.7,1.5,1.0),WHITE,0.2); box("head",(xn+0.15,0.2,1.75),(1.15,1.45,1.5),WHITE,0.16)
    box("face",(xn-0.44,0.2,1.8),(0.03,1.1,1.2),DARK,0.01)
    o=lathe("wheel",[(0.0,0.0),(0.5,0.0),(0.55,0.05),(0.55,0.22),(0.42,0.28),(0.0,0.28)],DARK,loc=(2.9,0.25,2.3)); o.rotation_euler=(0,math.pi/2,0)
    for k,(x,z,m_) in enumerate(((1.3,2.6,RED),(1.9,2.6,DARK),(2.35,1.4,DARK))):
        o=lathe("dial%d"%k,[(0.0,0.0),(0.17,0.0),(0.19,0.03),(0.15,0.1),(0.0,0.11)],m_,loc=(x,-0.5,z)); o.rotation_euler=(math.pi/2,0,0)
    box("window",(0.4,-0.505,2.6),(1.0,0.02,0.34),simple("win",(0.03,0.05,0.06),0.05,0.0,coat=1.0),0.03)
    cyl((1.6,0.5,3.05),(1.6,0.5,3.55),0.035,STEEL,12); spool((1.6,0.5,3.08))
    cyl((xn,Y0,1.0),(xn,Y0,2.3),0.09,STEEL,16)
    box("npl",(xn+0.1,Y0+0.1,-0.062),(1.3,1.0,0.02),STEEL,0.005)
    box("stripe",(0.55,-0.505,2.2),(4.5,0.02,0.09),simple("stripe",(0.85,0.2,0.03),0.3,0.1,60,coat=0.6),0.0)
    for sx in (-2.3,2.7):
        for sy in (-0.9,1.1): cyl((sx,sy,-0.8),(sx,sy,-0.86),0.14,DARK,20)
    box("lamp",(xn+0.5,0.1,2.04),(0.5,0.3,0.03),simple("lampm",(1,0.9,0.7),0.3,0.0,emit=(1.0,0.85,0.6),es=4.0),0.01)
    box("seam",(1.75,-0.502,1.5),(0.015,0.01,3.0),DARK,0.0); box("lvr",(2.35,-0.52,2.0),(0.07,0.1,0.34),DARK,0.02)
    cyl((xn+0.05,Y0-0.08,2.35),(xn+0.05,Y0-0.2,2.35),0.03,STEEL,12)

before=set(bpy.data.objects)
xn=0.30
if SCN==1:    # HOOK: the needle never passes all the way through, yet a locked row of stitches is left behind
    p=T*5.0; n=int(p); fr_=p-n; feed=sm((fr_-0.3)/0.4); dx=0.5
    tip=-0.12-0.38*math.cos(fr_*6.2832)
    fabric(xo=1.0-(n+feed)*dx*0.4-0.0); eye=mneedle(xn,tip)
    xe=xn-feed*dx; NS=3+n; holes(NS,xe)
    extra=[(xn-0.05,Y0-0.04,max(0.06,eye[2]*0.5))] if eye[2]>0.15 else []
    thread(top_stitches(NS,xe)+[(xe,Y0,-0.02),(xe+0.02,Y0-0.02,0.04)]+extra+up_thread(xn,eye,6.0))
    C=((-1.6+0.4*T,-3.4,0.95),(0.0,-0.5,0.5),48)
elif SCN==2:  # BY HAND: needle with the eye at the blunt end goes right through, the thread follows, then it comes back up
    fabric()
    sl=0.7-1.45*sm(T*1.15); a=Vector((0.55,Y0,-0.62))+Vector((-0.35,0,0.93))*sl; b_=Vector((0.05,Y0,0.72))+Vector((-0.35,0,0.93))*sl       # needle axis: point below the cloth, eye above
    d=(b_-a).normalized(); cyl(a+d*0.25,b_,0.036,STEEL,16); bpy.ops.mesh.primitive_cone_add(radius1=0.036,radius2=0.0,depth=0.25,location=a+d*0.125,vertices=16); o=bpy.context.object; o.rotation_euler=(-d).to_track_quat('Z','Y').to_euler(); put(smooth(o),STEEL)
    bpy.ops.mesh.primitive_torus_add(location=b_+d*0.04,rotation=(math.pi/2,0,0),major_radius=0.05,minor_radius=0.02); o=bpy.context.object; o.scale=(0.6,1,1.6); put(smooth(o),STEEL)
    run=[]; 
    for i in range(4):
        x=-2.1+i*0.6; run+=[(x,Y0,-0.09),(x+0.05,Y0,0.0),(x+0.1,Y0,0.03),(x+0.28,Y0,0.03),(x+0.33,Y0,0.0),(x+0.38,Y0,-0.09),(x+0.5,Y0,-0.1)]
    e=b_+d*0.04
    thread([(-2.35,Y0,0.03),(-2.3,Y0,0.03)]+run+[(0.28,Y0,-0.1),(0.33,Y0,-0.02),(0.32,Y0-0.02,0.08),((0.33+e.x)/2-0.22,Y0-0.03,max(0.06,e.z*0.45)),(e.x+0.03,e.y-0.03,e.z-0.02),(e.x-0.03,e.y+0.03,e.z+0.0),(e.x-0.07,Y0+0.04,e.z-0.1)],0.024)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045,location=(-2.36,Y0,0.035)); put(smooth(bpy.context.object),THREAD)       # the knot
    spool((1.6,0.55,0.0)); lathe("thimble",[(0.0,0.26),(0.10,0.26),(0.12,0.2),(0.13,0.0),(0.12,0.0),(0.105,0.2),(0.0,0.23)],BRASS,loc=(-1.3,0.6,0.0))
    C=((-1.5+0.4*T,-3.3,1.0),(-0.2,-0.5,0.15),50)
elif SCN==3:  # EYE AT THE POINT: needle dips, starts back up, the thread bulges into a loop... and the loop leaves with the needle
    if T<0.35: tip=0.5-1.35*sm(T/0.35); g=0.0
    elif T<0.55: g=sm((T-0.35)/0.2); tip=-0.85+0.22*g
    elif T<0.72: g=1.0; tip=-0.63
    else: u=sm((T-0.72)/0.28); g=1.0-u; tip=-0.63+1.2*u
    fabric(); eye=mneedle(xn,tip); holes(4,xn)
    if eye[2]<-0.06:
        d=min(1.0,(-eye[2])/0.25)*g
        loop=[(xn-0.03,Y0-0.03,0.0),(xn+0.02+0.03*d,Y0-0.05-0.03*d,-0.06),(xn+0.03+0.33*d,Y0-0.06-0.06*d,eye[2]*0.35),(xn+0.03+0.40*d,Y0-0.06-0.06*d,eye[2]*0.75),(xn+0.04+0.16*d,Y0-0.06-0.02*d,eye[2]-0.03)]
    else: loop=[(xn-0.04,Y0-0.03,0.03)]+([(xn-0.05,Y0-0.04,max(0.06,eye[2]*0.5))] if eye[2]>0.15 else [])
    thread(top_stitches(4,xn)+loop+up_thread(xn,eye,6.0))
    C=((-1.3+0.4*T,-3.3,-0.15),(0.25,-0.5,-0.05),55)
elif SCN==4:  # SECOND THREAD: a shuttle carries a second thread through the loop; the needle leaves and the stitch is locked
    if T<0.6: tip=-0.63; g=1.0
    else: u=sm((T-0.6)/0.4); tip=-0.63+1.15*u; g=1.0-0.85*u
    fabric(); eye=mneedle(xn,tip); holes(4,xn)
    ez=min(eye[2],-0.12)
    loop=[(xn-0.03,Y0-0.03,0.0),(xn+0.02+0.03*g,Y0-0.06-0.06*g,-0.06),(xn+0.03+0.42*g,Y0-0.08-0.10*g,-0.10-0.08*g),(xn+0.03+0.50*g,Y0-0.08-0.10*g,-0.14-0.2*g),(xn+0.04+0.18*g,Y0-0.06-0.04*g,-0.16-0.26*g)]
    if eye[2]<-0.1: thread(top_stitches(4,xn)+loop+up_thread(xn,eye,6.0))
    else: thread(top_stitches(4,xn)+loop+[(xn+0.0,Y0-0.04,-0.05),(xn-0.02,Y0-0.03,0.04)]+([(xn-0.05,Y0-0.04,max(0.06,eye[2]*0.5))] if eye[2]>0.15 else [])+up_thread(xn,eye,6.0))
    sx_=xn-0.55+1.5*sm(T/0.55); sz=-0.25; sy_=Y0-0.17
    o=lathe("shuttle",[(0.0,-0.42),(0.04,-0.34),(0.085,-0.15),(0.095,0.1),(0.07,0.3),(0.0,0.36)],BRASS,loc=(sx_,sy_,sz)); o.rotation_euler=(0,math.pi/2,0)
    box("shwin",(sx_+0.02,sy_-0.09,sz),(0.3,0.03,0.09),BLUE,0.02)
    thread(top_stitches(4,xn,z=-0.07,sgn=-1)+[(xn-0.02,Y0,-0.1),(xn+0.06,Y0-0.08,-0.17),(max(xn+0.1,sx_-0.45),sy_,sz+0.02),(max(xn+0.14,sx_-0.36),sy_,sz)],0.026,BLUE)
    C=((-1.2+0.4*T,-3.2,-0.3),(0.35,-0.5,-0.15),58)
elif SCN==5:  # THE HOOK: the bobbin stays put, a spinning hook catches the loop and carries it right around the bobbin
    fabric(); tip=-0.30; eye=mneedle(xn,tip); holes(4,xn)
    c=(xn+0.05,Y0-0.02,-0.80); bobbin(c); beak=rotary_hook(c,ang=1.2-T*12.566)
    lp=circle_pts(c,0.47,math.radians(95),math.radians(95-330*(0.35+0.6*T)),26,Y0-0.16)
    thread(top_stitches(4,xn)+[(xn-0.03,Y0-0.03,0.0),(xn-0.02,Y0-0.1,-0.12)]+lp+[(xn+0.12,Y0-0.1,-0.2),(xn+0.03,Y0-0.06,-0.08)]+up_thread(xn,eye,6.0))
    thread(top_stitches(4,xn,z=-0.07,sgn=-1)+[(xn-0.02,Y0,-0.1),(xn+0.0,Y0-0.03,-0.3),(c[0]+0.05,c[1]-0.12,c[2]+0.22)],0.026,BLUE)
    C=((-0.8+0.4*T,-3.1,-0.75),(0.3,-0.5,-0.45),55)
elif SCN==6:  # TAKE-UP LEVER: an arm above yanks the slack back and pulls the stitch tight
    fabric(); arm_skeleton(xn); tip=0.35; eye=mneedle(xn,tip,True); holes(5,xn); tension(xn); le=lever(xn,0.5-0.5*math.cos(T*6.2832*2))
    spool((2.2,1.75,4.32)); 
    thread(top_stitches(5,xn)+[(xn-0.04,Y0-0.03,0.03)]+up_thread(xn,eye,2.4)+[(xn+0.12,Y0-0.05,3.0),(le[0],le[1]-0.03,le[2]-0.06),(le[0]+0.02,le[1]+0.02,le[2]+0.06),(xn+0.6,Y0-0.2,3.3),(xn+0.82,Y0-0.29,3.02),(xn+1.18,Y0-0.29,2.9),(xn+1.4,Y0-0.1,3.5),(2.0,1.2,4.5),(2.2,1.6,4.62)],0.022)
    c=(xn+0.05,Y0-0.02,-0.72); bobbin(c); rotary_hook(c,2.6)
    thread(top_stitches(5,xn,z=-0.07,sgn=-1)+[(xn-0.02,Y0,-0.1),(xn+0.0,Y0-0.03,-0.3),(c[0]+0.05,c[1]-0.12,c[2]+0.22)],0.026,BLUE)
    C=((-1.6+0.4*T,-4.3,2.7),(0.75,-0.3,2.3),42)
elif SCN==7:  # FEED DOGS: tiny teeth rise under the cloth and push it one stitch forward
    fabric(x1=xn+0.02); plate_and_dogs(xn,0.5+0.5*math.sin(T*6.2832*3)); presser(xn); tip=0.5; eye=mneedle(xn,tip,True); holes(4,xn)
    thread(top_stitches(4,xn)+[(xn-0.04,Y0-0.03,0.03)]+up_thread(xn,eye,6.0))
    C=((1.5-0.3*T,-1.9,0.42),(0.42,-0.5,0.02),60)
elif SCN==8:  # REVEAL: one motor drives it all. you have just invented the sewing machine
    fabric(x1=2.4,frame=False) if False else box("fabric",(-0.9,0.0,-0.035),(3.6,1.6,0.07),CLOTH,0.012)
    machine(xn); presser(xn); eye=mneedle(xn,0.25+0.2*math.cos(T*6.2832*8),False); holes(5,xn)
    thread(top_stitches(5,xn)+[(xn-0.04,Y0-0.03,0.03)]+up_thread(xn,eye,1.7)+[(xn-0.3,Y0-0.25,2.4),(xn-0.2,Y0-0.2,3.1),(0.9,0.2,3.2),(1.45,0.45,3.5),(1.6,0.3,3.6)],0.02)
    an=math.radians(-118+38*T); R=6.6
    C=((R*math.cos(an),R*math.sin(an),3.0),(0.2,0.0,1.0),38)

def props():
    r=random.Random(5); z=-H
    for i in range(6):
        lathe("btn%d"%i,[(0.0,0.0),(0.12,0.0),(0.14,0.025),(0.12,0.05),(0.05,0.035),(0.0,0.035)],simple("btnm%d"%i,((0.7,0.12,0.08),(0.85,0.7,0.4),(0.08,0.25,0.5))[i%3],0.25,0.2,80,coat=0.6),loc=(-2.0+r.uniform(0,1.4),-1.95+r.uniform(-0.3,0.25),z))
    for i in range(5):
        px,py,a=1.2+0.22*i,-1.9+0.08*i,0.4+0.35*i
        cyl((px,py,z+0.012),(px+0.55*math.cos(a),py+0.55*math.sin(a),z+0.012),0.008,STEEL,8)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04,location=(px,py,z+0.04)); put(smooth(bpy.context.object),RED)
    lathe("thimble",[(0.0,0.26),(0.10,0.26),(0.12,0.2),(0.13,0.0),(0.12,0.0),(0.105,0.2),(0.0,0.23)],BRASS,loc=(2.3,-1.6,z))
    sp=lathe("spool2",[(0.0,0.0),(0.24,0.0),(0.24,0.04),(0.10,0.07),(0.10,0.62),(0.24,0.65),(0.24,0.69),(0.0,0.69)],WOOD,loc=(-3.1,-1.2,z+0.24)); sp.rotation_euler=(0,math.pi/2,0.5)
    st=lathe("spool2t",[(0.105,0.08),(0.20,0.10),(0.20,0.60),(0.105,0.615)],BLUE,loc=(-3.1,-1.2,z+0.24)); st.rotation_euler=(0,math.pi/2,0.5)
    tape=simple("tape",(0.9,0.72,0.08),0.5,0.4,150)
    pts=[(-0.6+0.5*i,-2.3+0.12*math.sin(i*1.3),z+0.012) for i in range(7)]
    for p,q in zip(pts,pts[1:]):
        mid=(Vector(p)+Vector(q))/2; d=Vector(q)-Vector(p); box("tp",mid,(d.length+0.01,0.16,0.012),tape,0.0,rot=(0,0,math.atan2(d.y,d.x)))
        box("tk",mid+Vector((0,0,0.007)),(0.012,0.1,0.002),DARK,0.0,rot=(0,0,math.atan2(d.y,d.x)))
if SCN!=8: props()
root=bpy.data.objects.new("rig",None); bpy.context.collection.objects.link(root)
for o in list(bpy.data.objects):
    if o not in before and o.parent is None and o is not root: o.parent=root
root.scale=(K,K,K); root.location=OFF
if SCN==8: root.location=Vector((OFF.x,OFF.y,0.8*K+0.02))
OFF=root.location.copy()
build_stage(W,S,mat,put,light)
aim(light('AREA',Wp((-4.5,-3.0,5.0)),4200,(1.0,0.86,0.66),6.0),Wp((0.2,-0.4,0.6)))       # key from the left: one bright side, one shadow side
aim(light('AREA',Wp((4.0,2.5,2.5)),1100,(0.55,0.8,1.0),5.0),Wp((0.2,-0.4,0.4)))             # cool rim from behind-right
cam(C[0],C[1],lens=C[2],fstop=5.6)
S.view_settings.exposure=-0.6
S.render.use_motion_blur=False
bpy.ops.render.render(write_still=True)
post()
