import bpy, bmesh, math, sys, os, random, json
from mathutils import Vector
FRAME=int(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4])
T=FRAME/30.0
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
clamp=lambda v,a=0.0,b=1.0: max(a,min(b,v))
ease=lambda u: u*u*(3-2*u)
def seg(t0,t1): return ease(clamp((T-t0)/max(1e-6,t1-t0)))
def lin(t0,t1): return clamp((T-t0)/max(1e-6,t1-t0))
# ------------------------------------------------------------------ materials
def mat(n,c,r=0.5,coat=0.0,alpha=1.0,sss=0.0,emit=None,metal=0.0,spec=0.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=metal
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=0.08; b.inputs["Alpha"].default_value=alpha
    b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Specular IOR Level"].default_value=spec
    if emit: b.inputs["Emission Color"].default_value=(*emit[0],1); b.inputs["Emission Strength"].default_value=emit[1]
    return m
def nodes(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]
def bump(m,kind,scale,strength,dist=0.01,color=None,rot=None,detail=8,**kw):
    n,l,b=nodes(m); tc=n.new("ShaderNodeTexCoord"); src=tc.outputs["Object"]
    if rot is not None:
        mp=n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=rot; l.new(src,mp.inputs["Vector"]); src=mp.outputs["Vector"]
    if kind=="noise":
        t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=scale; t.inputs["Detail"].default_value=detail; l.new(src,t.inputs["Vector"]); h=t.outputs["Fac"]
    elif kind=="voronoi":
        t=n.new("ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value=scale; l.new(src,t.inputs["Vector"]); h=t.outputs["Distance"]
    elif kind=="wave":
        t=n.new("ShaderNodeTexWave"); t.wave_type='BANDS'; t.bands_direction=kw.get("dir",'X'); t.inputs["Scale"].default_value=scale; t.inputs["Distortion"].default_value=kw.get("distort",2.0); t.inputs["Detail"].default_value=4
        l.new(src,t.inputs["Vector"]); h=t.outputs["Fac"]
    elif kind=="brick":
        t=n.new("ShaderNodeTexBrick"); t.offset=kw.get("off",0.5); t.inputs["Scale"].default_value=scale; t.inputs["Mortar Size"].default_value=kw.get("mort",0.03)
        t.inputs["Brick Width"].default_value=kw.get("bw",0.5); t.inputs["Row Height"].default_value=kw.get("rh",0.25)
        t.inputs["Color1"].default_value=(*kw.get("c1",(0.7,0.3,0.2)),1); t.inputs["Color2"].default_value=(*kw.get("c2",(0.6,0.25,0.18)),1); t.inputs["Mortar"].default_value=(*kw.get("cm",(0.8,0.8,0.8)),1)
        l.new(src,t.inputs["Vector"]); h=t.outputs["Fac"]; l.new(t.outputs["Color"],b.inputs["Base Color"])
    elif kind=="checker":
        t=n.new("ShaderNodeTexChecker"); t.inputs["Scale"].default_value=scale; t.inputs["Color1"].default_value=(*kw.get("c1",(0.9,0.95,0.95)),1); t.inputs["Color2"].default_value=(*kw.get("c2",(0.55,0.72,0.78)),1)
        l.new(src,t.inputs["Vector"]); h=t.outputs["Fac"]; l.new(t.outputs["Color"],b.inputs["Base Color"])
    if color:
        cr=n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*color[0],1); cr.color_ramp.elements[1].color=(*color[1],1)
        if len(color)>2: cr.color_ramp.elements[0].position=color[2]
        l.new(h,cr.inputs["Fac"]); l.new(cr.outputs["Color"],b.inputs["Base Color"])
    bp=n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=dist
    l.new(h,bp.inputs["Height"]); l.new(bp.outputs["Normal"],b.inputs["Normal"]); return m
grass=bump(mat("grass",(0.3,0.55,0.15),0.8,sss=0.15),"noise",350,1.2,0.02,color=((0.18,0.42,0.08),(0.45,0.7,0.22)))
soil=bump(mat("soil",(0.3,0.17,0.08),0.95),"voronoi",14,0.9,0.03,color=((0.12,0.06,0.025),(0.5,0.32,0.15),0.2))
soil2=bump(mat("soil2",(0.3,0.17,0.08),0.95),"noise",55,1.4,0.04,color=((0.15,0.07,0.03),(0.46,0.28,0.12)))
conc=bump(mat("conc",(0.62,0.62,0.6),0.9),"noise",60,0.5,0.01,color=((0.5,0.5,0.49),(0.72,0.72,0.7)))
asph=bump(mat("asph",(0.12,0.12,0.13),0.85),"noise",200,0.8,0.01,color=((0.07,0.07,0.08),(0.2,0.2,0.21)))
wood=bump(mat("wood",(0.5,0.32,0.16),0.7),"wave",9,0.6,0.01,color=((0.32,0.18,0.08),(0.62,0.4,0.2)),dir='X',distort=3.5)
wood2=bump(mat("wood2",(0.7,0.5,0.28),0.6),"wave",14,0.5,0.01,color=((0.5,0.3,0.14),(0.78,0.58,0.32)),dir='X',distort=3.0)
tin=bump(mat("tin",(0.55,0.58,0.6),0.35,metal=0.8),"wave",22,1.6,0.03,dir='X',distort=0.0)
roofm=bump(mat("roof",(0.7,0.3,0.2),0.7),"brick",7,0.6,0.01,rot=(math.pi/2,0,0),off=0.5,c1=(0.72,0.28,0.17),c2=(0.58,0.2,0.12),cm=(0.3,0.12,0.08),mort=0.04,bw=0.35,rh=0.2)
tilew=bump(mat("tilew",(0.92,0.85,0.74),0.2,coat=0.6),"brick",9,0.8,0.004,rot=(math.pi/2,0,0),off=0.0,c1=(0.95,0.88,0.76),c2=(0.9,0.8,0.68),cm=(0.7,0.62,0.5),mort=0.03,bw=0.5,rh=0.5)
floorm=bump(mat("floor",(0.8,0.9,0.9),0.25,coat=0.5),"checker",5,0.3,0.003,c1=(0.92,0.84,0.7),c2=(0.7,0.52,0.36))
paint=bump(mat("paint",(0.86,0.72,0.5),0.85),"noise",120,0.5,0.004,color=((0.78,0.62,0.42),(0.92,0.8,0.58))); paintW=mat("paintw",(0.92,0.9,0.84),0.85)
siding=bump(mat("siding",(0.78,0.7,0.6),0.8),"wave",11,0.7,0.01,rot=(math.pi/2,0,0),dir='Z',distort=0.4,color=((0.62,0.55,0.46),(0.82,0.74,0.64)))
glassb=mat("glassb",(0.45,0.65,0.9),0.05,coat=1.0,alpha=0.55)
ceram=mat("ceram",(0.97,0.97,0.95),0.12,coat=1.0,alpha=0.55)
ceramS=mat("ceramS",(0.97,0.97,0.95),0.12,coat=1.0)
pipeg=mat("pipeg",(0.78,0.84,0.88),0.15,coat=1.0,alpha=0.62)
pvc=mat("pvc",(0.9,0.92,0.92),0.3,coat=0.4)
water=mat("water",(0.25,0.62,0.95),0.03,coat=1.0,alpha=0.78,spec=0.9)
waste=bump(mat("waste",(0.26,0.12,0.04),0.35,coat=0.5),"noise",60,0.6,0.01)
fume=mat("fume",(0.7,0.85,0.4),0.5,alpha=0.22,emit=((0.7,0.9,0.3),0.5))
airm=mat("air",(0.9,0.97,1.0),0.2,alpha=0.5,emit=((0.7,0.9,1.0),1.2))
red=mat("red",(0.85,0.12,0.1),0.4,coat=0.5); copper=mat("copper",(0.85,0.45,0.2),0.25,metal=1.0)
blk=mat("blk",(0.03,0.03,0.035),0.4); metal=mat("metal",(0.7,0.72,0.75),0.3,metal=1.0); darkw=mat("darkw",(0.08,0.05,0.03),0.9)
glassw=mat("glassw",(0.6,0.82,1.0),0.03,coat=1.0,alpha=0.35); frame=mat("frame",(0.95,0.95,0.93),0.5)
yel=mat("yel",(1.0,0.82,0.1),0.35,coat=0.6); stripe=mat("stripe",(0.2,0.75,0.78),0.9)
leaf=mat("leaf",(0.15,0.5,0.15),0.6,sss=0.2); trunk=bump(mat("trunk",(0.3,0.2,0.1),0.9),"noise",30,1,0.02)
def trans(m,w=1.0,ior=1.45,rough=0.05,col=None):
    b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value=w; b.inputs["IOR"].default_value=ior; b.inputs["Roughness"].default_value=rough; b.inputs["Alpha"].default_value=1.0
    if col: b.inputs["Base Color"].default_value=(*col,1)
trans(pipeg,1.0,1.45,0.03,(0.92,0.96,0.98)); trans(water,0.95,1.33,0.015,(0.35,0.7,1.0)); trans(glassw,1.0,1.5,0.02,(0.9,0.96,1.0)); trans(glassb,1.0,1.5,0.02,(0.85,0.93,1.0)); trans(ceram,0.75,1.45,0.1,(0.97,0.96,0.92))
waste=bump(mat("waste2",(0.16,0.075,0.03),0.2,coat=1.0,sss=0.15),"noise",120,1.0,0.004,color=((0.2,0.09,0.03),(0.5,0.28,0.11)))
cloudb=mat("cloudb",(0.72,0.77,0.85),1.0,emit=((0.62,0.68,0.78),0.35)); cloudm=mat("cloudm",(0.93,0.95,0.98),1.0,emit=((0.85,0.89,0.94),0.45)); cloudt=mat("cloudt",(1,1,1),1.0,emit=((1.0,0.96,0.9),0.55))
leafv=[mat("lv%d"%i,c,0.8,sss=0.2) for i,c in enumerate([(0.2,0.4,0.12),(0.26,0.5,0.14),(0.16,0.34,0.1),(0.3,0.52,0.16),(0.22,0.44,0.2)])]
chrome=bump(mat("chrome",(0.9,0.9,0.92),0.14,metal=1.0),"wave",70,0.8,0.004,dir='X',distort=0.0)
_cache={}
def inst(kind,loc,sc,rot,m):
    key=(kind,m.name)
    if key not in _cache:
        if kind=='cone': bpy.ops.mesh.primitive_cone_add(vertices=5,radius1=0.012,depth=1.0,location=(0,0,-50))
        else: bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=1.0,location=(0,0,-50))
        o=bpy.context.object; d=o.data; bpy.data.objects.remove(o)
        for p in d.polygons: p.use_smooth=True
        d.materials.append(m); _cache[key]=d
    o=bpy.data.objects.new("i",_cache[key]); S.collection.objects.link(o); o.location=loc; o.scale=sc; o.rotation_euler=rot
    return o

