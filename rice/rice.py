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

# ---------- bathroom ----------
box("floor",(0,0,-0.02),(8,8,0.04),floorM)
for i in range(-10,11):
    box("gx",(i*0.4,0,0.001),(0.012,8,0.004),grout); box("gy",(0,i*0.4,0.001),(8,0.012,0.004),grout)
# back wall tiles (rounded, each its own tile)
random.seed(3)
for ix in range(-9,10):
    for iz in range(0,14):
        t=box("t",(ix*0.3,1.25,0.15+iz*0.3),(0.285,0.04,0.285),tile,bw=0.012)
box("wallbk",(0,1.28,2.0),(8,0.02,4.2),grout)
# side wall
for iy in range(-6,5):
    for iz in range(0,14):
        box("t",(-1.45,iy*0.3,0.15+iz*0.3),(0.04,0.285,0.285),tile,bw=0.012)
box("wallsd",(-1.48,0,2.0),(0.02,8,4.2),grout)

# ---------- toilet ----------
TX,TY=-0.45,0.55
lathe("pedestal",[(0.17,0.0),(0.19,0.02),(0.15,0.12),(0.14,0.3),(0.2,0.38)],porc,(TX,TY,0),sx=1.0,sy=1.25)
bowl=[(0.0,0.30),(0.08,0.30),(0.12,0.31),(0.17,0.34),(0.22,0.39),(0.25,0.41),(0.235,0.415),(0.205,0.395),(0.15,0.35),(0.12,0.33)]
bowl_out=[(0.2,0.36),(0.24,0.39),(0.255,0.405),(0.255,0.415)]
lathe("bowl",[(0.13,0.32),(0.17,0.345),(0.205,0.37),(0.235,0.395),(0.255,0.41),(0.262,0.425),(0.255,0.432),(0.24,0.43),(0.21,0.405),(0.17,0.37),(0.12,0.34),(0.08,0.325),(0.0,0.32)],porc,(TX,TY-0.06,0),sx=1.0,sy=1.3)
# seat ring (open, lifted)
lathe("seat",[(0.19,0.0),(0.25,0.0),(0.258,0.012),(0.25,0.024),(0.19,0.024),(0.183,0.012),(0.19,0.0)],porc,(0,0,0),sx=1.0,sy=1.3)
st=bpy.data.objects["seat"]; st.location=(TX,TY+0.32,0.44); st.rotation_euler=(math.radians(-80),0,0)
st.location=(TX,TY+0.26,0.44+0.31)
# water in bowl, disturbed
bpy.ops.mesh.primitive_circle_add(vertices=96,radius=0.2,fill_type='NGON',location=(TX,TY-0.06,0.355)); wtr=bpy.context.object
wtr.scale=(1,1.3,1); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode='OBJECT')
tx=bpy.data.textures.new("rip","CLOUDS"); tx.noise_scale=0.05
d=wtr.modifiers.new("d","DISPLACE"); d.texture=tx; d.strength=0.012
put(wtr,water)
# tank
box("tank",(TX,TY+0.42,0.68),(0.5,0.2,0.5),porc,bw=0.04)
box("lid",(TX,TY+0.42,0.945),(0.54,0.24,0.05),porc,bw=0.02)
bpy.ops.mesh.primitive_cylinder_add(radius=0.025,depth=0.02,location=(TX,TY+0.42,0.975)); put(bpy.context.object,chrome)
# decor: toilet paper holder, roll, plant, brush, mat
box("plate",(-1.43,0.2,0.65),(0.02,0.04,0.04),chrome,bw=0.005)
bpy.ops.mesh.primitive_cylinder_add(radius=0.006,depth=0.16,location=(-1.38,0.2,0.65),rotation=(math.radians(90),0,0)); put(bpy.context.object,chrome)
bpy.ops.mesh.primitive_cylinder_add(radius=0.055,depth=0.11,location=(-1.38,0.2,0.65),rotation=(math.radians(90),0,0)); put(bpy.context.object,mat("paper",(0.92,0.92,0.9),0.9,noise=0.3,nscale=120))
bpy.ops.mesh.primitive_cylinder_add(radius=0.07,depth=0.38,location=(-1.25,0.95,0.19)); put(bpy.context.object,mat("bin",(0.7,0.72,0.75),0.3,metal=1.0))
lathe("pot",[(0.06,0),(0.08,0.12),(0.0,0.12)],mat("pot",(0.15,0.1,0.08),0.6),(-0.05,1.12,1.0))
for k in range(9):
    a=k*0.7; bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05,location=(-0.05+0.06*math.cos(a),1.12+0.03*math.sin(a),1.16+0.02*k%3))
    l=bpy.context.object; l.scale=(1.5,0.3,0.6); l.rotation_euler=(0.3,0,a); put(l,mat("leaf%d"%k,(0.05,0.25,0.08),0.5))
box("shelf",(-0.05,1.14,0.99),(0.6,0.2,0.025),mat("wood",(0.25,0.14,0.07),0.5,noise=0.3,nscale=8),bw=0.006)
box("mat",(TX,TY-0.6,0.008),(0.6,0.45,0.016),mat("rug",(0.03,0.06,0.1),0.95,noise=0.6,nscale=300),bw=0.008)

