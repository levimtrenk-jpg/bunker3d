import bpy, bmesh, math, os, random
from mathutils import Vector
here=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(here,'..','onion','oscene3.py')).read().split("# ============================ materials ============================")[0])
import re
_src=open(os.path.join(here,'..','onion','oscene3.py')).read()
for _n in ("simple","wood_mat","smooth","post"):
    _m=re.search(r"^def %s\(.*?(?=^\S)"%_n,_src,re.S|re.M); exec(_m.group(0))
WOOD=wood_mat("wood")
T=CT
W.node_tree.nodes["Background"].inputs[0].default_value=(0.01,0.06,0.06,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.25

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
    hh=math_(nt,'ADD',h,math_(nt,'MULTIPLY',fz.outputs["Fac"],vb=0.3))
    cr=ramp(nt,[(0.1,c1),(0.9,c2)]); L(nt,hh,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.9,Distance=0.006); L(nt,hh,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.9; b.inputs["Sheen Weight"].default_value=0.6; return m
def rope_mat(name,col):
    """twisted sewing thread: diagonal plies + fuzz"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["UV"],sx.inputs[0])
    ph=math_(nt,'ADD',math_(nt,'MULTIPLY',sx.outputs["X"],vb=900.0),math_(nt,'MULTIPLY',sx.outputs["Y"],vb=6.2832*3))
    s=math_(nt,'ABSOLUTE',math_(nt,'SINE',ph))
    fz=N(nt,"ShaderNodeTexNoise",Scale=900.0,Detail=3.0); L(nt,tc.outputs["Object"],fz.inputs["Vector"])
    h=math_(nt,'ADD',s,math_(nt,'MULTIPLY',fz.outputs["Fac"],vb=0.35))
    cr=ramp(nt,[(0.0,(col[0]*0.35,col[1]*0.35,col[2]*0.35)),(0.6,col),(1.0,(min(1,col[0]*1.3),min(1,col[1]*1.3),min(1,col[2]*1.3)))]); L(nt,h,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=1.0,Distance=0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.75; b.inputs["Sheen Weight"].default_value=0.8; return m
def steel_m():
    m,nt,b=NM("needle"); b.inputs["Base Color"].default_value=(0.86,0.87,0.9,1); b.inputs["Metallic"].default_value=1.0
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(900.0,900.0,3.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=2.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.08; rr.inputs["To Max"].default_value=0.22; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"]); return m
MAT=grid_mat(); CLOTH=weave_mat("cloth",(0.36,0.30,0.20),(0.72,0.66,0.52),46.0); THREAD=rope_mat("thr",(0.85,0.17,0.02)); STEEL=steel_m()
EDGE=weave_mat("edge",(0.45,0.38,0.27),(0.80,0.74,0.60),160.0)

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
def scene_base():
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-1.2)); put(bpy.context.object,MAT)
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,7,3),rotation=(math.pi/2,0,0)); put(bpy.context.object,MAT)
def fabric(z=0.0,th=0.07,w=5.0,d=2.2):
    f=box("fabric",(0,0,z-th/2),(w,d,th),CLOTH,0.012); return f
def stitches(n,x0,dx,y,z,down=0.0):
    """a finished row of stitches lying on the cloth, dipping into each hole"""
    pts=[]
    for i in range(n+1):
        x=x0+i*dx; pts+=[(x,y,z-0.07),(x,y,z-0.07),(x+dx*0.06,y,z+0.01),(x+dx*0.2,y,z+0.03),(x+dx*0.8,y,z+0.03),(x+dx*0.94,y,z+0.01)]
    return pts
def lights():
    for loc,e,col,size,tg in (((-3.2,-3.4,4.0),520,(1.0,0.90,0.78),2.0,(0,0,0.3)),((3.4,-2.6,1.2),160,(0.6,0.85,1.0),3.0,(0,0,0.3)),
                              ((1.5,2.5,3.0),420,(1.0,0.85,0.6),1.5,(0,0,0.3)),((0.2,-5.0,2.8),70,(1,1,1),5.0,(0,0,0.8))):
        aim(light('AREA',loc,e,col,size),tg)

if SCN==1:   # HOOK: the needle never goes all the way through, yet a clean row of stitches is left behind
    scene_base(); fabric()
    y=-0.55; x_n=0.30; dip=0.55*abs(math.sin(T*math.pi*3))      # needle bobbing
    tip=(x_n,y,-0.45+dip*0.0 if False else 0.25-0.7*(0.5+0.5*math.sin(T*6.28*2)))
    needle(tip)
    st=stitches(5,-2.2,0.5,y,0.0)
    eye=(x_n,y-0.03,tip[2]+0.36)
    pts=st+[(x_n-0.06,y-0.03,0.03),(eye[0]-0.03,eye[1]-0.02,eye[2]-0.04),(eye[0]+0.04,eye[1]+0.05,eye[2]+0.03),(x_n+0.085,y+0.03,eye[2]+0.5),(x_n+0.085,y+0.03,tip[2]+1.5),(x_n+0.12,y+0.03,tip[2]+2.6),(x_n+0.5,y+0.1,tip[2]+4.5)]
    thread(pts)
    for i in range(6):     # needle holes with slight pucker
        bpy.ops.mesh.primitive_torus_add(location=(-2.2+0.5*i,y,0.001),major_radius=0.045,minor_radius=0.014); put(bpy.context.object,EDGE)
    # decor on the mat: spool, pins, thimble, scissors-like blade, buttons
    lathe("spool",[(0.0,0.0),(0.22,0.0),(0.22,0.04),(0.10,0.06),(0.10,0.46),(0.22,0.48),(0.22,0.52),(0.0,0.52)],WOOD,loc=(-1.5,1.9,-1.2))
    lathe("spoolth",[(0.105,0.07),(0.19,0.09),(0.19,0.44),(0.105,0.455)],THREAD,loc=(-1.5,1.9,-1.2))
    r=random.Random(3)
    for i in range(5):
        lathe("btn%d"%i,[(0.0,0.0),(0.10,0.0),(0.12,0.02),(0.10,0.04),(0.0,0.03)],simple("btnm%d"%i,((0.85,0.2,0.15),(0.95,0.85,0.6),(0.15,0.3,0.6))[i%3],0.25,0.2,80,coat=0.6),loc=(1.2+r.uniform(-0.4,0.6),1.5+r.uniform(-0.3,0.5),-1.2))
    lathe("thimble",[(0.0,0.20),(0.07,0.20),(0.09,0.16),(0.10,0.0),(0.09,0.0),(0.08,0.15),(0.0,0.18)],simple("thim",(0.8,0.7,0.4),0.25,0.6,220,metal=1.0),loc=(2.0,0.9,-1.2))
    for i in range(4):
        px,py=-2.2+0.25*i,1.2+0.1*i
        bpy.ops.mesh.primitive_cylinder_add(radius=0.008,depth=0.5,location=(px,py,-1.19),rotation=(math.pi/2,0,0.5+0.3*i)); put(bpy.context.object,STEEL)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035,location=(px-0.25*math.sin(0.5+0.3*i),py+0.25*math.cos(0.5+0.3*i),-1.19)); put(smooth(bpy.context.object),simple("pinh%d"%i,(0.9,0.1,0.1),0.15,0.0,coat=1.0))
    camera(Vector((-1.2+0.3*T,-3.1,1.05)),Vector((-0.05,-0.5,0.5)),lens=50,fstop=4.5,focus=3.0)
    lights()

S.view_settings.look='AgX - Punchy'
S.render.use_motion_blur=False
bpy.ops.render.render(write_still=True)
post()