# ------------------------------------------------------------------ geometry helpers
def fin(o,m,smooth=True):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    return o
def box(loc,sz,m,bev=0.012,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.scale=(sz[0]/2,sz[1]/2,sz[2]/2); o.rotation_euler=rot
    bpy.ops.object.transform_apply(scale=True)
    if bev: b=o.modifiers.new("b",'BEVEL'); b.width=min(bev,min(sz)/2.5); b.segments=3
    return fin(o,m,False)
def cyl(a,b_,r,m,v=32):
    a=Vector(a); b_=Vector(b_); d=b_-a; bpy.ops.mesh.primitive_cylinder_add(location=(a+b_)/2,radius=r,depth=d.length,vertices=v)
    o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return fin(o,m)
def sph(loc,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,radius=r,segments=32,ring_count=20); o=bpy.context.object; o.scale=sc; return fin(o,m)
def chaikin(pts,it=2):
    for _ in range(it):
        q=[pts[0]]
        for a,b in zip(pts,pts[1:]):
            q.append(tuple(0.75*x+0.25*y for x,y in zip(a,b))); q.append(tuple(0.25*x+0.75*y for x,y in zip(a,b)))
        q.append(pts[-1]); pts=q
    return pts
def plen(pts):
    L=[0.0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+(Vector(b)-Vector(a)).length)
    return L
def ppos(pts,u,L=None):
    L=L or plen(pts); d=clamp(u)*L[-1]
    for i in range(len(pts)-1):
        if d<=L[i+1] or i==len(pts)-2:
            k=(d-L[i])/max(1e-9,L[i+1]-L[i]); return tuple(a+(b-a)*clamp(k) for a,b in zip(pts[i],pts[i+1]))
def uat(pts,xz):
    L=plen(pts); best=min(range(len(pts)),key=lambda i:(pts[i][0]-xz[0])**2+(pts[i][2]-xz[1])**2); return L[best]/L[-1]
def tube(pts,r,m,s=0.0,e=1.0,res=10):
    if e-s<0.002: return None
    cu=bpy.data.curves.new("t",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res//2; cu.use_fill_caps=True
    cu.bevel_factor_mapping_start='SPLINE'; cu.bevel_factor_mapping_end='SPLINE'; cu.bevel_factor_start=clamp(s); cu.bevel_factor_end=clamp(e)
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts): p.co=(v[0],v[1],v[2],1)
    o=bpy.data.objects.new("t",cu); S.collection.objects.link(o); cu.materials.append(m); return o
def lathe(prof,loc,m,steps=64,thick=0.0,sy=1.0,cut=True):
    me=bpy.data.meshes.new("l"); bm=bmesh.new(); vs=[bm.verts.new((r,0,z)) for r,z in prof]
    es=[bm.edges.new((a,b)) for a,b in zip(vs,vs[1:])]
    bmesh.ops.spin(bm,geom=vs+es,cent=(0,0,0),axis=(0,0,1),dvec=(0,0,0),angle=2*math.pi,steps=steps,use_merge=True)
    for v in bm.verts: v.co.y*=sy
    if cut:
        g=bm.verts[:]+bm.edges[:]+bm.faces[:]; bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("l",me); S.collection.objects.link(o); o.location=loc; fin(o,m)
    if thick: s=o.modifiers.new("s",'SOLIDIFY'); s.thickness=thick; s.offset=0
    return o
def puff(loc,r,m=fume): return sph(loc,r*0.6,m,(1,0.8,1))
# ------------------------------------------------------------------ world (sky, light)
w=S.world=bpy.data.worlds.new("w"); w.use_nodes=True; wn=w.node_tree.nodes; wl=w.node_tree.links; bg=wn["Background"]
tc=wn.new("ShaderNodeTexCoord"); sp_=wn.new("ShaderNodeSeparateXYZ"); rp=wn.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color=(0.85,0.92,1.0,1); rp.color_ramp.elements[1].color=(0.3,0.55,0.95,1); rp.color_ramp.elements[0].position=0.45; rp.color_ramp.elements[1].position=0.75
wl.new(tc.outputs["Generated"],sp_.inputs[0]); wl.new(sp_.outputs["Z"],rp.inputs["Fac"]); wl.new(rp.outputs["Color"],bg.inputs[0]); bg.inputs[1].default_value=0.6
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(50),math.radians(8),math.radians(-35))); sun=bpy.context.object; sun.data.energy=3.6; sun.data.angle=math.radians(3.0); sun.data.color=(1.0,0.86,0.66)
bpy.ops.object.light_add(type='AREA',location=(1.4,-4.5,2.6),rotation=(math.radians(78),0,0)); fl=bpy.context.object; fl.data.energy=200; fl.data.size=6; fl.data.color=(1.0,0.96,0.9)
bpy.ops.object.light_add(type='AREA',location=(-6,-3,3),rotation=(math.radians(70),0,math.radians(-60))); rl=bpy.context.object; rl.data.energy=110; rl.data.size=4; rl.data.color=(0.7,0.82,1.0)
bpy.ops.object.light_add(type='POINT',location=(1.5,1.2,2.4)); pl=bpy.context.object; pl.data.energy=22; pl.data.color=(1.0,0.9,0.7); pl.data.shadow_soft_size=0.3
random.seed(21)
for cx,cy,cz,sc in [(-4,14,6,1.7),(6,15,5.5,1.9),(-9,22,7,2.4),(0,24,9,3.0),(10,21,6.5,2.2),(-16,20,9,2.6),(18,24,8,2.8),(4,19,12,2.0)]:
    wide=3+int(random.random()*3)
    for k in range(wide): sph((cx+(k-wide/2)*sc*1.1,cy,cz),sc*(0.9+random.random()*0.4),cloudb,(1,0.55,0.32))
    for k in range(wide+1): sph((cx+(k-wide/2)*sc*0.95,cy-0.2,cz+sc*0.35+random.random()*sc*0.3),sc*(0.75+random.random()*0.45),cloudm,(1,0.65,0.7))
    for k in range(3+int(random.random()*3)): sph((cx+(random.random()-0.5)*sc*wide*0.8,cy-0.4,cz+sc*(0.75+random.random()*0.4)),sc*(0.6+random.random()*0.4),cloudt,(1,0.7,0.85))
