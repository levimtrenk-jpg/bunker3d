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
AV["HAIR_TONES"]=[(0.010,0.010,0.013)]*5
for _m in (AV["hrd"],AV["hair"]):
    _b=_m.node_tree.nodes["Principled BSDF"]; _b.inputs["Base Color"].default_value=(0.008,0.008,0.011,1); _b.inputs["Roughness"].default_value=0.32
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o,do_unlink=True)
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.render.image_settings.file_format='PNG'
S.view_settings.view_transform='Standard'; S.view_settings.exposure=0.0
S.cycles.max_bounces=6; S.cycles.transmission_bounces=6; S.cycles.glossy_bounces=4; S.cycles.diffuse_bounces=3
try: S.view_settings.look='AgX - Medium High Contrast'
except Exception: pass

# ---------- v4: matched to reference video (sky-blue bg, realistic finger, wet macro flesh, glass sensors)
def P(n):
    x=bpy.data.materials.new(n); x.use_nodes=True; return x,x.node_tree.nodes,x.node_tree.links,x.node_tree.nodes["Principled BSDF"]
def setb(b,**k):
    for a,v in k.items(): b.inputs[a].default_value=v
def coords(nd,lk):
    tc=nd.new("ShaderNodeTexCoord"); return tc.outputs["Object"]
def bumpnode(nd,lk,b,h,st,dist):
    bp=nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=st; bp.inputs["Distance"].default_value=dist
    lk.new(h,bp.inputs["Height"]); lk.new(bp.outputs["Normal"],b.inputs["Normal"])
def skin_mat():
    m,nd,lk,b=P("skin"); setb(b,**{"Base Color":(0.30,0.13,0.075,1),"Roughness":0.42,"Subsurface Weight":0.6,"Subsurface Scale":0.02,"Coat Weight":0.15,"Coat Roughness":0.3})
    b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2)
    v=coords(nd,lk)
    w=nd.new("ShaderNodeTexWave"); w.wave_type='RINGS'; w.inputs["Scale"].default_value=60; w.inputs["Distortion"].default_value=3; w.inputs["Detail"].default_value=2; lk.new(v,w.inputs["Vector"])
    n=nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=400; n.inputs["Detail"].default_value=6; lk.new(v,n.inputs["Vector"])
    mx=nd.new("ShaderNodeMath"); mx.operation='ADD'; lk.new(w.outputs["Fac"],mx.inputs[0]); lk.new(n.outputs["Fac"],mx.inputs[1])
    n2=nd.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=6; lk.new(v,n2.inputs["Vector"])
    cr=nd.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.24,0.10,0.06,1); cr.color_ramp.elements[1].color=(0.36,0.17,0.10,1)
    lk.new(n2.outputs["Fac"],cr.inputs["Fac"]); lk.new(cr.outputs["Color"],b.inputs["Base Color"])
    bumpnode(nd,lk,b,mx.outputs[0],0.35,0.002); return m
