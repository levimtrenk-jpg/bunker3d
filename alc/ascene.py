# alcohol / sensors video - one still per scene (SCN 1..10). Blender bpy, runs on GitHub Actions only.
import bpy, math, sys, random
from mathutils import Vector
SCN=int(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4])
random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.render.image_settings.file_format='PNG'
S.view_settings.view_transform='AgX'
try: S.view_settings.look='AgX - Medium High Contrast'
except Exception: pass

# ---------- materials (palette: blue background, one skin tone, grey-blue sensors -> orange-red when lit)
def mat(n,c,r=0.5,m=0.0,coat=0.0,sss=0.0,em=0.0,emc=None,alpha=1.0):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Subsurface Weight"].default_value=sss
    b.inputs["Subsurface Radius"].default_value=(0.9,0.35,0.2)
    if em>0: b.inputs["Emission Color"].default_value=(*(emc or c),1); b.inputs["Emission Strength"].default_value=em
    if alpha<1:
        b.inputs["Alpha"].default_value=alpha
        try: x.surface_render_method='BLENDED'
        except Exception: pass
    return x
M=dict(
 skin=mat("skin",(0.85,0.54,0.38),0.42,sss=0.35), flesh=mat("flesh",(0.62,0.10,0.09),0.38,sss=0.6),
 sensor=mat("sensor",(0.42,0.52,0.66),0.12,coat=0.6), sensor_lit=mat("sensor_lit",(1.0,0.45,0.12),0.2,em=6,emc=(1,0.4,0.1)),
 sensor_hot=mat("sensor_hot",(1,0.9,0.7),0.2,em=12,emc=(1,0.85,0.6)),
 glass=mat("glass",(0.8,0.9,1.0),0.02,coat=1.0,alpha=0.35), amber=mat("amber",(0.55,0.25,0.05),0.1,coat=0.5),
 label=mat("label",(0.95,0.95,0.92),0.6), steel=mat("steel",(0.6,0.62,0.66),0.3,m=1.0), wood=mat("wood",(0.40,0.22,0.1),0.55),
 coat=mat("coat",(0.92,0.92,0.94),0.6,coat=0.1), pants=mat("pants",(0.18,0.2,0.3),0.7), hair=mat("hair",(0.12,0.08,0.05),0.5),
 chili=mat("chili",(0.8,0.05,0.04),0.25,coat=0.4), leaf=mat("leaf",(0.12,0.42,0.16),0.5), dish=mat("dish",(0.9,0.95,1.0),0.05,coat=1.0,alpha=0.3),
 cell=mat("cell",(0.9,0.75,0.4),0.3,sss=0.4), drop=mat("drop",(0.85,0.93,1.0),0.02,coat=1.0,alpha=0.55),
 bright=mat("bright",(1,0.2,0.1),0.3,em=10,emc=(1,0.2,0.1)), line=mat("line",(1,0.8,0.3),0.3,em=12,emc=(1,0.75,0.3)),
 alarm=mat("alarm",(1,0.05,0.05),0.3,em=18,emc=(1,0.05,0.05)), table=mat("table",(0.18,0.11,0.07),0.6),
 floor=mat("floor",(0.06,0.18,0.26),0.9),
)
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,0,-1.2)); fl=bpy.context.object; fl.data.materials.append(M["floor"])