# ------------------------------------------------------------------ states
D=1.7*seg(0.05,1.5)                         # pit depth
OH=seg(1.35,2.7)                           # outhouse built
FILL=seg(7.7,9.1)                           # pit fills
FACADE=T<9.4                                # house front wall only in the yard shots
BOWL_ON=T>=9.9; BDROP=(1-seg(9.9,10.7))*1.3
PIPE_GROW=seg(11.3,13.2)
SM=seg(23.8,25.4)                           # straight pipe -> S bend
TANK=seg(45.9,46.8)
VENT=seg(56.9,59.3)
# ------------------------------------------------------------------ yard, soil cross-section, street
PX0,PX1=-3.05,-2.15
box((-5.05,3,-1.5-0.04),(4.0,6,3.0-0.08),soil)                      # left soil
box((-5.05,3,-0.04),(4.0,6,0.08),grass,0)                           # left grass
box((-1.225,3,-1.5-0.04),(1.85,6,3.0-0.08),soil2)                  # middle soil (under outhouse right part to house)
box((-1.225,3,-0.04),(1.85,6,0.08),grass)
box((1.5,3,-0.85),(3.6,6,1.3),soil2)
box((0.5*(PX0+PX1),3,-0.5*(3.0-D)-D-0.0+0.0-1.5+1.5-0.5*(3.0-D)+0.0-0.0),(PX1-PX0,6,0.001),soil) if False else None
box((0.5*(PX0+PX1),3,-D-(3.0-D)/2),(PX1-PX0,6,3.0-D),soil2)       # plug under the pit (top at -D)
if D<0.06: box((0.5*(PX0+PX1),3,-0.04),(PX1-PX0,6,0.08),grass)
box((0.5*(PX0+PX1),3.0,-1.5),(PX1-PX0+0.0,0.2,3.0),soil2) if False else None
box((0.5*(PX0+PX1),6.0,-D/2),(PX1-PX0,0.05,max(D,0.01)),darkw)    # back wall of the pit (dark)
if FILL>0.01:
    h=1.45*FILL*(D/1.7); box((0.5*(PX0+PX1),0.55,-D+h/2),(PX1-PX0-0.02,1.1,h),waste,0.03)
box((5.95,3,-1.5-0.06),(5.4,6,3.0-0.12),soil)                       # street soil
box((5.95,3,-0.06),(5.4,6,0.12),asph)
box((3.65,1.4,0.04),(0.7,2.8,0.1),conc)                              # sidewalk
box((3.3,2.8,0.1),(0.12,6,0.2),conc)                                # curb
cyl((6.2,1.8,-0.0),(6.2,1.8,0.012),0.28,blk); cyl((6.2,1.8,0.012),(6.2,1.8,0.016),0.2,metal)  # manhole
box((1.5,3,-4.0),(40,8,3.2),soil2)
box((-10,3,-2.0),(10,8,4.2),soil2)
# dirt pile and shovel next to the hole
pile=sph((-3.6,0.55,0.0),0.5,soil2,(1.0,0.7,0.6)); pile.scale=(0.5+0.35*seg(0.1,1.5),0.4+0.25*seg(0.1,1.5),0.3*seg(0.1,1.5)+0.02)
for i in range(6): sph((-3.2-0.12*i+0.05*(i%2),0.2+0.22*(i%3),0.03),0.045,soil2,(1,1,0.7))
a=math.radians(18)
cyl((-3.55,0.5,0.05),(-3.55+0.7*math.sin(a),0.5,0.05+0.7*math.cos(a)),0.018,wood2)
box((-3.55,0.5,0.0),(0.2,0.015,0.28),metal,0.01,rot=(0,a,0))
cyl((-3.55+0.7*math.sin(a)-0.07,0.5,0.05+0.7*math.cos(a)),(-3.55+0.7*math.sin(a)+0.07,0.5,0.05+0.7*math.cos(a)),0.02,wood2)
# outhouse
if OH>0.01:
    ox=0.5*(PX0+PX1); hh=2.0*OH
    box((ox,0.4,hh/2),(0.92,0.9,hh),wood,0.01)
    box((ox,-0.045,hh/2),(0.74,0.03,hh*0.97),wood2,0.01)                   # door
    if OH>0.8:
        box((ox,-0.065,1.35),(0.2,0.01,0.2),darkw); sph((ox+0.03,-0.07,1.35),0.075,wood2,(1,0.3,1))   # crescent moon
        cyl((ox+0.25,-0.075,1.0),(ox+0.25,-0.075,1.08),0.02,metal)
    roz=hh+0.02+(1-OH)*2.5
    box((ox,0.45,roz+0.12),(1.15,1.2,0.05),tin,0.0,rot=(math.radians(-14),0,0))
    box((ox-0.62,0.45,roz+0.06),(0.04,1.1,0.25),wood,0.0)
# trees, fence, background houses
for tx,ty,s_ in [(-6.5,4.0,1.0),(-1.0,7.5,1.3),(5.5,8.5,1.2),(8.5,6.0,1.0),(-4.0,15.5,1.7),(2.0,17.5,1.6)]:
    lean=(random.random()-0.5)*0.25
    cyl((tx,ty,0),(tx+lean,ty,2.0*s_),0.17*s_,trunk,10); cyl((tx+lean,ty,2.0*s_),(tx+lean*2,ty,3.0*s_),0.1*s_,trunk,8)
    for bb in range(5):
        a_=bb*1.25+random.random(); ln=(0.9+random.random()*0.7)*s_
        cyl((tx+lean*2,ty,2.6*s_),(tx+lean*2+ln*math.cos(a_),ty+ln*math.sin(a_)*0.6,(3.0+0.4*random.random())*s_),0.05*s_,trunk,6)
    for i in range(9):
        a_=i/9*6.28+random.random()*0.5; rr=(0 if i==0 else 0.8+random.random()*1.0)*s_
        sph((tx+lean*2+rr*math.cos(a_),ty+rr*math.sin(a_)*0.6,(3.2+random.random()*0.9)*s_),(1.3 if i==0 else 0.7+random.random()*0.6)*s_,leafv[(i+bb)%5],(1,1,0.85))
    for i in range(30):
        a_=random.random()*6.28; r_=random.random()*1.5*s_
        inst('sph',(tx+lean*2+r_*math.cos(a_),ty+r_*math.sin(a_)*0.6,(3.0+random.random()*1.4)*s_),(0.17*s_,0.17*s_,0.12*s_),(random.random(),random.random(),0),leafv[i%5])
for i in range(26):
    hh_=0.85+0.1*random.random(); box((-6.9+i*0.28,4.2,hh_/2),(0.22,0.035,hh_),[wood,wood2][i%2],0.008)
    sph((-6.9+i*0.28,4.2,hh_),0.0,wood) if False else None
    box((-6.9+i*0.28,4.2,hh_+0.02),(0.22,0.035,0.04),wood,0.015,rot=(0,0,0))
for zr in (0.25,0.65): box((-3.4,4.16,zr),(7.4,0.03,0.07),wood)
for px in range(-7,1,2): box((px*1.0-0.0+0.1,4.14,0.55),(0.1,0.1,1.1),wood,0.02)
for bx,by,bw,bh,cc in [(-5,12,4,3,siding),(2,13,5,3.4,siding),(8,12,4,2.8,siding)]:
    box((bx,by,bh/2),(bw,3,bh),cc); box((bx,by,bh+0.4),(bw+0.4,3.2,0.8),roofm,0.0,rot=(0,0,0))
# ------------------------------------------------------------------ house (cut-away) at x -0.3 .. 3.3
HX0,HX1=-0.3,3.3; HC=(HX0+HX1)/2
box((HC,1.2,-0.1),(HX1-HX0,2.4,0.2),conc)                              # floor slab
box((HC,1.2,0.005),(HX1-HX0-0.05,2.35,0.012),floorm)
wallT=box((HC,2.4,0.65),(HX1-HX0,0.1,1.3),tilew); box((HC,2.4,1.32),(HX1-HX0,0.1,0.04),stripe)
wallP=box((HC,2.4,1.9),(HX1-HX0,0.1,1.2),paint)
box((HX0,1.2,1.25),(0.1,2.4,2.5),paint); box((HX1,1.2,1.25),(0.1,2.4,2.5),paint)
box((HC,1.2,2.55),(HX1-HX0+0.2,2.6,0.08),paintW)                       # ceiling
box((HX0+0.05,1.2,0.65),(0.02,2.4,1.3),tilew)