def finger_skin(c,r,glow=False):
    m,nd,lk,b=P("fskin"); setb(b,**{"Roughness":0.42,"Subsurface Weight":0.6,"Subsurface Scale":0.02,"Coat Weight":0.12,"Coat Roughness":0.3})
    b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2)
    v=coords(nd,lk); pos=nd.new("ShaderNodeNewGeometry").outputs["Position"]
    w=nd.new("ShaderNodeTexWave"); w.wave_type='RINGS'; w.inputs["Scale"].default_value=60; w.inputs["Distortion"].default_value=3; w.inputs["Detail"].default_value=2; lk.new(v,w.inputs["Vector"])
    n=nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=400; n.inputs["Detail"].default_value=6; lk.new(v,n.inputs["Vector"])
    mx=nd.new("ShaderNodeMath"); mx.operation='ADD'; lk.new(w.outputs["Fac"],mx.inputs[0]); lk.new(n.outputs["Fac"],mx.inputs[1])
    n2=nd.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=6; lk.new(v,n2.inputs["Vector"])
    cr=nd.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.24,0.10,0.06,1); cr.color_ramp.elements[1].color=(0.36,0.17,0.10,1); lk.new(n2.outputs["Fac"],cr.inputs["Fac"])
    def dist(sc):
        mp=nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=sc; mp.inputs["Location"].default_value=(-c[0]*sc[0],-c[1]*sc[1],-c[2]*sc[2]); lk.new(pos,mp.inputs["Vector"])
        vm=nd.new("ShaderNodeVectorMath"); vm.operation='LENGTH'; lk.new(mp.outputs[0],vm.inputs[0]); return vm.outputs["Value"]
    def ramp(inp,a,b_):
        rr=nd.new("ShaderNodeValToRGB"); rr.color_ramp.elements[0].position=a; rr.color_ramp.elements[0].color=(1,1,1,1); rr.color_ramp.elements[1].position=b_; rr.color_ramp.elements[1].color=(0,0,0,1); lk.new(inp,rr.inputs["Fac"]); return rr.outputs["Color"]
    blush=ramp(dist((2.2,0.8,1.0)),0.0,0.13); slit=ramp(dist((9.0,0.45,1.0)),0.028,0.05)
    m1=nd.new("ShaderNodeMix"); m1.data_type='RGBA'; m1.inputs["B"].default_value=(0.55,0.10,0.07,1); lk.new(blush,m1.inputs["Factor"]); lk.new(cr.outputs["Color"],m1.inputs["A"])
    m2=nd.new("ShaderNodeMix"); m2.data_type='RGBA'; m2.inputs["B"].default_value=(0.10,0.0,0.004,1); lk.new(slit,m2.inputs["Factor"]); lk.new(m1.outputs["Result"],m2.inputs["A"])
    lk.new(m2.outputs["Result"],b.inputs["Base Color"])
    if glow:
        e=nd.new("ShaderNodeMath"); e.operation='MULTIPLY'; e.inputs[1].default_value=7.0; lk.new(slit,e.inputs[0]); lk.new(e.outputs[0],b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value=(1,0.3,0.04,1)
    sm_=nd.new("ShaderNodeMath"); sm_.operation='MULTIPLY'; sm_.inputs[1].default_value=-6.0; lk.new(slit,sm_.inputs[0])
    hh=nd.new("ShaderNodeMath"); hh.operation='ADD'; lk.new(mx.outputs[0],hh.inputs[0]); lk.new(sm_.outputs[0],hh.inputs[1])
    bumpnode(nd,lk,b,hh.outputs[0],0.4,0.002); return m
def flesh_mat(hot=0.0):
    m,nd,lk,b=P("flesh%d"%int(hot*10)); setb(b,**{"Roughness":0.35,"Subsurface Weight":0.4,"Coat Weight":0.3,"Coat Roughness":0.25})
    v=coords(nd,lk)
    mp=nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.5,1.5,7); lk.new(v,mp.inputs["Vector"])
    n=nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=9; n.inputs["Detail"].default_value=14; n.inputs["Distortion"].default_value=1.5; lk.new(mp.outputs[0],n.inputs["Vector"])
    cr=nd.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements
    base=(0.30,0.006,0.012) if hot<0.5 else (0.40,0.06,0.004); hi=(0.64,0.05,0.045) if hot<0.5 else (0.95,0.30,0.03)
    e[0].position=0.40; e[0].color=(*base,1); e[1].position=0.62; e[1].color=(*hi,1)
    lk.new(n.outputs["Fac"],cr.inputs["Fac"]); lk.new(cr.outputs["Color"],b.inputs["Base Color"])
    bumpnode(nd,lk,b,n.outputs["Fac"],0.6,0.01); return m
def glass_mat(n,col,em=0.0):
    m,nd,lk,b=P(n); setb(b,**{"Base Color":(*col,1),"Roughness":0.04,"Transmission Weight":1.0,"IOR":1.25,"Coat Weight":1.0})
    if em: setb(b,**{"Emission Color":(*col,1),"Emission Strength":em})
    return m
def solid(n,col,r=0.3,em=0.0,emc=None,coat=0.5):
    m,nd,lk,b=P(n); setb(b,**{"Base Color":(*col,1),"Roughness":r,"Coat Weight":coat})
    if em: setb(b,**{"Emission Color":(*(emc or col),1),"Emission Strength":em})
    return m