# ---------- rice bag ----------
BX,BY=0.12,0.02
lathe("bag",[(0.0,0.0),(0.2,0.0),(0.23,0.05),(0.24,0.2),(0.22,0.34),(0.25,0.38),(0.27,0.4),(0.265,0.41),(0.24,0.39),(0.2,0.35)],bagM,(BX,BY,0),sx=1.0,sy=0.85)
bg=bpy.data.objects["bag"]; ns=bpy.data.textures.new("crumple","STUCCI"); ns.noise_scale=0.08
dd=bg.modifiers.new("d","DISPLACE"); dd.texture=ns; dd.strength=0.03
# rice mound + grains
lathe("ricefill",[(0.0,0.38),(0.12,0.37),(0.21,0.345),(0.2,0.33)],riceM,(BX,BY,0),sx=1.0,sy=0.85)
bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=0.006); g=bpy.context.object; g.scale=(1,1,2.6); put(g,riceM); g.name="grain"
random.seed(7)
def grain(p,r):
    o=g.copy(); o.location=p; o.rotation_euler=r; bpy.context.collection.objects.link(o)
for i in range(900):
    a=random.random()*6.283; rr=0.2*math.sqrt(random.random())
    z=0.38-0.03*(rr/0.2)**2+random.random()*0.01
    grain((BX+rr*math.cos(a),BY+0.85*rr*math.sin(a),z),(random.random()*3,random.random()*3,random.random()*3))
for i in range(160):  # spilled grains on floor
    a=random.random()*6.283; rr=0.28+0.35*random.random()**2
    grain((BX+rr*math.cos(a),BY+rr*math.sin(a),0.006),(math.pi/2,0,random.random()*6.28))
g.hide_render=True

# ---------- phone + water ----------
u=sm(CT)
P=Vector((TX,TY-0.06,0.36)).lerp(Vector((TX+0.25,TY-0.2,1.05)),u)
def phone(loc,rot):
    body=box("phone",loc,(0.075,0.16,0.008),phoneM,bw=0.009)
    body.rotation_euler=rot
    parts=[]
    bk=box("back",(0,0,-0.0041),(0.07,0.154,0.001),glassBk,bw=0.004); parts.append(bk)
    sc=box("screen",(0,0,0.0041),(0.07,0.154,0.001),screen,bw=0.004); parts.append(sc)
    bump=box("bump",(-0.016,0.05,-0.0055),(0.034,0.036,0.003),glassBk,bw=0.006); parts.append(bump)
    for (x,y) in [(-0.024,0.058),(-0.024,0.042),(-0.008,0.05)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0068,depth=0.003,location=(x,y,-0.0075)); r=bpy.context.object; put(r,ring); parts.append(r)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0052,depth=0.0032,location=(x,y,-0.0078)); r=bpy.context.object; put(r,lens); parts.append(r)
    for p_ in parts: p_.parent=body
    body.location=loc; body.rotation_euler=rot
    return body
ph=phone(P,(math.radians(-70+40*u),math.radians(12),math.radians(25+30*u)))
# drips & stream falling from phone down to bowl
random.seed(11)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=10); dr=bpy.context.object; put(dr,water); dr.name="drop"
bot=P+Vector((0,0,-0.05))
for i in range(70):
    t=random.random(); pos=bot.lerp(Vector((TX+random.uniform(-0.05,0.05),TY-0.06+random.uniform(-0.05,0.05),0.37)),t**0.8)
    pos+=Vector((random.gauss(0,0.03*t),random.gauss(0,0.03*t),0))
    o=dr.copy(); bpy.context.collection.objects.link(o); o.location=pos
    s=random.uniform(0.003,0.011); o.scale=(s,s,s*random.uniform(1.4,3.2))
for i in range(40):  # droplets clinging/spraying around phone
    o=dr.copy(); bpy.context.collection.objects.link(o)
    o.location=P+Vector((random.gauss(0,0.07),random.gauss(0,0.05),random.gauss(0.0,0.05)))
    s=random.uniform(0.002,0.006); o.scale=(s,s,s*1.6)
# splash crown in bowl
for i in range(26):
    a=i/26*6.283; r=0.07+random.random()*0.02; h=random.uniform(0.02,0.08)
    o=dr.copy(); bpy.context.collection.objects.link(o)
    o.location=(TX+r*math.cos(a),TY-0.06+1.2*r*math.sin(a),0.36+h/2); o.scale=(0.006,0.006,h/2); o.rotation_euler=(math.sin(a)*0.5,-math.cos(a)*0.5,0)
dr.hide_render=True

# ---------- lights ----------
k=light('AREA',(1.6,-1.2,2.4),420,(1.0,0.86,0.72),1.2); aim(k,(TX,TY,0.6))
f=light('AREA',(-1.0,-1.6,1.2),70,(0.45,0.65,1.0),1.5); aim(f,(TX,TY,0.6))
r=light('AREA',(0.2,1.0,2.2),160,(0.3,0.55,1.0),0.8); aim(r,P)
sp=light('SPOT',(TX+0.4,TY-0.9,2.4),260,(0.85,0.92,1.0)); aim(sp,P); sp.data.spot_size=math.radians(28); sp.data.spot_blend=0.8
# light fog
W.node_tree.nodes["Background"].inputs[1].default_value=0.5
camT=Vector(P)*0.5+Vector((TX,TY-0.06,0.38))*0.25+Vector((BX,BY,0.35))*0.25
CL=Vector((-0.05-0.08*u,-0.62,0.62+0.12*u)); camera(CL,camT,lens=24,fstop=2.8,focus=(P-CL).length)
print("PH",ph.location,ph.dimensions, st.location)
S.view_settings.exposure=-2.0
bpy.ops.render.render(write_still=True)
print("ok",OUT)