box((2.4,2.15,1.08),(0.9,0.3,0.05),wood2)
cyl((2.3,2.15,1.1),(2.3,2.15,1.27),0.06,red); sph((2.3,2.15,1.38),0.1,leaf,(1,1,1.1)); sph((2.36,2.15,1.45),0.07,leaf)
box((0.55,0.5,0.0),(1.0,0.7,0.012),stripe)                             # striped bath mat
for i in range(5): box((0.55,0.5,0.008),(1.0,0.06,0.004),frame) if False else None
# washbasin on the left
cyl((0.25,1.8,0),(0.25,1.8,0.7),0.09,ceramS); sph((0.25,1.8,0.78),0.2,ceramS,(1.2,0.9,0.5)); cyl((0.25,2.0,0.82),(0.25,2.0,0.95),0.015,metal)
cyl((0.25,2.0,0.95),(0.25,2.0,1.02),0.022,chrome); cyl((0.25,2.0,1.02),(0.25,1.88,1.06),0.016,chrome); sph((0.25,1.88,1.06),0.02,chrome); box((0.33,2.0,1.0),(0.03,0.03,0.04),chrome,0.008)
# vent stack (white pvc) at the back-right, grows from the drain up to the roof
STX,STY=1.72,0.45
# roof (gable, ridge along y)
for sgn in (-1,1):
    box((HC+sgn*1.05,1.2,3.0),(2.4,2.8,0.1),roofm,0.0,rot=(0,math.radians(sgn*-24),0))
box((HC,1.2,2.78),(HX1-HX0,2.4,0.04),paintW)
FR=(0.0,0.0,0.0)
if FACADE:
    box((HC,-0.08,1.25),(HX1-HX0,0.12,2.5),siding)
    for wx in (0.5,2.5): box((wx,-0.16,1.5),(0.9,0.05,1.0),frame); box((wx,-0.19,1.5),(0.78,0.02,0.88),glassb); box((wx,-0.2,1.5),(0.04,0.03,0.88),frame); box((wx,-0.2,1.5),(0.78,0.03,0.04),frame)
    box((1.5,-0.16,0.9),(0.8,0.06,1.8),wood2)
# ------------------------------------------------------------------ the toilet
BX=1.0
if BOWL_ON:
    bz=BDROP
    prof=[(0.001,0.20),(0.10,0.205),(0.18,0.23),(0.25,0.29),(0.285,0.37),(0.29,0.46),(0.31,0.49),(0.30,0.51)]
    lathe(prof,(BX,0,bz),ceram,thick=0.012,sy=1.25)
    lathe([(0.001,0.12),(0.12,0.125),(0.2,0.17),(0.24,0.20),(0.001,0.205)],(BX,0,bz),ceram,thick=0.01,sy=1.2) if False else None
    cyl((BX-0.06,0.1,0.0+bz),(BX-0.06,0.1,0.21+bz),0.0001,blk) if False else None
    box((BX+0.0,0.2,0.1+bz),(0.50,0.4,0.2),ceram,0.04)                          # base block under the bowl
    # water level in the bowl
    BL=0.36
    bl=BL
    if 16.6<=T<19.4: bl=BL+0.07*seg(16.9,17.6)-0.07*seg(18.4,19.3)
    if 32.4<=T<=39.0: bl=BL+0.09*seg(33.2,34.8)-(BL+0.09-0.215)*seg(36.4,38.4)
    if 52.3<=T<56.3: bl=BL-0.05*seg(53.5,55.5)
    br=lambda z: 0.19+(z-0.2)*0.38
    wp=[(0.001,0.215)]+[(br(z)-0.012,z) for z in [0.22+(bl-0.22)*k/5 for k in range(1,6)]]+[(0.001,bl)]
    if bl>0.225: lathe(wp,(BX,0,bz),water,sy=1.2)
# trap + drain pipe path
A_S=[(1.00,0.22),(1.00,0.10),(1.07,0.04),(1.17,0.10),(1.17,0.30),(1.24,0.37),(1.32,0.30),(1.32,0.05),(1.32,-0.20)]
A_L=[(1.0,0.22),(1.0,0.14),(1.0,0.06),(1.0,-0.02),(1.0,-0.10),(1.04,-0.17),(1.12,-0.21),(1.22,-0.21),(1.32,-0.20)]
mixp=lambda a,b,m_: (a[0]+(b[0]-a[0])*m_,a[1]+(b[1]-a[1])*m_)
core=[mixp(l,s_,SM) for l,s_ in zip(A_L,A_S)]
rest=[(1.32,-1.05),(1.55,-1.16),(2.6,-1.32),(3.6,-1.42),(4.3,-1.5)]
PP3=chaikin([(x,0.0,z) for x,z in core+rest],2)
UB=uat(PP3,(1.00,0.10)); UF=uat(PP3,(1.24,0.37)); UC=uat(PP3,(1.07,0.04)); UH=uat(PP3,(1.32,0.05)); UI=uat(PP3,(1.32,-0.20)); UE=uat(PP3,(1.17,0.30)); UEND=1.0
LP=plen(PP3)
PPall=PP3+[(5.0,0.0,-1.5),(6.4,0.0,-1.5),(8.6,0.0,-1.5)]
LA=plen(PPall); KK=LP[-1]/LA[-1]
sand=bump(mat("sandb",(0.97,0.95,0.88),0.9),"noise",120,0.8,0.01,color=((0.72,0.6,0.4),(0.92,0.82,0.62)))
if BOWL_ON and PIPE_GROW>0.01:
    tube(PPall,0.11,pipeg,0,PIPE_GROW)
    _bk=tube(PPall,0.17,sand,0,PIPE_GROW)
    if _bk: _bk.scale=(1,0.12,1)
# water inside the pipes
ws,we=0.0,0.0
if 16.6<=T<19.6:
    ws=0.0; we=seg(17.1,19.0)
if 23.0<=T<31.0 and SM>0.4: ws,we=UB,UF
if 31.9<T<32.4: ws,we=UB,UF
if 32.4<=T<39.0:
    if T<34.9: ws,we=UB,UF
    elif T<36.5: ws=UB; we=UF+(UEND-UF)*seg(35.1,36.5)*0.6
    else: ws=UB+(UI-UB)*seg(36.4,38.2); we=UF+(1.0-UF)*seg(36.2,38.0)
if 52.3<=T<56.4 and VENT<0.01: ws,we=UB+(UH-UB)*seg(53.6,55.6),UF+(UH-UF)*seg(53.6,55.6)
if 62.0<=T: ws,we=UB,UF
if 56.4<=T<62.0: ws,we=0,0
if we-ws>0.003 and BOWL_ON: tube(PPall,0.093,water,ws*KK,we*KK)
_pn=None
def poop(p,sc=1.0,rot=0.0,d=None):
    global _pn
    if _pn is None:
        _pn=bpy.data.textures.new("pn",'CLOUDS'); _pn.noise_scale=0.05
    rr=random.Random(int(abs(rot*7))+3)
    L=1.0+0.25*rr.random()
    base=[(0.001,0.0),(0.034,0.012),(0.046,0.05),(0.05,0.09),(0.048,0.13),(0.04,0.165),(0.028,0.19),(0.014,0.205),(0.001,0.215)]
    prof=[]
    for i in range(len(base)-1):
        for k in range(5):
            t=k/5.0; r=base[i][0]+(base[i+1][0]-base[i][0])*t; z=base[i][1]+(base[i+1][1]-base[i][1])*t
            prof.append((max(0.001,r*(1.0+0.07*math.sin(z*55+rot)*(1 if r>0.02 else 0))),z*L))
    prof.append((0.001,0.215*L))
    o=lathe(prof,(0,0,0),waste,steps=36,cut=False)
    o.scale=(sc*(1.0+0.08*rr.random()),sc*0.92,sc)
    dm=o.modifiers.new("d",'DISPLACE'); dm.texture=_pn; dm.strength=0.003*sc; dm.mid_level=0.5
    sb=o.modifiers.new("s",'SUBSURF'); sb.levels=1; sb.render_levels=1
    from mathutils import Vector as V
    dv=V(d) if d else V((math.sin(rot)*0.7,math.cos(rot)*0.2,1.0)); dv.normalize()
    o.rotation_euler=dv.to_track_quat('Z','Y').to_euler()
    c=V(p)-dv*(0.105*L*sc)   # centre the lump on p
    o.location=c
    return o