M=dict(skin=skin_mat(), flesh=flesh_mat(0), fleshhot=flesh_mat(1),
 shell=glass_mat("shell",(0.70,0.85,1.0)), core=solid("core",(0.62,0.66,0.72),0.15),
 shellhot=glass_mat("shellhot",(0.95,0.45,0.10),em=0.8), corehot=solid("corehot",(1,0.9,0.7),0.2,em=5,emc=(1,0.85,0.6)),
 gel=glass_mat("gel",(0.85,0.95,1.0)), gelblue=glass_mat("gelblue",(0.35,0.85,0.85),em=0.3),
 nail=solid("nail",(0.42,0.20,0.15),0.3,coat=0.25), cut=solid("cut",(0.45,0.02,0.02),0.3,coat=1.0),
 cutglow=solid("cutglow",(1,0.35,0.05),0.2,em=12,emc=(1,0.35,0.05)),
 bottle=solid("bottle",(0.95,0.95,0.93),0.35,coat=0.6), steel=solid("steel",(0.7,0.72,0.75),0.2,coat=0.3),
 flame=solid("flame",(1,0.18,0.01),0.3,em=2.5,emc=(1,0.16,0.01),coat=0), flamec=solid("flamec",(1,0.45,0.04),0.3,em=4,emc=(1,0.42,0.03),coat=0),
 chili=solid("chili",(0.75,0.04,0.03),0.18,coat=1.0), leaf=solid("leaf",(0.10,0.40,0.14),0.4),
 dish=solid("dish",(0.8,0.9,1.0),0.05,coat=0.0), cell=solid("cell",(0.95,0.70,0.45),0.35,coat=0.6),
 line=solid("line",(1,0.6,0.15),0.3,em=4,emc=(1,0.5,0.1),coat=0), alarm=solid("alarm",(1,0.08,0.05),0.3,em=20,emc=(1,0.08,0.05)),
 merc=solid("merc",(0.9,0.1,0.05),0.2,em=3,emc=(1,0.1,0.05)), tick=solid("tick",(0.1,0.1,0.12),0.4))

def _alpha(m,a):
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=a
    try: m.surface_render_method='BLENDED'
    except Exception: pass
_alpha(M["dish"],0.18)
def link(o): S.collection.objects.link(o); return o
def smooth(o,lv=2):
    bpy.ops.object.shade_smooth(); s=o.modifiers.new("s","SUBSURF"); s.levels=lv; s.render_levels=lv
def sph(n,c,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=64,ring_count=32); o=bpy.context.object; o.name=n; o.scale=sc
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def cyl(n,p0,p1,r,m,v=64):
    p0=Vector(p0); p1=Vector(p1); d=p1-p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d.length,location=(p0+p1)/2)
    o=bpy.context.object; o.name=n; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def cam(loc,tgt,lens=50,fstop=2.8):
    c=bpy.data.cameras.new("cam"); c.lens=lens; c.sensor_width=36; c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    o=bpy.data.objects.new("cam",c); link(o); o.location=loc
    d=Vector(tgt)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.dof.focus_distance=d.length; S.camera=o
def area(n,loc,tgt,e,size,col):
    l=bpy.data.lights.new(n,"AREA"); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new(n,l); link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def lights(t=(0,0,0),k=1.0):
    area("key",(t[0]-1.2,t[1]-1.2,t[2]+2.2),t,230*k,3.5,(1,0.93,0.85))
    area("fill",(t[0]-2.0,t[1]-1.0,t[2]+0.3),t,25*k,3,(0.7,0.85,1.0))
    area("rim",(t[0],t[1]+2.0,t[2]+1.5),t,150*k,1.5,(0.8,0.9,1.0))
def world():
    S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True
    bg=S.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value=(0.054,0.44,0.77,1); bg.inputs["Strength"].default_value=1.0

