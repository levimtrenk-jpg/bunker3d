# alcohol / sensors video - one still per scene (SCN 1..10). Blender bpy, runs on GitHub Actions only.
import bpy, math, sys, random, os
from mathutils import Vector
SCN=int(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4])
random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
# ---- load the zipper-video scientist builder (same method as zip/zscene.py)
HERE=os.path.dirname(os.path.abspath(__file__))
_av=open(os.path.join(HERE,"..","blender","avatar.py")).read()
_av=_av[:_av.index("def area(n,loc")]
_av=_av.replace("bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene","S=bpy.context.scene")
_av=_av.replace("ANG=float(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]);","ANG=0.0; OUT=''; RES=1; SMP=1;")
AV={"__name__":"avatar_ns"}
exec(compile(_av,"avatar_lib","exec"),AV)
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.render.image_settings.file_format='PNG'
S.view_settings.view_transform='AgX'; S.view_settings.exposure=-0.7
try: S.view_settings.look='AgX - Medium High Contrast'
except Exception: pass

# ---------- materials (palette: blue background, one skin tone, grey-blue sensors -> orange-red when lit)
def mat(n,c,r=0.5,m=0.0,coat=0.0,sss=0.0,em=0.0,emc=None,alpha=1.0):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Subsurface Weight"].default_value=sss
    b.inputs["Subsurface Radius"].default_value=(0.9,0.3,0.15)
    if em>0: b.inputs["Emission Color"].default_value=(*(emc or c),1); b.inputs["Emission Strength"].default_value=em
    if alpha<1:
        b.inputs["Alpha"].default_value=alpha
        try: x.surface_render_method='BLENDED'
        except Exception: pass
    return x
M=dict(
 skin=mat("skin",(0.80,0.50,0.34),0.42,sss=0.25), nail=mat("nail",(0.95,0.78,0.72),0.3,coat=0.5),
 flesh=mat("flesh",(0.44,0.08,0.07),0.35,sss=0.5),
 sensor=mat("sensor",(0.36,0.46,0.60),0.10,coat=0.8), sensor_lit=mat("sensor_lit",(1.0,0.42,0.12),0.2,em=3.0,emc=(1,0.4,0.1)),
 sensor_hot=mat("sensor_hot",(1,0.9,0.7),0.2,em=5.0,emc=(1,0.85,0.6)),
 glass=mat("glass",(0.8,0.9,1.0),0.02,coat=1.0,alpha=0.3), amber=mat("amber",(0.45,0.18,0.03),0.12,coat=0.6),
 label=mat("label",(0.92,0.9,0.85),0.6), steel=mat("steel",(0.55,0.57,0.62),0.3,m=1.0), wood=mat("wood",(0.35,0.18,0.08),0.55),
 chili=mat("chili",(0.75,0.04,0.03),0.22,coat=0.5), leaf=mat("leaf",(0.10,0.38,0.14),0.5),
 dish=mat("dish",(0.85,0.92,1.0),0.05,coat=1.0,alpha=0.25), cell=mat("cell",(0.92,0.72,0.38),0.3,sss=0.4),
 drop=mat("drop",(0.80,0.90,1.0),0.02,coat=1.0,alpha=0.5),
 flame=mat("flame",(1,0.5,0.1),0.3,em=6.0,emc=(1,0.45,0.1)), flamec=mat("flamec",(1,0.9,0.6),0.3,em=9.0,emc=(1,0.9,0.6)),
 bright=mat("bright",(1,0.2,0.1),0.3,em=4.0,emc=(1,0.2,0.1)), line=mat("line",(1,0.8,0.3),0.3,em=5.0,emc=(1,0.75,0.3)),
 alarm=mat("alarm",(1,0.05,0.05),0.3,em=8.0,emc=(1,0.05,0.05)), floor=mat("floor",(0.03,0.10,0.20),0.9),
 table=mat("table",(0.30,0.16,0.07),0.55),
)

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
def key(loc,tgt,e,size=2.0,col=(1,0.84,0.66)):
    l=bpy.data.lights.new("key","AREA"); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new("key",l); link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def fill(loc,e=40):
    l=bpy.data.lights.new("fill","AREA"); l.energy=e; l.size=3; l.color=(0.6,0.75,1.0)
    o=bpy.data.objects.new("fill",l); link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def world():
    S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True
    bg=S.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value=(0.10,0.28,0.45,1); bg.inputs["Strength"].default_value=0.5
    bpy.ops.mesh.primitive_plane_add(size=14,location=(0,1.2,0.7),rotation=(math.pi/2,0,0)); w=bpy.context.object; w.name='wall'; w.data.materials.append(M['floor'])
    bpy.ops.mesh.primitive_plane_add(size=14,location=(0,0,0)); fl=bpy.context.object; fl.name="floor"; fl.data.materials.append(M["floor"])
    bpy.ops.mesh.primitive_plane_add(size=0.5,location=(0,0,-0.5)); bpy.data.objects.remove(bpy.context.object,do_unlink=True)