# waste blob moves along the pipe
def blob(u,sc=1.0):
    q=ppos(PP3,u,LP); q2=ppos(PP3,clamp(u+0.01),LP); q0=ppos(PP3,clamp(u-0.01),LP)
    d=(q2[0]-q0[0],q2[1]-q0[1],q2[2]-q0[2]); poop((q[0],q[1],q[2]-0.03),min(sc,1.0)*1.3,u*20,d)
if 13.8<=T<16.5 and PIPE_GROW>0.9: blob(0.33)
if 16.5<=T<19.8: blob(0.33+(0.99-0.33)*seg(17.2,19.2))
if 29.8<=T<32.6 and SM>0.9: blob(UB+0.012,0.8) if T<32.4 else None
if 33.6<=T<38.8:
    if T<36.4: blob(UB+0.02,0.8)
    else: blob(UB+(0.99-UB)*seg(36.4,38.5),0.8)
if 12.6<=T<14.2 and PIPE_GROW>0.8: blob(0.2+0.13*seg(12.8,13.8))
if 14.0<=T<16.2: sph((BX,0.0,0.30),0.05,waste,(1.1,1.0,0.8)) if False else None
# bucket + pouring stream
def bucket(loc,tilt,sc=1.0):
    ob=bpy.data.objects.new("bk",None); S.collection.objects.link(ob); ob.location=loc; ob.rotation_euler=(0,math.radians(tilt),0)
    parts=[]
    c=cyl((0,0,0.0),(0,0,0.26*sc),0.12*sc,wood2,48); parts.append(c)
    for z in (0.05,0.2): parts.append(cyl((0,0,z*sc),(0,0,(z+0.02)*sc),0.126*sc,metal,48))
    for p in parts: p.parent=ob
    return ob
if 16.5<=T<19.4:
    tilt=-100*seg(16.7,17.4)+100*seg(18.6,19.3)
    bucket((BX-0.55+0.1*seg(16.5,17.2)-0.1*seg(18.7,19.3),0,0.78+0.25*seg(16.5,17.2)-0.25*seg(18.7,19.3)),tilt)
    if 17.0<T<18.9:
        tube([(BX-0.35,0,0.9),(BX-0.2,0,0.7),(BX-0.02,0,0.42)],0.03,water)
        for i in range(14):
            ph=(T*3+i/14)%1.0; inst('sph',(BX-0.35+0.33*ph+0.02*math.sin(i*5),0.015*math.sin(i*3),0.9-0.48*ph*ph-0.0),(0.014,0.014,0.014),(0,0,0),water)
        for i in range(10): inst('sph',(BX+0.12*math.cos(i*0.9+T*8),0.12*math.sin(i*0.9+T*8)*1.2,0.42+0.05*abs(math.sin(T*10+i))),(0.015,0.015,0.015),(0,0,0),water)
if 32.4<=T<35.2:
    tilt=-120*seg(32.5,33.0)+120*seg(34.4,35.1)
    bucket((BX-0.55,0,0.9+0.2*seg(32.4,33.0)-0.2*seg(34.4,35.1)),tilt,1.5)
    if 33.0<T<34.5: tube([(BX-0.4,0,1.05),(BX-0.22,0,0.85),(BX-0.02,0,0.5)],0.05,water)
if 43.3<=T<45.8: bucket((0.45+0.04*math.sin(T*3),0,0.14),0,1.5)
# smell puffs
def pufflist(T_):
    out=[]
    if 4.7<=T_<9.4:
        for k in range(14):
            ph=(T_*0.6+k/14.0)%1.0; out.append(((-2.6+0.18*math.sin(ph*9+k),-0.15,1.4+ph*1.3),0.05+0.05*ph))
    if 19.6<=T_<23.6 and PIPE_GROW>0.9:
        fr=seg(19.8,22.4)
        for k in range(10):
            pass
        if T_>22.3:
            for k in range(10): ph=(T_*0.7+k/10.0)%1.0; out.append(((BX+0.15*math.sin(ph*8+k),0.0,0.42+0.9*ph*seg(22.3,23.2)),0.05+0.05*ph))
    if 26.0<=T_<29.8 and SM>0.9:
        for k in range(9):
            pass
    if 55.8<=T_<59.4:
        for k in range(10): ph=(T_*0.7+k/10.0)%1.0; out.append(((BX+0.15*math.sin(ph*8+k),0.0,0.42+0.8*ph),0.05+0.04*ph))
    return out
for p_,r_ in pufflist(T): puff(p_,r_)
# flies around the outhouse
if 4.6<=T<9.4:
    for i in range(12):
        a_=T*5+i*1.7; c=(-2.6+0.55*math.cos(a_*0.7+i),-0.2-0.2*math.sin(a_+i),1.1+0.45*math.sin(a_*0.9+i*2))
        sph(c,0.014,blk,(1,1,0.8)); sph((c[0]+0.01,c[1],c[2]+0.012),0.012,airm,(1.5,0.2,1))
# gurgle bubbles
if 38.4<=T<43.2:
    for i in range(10):
        ph=(T*0.9+i*0.1)%1.0; sph((BX-0.08+0.14*math.sin(ph*6+i*2),0.02,0.27+0.04*math.cos(i)+0.0*ph),0.016+0.012*(i%3),airm)
# air arrows in the vent / drain
def arrows(path_pts,t0,t1):
    for k in range(7):
        ph=(T*0.8+k/7.0)%1.0; p=ppos(path_pts,ph); sph(p,0.022,airm,(1,1,1.6))
# ------------------------------------------------------------------ tank, vent pipe, seat, lid
if T>=45.9:
    tx0,tx1=BX-0.38,BX+0.38; sc_=TANK
    zt=0.56; th=0.62*sc_
    box((BX,0.8,zt+th/2),(0.76,0.04,th),ceramS,0.01)                                   # back wall
    box((tx0,0.57,zt+th/2),(0.03,0.46,th),ceram); box((tx1,0.57,zt+th/2),(0.03,0.46,th),ceram)
    box((BX,0.57,zt),(0.78,0.46,0.04),ceram)
    box((BX,0.57,zt+th),(0.82,0.5,0.04),ceramS,0.01) if T<48.0 else None
    if sc_>0.95:
        lv=0.30+0.20*seg(50.6,51.7) if T>=46.0 else 0.0
        if T<50.0: lv=0.30
        if 51.0<T<51.7: pass
        box((BX,0.57,zt+0.02+lv/2),(0.72,0.44,lv),water)
        box((BX,0.57,zt+0.05),(0.12,0.12,0.02),blk)
        fp=1.0+0.3*seg(48.3,48.7)*(1.0 if 48.3<T<48.9 else 0.0)
        cyl((BX,0.57,zt+0.06),(BX,0.57,zt+0.12),0.05*fp,red,32)                     # flapper
        cyl((BX+0.28,0.65,zt+0.04),(BX+0.28,0.65,zt+0.58),0.025,pvc)               # overflow tube
        cyl((BX+0.2,0.4,zt+0.04),(BX+0.2,0.4,zt+0.36),0.035,metal)                  # fill valve
        fz=zt+0.02+lv; 
        cyl((BX+0.2,0.4,zt+0.34),(BX-0.12,0.4,fz+0.02),0.008,metal); sph((BX-0.12,0.4,fz+0.02),0.055*(1.0+0.3*seg(49.6,49.9)*(1.0 if T<50.2 else 0.0)),copper)   # float ball
        cyl((tx0-0.1,0.57,zt+0.5),(tx0+0.03,0.57,zt+0.5),0.015,metal); cyl((tx0-0.1,0.57,zt+0.5),(tx0-0.1,0.5,zt+0.5),0.015,metal) if False else None
        box((tx0-0.1,0.57,zt+0.5),(0.02,0.02,0.02),metal)
        cyl((tx0-0.02,0.57,zt+0.5),(BX-0.02,0.57,zt+0.12),0.004,metal)               # chain
        cyl((tx0-0.12,0.57,zt+0.5),(tx0+0.0,0.57,zt+0.5),0.012,red)                  # handle lever
if VENT>0.01:
    vp=[(1.52,0.2,0.3),(1.72,0.28,0.5),(1.72,0.28,3.6)]; vpp=chaikin(vp,2)
    tube(vpp,0.045,pvc,0,VENT)
    tube([(1.32,0,-0.2),(1.32,0.1,0.12),(1.52,0.2,0.3)],0.04,pvc,0,seg(56.8,57.2))
    if VENT>0.98: cyl((1.72,0.28,3.6),(1.72,0.28,3.62),0.06,pvc); cyl((1.72,0.28,3.5),(1.72,0.28,3.56),0.065,metal)
    if 59.3<T<63.2:
        for k in range(8):
            ph=(T*0.9+k/8.0)%1.0; sph((1.72+0.02*math.sin(ph*9),0.28,3.9-ph*1.3),0.03,airm,(1,1,1.5))