# ---------- props
def finger(tip=(0,0,0),length=1.6,r=0.17,glow=False,gel=False,cut=True):
    t=Vector(tip)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=t,segments=64,ring_count=32); a_=bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=length,location=t-Vector((0,length/2,0)),rotation=(math.pi/2,0,0)); c_=bpy.context.object
    a_.select_set(True); c_.select_set(True); bpy.context.view_layer.objects.active=c_; bpy.ops.object.join(); o=bpy.context.object; o.name="finger"
    o.scale=(1.0,1.0,0.85); bpy.ops.object.transform_apply(scale=True)
    rm=o.modifiers.new("r","REMESH"); rm.mode='VOXEL'; rm.voxel_size=r/24
    smooth(o,1)
    cc=(t.x-r*0.78,t.y+r*0.0,t.z+r*0.60)                      # wound centre on the left of the tip, outside the nail
    o.data.materials.append(finger_skin(cc if cut else (9,9,9),r,glow))
    # nail = curved plate cut from a slightly larger copy of the finger (follows the surface, no floating arcs)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r*1.03,depth=r*1.7,location=t+Vector((0,-r*1.05,0)),rotation=(math.pi/2,0,0)); nl=bpy.context.object; nl.name="nail"
    nl.scale=(1.0,1.0,0.85); bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=48,ring_count=24,location=t+Vector((0,-r*1.05,r*0.62))); cb=bpy.context.object; cb.scale=(r*0.62,r*0.88,r*0.50); bpy.ops.object.transform_apply(scale=True)
    bm_=nl.modifiers.new("bi","BOOLEAN"); bm_.operation='INTERSECT'; bm_.object=cb; bm_.solver='EXACT'
    bpy.context.view_layer.objects.active=nl; bpy.ops.object.modifier_apply(modifier=bm_.name); bpy.data.objects.remove(cb,do_unlink=True)
    bpy.ops.object.shade_smooth(); nl.data.materials.append(M["nail"])
    if gel:   # thin gel film over the wound, not a bubble
        g=sph("gelfilm",(cc[0],cc[1],cc[2]+r*0.02),r*0.55,M["gel"],(1.0,1.7,0.22))
        for i in range(10): sph("gb",(cc[0]+random.uniform(-0.4,0.4)*r,cc[1]+random.uniform(-0.8,0.8)*r,cc[2]+r*0.05),random.uniform(0.003,0.007),M["gel"])
    return o
def gel_drop(c,r=0.08):
    sph("drop",c,r,M["gel"],(1,1,1.25))
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r*0.55,radius2=r*0.10,depth=r*1.5,location=(c[0],c[1],c[2]+r*1.55)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(M["gel"])
    for i in range(12): sph("bub",(c[0]+random.uniform(-0.55,0.55)*r,c[1]+random.uniform(-0.4,0.4)*r,c[2]+random.uniform(-0.8,0.7)*r),random.uniform(0.004,0.011),M["gel"],(1,1,random.uniform(1,2.2)))
    cyl("strand",(c[0],c[1],c[2]+r*2.2),(c[0],c[1],c[2]+r*3.0),r*0.12,M["gel"])
def bottle_nozzle(x,y,z):
    cyl("bneck",(x,y,z),(x,y,z+0.25),0.12,M["bottle"]); bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=0.12,radius2=0.03,depth=0.18,location=(x,y,z-0.09),rotation=(math.pi,0,0))
    o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(M["bottle"]); cyl("tip",(x,y,z-0.18),(x,y,z-0.24),0.025,M["steel"])
def flesh_field(hot=False,size=4.0):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,0)); o=bpy.context.object; o.name="flesh"
    o.rotation_euler=(math.radians(90),0,0)
    sd=o.modifiers.new("s","SUBSURF"); sd.subdivision_type='SIMPLE'; sd.levels=5; sd.render_levels=5
    tx=bpy.data.textures.new("ft","CLOUDS"); tx.noise_scale=0.55; tx.noise_depth=3
    dp=o.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=0.5; dp.mid_level=0.5
    tx2=bpy.data.textures.new("ft2","STUCCI"); tx2.noise_scale=0.25
    dp2=o.modifiers.new("d2","DISPLACE"); dp2.texture=tx2; dp2.strength=0.06
    bpy.ops.object.shade_smooth(); o.data.materials.append(M["fleshhot"] if hot else M["flesh"]); return o