def link(o): S.collection.objects.link(o); return o
def sph(n,c,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=48,ring_count=24); o=bpy.context.object; o.name=n; o.scale=sc
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def cyl(n,p0,p1,r,m,v=48):
    p0=Vector(p0); p1=Vector(p1); d=p1-p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d.length,location=(p0+p1)/2)
    o=bpy.context.object; o.name=n; o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def box(n,c,sz,m,bev=0.0):
    bpy.ops.mesh.primitive_cube_add(location=c); o=bpy.context.object; o.name=n
    o.scale=(sz[0]/2,sz[1]/2,sz[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bev>0:
        b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=4
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def cam(loc,tgt,lens=50,fstop=5.6):
    c=bpy.data.cameras.new("cam"); c.lens=lens; c.sensor_width=36; c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    o=bpy.data.objects.new("cam",c); link(o); o.location=loc
    d=Vector(tgt)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.dof.focus_distance=d.length; S.camera=o
def key(loc,tgt,e,size=2.5,col=(1,0.82,0.62)):
    l=bpy.data.lights.new("key","AREA"); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new("key",l); link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def fill(loc,e=200):
    l=bpy.data.lights.new("fill","AREA"); l.energy=e; l.size=4; l.color=(0.6,0.75,1.0)
    o=bpy.data.objects.new("fill",l); link(o); o.location=loc; o.rotation_euler=(0,0,0)
def world():
    S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True
    bg=S.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value=(0.04,0.14,0.30,1); bg.inputs["Strength"].default_value=0.6

# ---------- shared props
def finger(x=0.0,y=0.0,z=-0.6,lit=0.0):
    cyl("finger",(x,y,z),(x,y,0.30),0.075,M["skin"])
    sph("fingertip",(x,y,0.30),0.075,M["skin"])
    sph("cut",(x,y-0.02,0.36),0.018,M["flesh"],(1,1,0.4))           # small cut on the tip
    if lit>0: sph("glow",(x,y-0.02,0.36),0.03*lit,M["bright"])
def bottle(x,y,z):
    cyl("bottle",(x,y,z),(x,y,z+0.45),0.11,M["amber"]); cyl("neck",(x,y,z+0.45),(x,y,z+0.6),0.04,M["amber"])
    box("lbl",(x,y-0.115,z+0.22),(0.14,0.01,0.12),M["label"])
    cyl("cap",(x,y,z+0.6),(x,y,z+0.66),0.045,M["steel"])
def sensors(cx,cy,cz,n=5,r=0.035,lit=None,sp=0.11):
    lit=lit or []
    for i in range(n):
        for j in range(n):
            x=cx+(i-(n-1)/2)*sp; z=cz+(j-(n-1)/2)*sp
            on=(i+j) in lit if lit else False
            sph("sens",(x,cy,z),r,M["sensor_lit"] if on else M["sensor"])
def thermo(x,y,z,t):
    cyl("tube",(x,y,z),(x,y,z+0.7),0.025,M["glass"])
    cyl("bulb",(x,y,z-0.02),(x,y,z+0.02),0.045,M["glass"])
    h=max(0.02,(t-30)/16*0.6)
    cyl("merc",(x,y,z),(x,y,z+h),0.014,M["bright"] if t>=37 else M["sensor_lit"])
    for k in range(7): box("tick",(x+0.04,y,z+k*0.1),(0.03,0.005,0.006),M["steel"])
def kettle(x,y,z):
    cyl("kbody",(x,y,z),(x,y,z+0.35),0.2,M["steel"]); sph("klid",(x,y,z+0.38),0.07,M["steel"])
    cyl("khandle",(x-0.22,y,z+0.2),(x-0.22,y,z+0.1),0.02,M["wood"])
    sph("steam",(x,y,z+0.5),0.04,M["glass"])
def scientist(x,y,z,s=1.0):
    box("coat",(x,y,z+0.55*s),(0.42*s,0.24*s,0.75*s),M["coat"],0.05*s)
    box("legs",(x,y,z-0.25*s),(0.34*s,0.22*s,0.55*s),M["pants"],0.03*s)
    sph("head",(x,y,z+1.25*s),0.17*s,M["skin"])
    sph("hair",(x,y+0.01*s,z+1.36*s),0.18*s,M["hair"],(1.0,1.0,0.7))
    cyl("armL",(x-0.26*s,y,z+0.95*s),(x-0.30*s,y,z+0.35*s),0.08*s,M["coat"])
    cyl("armR",(x+0.26*s,y,z+0.95*s),(x+0.46*s,y-0.1*s,z+1.25*s),0.08*s,M["coat"])   # right arm raised
    sph("handR",(x+0.48*s,y-0.12*s,z+1.36*s),0.07*s,M["skin"])
    sph("eyeL",(x-0.06*s,y-0.15*s,z+1.27*s),0.02*s,M["hair"]); sph("eyeR",(x+0.06*s,y-0.15*s,z+1.27*s),0.02*s,M["hair"])
def nerve(y,z):
    cu=bpy.data.curves.new("nerve","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.012; cu.bevel_resolution=3
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(3)
    pts=[(-0.9,y,z-0.6),(-0.3,y+0.1,z),(0.3,y-0.1,z+0.6),(0.9,y,z+1.2)]
    for p,c in zip(sp.bezier_points,pts): p.co=c; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new("nerve",cu); link(o); cu.materials.append(M["line"])

def table():
    box("table",(0,0,-0.45),(3.0,1.4,0.1),M["table"],0.02)

# ---------- the 10 scenes
def s1():   # hook: bottle, drop on the fingertip, close-up
    table(); bottle(-0.45,0.25,-0.4); finger(0,0,-0.6)
    sph("drop",(0,-0.02,0.44),0.03,M["drop"],(1,1,1.3))
    key((0.8,-1.2,1.2),(0,0,0.3),420); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.1,0.55),(0,0,0.25),lens=85,fstop=2.8)
def s2():   # scientist, glowing fingertip
    table(); scientist(0.25,0.0,-0.4); finger(0.7,-0.1,-0.9,lit=1.0)
    key((-1.0,-1.4,1.6),(0,0,0.9),520); fill((1.2,-1.2,0.6))
    cam((0.2,-3.0,0.9),(0.3,0,0.8),lens=60,fstop=4.0)
def s3():   # flame above a calm finger
    table(); finger(0,0,-0.6)
    for i in range(6):
        sph("fl",(0.0+random.uniform(-0.03,0.03),-0.02,0.42+i*0.05),0.05-i*0.005,M["bright"],(1,1,1.6))
    sph("flcore",(0,-0.02,0.42),0.035,M["line"],(1,1,1.4))
    key((0.9,-1.3,1.2),(0,0,0.35),380); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.0,0.5),(0,0,0.3),lens=85,fstop=2.8)