# ---------- shared props (floor is z=0; props stand on it)
def finger(x=0.0,y=0.0,z=-0.6,lit=0.0):
    cyl("finger",(x,y,z),(x,y,0.30),0.075,M["skin"])
    sph("fingertip",(x,y,0.30),0.075,M["skin"])
    sph("nail",(x,y-0.05,0.36),0.035,M["nail"],(1,0.6,1.1))
    sph("cut",(x,y-0.03,0.40),0.015,M["flesh"],(1,1,0.5))
    if lit>0: sph("glow",(x,y-0.03,0.40),0.035*lit,M["bright"])
def bottle(x,y):
    cyl("bottle",(x,y,0.0),(x,y,0.45),0.11,M["amber"]); cyl("neck",(x,y,0.45),(x,y,0.6),0.04,M["amber"])
    box("lbl",(x,y-0.115,0.22),(0.14,0.01,0.12),M["label"])
    cyl("cap",(x,y,0.6),(x,y,0.66),0.045,M["steel"])
def sensors(cx,cy,cz,n=5,r=0.035,lit=None,sp=0.11):
    for i in range(n):
        for j in range(n):
            x=cx+(i-(n-1)/2)*sp; z=cz+(j-(n-1)/2)*sp
            on=lit is not None and (i+j) in lit
            sph("sens",(x,cy,z),r,M["sensor_lit"] if on else M["sensor"])
def thermo(x,y,t):
    cyl("tube",(x,y,0.0),(x,y,0.7),0.025,M["glass"])
    cyl("bulb",(x,y,-0.02),(x,y,0.02),0.045,M["glass"])
    h=max(0.02,(t-30)/16*0.6)
    cyl("merc",(x,y,0.0),(x,y,h),0.014,M["bright"] if t>=37 else M["sensor_lit"])
    for k in range(7): box("tick",(x+0.04,y,0.05+k*0.1),(0.03,0.005,0.006),M["steel"])
def kettle(x,y):
    cyl("kbody",(x,y,0.0),(x,y,0.35),0.2,M["steel"]); sph("klid",(x,y,0.38),0.07,M["steel"])
    cyl("khandle",(x-0.22,y,0.2),(x-0.22,y,0.1),0.02,M["wood"])
def scientist(x,y,sc=0.8,arm_up=True):
    coat=AV["cmat"]("coat",(0.90,0.90,0.92),"n",0.7,220,0.4)
    pn=AV["cmat"]("pn",(0.18,0.20,0.30),"n",0.85,900,0.4)
    fig=AV["person"]("sc_",x,y,sc,coat,pn,AV["hair"],AV["skin"],coat=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(("cyc","Circle")): bpy.data.objects.remove(o,do_unlink=True)
    if arm_up: fig["arm"][1].rotation_euler=(math.radians(-100),0,0)
    return fig
def flame(x,y,z0,h=0.35):
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=0.075,radius2=0.005,depth=h,location=(x,y,z0+h/2)); o=bpy.context.object; o.name='flame'; bpy.ops.object.shade_smooth(); o.data.materials.append(M['flame'])
    sph('flcore',(x,y,z0+0.04),0.06,M['flamec'],(1,1,1.4))
    for i in range(3): sph('flt',(x+random.uniform(-0.03,0.03),y,z0+0.12+i*0.09),0.035-i*0.007,M['flamec'],(1,1,1.5))
def nerve(y,z):
    cu=bpy.data.curves.new("nerve","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.012; cu.bevel_resolution=3
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(3)
    pts=[(-0.9,y,z-0.6),(-0.3,y+0.1,z),(0.3,y-0.1,z+0.6),(0.9,y,z+1.2)]
    for p,c in zip(sp.bezier_points,pts): p.co=c; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new("nerve",cu); link(o); cu.materials.append(M["line"])
def table(): box("table",(0,0,0.04),(3.0,1.4,0.08),M["table"],0.02)

# ---------- the 10 scenes (hero shots in 9:16 framing)
def s1():   # hook: bottle, drop on the fingertip, close-up
    world(); table(); bottle(-0.45,0.25); finger(0,0,-0.6)
    sph("drop",(0,-0.04,0.46),0.03,M["drop"],(1,1,1.3))
    key((0.8,-1.2,1.2),(0,0,0.3),110); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.1,0.55),(0,0,0.3),lens=85,fstop=2.8)