def sensor(c,r,hot=False):
    sph("shell",c,r,M["shellhot"] if hot else M["shell"])
    sph("core",(c[0],c[1]-r*0.15,c[2]),r*0.45,M["corehot"] if hot else M["core"])
def gel_smear(pts):
    for (x,y,z,s) in pts: sph("smear",(x,y,z),s,M["gelblue"],(1.6,0.4,1.0))
def thermo(x,y,z,t,s=1.0):
    cyl("tube",(x,y,z),(x,y,z+0.8*s),0.035*s,M["gel"]); sph("bulb",(x,y,z),0.06*s,M["merc"])
    cyl("merc",(x,y,z),(x,y,z+max(0.05,(t-30)/16*0.7)*s),0.016*s,M["merc"])
    for k in range(8): cyl("tick",(x+0.04*s,y-0.02*s,z+0.08*s+k*0.085*s),(x+0.07*s,y-0.02*s,z+0.08*s+k*0.085*s),0.004*s,M["tick"])
def scientist(x,y,sc=1.0,arm_up=True):
    coat=AV["cmat"]("coat",(0.93,0.93,0.95),"n",0.7,220,0.4); pn=AV["cmat"]("pn",(0.16,0.18,0.28),"n",0.85,900,0.4)
    hb=AV["hair"].node_tree.nodes["Principled BSDF"]; hb.inputs["Base Color"].default_value=(0.012,0.012,0.015,1); hb.inputs["Roughness"].default_value=0.35
    fig=AV["person"]("sc_",x,y,sc,coat,pn,AV["hair"],AV["skin"],glasses=True,coat=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(("cyc","Circle")): bpy.data.objects.remove(o,do_unlink=True)
    if arm_up: fig["arm"][1].rotation_euler=(math.radians(-float(arm_up)),0,0)
    return fig
def hand_tip():
    bpy.context.view_layer.update()
    c=[o for o in bpy.data.objects if o.name.startswith(("sc_ftip1","sc_fing1"))] or [o for o in bpy.data.objects if o.name.startswith("sc_palm1")]
    return max((o.matrix_world.translation for o in c),key=lambda v:v.z)
def flame(x,y,z0,h=0.5):
    bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=0.12,radius2=0.0,depth=h,location=(x,y,z0+h/2)); o=bpy.context.object; o.name="flame"; smooth(o,2); o.data.materials.append(M["flame"])
    sph("flcore",(x,y,z0+0.10),0.07,M["flamec"],(1,1,2.2))
    for i,(dx,hh) in enumerate([(-0.07,0.32),(0.07,0.28),(0.0,0.42)]):
        bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=0.05,radius2=0.0,depth=hh,location=(x+dx,y,z0+hh/2+0.02),rotation=(0,dx*1.5,0)); t=bpy.context.object; smooth(t,2); t.data.materials.append(M["flame"])

# ---------- scenes (shot list copied from the reference video; Blender sensor-fit is on the long side, so width = 20/lens * distance)
SENS=[(0.08,0.45,0.13),(-0.2,0.05,0.12),(0.2,-0.2,0.14),(-0.12,-0.5,0.10),(0.25,0.62,0.09)]
def s1():   # gel drop hanging over the cut fingertip, extreme close-up
    world(); finger(); gel_drop((-0.13,0.0,0.50),0.06); bottle_nozzle(-0.13,0.0,0.95)
    lights((0,0,0.2)); cam((-0.10,-0.62,1.25),(-0.10,-0.02,0.15),lens=45,fstop=2.4)
def s2():   # scientist wincing, holding up the glowing fingertip
    world(); scientist(0,0,1.0,arm_up=70); t=hand_tip(); sph("tipglow",(t.x,t.y-0.012,t.z+0.01),0.012,M["cutglow"]); sph("halo",(t.x,t.y-0.012,t.z+0.01),0.030,M["flame"])
    lights((0.1,0,1.2)); cam((0.1,-1.7,1.3),(0.08,0,1.25),lens=50,fstop=2.8)
def s3():   # flame on the fingertip (no real fire: just the sensation)
    world(); finger(); flame(-0.13,0.0,0.10,0.42)
    lights((0,0,0.2),0.8); cam((-1.25,-0.35,0.5),(0,-0.1,0.30),lens=45,fstop=2.2)