def s4():   # macro: flesh, grid of grey-blue sensors, kettle and thermometer
    box("flesh",(0,0,0),(1.2,0.6,1.2),M["flesh"],0.25)
    sensors(0,-0.31,0,n=5,r=0.04,lit=[])
    kettle(0.9,0.6,-1.2); thermo(-0.8,0.4,-1.1,42)
    key((-1.0,-1.5,1.8),(0,0,0),720); fill((1.2,-1.0,0.5))
    cam((0.0,-1.9,0.2),(0,0,0),lens=85,fstop=2.8)
def s5():   # sensors off, droplets creeping in
    box("flesh",(0,0,0),(1.2,0.6,1.2),M["flesh"],0.25)
    sensors(0,-0.31,0,n=5,r=0.04,lit=[])
    for i in range(6): sph("drp",(-0.25+i*0.1,-0.25,0.25-i*0.06),0.025,M["drop"],(1,1,1.2))
    key((-1.0,-1.5,1.8),(0,0,0),640); fill((1.2,-1.0,0.5))
    cam((0.0,-1.9,0.2),(0,0,0),lens=85,fstop=2.8)
def s6():   # scientist with a chili pepper, lit sensors
    table(); scientist(-0.2,0.0,-0.4)
    sph("chili",(0.55,-0.2,-0.05),0.07,M["chili"],(1,1,3.5)); cyl("stem",(0.55,-0.2,0.2),(0.55,-0.2,0.1),0.02,M["leaf"])
    sensors(0.5,0.3,0.6,n=3,r=0.04,lit=[0,1,2,3])
    key((-1.0,-1.4,1.6),(0,0,0.7),520); fill((1.2,-1.2,0.6))
    cam((0.0,-3.2,0.9),(0.1,0,0.7),lens=60,fstop=4.0)
def s7():   # petri dish with one cell, thermometer at 34
    table(); cyl("dish",(0,0,-0.2),(0,0,-0.12),0.45,M["dish"],64)
    sph("cell",(0,0,-0.15),0.12,M["cell"]); thermo(-0.6,0.2,-0.35,34)
    key((0.8,-1.4,1.4),(0,0,0),520); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.4,0.9),(0,0,-0.1),lens=60,fstop=4.0)
def s8():   # thermometer at 37, sensors turning white-hot
    table(); thermo(-0.5,0.0,-0.55,37)
    sensors(0.45,0.0,0.0,n=4,r=0.045,lit=[0,1,2,3,4,5,6])
    key((0.9,-1.4,1.3),(0,0,0),560); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.8,0.5),(0,0,0),lens=60,fstop=4.0)
def s9():   # nerve line and alarm light
    box("flesh",(0,0,0),(2.2,0.4,2.6),M["flesh"],0.2)
    nerve(-0.15,0.0)
    sph("alarm",(1.0,-0.4,0.9),0.12,M["alarm"])
    key((-1.0,-1.4,1.5),(0,0,0),600); fill((1.2,-1.0,0.5))
    cam((0.0,-2.4,0.3),(0,0,0),lens=60,fstop=5.6)
def s10():  # closing: finger back to calm, bottle
    table(); bottle(-0.45,0.25,-0.4); finger(0,0,-0.6)
    key((0.8,-1.2,1.2),(0,0,0.3),420); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.1,0.55),(0,0,0.25),lens=85,fstop=2.8)

world()
{1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9,10:s10}[SCN]()
S.render.filepath=OUT
bpy.ops.render.render(write_still=True)
print("ok",SCN,OUT)