if T>=63.4:
    sd=seg(63.4,63.9)
    ring=[(0.27+0.03*math.cos(a_),0.51+0.03*math.sin(a_)) for a_ in [i*2*math.pi/16 for i in range(17)]]
    lathe(ring,(BX,0,0.0+(1-sd)*0.8),ceramS,steps=48,sy=1.25)
    ang=100*(1-seg(64.6,65.6))
    hz=bpy.data.objects.new("hz",None); S.collection.objects.link(hz); hz.location=(BX,0.35,0.545)
    hz.rotation_euler=(math.radians(-ang),0,0)
    lid=lathe([(0.001,0.0),(0.29,0.0),(0.29,0.025),(0.001,0.025)],(0,0,0),ceramS,steps=48,sy=1.25)
    lid.parent=hz; lid.location=(0,-0.35,0.0)
    if T>=65.4:
        random.seed(3)
        for i in range(40):
            sx=random.uniform(-1.2,3.2); sz=3.4-((T-65.4)*0.9+random.random()*1.5)%3.4
            box((sx,random.uniform(0.2,1.8),sz),(0.05,0.03,0.02),[red,yel,stripe,copper][i%4],0.0,rot=(random.random()*3,random.random()*3,random.random()*3))
    yd=sph((1.75,0.4,0.62),0.07,yel,(1.1,1,0.9)); sph((1.78,0.4,0.7),0.045,yel); box((1.84,0.4,0.7),(0.04,0.03,0.015),red)
# toilet brush stand
cyl((1.95,1.6,0),(1.95,1.6,0.3),0.06,metal); cyl((1.95,1.6,0.3),(1.95,1.6,0.75),0.012,blk); sph((1.95,1.6,0.78),0.04,blk)

# ================= EXTRA DETAIL PASS =================
random.seed(11)
grassd=mat("grassd",(0.14,0.4,0.07),0.8,sss=0.2); flw=[mat("fl%d"%i,c,0.5) for i,c in enumerate([(1,0.9,0.2),(0.95,0.95,0.95),(0.9,0.3,0.5)])]
stone=bump(mat("stone",(0.5,0.49,0.47),0.9),"noise",25,1.0,0.02,color=((0.22,0.2,0.18),(0.45,0.42,0.38)))

_cone=None; _sph=None
def tuft_old(x,y,sc=1.0):
    for k in range(5):
        a_=k*1.26+random.random(); h=(0.09+0.07*random.random())*sc
        bpy.ops.mesh.primitive_cone_add(vertices=5,radius1=0.012*sc,depth=h,location=(x+0.02*math.cos(a_),y+0.02*math.sin(a_),h/2),rotation=(0.25*math.sin(a_),0.25*math.cos(a_),0)); fin(bpy.context.object,grassd)
def tuft(x,y,sc=1.0):
    for k in range(5):
        a_=k*1.26+random.random(); h=(0.09+0.07*random.random())*sc
        inst('cone',(x+0.02*math.cos(a_),y+0.02*math.sin(a_),h/2),(1,1,h),(0.25*math.sin(a_),0.25*math.cos(a_),0),grassd)
for i in range(70):
    x=random.choice([random.uniform(-6.9,-3.2),random.uniform(-1.9,-0.4)]); y=random.uniform(0.15,3.8)
    if -3.9<x<-3.2 and y<1.1: continue
    tuft(x,y)
for i in range(16):
    x=random.uniform(-6.8,-3.4); y=random.uniform(0.3,3.5); c=flw[i%3]
    cyl((x,y,0),(x,y,0.14),0.004,grassd,6); sph((x,y,0.15),0.022,c,(1,1,0.5))
for i in range(14):
    x=random.uniform(-6.8,-0.5); y=random.uniform(0.2,3.5)
    if -3.2<x<-2.1: continue
    sph((x,y,0.01),random.uniform(0.03,0.07),stone,(1,1,0.6))
# stones/roots/strata in the soil cut face (y=0 plane, in front of camera)
for i in range(46):
    x=random.choice([random.uniform(-6.9,-3.1),random.uniform(-2.1,0.9),random.uniform(1.5,3.2),random.uniform(3.4,8.5)])
    z=-random.uniform(0.08,1.45)
    if -3.05<x<-2.15 and z>-D-0.02: continue
    if 4.2<x<8.5 and abs(z+1.5)<0.25: continue
    sph((x,-0.005,z),random.uniform(0.015,0.04),stone,(1,0.25,0.8))
for i in range(8):
    x0=random.uniform(-6.5,-3.6); cyl((x0,-0.008,-0.08),(x0+random.uniform(-0.3,0.3),-0.008,-random.uniform(0.3,0.6)),0.008,trunk,6)
box((-5.05,-0.004,-0.35),(4.0,0.004,0.012),darkw); box((1.5,-0.004,-0.35),(3.6,0.004,0.012),darkw); box((-5.05,-0.004,-0.9),(4.0,0.004,0.01),darkw)
# street details: lane dashes, lamp, hydrant, grate
for i in range(7): box((4.4+i*0.0,1.0+i*0.8,0.002),(0.05,0.35,0.004),yel) if False else None
for i in range(5): box((6.8,0.4+i*1.2,0.003),(0.08,0.55,0.004),frame)
cyl((3.5,0.2,0),(3.5,0.2,2.0),0.03,metal); box((3.5,0.2,2.0),(0.5,0.12,0.06),metal); sph((3.28,0.2,1.96),0.07,yel)
cyl((3.65,2.2,0),(3.65,2.2,0.3),0.07,red); sph((3.65,2.2,0.32),0.075,red); cyl((3.58,2.2,0.2),(3.72,2.2,0.2),0.03,red)
for i in range(6): box((5.0,0.3+i*0.1,0.003),(0.4,0.02,0.004),blk)
# outhouse extras: gaps between planks, nails, hinges, handle, step stone
if OH>0.95:
    ox=0.5*(PX0+PX1)
    for i in range(1,5): box((ox-0.37+i*0.148,-0.012,1.0),(0.006,0.01,1.95),darkw)
    for i in range(5): box((ox-0.37+i*0.185,-0.075,1.82),(0.02,0.01,0.02),metal)
    for z in (0.45,1.5): box((ox-0.33,-0.07,z),(0.12,0.01,0.05),blk)
    box((ox,-0.35,0.03),(0.8,0.5,0.06),stone,0.01)
    cyl((ox-0.4,-0.01,0.0),(ox-0.4,-0.01,1.95),0.015,wood)
# bathroom extras
box((HC,2.34,0.03),(HX1-HX0-0.1,0.03,0.07),frame)                     # baseboard
box((1.0,2.35,1.6),(0.6,0.03,0.78),wood2,0.02); box((1.0,2.33,1.6),(0.5,0.02,0.68),metal)
box((1.9,2.33,1.7),(0.32,0.02,0.42),wood,0.02); box((1.9,2.32,1.7),(0.26,0.015,0.36),stripe); sph((1.9,2.31,1.72),0.07,yel,(1,0.2,1))   # mirror above basin axis

box((2.95,2.33,1.3),(0.1,0.02,0.16),frame); box((2.95,2.32,1.33),(0.02,0.01,0.04),blk)  # switch
cyl((0.0,2.3,1.0),(0.5,2.3,1.0),0.012,metal); box((0.25,2.28,0.75),(0.4,0.03,0.5),stripe)   # towel
cyl((1.95,0.0,0),(1.95,0.0,0),0.001,blk) if False else None
cyl((0.0,1.7,1.0),(0.0,1.5,1.0),0.012,metal); cyl((-0.02,1.58,1.0),(0.1,1.58,1.0),0.05,paintW)   # paper holder + roll
sph((HC,1.2,2.35),0.1,paintW,(1,1,0.6)); cyl((HC,1.2,2.5),(HC,1.2,2.4),0.012,metal)           # ceiling lamp
box((1.2,0.35,0.0),(0.45,0.55,0.01),floorm) if False else None
for i in range(3): box((2.7,1.9,0.12+i*0.2),(0.5,0.3,0.03),wood2); 
sph((2.6,1.9,0.18),0.06,frame,(1,1,0.8)); sph((2.8,1.9,0.18),0.05,red,(1,1,1.2)); box((2.7,1.9,0.4),(0.18,0.12,0.12),yel)
# toilet extras
if BOWL_ON:
    bz=BDROP
    bpy.ops.mesh.primitive_torus_add(location=(BX,0.0,0.51+bz),major_radius=0.31,minor_radius=0.014,major_segments=48,minor_segments=10); r_=bpy.context.object; r_.scale=(1,1.25,1); fin(r_,ceramS)
    for dx in (-0.2,0.2): sph((BX+dx,-0.05,0.215+bz),0.022,metal,(1,1,0.6)); sph((BX+dx,-0.05,0.215+bz),0.012,ceramS)
    cyl((BX,-0.34,0.02+bz),(BX,-0.34,0.05+bz),0.045,metal)