def s4():   # macro inside the cut: wet red flesh, glass sensors
    world(); flesh_field(); random.seed(2)
    for (x,z,r) in SENS: sensor((x,-0.28,z),r)
    lights((0,-0.3,0),1.0); cam((0.0,-1.8,0.0),(0.0,-0.28,-0.05),lens=40,fstop=2.0)
def s5():   # gel (turquoise) creeping between the sensors
    world(); flesh_field()
    for (x,z,r) in SENS: sensor((x,-0.28,z),r)
    gel_smear([(-0.25,-0.22,0.4,0.12),(-0.3,-0.22,0.0,0.10),(0.0,-0.24,0.15,0.08),(-0.2,-0.22,-0.35,0.10)])
    lights((0,-0.3,0),1.0); cam((-0.1,-1.7,0.2),(0.0,-0.25,0.0),lens=40,fstop=2.0)
def s6():   # scientist with a chili pepper, lit sensor beside him
    world(); scientist(-0.15,0,1.0,arm_up=70)
    t=hand_tip(); c=sph("chili",(t.x+0.03,t.y-0.03,t.z+0.10),0.04,M["chili"],(1,1,3.0)); c.rotation_euler=(0,math.radians(20),0); cyl("stem",(t.x,t.y-0.03,t.z+0.22),(t.x-0.02,t.y-0.03,t.z+0.28),0.010,M["leaf"])
    sensor((0.55,-0.2,1.15),0.14,hot=True)
    lights((0,0,1.2)); cam((0.12,-2.9,1.1),(0.12,0,1.1),lens=50,fstop=2.8)
def s7():   # lab dish with ONE cell, thermometer 42 -> 34
    world(); d=cyl("dish",(0,0,-0.03),(0,0,0.02),0.55,M["dish"],96); bpy.ops.mesh.primitive_torus_add(major_radius=0.55,minor_radius=0.02,location=(0,0,0.03)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(M["dish"]); sph("cell",(0,0,0.06),0.16,M["cell"],(1,1,0.6))
    sph("nucleus",(0.03,-0.02,0.1),0.06,M["core"]); sph("adrop",(0,0,0.55),0.06,M["gel"],(1,1,1.2))
    thermo(0.52,0.1,0.0,34,0.9)
    lights((0,0,0.1),0.9); cam((0.0,-2.4,1.3),(0,0,0.15),lens=40,fstop=3.2)
def s8():   # 37 degrees is enough: sensors glow orange-white, flesh turns orange
    world(); flesh_field(hot=True)
    for (x,z,r) in SENS: sensor((x,-0.30,z),r,hot=True)
    lights((0,-0.3,0),0.7); cam((0.0,-1.8,0.0),(0.0,-0.28,-0.05),lens=40,fstop=2.0)
def s9():   # glowing nerve signal racing up + alarm
    world(); flesh_field(hot=True)
    cu=bpy.data.curves.new("nerve","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.015; cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(3)
    for p_,c in zip(sp.bezier_points,[(-0.25,-0.35,-0.55),(-0.1,-0.4,-0.15),(0.05,-0.35,0.2),(0.2,-0.4,0.55)]): p_.co=c; p_.handle_left_type=p_.handle_right_type='AUTO'
    link(bpy.data.objects.new("nerve",cu)); cu.materials.append(M["line"])
    sph("alarm",(0.22,-0.45,0.50),0.07,M["alarm"]); sensor((-0.15,-0.32,-0.5),0.09,hot=True)
    lights((0,-0.3,0),0.6); cam((0.0,-1.7,0.0),(0.0,-0.3,0.0),lens=40,fstop=2.8)
def s10():  # back to the finger: gel on top, cut glowing orange underneath
    world(); finger(glow=True,gel=True)
    lights((0,0,0.2),0.9); cam((-0.35,-0.45,0.8),(-0.1,0.0,0.12),lens=45,fstop=2.0)

world_done=None
{1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9,10:s10}[SCN]()
S.render.filepath=OUT
bpy.ops.render.render(write_still=True)
print("ok",SCN,OUT)
