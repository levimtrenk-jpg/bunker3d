import bpy, bmesh, math, os, random
from mathutils import Vector
SCN=int(os.environ.get("SCN","1")); CT=float(os.environ.get("CT","0.5"))
RES=int(os.environ.get("RES","50")); SMP=int(os.environ.get("SMP","48"))
OUT=os.environ.get("OUT","/tmp/r.png")
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.filepath=OUT

def sm(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def mat(name,col,rough=0.4,metal=0.0,trans=0.0,ior=1.45,noise=0.0,nscale=40,emit=None,es=0,coat=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal; b.inputs["Transmission Weight"].default_value=trans
    b.inputs["IOR"].default_value=ior; b.inputs["Coat Weight"].default_value=coat
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    if noise>0:
        n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=nscale; n.inputs["Detail"].default_value=10
        bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=noise
        nt.links.new(n.outputs["Fac"],bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"],b.inputs["Normal"])
        r=nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value=rough*0.75; r.inputs["To Max"].default_value=min(1,rough*1.3)
        nt.links.new(n.outputs["Fac"],r.inputs["Value"]); nt.links.new(r.outputs["Result"],b.inputs["Roughness"])
    return m
def put(o,m):
    o.data.materials.append(m); return o
def bevel(o,w,seg=4):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=seg; md.limit_method='ANGLE'
    bpy.context.view_layer.objects.active=o
    for p in o.data.polygons: p.use_smooth=True
    return o
def box(name,loc,size,m,bw=0.0,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(size[0]/2,size[1]/2,size[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bw: bevel(o,bw)
    return put(o,m)
def lathe(name,prof,m,loc=(0,0,0),sx=1.0,sy=1.0,seg=96):
    me=bpy.data.meshes.new(name); bm_=bmesh.new()
    rings=[]
    for i in range(seg):
        a=2*math.pi*i/seg; r=[]
        for (rad,z) in prof: r.append(bm_.verts.new((rad*math.cos(a)*sx,rad*math.sin(a)*sy,z)))
        rings.append(r)
    for i in range(seg):
        A=rings[i]; B=rings[(i+1)%seg]
        for k in range(len(prof)-1): bm_.faces.new((A[k],B[k],B[k+1],A[k+1]))
    bm_.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.location=loc
    for p in me.polygons: p.use_smooth=True
    sub=o.modifiers.new("s","SUBSURF"); sub.levels=1; sub.render_levels=2
    return put(o,m)
def light(kind,loc,energy,col=(1,1,1),size=1.0,rot=(0,0,0)):
    d=bpy.data.lights.new("L",kind); d.energy=energy; d.color=col
    if kind=='AREA': d.size=size; d.shape='DISK'
    o=bpy.data.objects.new("L",d); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return o
def aim(o,t):
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(loc,tgt,lens=35,fstop=4.0,focus=None):
    c=bpy.data.cameras.new("C"); c.lens=lens; c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    o=bpy.data.objects.new("C",c); bpy.context.collection.objects.link(o); o.location=loc; aim(o,tgt)
    c.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length; S.camera=o; return o

W=bpy.data.worlds.new("W"); S.world=W; W.use_nodes=True
W.node_tree.nodes["Background"].inputs[0].default_value=(0.004,0.012,0.03,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.6

# ---------- materials ----------
porc=mat("porc",(0.86,0.88,0.9),0.08,coat=0.6,noise=0.02,nscale=300)
water=mat("water",(0.75,0.9,1.0),0.02,trans=1.0,ior=1.33)
phoneM=mat("phone",(0.95,0.42,0.12),0.25,metal=0.7,noise=0.03,nscale=200)
glassBk=mat("back",(0.9,0.45,0.18),0.12,coat=1.0)
screen=mat("screen",(0.01,0.01,0.015),0.05,coat=1.0,emit=(0.05,0.2,0.6),es=0.6)
lens=mat("lens",(0.01,0.01,0.02),0.05,coat=1.0)
ring=mat("ring",(0.6,0.62,0.66),0.2,metal=1.0)
tile=mat("tile",(0.03,0.06,0.11),0.25,coat=0.3,noise=0.05,nscale=60)
grout=mat("grout",(0.03,0.04,0.06),0.9)
floorM=mat("floor",(0.05,0.07,0.1),0.35,noise=0.08,nscale=30)
riceM=mat("rice",(0.93,0.91,0.84),0.45,noise=0.02,nscale=400)
bagM=mat("bag",(0.42,0.3,0.17),0.9,noise=0.9,nscale=140)
chrome=mat("chrome",(0.8,0.82,0.85),0.08,metal=1.0)