# ================= PASS 3: richer detail =================
random.seed(5)
for i in range(260):
    x=random.choice([random.uniform(-6.95,-3.2),random.uniform(-1.9,-0.4),random.uniform(-6.9,-3.0)]); y=random.uniform(0.1,4.0)
    if -3.9<x<-3.2 and y<1.1: continue
    if -3.1<x<-2.1 and y<1.3: continue
    tuft(x,y,1.0+random.random()*0.8)
for i in range(5):
    x=random.uniform(-6.5,-3.5); y=random.uniform(2.5,3.9)
    for k in range(7): sph((x+0.15*math.cos(k),y+0.15*math.sin(k),0.2+0.05*(k%3)),0.12,leaf,(1,1,0.9))
# soil strata colour bands on the cut face and pebbles
if FILL>0.05:
    xo=0.5*(PX0+PX1)
    for i in range(34): poop((xo+random.uniform(-0.33,0.33),-0.04,-D+0.06+random.uniform(0,1.3*FILL*(D/1.7))),random.uniform(1.5,2.6),i)
# filled pit: lumpy contents
if FILL>0.05:
    xo=0.5*(PX0+PX1)
    for i in range(40):
        zz=-D+random.uniform(0.05,1.4*FILL*(D/1.7)); sph((xo+random.uniform(-0.38,0.38),-0.01,zz),random.uniform(0.03,0.09),waste if i%3 else darkw,(1.1,0.3,0.8))
    for i in range(10): sph((xo+random.uniform(-0.35,0.35),-0.02,-D+0.1*FILL+random.uniform(0,1.3*FILL)),random.uniform(0.025,0.05),yel if i%2 else red,(1,0.3,1))
# toilet: tank lid, seat hinge bolts, cistern details
if BOWL_ON:
    box((BX,0.6,0.62+TANK*0.62+0.03),(0.86,0.52,0.05),ceramS,0.02) if T>=47.5 else None
# wallpaper stripes
for i in range(14): box((-0.2+i*0.26,2.345,1.9),(0.05,0.004,1.15),mat("wp%d"%i,(0.62,0.78,0.6),0.85),0.0)
# door frame + rug + bin + curtain
box((3.2,1.9,0.9),(0.05,0.6,1.8),wood2); box((3.18,1.9,0.9),(0.03,0.5,1.7),wood)
sph((3.15,1.7,0.9),0.035,metal)
cyl((0.45,2.0,0),(0.45,2.0,0.28),0.1,metal); cyl((0.45,2.0,0.28),(0.45,2.0,0.3),0.11,blk)
box((2.45,2.28,1.5),(0.18,0.03,0.85),stripe,0.01); box((2.0,2.28,1.5),(0.18,0.03,0.85),stripe,0.01)
box((1.7,0.55,0.012),(1.1,0.65,0.014),bump(mat('rug',(0.7,0.28,0.16),0.95),'wave',60,1.5,0.01,dir='X',distort=0.5,color=((0.5,0.18,0.1),(0.85,0.4,0.2))),0.005)
box((1.7,0.2,0.014),(1.1,0.04,0.002),yel,0.0); box((1.7,0.9,0.014),(1.1,0.04,0.002),yel,0.0)

# ===== PASS 4: more detail, warm light, flanges =====
bpy.ops.object.light_add(type='POINT',location=(2.6,0.8,0.9)); wl=bpy.context.object; wl.data.energy=14; wl.data.color=(1.0,0.7,0.4); wl.data.shadow_soft_size=0.5
cyl((2.7,0.5,0),(2.7,0.5,0.26),0.09,red); sph((2.7,0.5,0.4),0.14,leaf,(1,1,1.3)); sph((2.78,0.5,0.48),0.1,leaf); sph((2.62,0.52,0.46),0.09,leaf)
box((0.2,0.3,0.15),(0.26,0.26,0.3),wood2,0.02); box((0.2,0.3,0.31),(0.2,0.14,0.04),paintW,0.01)
box((1.4,2.28,0.45),(0.08,0.05,0.9),metal,0.01)
for i in range(6): box((3.2,2.0+0.0,0.2+i*0.05),(0.0,0.0,0.0),metal) if False else None
for i in range(8): box((-0.2+0.0,0.4+i*0.25,1.2),(0.02,0.1,0.02),metal) if False else None
box((HX1-0.06,1.3,1.3),(0.03,0.5,0.7),wood,0.02); box((HX1-0.07,1.3,1.3),(0.02,0.42,0.62),glassw)
for i in range(3): box((HX0+0.08,0.5+i*0.5,1.8),(0.02,0.35,0.28),[stripe,yel,red][i],0.01)

# ===== PASS 5: windows with views, door panels, toilet hardware, tree detail, soil life =====
skyv=mat("skyv",(0.7,0.85,1.0),1.0,emit=((0.65,0.82,1.0),1.4)); hill=mat("hill",(0.3,0.6,0.25),1.0,emit=((0.3,0.6,0.22),0.9))
glassR=mat("glassR",(0.8,0.9,1.0),0.02,coat=1.0,alpha=0.18,spec=1.0); trans(glassR,1.0,1.5,0.02,(0.92,0.97,1.0))
curt=bump(mat("curtain",(0.8,0.35,0.25),0.9,sss=0.1),"wave",40,0.9,0.02,dir='X',distort=0.3,color=((0.55,0.2,0.14),(0.85,0.45,0.3)))
def window(cx,cz,w,h,y=2.35):
    cut=box((cx,2.4,cz),(w,0.5,h),frame,0.0); cut.hide_render=True; cut.hide_viewport=True
    for wl in (wallT,wallP):
        md=wl.modifiers.new("hole","BOOLEAN"); md.operation='DIFFERENCE'; md.object=cut; md.solver='EXACT'
    fw=0.06
    box((cx,2.36,cz+h/2+fw/2),(w+0.14,0.14,fw),frame,0.012); box((cx,2.36,cz-h/2-fw/2),(w+0.14,0.14,fw),frame,0.012)
    box((cx-w/2-fw/2,2.36,cz),(fw,0.14,h+0.12),frame,0.012); box((cx+w/2+fw/2,2.36,cz),(fw,0.14,h+0.12),frame,0.012)
    box((cx,2.38,cz),(0.035,0.05,h),frame,0.01); box((cx,2.38,cz),(w,0.05,0.035),frame,0.01)
    box((cx,2.36,cz),(w,0.012,h),glassR,0.0)
    box((cx,2.22,cz-h/2-0.09),(w+0.28,0.3,0.05),wood2,0.015)
    # curtains with folds + rod
    cyl((cx-w/2-0.2,2.28,cz+h/2+0.12),(cx+w/2+0.2,2.28,cz+h/2+0.12),0.015,chrome)
    for side in (-1,1):
        for k in range(6):
            xx=cx+side*(w/2+0.02+k*0.045); box((xx,2.26,cz+0.02),(0.05,0.04+0.02*(k%2),h+0.28),curt,0.015)
    # shutters
    for side in (-1,1): box((cx+side*(w/2+0.12),2.34,cz),(0.18,0.03,h+0.1),mat("shut",(0.2,0.65,0.68),0.7),0.01)
    # real outside: trees, hills, clouds, lit by an outside light
    sph((cx+0.3,3.4,cz-0.2),0.55,leafv[0],(1,1,1.1)); sph((cx-0.25,3.9,cz+0.1),0.7,leafv[2],(1,1,1)); cyl((cx+0.3,3.4,cz-0.7),(cx+0.3,3.4,cz-0.2),0.07,trunk)
    bpy.ops.object.light_add(type='AREA',location=(cx,3.6,cz+0.1),rotation=(math.radians(-90),0,0)); ow=bpy.context.object; ow.data.energy=70; ow.data.size=1.4; ow.data.color=(1.0,0.9,0.75)