def s2():   # scientist, glowing fingertip held in front
    world(); scientist(0.0,0.0,0.8); finger(0.7,-0.55,0.3,lit=1.0)
    key((-1.0,-1.6,1.6),(0,0,0.9),150); fill((1.2,-1.2,0.6))
    cam((0.3,-3.2,1.0),(0.2,0,0.9),lens=60,fstop=4.0)
def s3():   # flame above a calm finger
    world(); finger(0,0,-0.6); flame(0,-0.03,0.40)
    key((0.9,-1.3,1.2),(0,0,0.35),100); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.0,0.5),(0,0,0.35),lens=85,fstop=2.8)
def s4():   # macro: flesh, grid of grey-blue sensors, kettle and thermometer
    world(); box("flesh",(0,0,-0.2),(1.6,0.5,1.4),M["flesh"],0.25)
    sensors(0,-0.27,-0.2,n=5,r=0.04)
    thermo(-0.42,-0.2,42)
    key((-1.0,-1.5,1.8),(0,0,0),150); fill((1.2,-1.0,0.5))
    cam((0.0,-1.9,-0.2),(0,0,-0.2),lens=60,fstop=2.8)
def s5():   # sensors off, droplets creeping in
    world(); box("flesh",(0,0,-0.2),(1.6,0.5,1.4),M["flesh"],0.25)
    sensors(0,-0.27,-0.2,n=5,r=0.04)
    for i in range(6): sph("drp",(-0.25+i*0.1,-0.3,0.2-i*0.05),0.025,M["drop"],(1,1,1.2))
    key((-1.0,-1.5,1.8),(0,0,0),150); fill((1.2,-1.0,0.5))
    cam((0.0,-1.9,-0.2),(0,0,-0.2),lens=60,fstop=2.8)
def s6():   # scientist with a chili pepper, lit sensors
    world(); scientist(-0.25,0.0,0.8,arm_up=False); table()
    sph("chili",(0.30,-0.2,0.10),0.06,M["chili"],(1,1,3.5)); cyl("stem",(0.30,-0.2,0.2),(0.30,-0.2,0.14),0.02,M["leaf"])
    sensors(0.25,0.3,0.6,n=3,r=0.04,lit=[0,1,2,3])
    key((-1.0,-1.6,1.6),(0,0,0.7),150); fill((1.2,-1.2,0.6))
    cam((0.0,-3.2,0.9),(0.1,0,0.8),lens=60,fstop=4.0)
def s7():   # petri dish with one cell, thermometer at 34
    world(); table(); cyl("dish",(0,0,0.08),(0,0,0.16),0.42,M["dish"],64)
    sph("cell",(0,0,0.2),0.12,M["cell"]); thermo(-0.6,0.2,34)
    key((0.8,-1.4,1.4),(0,0,0.1),140); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.9,0.9),(0,0,0.1),lens=60,fstop=4.0)
def s8():   # thermometer at 37, sensors turning white-hot
    world(); table(); thermo(-0.45,0.0,37)
    sensors(0.25,0.0,0.6,n=4,r=0.045,lit=[0,1,2,3,4,5,6])
    key((0.9,-1.4,1.3),(0,0,0.5),140); fill((-1.0,-1.2,0.4))
    cam((0.0,-2.0,0.7),(0.05,0,0.5),lens=60,fstop=4.0)
def s9():   # nerve line and alarm light
    world(); box("flesh",(0,0,0.0),(2.2,0.4,2.6),M["flesh"],0.2)
    nerve(-0.15,0.0); sph("alarm",(0.5,-0.35,0.9),0.12,M["alarm"])
    key((-1.0,-1.4,1.5),(0,0,0),150); fill((1.2,-1.0,0.5))
    cam((0.0,-3.0,0.3),(0.1,0,0.2),lens=50,fstop=5.6)
def s10():  # closing: finger back to calm, bottle
    world(); table(); bottle(-0.45,0.25); finger(0,0,-0.6)
    key((0.8,-1.2,1.2),(0,0,0.3),110); fill((-1.0,-1.2,0.4))
    cam((0.0,-1.1,0.55),(0,0,0.3),lens=85,fstop=2.8)

{1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9,10:s10}[SCN]()
S.render.filepath=OUT
bpy.ops.render.render(write_still=True)
print("ok",SCN,OUT)