window(2.4,1.5,0.7,0.7)
window(0.55,1.55,0.45,0.6,2.35) if False else None
# outhouse door panels + ridge + roof nails
if OH>0.95:
    ox=0.5*(PX0+PX1)
    box((ox,-0.07,1.35),(0.62,0.012,0.66),wood,0.02); box((ox,-0.07,0.55),(0.62,0.012,0.7),wood,0.02)
    box((ox,-0.1,1.0),(0.72,0.02,0.05),wood2,0.01); box((ox+0.22,-0.1,0.9),(0.045,0.03,0.2),metal,0.01)
    box((ox,0.45,roz+0.2),(1.2,0.04,0.04),metal,0.0,rot=(0,0,0))
    for i in range(10): box((ox-0.5+i*0.11,0.45-0.05,roz+0.14),(0.012,0.03,0.012),metal,0.0)
# toilet hardware: supply pipe, valve, flush button, hinges
if T>=45.9 and TANK>0.9:
    cyl((BX+0.2,2.3,0.45),(BX+0.2,0.4,0.45),0.012,copper) if False else None
    cyl((BX+0.2,2.3,0.45),(BX+0.2,2.3,0.45),0.001,copper) if False else None
    cyl((BX+0.2,2.28,0.05),(BX+0.2,2.28,0.6),0.014,copper); cyl((BX+0.2,2.28,0.6),(BX+0.2,0.55,0.6),0.014,copper) if False else None
    cyl((BX+0.2,2.28,0.6),(BX+0.2,0.95,0.6),0.014,copper)
    sph((BX+0.2,2.28,0.33),0.03,copper); cyl((BX+0.2,2.28,0.33),(BX+0.26,2.28,0.33),0.012,metal); sph((BX+0.27,2.28,0.33),0.022,red)
    cyl((BX,0.57,0.62+0.62*TANK+0.04),(BX,0.57,0.62+0.62*TANK+0.07),0.03,metal)
# life in the soil: more pebbles, roots, worms, bones-free
for i in range(120):
    x=random.choice([random.uniform(-6.9,-3.1),random.uniform(-2.1,3.2),random.uniform(3.4,8.5)]); z=-random.uniform(0.1,1.45)
    if -3.05<x<-2.15 and z>-D-0.02: continue
    if 3.2<x<8.7 and abs(z+1.5)<0.26: continue
    inst('sph',(x,-0.004,z),(random.uniform(0.01,0.035),0.008,random.uniform(0.008,0.025)),(0,0,random.random()*3),stone)
for i in range(10):
    x0=random.uniform(-6.8,-3.2); z0=-random.uniform(0.2,1.2)
    cyl((x0,-0.01,z0),(x0+random.uniform(0.15,0.4),-0.01,z0-random.uniform(-0.1,0.2)),0.006,mat("worm%d"%i,(0.75,0.45,0.4),0.5),6)

# ------------------------------------------------------------------ camera
SHOTS=[(0,3.25,[((-1.0,-4.6,1.0),(-2.6,0,0.6)),((-2.3,-4.2,1.0),(-2.6,0,0.5)),((-2.1,-3.8,0.9),(-2.6,0,0.4))]),
 (3.25,4.65,[((-2.9,-2.9,1.2),(-2.6,0,1.0)),((-2.65,-2.3,1.3),(-2.6,0,1.15))]),
 (4.65,7.65,[((-1.4,-4.4,1.4),(-2.6,0,1.3)),((-2.0,-3.8,1.7),(-2.6,0,1.5)),((-3.0,-3.8,1.8),(-2.6,0,1.4))]),
 (7.65,9.45,[((-1.6,-3.6,0.1),(-2.6,0,-0.7)),((-2.3,-3.0,-0.3),(-2.6,0,-0.8))]),
 (9.45,11.6,[((0.2,-3.8,1.1),(1.0,0,0.35)),((0.9,-3.2,0.8),(1.0,0,0.3)),((1.2,-3.0,0.5),(1.1,0,0.2))]),
 (11.6,13.7,[((1.5,-3.4,-0.1),(2.0,0,-0.7)),((3.0,-3.8,-0.5),(3.4,0,-1.0)),((4.6,-4.2,-0.6),(5.0,0,-1.2))]),
 (13.7,16.3,[((lambda p:(p[0]+0.15,-0.95,p[2]+0.12))(ppos(PP3,u_,LP)),ppos(PP3,u_,LP)) for u_ in (0.28,0.33,0.38)]),
 (16.3,19.45,[((0.9,-1.9,0.5),(1.05,0,0.3)),((1.6,-1.5,-0.3),(1.9,0,-0.8)),((2.6,-1.6,-0.8),(3.0,0,-1.25))]),
 (19.45,23.65,[((4.6,-4.0,-0.8),(4.2,0,-1.4)),((2.8,-3.4,-0.4),(2.4,0,-1.3)),((1.2,-3.0,0.2),(1.2,0,0.1)),((0.9,-3.8,0.9),(1.0,0,0.8))]),
 (23.65,25.85,[((0.5,-1.9,0.4),(1.2,0,0.15)),((0.9,-1.6,0.3),(1.2,0,0.12))]),
 (25.85,29.85,[((0.7,-1.7,0.3),(1.2,0,0.15)),((1.4,-1.7,0.2),(1.2,0,0.15)),((1.8,-2.0,0.1),(1.25,0,0.1))]),
 (29.85,32.3,[((1.9,-1.6,0.2),(1.2,0,0.12)),((1.5,-1.4,0.25),(1.15,0,0.12))]),
 (32.3,38.9,[((0.2,-2.6,0.7),(1.1,0,0.3)),((0.7,-2.2,0.5),(1.2,0,0.2)),((1.8,-2.6,0.4),(1.4,0,0.0)),((2.0,-3.0,-0.2),(1.8,0,-0.6))]),
 (38.9,43.3,[((0.7,-1.5,0.45),(1.0,0,0.3)),((1.0,-1.2,0.4),(1.0,0,0.25))]),
 (43.3,45.8,[((0.0,-3.0,0.8),(0.6,0,0.2)),((0.3,-2.5,0.6),(0.6,0,0.15))]),
 (45.8,52.3,[((0.4,-2.2,1.3),(1.0,0.5,0.9)),((0.9,-1.7,1.05),(1.0,0.5,0.85)),((1.3,-1.6,0.95),(1.0,0.5,0.8))]),
 (52.3,56.5,[((1.8,-2.4,0.4),(1.3,0,0.0)),((1.4,-2.0,0.1),(1.3,0,0.0)),((1.0,-2.0,0.4),(1.0,0,0.2))]),
 (56.5,60.0,[((2.2,-2.6,0.4),(1.7,0,0.4)),((2.6,-3.8,1.5),(1.7,0,1.6)),((2.4,-4.4,2.8),(1.7,0,3.0))]),
 (60.0,63.4,[((2.3,-3.2,3.3),(1.7,0.3,3.5)),((2.4,-4.4,3.0),(1.7,0.3,3.2)),((2.4,-6.5,1.9),(1.4,0,1.3))]),
 (63.4,67.6,[((0.4,-2.6,0.8),(1.0,0,0.45)),((0.8,-3.2,0.85),(1.1,0,0.55)),((1.4,-6.2,1.2),(1.4,0,1.0))])]
def cr(p0,p1,p2,p3,u): return tuple(0.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3) for a,b,c,d in zip(p0,p1,p2,p3))
SH=[s_ for s_ in SHOTS if s_[0]<=T<s_[1]]; SH=SH[0] if SH else SHOTS[-1]
ks=SH[2]; n=len(ks); uu=clamp((T-SH[0])/(SH[1]-SH[0]))*(n-1); i=min(int(uu),n-2); u=uu-i
gk=lambda j: ks[max(0,min(n-1,j))]
loc=cr(gk(i-1)[0],gk(i)[0],gk(i+1)[0],gk(i+2)[0],u); tgt=cr(gk(i-1)[1],gk(i)[1],gk(i+1)[1],gk(i+2)[1],u)
bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; S.camera=cam
cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=28
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; cam.data.dof.aperture_fstop=9.0
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.denoiser="OPENIMAGEDENOISE"; S.cycles.denoising_prefilter="ACCURATE"
S.cycles.max_bounces=8; S.cycles.transparent_max_bounces=14
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=-0.55
S.render.filepath=OUT
if not os.environ.get("NORENDER"): bpy.ops.render.render(write_still=True)
