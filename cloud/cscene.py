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
grass=bump(mat("grass",(0.42,0.46,0.12),0.8,sss=0.15),"noise",350,1.2,0.02,color=((0.24,0.3,0.06),(0.62,0.58,0.2)))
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
waste=bump(mat("waste2",(0.16,0.075,0.03),0.2,coat=1.0,sss=0.15),"noise",120,1.0,0.004,color=((0.1,0.045,0.018),(0.26,0.12,0.045)))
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
# ================================================================== CLOUD FILM (Hebrew remake)
def lerp(a,b,u): return a+(b-a)*u
def mix3(a,b,u): return tuple(lerp(x,y,u) for x,y in zip(a,b))
def rr(seed): return random.Random(seed)
# ---- shot table (time ranges follow the narration)
SHOT_T=[0,2.5,5.7,9.6,12.9,16.5,22.2,26.3,31.7,34.0,36.4,40.6,44.0,48.2,53.0]
SID=max(i for i in range(len(SHOT_T)-1) if SHOT_T[i]<=T)+1 if T<SHOT_T[-1] else 14
CD=seg(31.4,34.0)*(1-seg(44.0,47.0))        # storminess
# ---- materials (warm golden-hour palette)
def gl(n,col,ior=1.33,rough=0.01):
    m=mat(n,col,rough,coat=1.0); trans(m,1.0,ior,rough,col); return m
drop=gl("drop",(0.9,0.97,1.0)); dropBig=gl("dropBig",(0.82,0.93,1.0),1.33,0.005)
dropF=mat("dropF",(0.95,0.98,1.0),0.1,alpha=0.35,emit=((0.9,0.95,1.0),0.6))
hairm=bump(mat("hair",(0.2,0.1,0.05),0.28,coat=0.8),"wave",60,0.8,0.004,dir='X',distort=0.5,color=((0.1,0.05,0.025),(0.38,0.2,0.09)))
rulerm=mat("ruler",(0.96,0.8,0.32),0.45,coat=0.4); tickm=mat("tick",(0.1,0.07,0.05),0.6)
vapor=mat("vapor",(1,0.95,0.9),0.5,alpha=0.25,emit=((1,0.9,0.8),0.8))
heat=mat("heat",(1.0,0.75,0.5),0.5,alpha=0.12,emit=((1.0,0.7,0.4),0.9))
eleph=bump(mat("eleph",(0.58,0.5,0.45),0.8,sss=0.15),"noise",60,1.6,0.025,color=((0.42,0.35,0.31),(0.74,0.65,0.58)))
earin=mat("earin",(0.62,0.4,0.38),0.7); tusk=mat("tusk",(0.97,0.93,0.82),0.35,coat=0.3)
ghost=mat("ghost",(0.8,0.75,0.95),0.6,alpha=0.3,emit=((0.7,0.62,0.9),0.9))
roofc=bump(mat("roofc",(0.72,0.3,0.2),0.7),"noise",30,0.8,0.01,color=((0.55,0.2,0.12),(0.82,0.4,0.25)))
wallc=bump(mat("wallc",(0.95,0.88,0.75),0.85),"noise",90,0.5,0.004,color=((0.86,0.77,0.62),(0.97,0.9,0.78)))
wheat=bump(mat("wheat",(0.85,0.65,0.25),0.8,sss=0.1),"wave",40,0.8,0.02,dir='X',distort=0.6,color=((0.7,0.48,0.14),(0.95,0.78,0.34)))
crop=bump(mat("crop",(0.46,0.46,0.14),0.85,sss=0.15),"wave",34,0.8,0.02,dir='Y',distort=0.6,color=((0.26,0.3,0.07),(0.6,0.55,0.18)))
plow=bump(mat("plow",(0.4,0.22,0.1),0.9),"wave",30,1.0,0.03,dir='X',distort=0.4,color=((0.25,0.12,0.05),(0.5,0.3,0.14)))
riverm=mat("river",(0.2,0.55,0.62),0.05,coat=1.0); roadm=mat("road",(0.82,0.72,0.55),0.9)
blade=mat("blade",(0.5,0.5,0.14),0.7,sss=0.3); leafgold=mat("leafg",(0.72,0.6,0.2),0.5,sss=0.4)
leafM=bump(mat("leafM",(0.3,0.28,0.06),0.45,sss=0.35,coat=0.5),"noise",6,0.9,0.015,color=((0.2,0.18,0.04),(0.52,0.42,0.1)))
def cloudmats(cd):
    cb=mix3((0.74,0.6,0.52),(0.3,0.31,0.38),cd); cm=mix3((0.97,0.88,0.8),(0.45,0.46,0.54),cd); ct=mix3((1,0.94,0.8),(0.6,0.6,0.68),cd)
    mk=lambda n,c,e: bump(mat(n,c,1.0,sss=0.25,emit=(c,e)),"noise",3.2,0.5,0.1,detail=10)
    return mk("cb",cb,0.08*(1-cd)+0.03),mk("cm",cm,0.16*(1-cd)+0.05),mk("ct",ct,0.28*(1-cd)+0.08)
CB,CM,CT=cloudmats(CD)
# ---- world
w=S.world=bpy.data.worlds.new("w"); w.use_nodes=True; wn=w.node_tree.nodes; wl=w.node_tree.links; bg=wn["Background"]
tc=wn.new("ShaderNodeTexCoord"); sp_=wn.new("ShaderNodeSeparateXYZ"); rp=wn.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color=(*mix3((1.0,0.8,0.58),(0.55,0.5,0.5),CD),1); rp.color_ramp.elements[1].color=(*mix3((0.2,0.42,0.82),(0.3,0.3,0.4),CD),1)
rp.color_ramp.elements[0].position=0.30; rp.color_ramp.elements[1].position=0.86
if SID==2: rp.color_ramp.elements[0].color=(0.72,0.84,0.98,1)
me=rp.color_ramp.elements.new(0.5); me.color=(*mix3((0.62,0.76,0.95),(0.5,0.5,0.55),CD),1)
wl.new(tc.outputs["Generated"],sp_.inputs[0]); wl.new(sp_.outputs["Z"],rp.inputs["Fac"]); wl.new(rp.outputs["Color"],bg.inputs[0]); bg.inputs[1].default_value=0.75
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(62),math.radians(10),math.radians(-30))); sun=bpy.context.object
sun.data.energy=lerp(3.4,1.2,CD); sun.data.angle=math.radians(3); sun.data.color=(1.0,0.82,0.58)
def area(loc,rot,en,size,col):
    bpy.ops.object.light_add(type='AREA',location=loc,rotation=rot); a=bpy.context.object; a.data.energy=en; a.data.size=size; a.data.color=col; return a
def backdrop(c,top,bot,rad=60,strength=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(location=c,radius=rad,segments=48,ring_count=24); o=bpy.context.object
    m=bpy.data.materials.new("bd"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    for x in list(n): n.remove(x)
    tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); ra=n.new("ShaderNodeValToRGB"); em=n.new("ShaderNodeEmission"); out=n.new("ShaderNodeOutputMaterial")
    mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/rad,1/rad,1/rad); l.new(tc.outputs["Object"],mp.inputs["Vector"])
    ra.color_ramp.elements[0].color=(*bot,1); ra.color_ramp.elements[1].color=(*top,1); ra.color_ramp.elements[0].position=0.35; ra.color_ramp.elements[1].position=0.7
    l.new(mp.outputs["Vector"],sp.inputs[0]); l.new(sp.outputs["Z"],ra.inputs["Fac"]); l.new(ra.outputs["Color"],em.inputs["Color"]); em.inputs["Strength"].default_value=strength; l.new(em.outputs["Emission"],out.inputs["Surface"])
    o.data.materials.append(m); o.visible_shadow=False; o.visible_glossy=True; return o
def bokeh(c,n,R,cols,dmin=22,dmax=45):
    for i in range(n):
        d=Vector((R.uniform(-1,1),R.uniform(0.2,1),R.uniform(-0.6,1))); d.normalize(); L=R.uniform(dmin,dmax); r_=R.uniform(0.8,3.2)
        m=mat("bk%d"%(i%6),cols[i%len(cols)],0.9,alpha=0.35,emit=(cols[i%len(cols)],0.7))
        o=sph((c[0]+d.x*L,c[1]+d.y*L,c[2]+d.z*L),r_,m); o.visible_shadow=False
def bgclouds(c,seed):
    R=rr(seed)
    for i in range(2):
        cloud((c[0]+R.uniform(-45,45),c[1]+R.uniform(38,55),c[2]+R.uniform(8,26)),R.uniform(7,10),seed*10+i,None,0.6)
def lights_at(c,key=900,fill=250):
    area((c[0]-6,c[1]-8,c[2]+6),(math.radians(55),0,math.radians(-35)),key,6,(1.0,0.85,0.62))
    area((c[0]+8,c[1]-7,c[2]+1),(math.radians(80),0,math.radians(50)),fill,8,(0.7,0.82,1.0))
    area((c[0]+1,c[1]+8,c[2]+4),(math.radians(-110),0,0),fill*1.2,6,(1.0,0.9,0.8))
# ---- cloud builder
def cloud_old(c,s,seed,cd_mats=None,n=1.0):
    R=rr(seed); W=s*1.9; H=s*1.15
    for i in range(70):                                   # flat dark base
        x=R.uniform(-1,1)*W; y=R.uniform(-1,1)*s*0.9; r_=s*R.uniform(0.28,0.42)*(1-0.55*abs(x)/W)
        inst('sph',(c[0]+x,c[1]+y,c[2]-s*0.12+R.uniform(-0.05,0.05)*s),(r_,r_,r_*0.5),(0,0,0),CB)
    for i in range(330):                                  # body and cauliflower top
        u=R.random(); x=R.uniform(-1,1)*W*(1-0.25*u); y=R.uniform(-1,1)*s*0.8
        dome=1.0-(abs(x)/W)**2; zt=H*dome*(0.15+0.85*u)
        r_=s*R.uniform(0.13,0.3)*(0.55+0.6*dome)
        m=CT if u>0.62 else CM
        inst('sph',(c[0]+x,c[1]+y*(0.5+0.5*dome),c[2]+zt*0.9),(r_,r_,r_*0.9),(0,0,0),m)
TXA=bpy.data.textures.new("clA",'CLOUDS'); TXA.noise_scale=0.75; TXA.noise_depth=3
TXB=bpy.data.textures.new("clB",'CLOUDS'); TXB.noise_scale=0.22; TXB.noise_depth=2
def cloudmat2(c,s):
    m=bpy.data.materials.new("cl2"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]
    g=n.new("ShaderNodeNewGeometry"); sp=n.new("ShaderNodeSeparateXYZ"); mr=n.new("ShaderNodeMapRange"); cr=n.new("ShaderNodeValToRGB")
    l.new(g.outputs["Position"],sp.inputs[0]); l.new(sp.outputs["Z"],mr.inputs["Value"])
    mr.inputs["From Min"].default_value=c[2]-0.3*s; mr.inputs["From Max"].default_value=c[2]+1.2*s
    l.new(mr.outputs["Result"],cr.inputs["Fac"])
    e=cr.color_ramp.elements; e[0].position=0.0; e[1].position=1.0; e.new(0.3); e.new(0.6)
    cols=[mix3((0.66,0.56,0.55),(0.26,0.26,0.32),CD),mix3((0.86,0.78,0.72),(0.36,0.37,0.44),CD),mix3((0.98,0.93,0.85),(0.5,0.5,0.58),CD),mix3((1.0,0.98,0.93),(0.62,0.62,0.7),CD)]
    for i,col in enumerate(cols): e[i].color=(*col,1)
    l.new(cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=1.0
    for k in ("Subsurface Weight",):
        if k in b.inputs: b.inputs[k].default_value=0.35
    if "Subsurface Radius" in b.inputs: b.inputs["Subsurface Radius"].default_value=(1.0,0.8,0.6)
    if "Subsurface Scale" in b.inputs: b.inputs["Subsurface Scale"].default_value=0.4*s
    if "Emission Color" in b.inputs:
        l.new(cr.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=0.12
    return m
def lobe2(m,p,rad,R,st):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,location=p); o=bpy.context.object
    o.scale=rad; o.rotation_euler=(R.uniform(0,6.28),R.uniform(0,6.28),R.uniform(0,6.28))
    for tx,stg in ((TXA,st),(TXB,st*0.32)):
        d=o.modifiers.new("d","DISPLACE"); d.texture=tx; d.strength=stg; d.mid_level=0.5
    for q in o.data.polygons: q.use_smooth=True
    o.data.materials.append(m); return o
def cloud(c,s,seed,cd_mats=None,n=1.0):
    R=rr(seed); m=cloudmat2(c,s)
    for i in range(7):                                    # flat-ish base band
        x=(i-3)*s*0.62+R.uniform(-0.1,0.1)*s; r_=s*R.uniform(0.62,0.82)*(1-0.12*abs(i-3))
        lobe2(m,(c[0]+x,c[1]+R.uniform(-0.3,0.3)*s,c[2]),(r_,r_*0.8,r_*0.5),R,0.5)
    for i in range(int(11*n)):                            # cauliflower billows
        u=R.uniform(-1,1); x=u*s*1.7; dome=1-u*u; r_=s*R.uniform(0.38,0.72)*(0.6+0.5*dome)
        lobe2(m,(c[0]+x,c[1]+R.uniform(-0.35,0.35)*s,c[2]+s*(0.28+0.62*dome*R.uniform(0.5,1.0))),(r_,r_*0.85,r_*0.8),R,0.55)
def tree(x,y,sc,R):
    h=1.5*sc
    cyl((x,y,-0.05),(x+0.04,y,h),0.13*sc,trunk,10); inst('sph',(x,y,0.02),(0.2*sc,0.2*sc,0.09*sc),(0,0,0),trunk)
    for k in range(3):
        a_=R.uniform(0,6.28); cyl((x,y,h*0.7),(x+0.7*sc*math.cos(a_),y+0.7*sc*math.sin(a_),h*1.2),0.05*sc,trunk,6)
    for i in range(17):
        a_=i*0.97+R.random(); rr_=(0 if i<2 else 0.3+R.random()*0.65)*sc; zz=(1.55+0.9*R.random()+(0.25 if i<2 else 0))*sc
        q_=(0.68 if i<2 else 0.34+R.random()*0.3)*sc; inst('sph',(x+rr_*math.cos(a_),y+rr_*math.sin(a_),zz),(q_,q_,q_*0.88),(0,0,0),leafv[(i+int(x))%5])
leafv=[bump(mat("lv%d"%i,c,0.8,sss=0.25),"noise",25,1.2,0.03) for i,c in enumerate([(0.4,0.42,0.1),(0.52,0.46,0.12),(0.32,0.38,0.09),(0.66,0.46,0.12),(0.38,0.44,0.14)])]
trunk=bump(mat("trunk",(0.32,0.2,0.1),0.9),"noise",30,1,0.02)
def village(R,trees=True):
    box((0,60,-0.5),(400,300,1.0),crop,0)                                  # base ground
    for (x,y,wx,wy,m) in [(-30,10,24,18,wheat),(-4,18,20,14,crop),(26,12,22,18,plow),(-36,34,28,16,crop),(8,36,26,16,wheat),(38,38,26,14,crop),(-12,56,40,20,wheat),(30,60,40,20,plow)]:
        box((x,y,0.02),(wx,wy,0.06),m,0.0)
    box((0,-8,0.03),(400,3.2,0.08),roadm,0.0)                              # road
    box((-8,-30,0.02),(400,5.0,0.09),riverm,0.0)                            # river
    for (hx,hy,hw,hd,hh) in [(-14,-14,4,3.4,2.6),(-8,-18,3.4,3,2.2),(-1,-13,4.4,3.6,2.8),(6,-17,3.6,3.2,2.4),(13,-12,4,3.4,2.6),(-20,-19,3.2,3,2.2),(19,-18,3.6,3.2,2.4),(1,-22,3.4,3,2.2)]:
        box((hx,hy,hh/2),(hw,hd,hh),wallc,0.06)
        bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=max(hw,hd)*0.78,radius2=0.0,depth=hh*0.6,location=(hx,hy,hh+hh*0.3),rotation=(0,0,math.radians(45))); r=bpy.context.object; r.scale=(hw/max(hw,hd),hd/max(hw,hd),1); fin(r,roofc,False)
        box((hx+hw*0.25,hy-hd/2-0.01,hh*0.45),(0.6,0.04,hh*0.5),darkw,0.02); box((hx-hw*0.2,hy-hd/2-0.01,hh*0.55),(0.7,0.04,0.7),glassb,0.02)
        box((hx+hw*0.28,hy+0.2,hh+hh*0.55),(0.4,0.4,0.8),wallc,0.02)
    for i in range(80 if trees else 0): tree(R.uniform(-70,70),R.uniform(-4,90),R.uniform(1.3,2.6),R)
    for i in range(70 if trees else 0): tree(R.uniform(-120,120),R.uniform(95,150),R.uniform(2.5,4.0),R)
    for k in range(7):
        hx=-30+k*3.1; cyl((hx,22,0),(hx,22,1.0),0.9,wheat,16); sph((hx,22,1.0),0.9,wheat,(1,1,0.6))
    for k in range(40): box((-40+k*2.0,2.4,0.4),(0.12,0.12,0.8),wood,0.01)
    box((0,2.4,0.65),(80,0.07,0.07),wood,0.0); box((0,2.4,0.35),(80,0.07,0.07),wood,0.0)
    cyl((24,-6,0),(24,-6,6.5),0.9,wallc,12); bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=1.2,radius2=0.0,depth=1.8,location=(24,-6,7.2)); fin(bpy.context.object,roofc,False)
    for q in range(4):
        aq=q*math.pi/2+T*0.35; cyl((24,-6.9,6.0),(24+4.2*math.cos(aq),-6.9,6.0+4.2*math.sin(aq)),0.08,wood2,6); box((24+2.4*math.cos(aq),-6.95,6.0+2.4*math.sin(aq)),(0.9,0.05,0.9),paintW,0.0,rot=(0,-aq,0))
    for (x,y,rx,ry,h_) in [(-90,160,80,40,26),(30,200,100,50,34),(110,150,70,40,24),(-30,260,120,50,40)]:
        s_=sph((x,y,-2),1.0,mat("hill%d"%int(x),mix3((0.62,0.56,0.34),(0.78,0.62,0.45),R.random()),0.9),(rx,ry,h_))
def tufts(R,cx,cy,n,rad,h=0.4):
    for i in range(n):
        a=R.random()*6.28; r_=R.random()**0.6*rad
        inst('cone',(cx+r_*math.cos(a),cy+r_*math.sin(a),0.0),(2.2,2.2,R.uniform(0.5,1.0)*h/1.0),(R.uniform(-0.25,0.25),R.uniform(-0.25,0.25),0),blade if R.random()<0.7 else leafgold)
# ---- elephant (one joined mesh, instanced)
def make_elephant():
    parts=[]; A=parts.append
    A(sph((0.0,0,0.8),0.5,eleph,(1.3,0.8,0.82)))             # barrel body
    A(sph((-0.38,0,0.84),0.44,eleph,(1.0,0.9,0.95)))         # rump
    A(sph((0.48,0,0.84),0.45,eleph,(1.0,0.9,0.95)))          # chest
    A(sph((0.98,0,0.96),0.35,eleph,(1.05,0.92,1.0)))         # head
    A(sph((1.02,0,1.14),0.28,eleph,(1.0,0.9,0.9)))           # forehead
    for sd in (-1,1):
        A(sph((0.78,sd*0.42,1.0),0.46,eleph,(0.17,0.9,1.0)))    # ear
        A(sph((0.78,sd*0.46,1.0),0.38,earin,(0.1,0.74,0.86)))
        A(cyl((1.14,sd*0.15,0.8),(1.42,sd*0.2,0.64),0.04,tusk,10)); A(sph((1.43,sd*0.2,0.64),0.045,tusk))
        A(sph((1.2,sd*0.2,1.02),0.035,blk))                   # eye
    tp=[(1.22,0.88,0.17),(1.32,0.74,0.155),(1.38,0.6,0.14),(1.4,0.46,0.125),(1.39,0.33,0.11),(1.36,0.21,0.1),(1.4,0.12,0.085),(1.48,0.08,0.07)]
    for (x,z,r) in tp: A(sph((x,0,z),r,eleph))
    for lx in (-0.45,0.4):
        for ly in (-0.27,0.27):
            A(cyl((lx,ly,0.72),(lx,ly,0.1),0.16,eleph,14)); A(sph((lx,ly,0.08),0.175,eleph,(1,1,0.5)))
            for k in (-1,0,1): A(sph((lx+0.15,ly+k*0.07,0.06),0.032,tusk))
    A(cyl((-0.7,0,0.95),(-0.8,0,0.5),0.032,eleph,8)); A(sph((-0.8,0,0.45),0.065,blk,(1,1,1.6)))
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); e=bpy.context.object; e.location=(0,0,-500); e.hide_render=True
    ZMIN[0]=min(v.co.z for v in e.data.vertices)
    return e
ZMIN=[0.0]
def elephants(c,R,n=100,spread=None):
    e=make_elephant(); k=0
    cols,rows=10,10
    for r_ in range(rows):
        for q in range(cols):
            if k>=n: break
            o=bpy.data.objects.new("el",e.data); S.collection.objects.link(o); ph=R.uniform(0,6.28)
            x=(q-(cols-1)/2)*5.4+(2.4 if r_%2 else 0)+R.uniform(-0.3,0.3); y=r_*4.8+R.uniform(-0.3,0.3)
            o.location=(c[0]+x,c[1]+y,c[2]-ZMIN[0]*2.0+0.04*abs(math.sin(T*1.4+ph)))
            o.rotation_euler=(0.03*math.sin(T*1.4+ph),0,math.radians(-25)+0.1*math.sin(T*0.5+ph)+R.uniform(-0.2,0.2))
            kk=R.uniform(1.9,2.1); o.scale=(kk,kk,kk); k+=1
def droplets_cloud(c,box_,n,R,drift,mat_=None,rmin=0.04,rmax=0.1):
    for i in range(n):
        x=R.uniform(-1,1)*box_[0]; y=R.uniform(-1,1)*box_[1]; z=R.uniform(-1,1)*box_[2]
        ph=R.uniform(0,6.28); r=R.uniform(rmin,rmax)
        inst('sph',(c[0]+x+0.3*math.sin(T*0.7+ph)+drift[0]*T,c[1]+y+0.3*math.cos(T*0.6+ph)+drift[1]*T,c[2]+z+0.35*math.sin(T*0.8+ph*1.7)+drift[2]*T),(r,r,r),(0,0,0),mat_ or drop)
# ================================================================== per-shot content
R=rr(5)
camk=None
def cam_path(keys,t0,t1): return keys,t0,t1
if SID in (1,7,8,9,14): village(R); tufts(R,0,-4,260,14) if SID==8 else None
if SID in (1,9): cloud((0,60,30),9.0,3)
def sun_disc():
    P=(150,330,105)
    for i,(r_,al,en) in enumerate([(12,1.0,18.0),(20,0.10,2.5)]):
        o=sph(P,r_,mat("sun%d"%i,(1.0,0.9,0.65),0.5,alpha=al,emit=((1.0,0.88,0.6),en))); o.visible_shadow=False
FLM=[mat("fl%d"%i,c,0.6) for i,c in enumerate([(1,0.9,0.3),(1,1,1),(0.95,0.45,0.5),(0.7,0.55,0.95)])]
def bushes(R,n):
    for i in range(n):
        x=R.uniform(-60,60); y=R.uniform(0,90); r_=R.uniform(0.5,1.1)
        for k in range(5): inst('sph',(x+R.uniform(-0.6,0.6),y+R.uniform(-0.5,0.5),0.45*r_+R.uniform(0,0.4)),(r_*0.7,r_*0.7,r_*0.6),(0,0,0),leafv[(i+k)%5])
def rocks(R,n):
    rm=bump(mat("rockm",(0.45,0.4,0.34),0.9),"noise",8,1.4,0.05,color=((0.3,0.26,0.22),(0.58,0.52,0.44)))
    for i in range(n):
        r_=R.uniform(0.25,0.8); inst('sph',(R.uniform(-60,60),R.uniform(0,90),r_*0.3),(r_,r_*R.uniform(0.7,1.2),r_*0.6),(0,0,R.random()*3),rm)
def flowers(R,n,rad,cy):
    for i in range(n):
        a=R.random()*6.28; r_=R.random()**0.7*rad; c=[(1,0.9,0.3),(1,1,1),(0.95,0.45,0.5),(0.7,0.55,0.95)][i%4]
        inst('sph',(r_*math.cos(a),cy+r_*math.sin(a)*0.8,0.12),(0.09,0.09,0.09),(0,0,0),FLM[i%4])
if SID in (1,2,9,14):
    sun_disc()
    if SID!=2: tufts(rr(41),0,12,2200,45,0.55); tufts(rr(43),0,60,1400,60,0.7); flowers(rr(42),260,40,14); bushes(rr(44),50); rocks(rr(45),40)
    for (fx,fy,fz,fs,sd) in [(-95,230,48,5.0,31),(100,250,60,6.5,32),(-40,300,75,5.5,33),(-150,280,40,4.0,34),(150,330,85,6.0,35)]: cloud((fx,fy,fz),fs,sd,None,0.6)
if SID==1:
    camk=([(-14,-26,5),(-6,-22,6)],(0,40,26))
def platform(c,W,D,n,seed):
    R=rr(seed)
    for i in range(n):
        x=R.uniform(-1,1)*W; y=R.uniform(-1,1)*D; e=1-max(abs(x)/W,abs(y)/D)**3; r_=R.uniform(2.4,4.2)*(0.5+0.5*e)
        inst('sph',(c[0]+x,c[1]+y,c[2]-r_*0.45+R.uniform(-0.25,0.25)),(r_,r_,r_*0.7),(0,0,0),CT if R.random()<0.7 else CM)
    for i in range(n//4):
        x=R.uniform(-0.9,0.9)*W; y=R.uniform(-0.9,0.9)*D; r_=R.uniform(3,5)
        inst('sph',(c[0]+x,c[1]+y,c[2]-4.5-R.uniform(0,2)),(r_,r_,r_*0.6),(0,0,0),CB)
if SID==2:
    Z0=60.0; NE=int(os.environ.get("N_ELE","100")); COLS=10; ROWS=(NE+COLS-1)//COLS
    cloud((0,40,Z0),6.0,3)
    e_=make_elephant(); Rq=rr(9); k=0
    for r_ in range(ROWS):
        for q in range(COLS):
            if k>=NE: break
            ph=Rq.uniform(0,6.28); pop=seg(2.7+k*0.011,3.05+k*0.011)
            o=bpy.data.objects.new("el",e_.data); S.collection.objects.link(o)
            o.location=((q-(COLS-1)/2)*3.6+(0.9 if r_%2 else 0)+Rq.uniform(-0.2,0.2),40+Rq.uniform(-1.5,1.5),Z0+9+r_*3.1+0.3*math.sin(T*1.3+ph))
            o.rotation_euler=(0.06*math.sin(T+ph),0.05*math.cos(T*0.8+ph),math.radians(-35)+0.12*math.sin(T*0.6+ph)+Rq.uniform(-0.15,0.15))
            kk=1.75*max(0.001,pop); o.scale=(kk,kk,kk); k+=1
    for (fx,fy,fz,fs,sd) in [(-110,170,Z0+10,5.0,41),(120,190,Z0+35,6.0,42),(-60,240,Z0+55,5.0,44),(70,150,Z0-18,4.5,45)]: cloud((fx,fy,fz),fs,sd,None,0.7)
    camk=([(-4,-14,Z0+20),(-2,-34,Z0+22)],(0,40,Z0+21))
if SID==3:
    B=(70,0,40); backdrop(B,(1.0,0.74,0.46),(0.82,0.52,0.42),70,1.0); lights_at(B,1100,300); bgclouds(B,3); bokeh(B,26,rr(3),[(1,0.85,0.6),(1,0.8,0.55),(1,0.7,0.6)])
    wob=0.06*math.sin(T*3)
    burst=seg(8.6,9.7); Rb=2.2*(1-seg(8.6,8.9))
    if Rb>0.05: sph(B,Rb*(1+wob),dropBig,(1,1,1.04))
    Rd=rr(11)
    for i in range(520):
        d=Vector((Rd.gauss(0,1),Rd.gauss(0,1),Rd.gauss(0,1))); d.normalize(); sp_=Rd.uniform(1.2,6.0); r_=Rd.uniform(0.07,0.16)
        t_=max(0.0,T-8.65); dist=Rd.uniform(0.0,2.0)*0.8+sp_*(1-math.exp(-t_*1.4))
        if T>8.65 or True:
            if T>8.6: inst('sph',(B[0]+d.x*dist,B[1]+d.y*dist,B[2]+d.z*dist),(r_,r_,r_),(0,0,0),drop)
    camk=([(B[0]-10,B[1]-13,B[2]+0.5),(B[0]-7,B[1]-9,B[2]+1.4)],B)
if SID==4:
    C=(-70,0,40); backdrop(C,(1.0,0.88,0.68),(0.92,0.68,0.52),70,1.1); lights_at(C,1000,350); bgclouds(C,4); bokeh(C,40,rr(4),[(1,0.95,0.85),(1,0.9,0.7),(1,0.8,0.7)],10,40)
    droplets_cloud(C,(9,9,6),520,rr(14),(0.0,0.0,0.03))
    camk=([(C[0]-7,C[1]-6,C[2]-1),(C[0]+3,C[1]-3,C[2]+1)],(C[0]+4,C[1]+3,C[2]))
if SID==5:
    H=(0,-70,40); backdrop(H,(1.0,0.86,0.7),(0.9,0.68,0.55),70,1.1); lights_at(H,1100,300); bgclouds(H,5); bokeh(H,24,rr(5),[(1,0.8,0.6),(1,0.9,0.75),(0.8,0.7,0.6)])
    pts=[(H[0]-9,H[1]+0.4,H[2]-3.5),(H[0]-3,H[1]+0.5,H[2]-1.2),(H[0]+1,H[1]+0.2,H[2]+0.3),(H[0]+5,H[1]+0.4,H[2]+1.6),(H[0]+10,H[1]+0.3,H[2]+4.5)]
    tube(chaikin(pts,3),0.45,hairm,0,1,16)
    dpos=(H[0]+0.6,H[1]-0.9,H[2]-1.1+0.12*math.sin(T*1.2))
    sph(dpos,0.45/3.5,dropBig)
    droplets_cloud((H[0]+1,H[1]-6,H[2]),(8,2,5),60,rr(21),(0.0,0.0,0.01),None,0.05,0.14)
    camk=([(H[0]-3.5,H[1]-4.4,H[2]-0.6),(H[0]+1.2,H[1]-4.0,H[2]+0.3)],(H[0]+0.4,H[1],H[2]-0.2))
if SID==6:
    Rp=(70,-70,40); backdrop(Rp,(0.78,0.92,0.9),(1.0,0.82,0.62),70,1.0); lights_at(Rp,1100,320); bgclouds(Rp,6); bokeh(Rp,24,rr(6),[(0.7,0.95,0.9),(1,0.85,0.6),(0.8,0.9,1)])
    box((Rp[0],Rp[1]+1.0,Rp[2]-4.5),(2.2,0.25,19.0),rulerm,0.05)
    for i in range(0,60):
        z=Rp[2]-14+i*1.6/2; L=0.9 if i%2==0 else 0.5
        box((Rp[0]+1.1-L/2,Rp[1]+0.86,z),(L,0.05,0.07),tickm,0.0)
        if i%2==0 and i>=0:
            bpy.ops.object.text_add(location=(Rp[0]-0.8,Rp[1]+0.84,z-0.3),rotation=(math.radians(90),0,0)); tx=bpy.context.object; tx.data.body=str(i//2); tx.data.size=0.6; tx.data.extrude=0.02; tx.data.materials.append(tickm)
    fz=Rp[2]+3.0-(T-16.5)*1.6*0.9
    sph((Rp[0]+0.2,Rp[1]-0.4,fz),0.38,dropBig)
    droplets_cloud((Rp[0],Rp[1]-6,Rp[2]),(8,2,7),40,rr(23),(0,0,-0.02),None,0.06,0.18)
    camk=([(Rp[0]-4.5,Rp[1]-7.5,fz+0.3),(Rp[0]-3.0,Rp[1]-7.0,fz-0.4)],(Rp[0]+0.2,Rp[1],fz))
if SID==7:
    u=seg(22.4,25.7); r_=0.5*(1-u)**1.3+0.001
    dz=26-14*u; dp=(2.0,12,dz)
    sph(dp,r_,dropBig)
    for i in range(14):
        a=i*0.9; q=rr(40+i).random(); t_=u*3+i*0.3
        if u<0.98: sph((dp[0]+0.5*math.sin(a+T*2)*(u+0.1),dp[1]+0.5*math.cos(a)*(u+0.1),dp[2]+0.2+0.9*((t_+q)%1.0)),0.05+0.25*u*0.5,vapor)
    camk=([(6,6,dz+1.6),(5.4,6.6,dz-0.6)],dp)
if SID==8:
    th=lambda x: [(x+0.4*math.sin(T*1.6+z*0.45+x),-1.0+0.3*math.cos(T*1.2+z*0.4),z) for z in [i*0.8 for i in range(0,18)]]
    for x in [i*0.9-7 for i in range(16)]:
        tube(chaikin(th(x+0.3*math.sin(x*3)),2),0.035,heat,0.0,1.0,6)
    Rd=rr(60)
    for i in range(70):
        x=Rd.uniform(-9,9); y=Rd.uniform(-2,10); z0=Rd.uniform(2,14); ph=Rd.uniform(0,6.28); r_=Rd.uniform(0.07,0.16)
        inst('sph',(x+0.3*math.sin(T+ph),y,z0+0.6*math.sin(T*0.9+ph)+0.12*(T-26.3)),(r_*1.4,r_*1.4,r_*1.4),(0,0,0),drop)
    area((6,-6,3),(math.radians(75),0,math.radians(40)),500,5,(1.0,0.6,0.3))
    camk=([(-4,-8,1.0),(-1,-7,2.4)],(0,4,9))
if SID==9:
    camk=([(0,-30,8),(0,-38,10)],(0,60,24))
if SID==10:
    C=(-70,-70,40); backdrop(C,(0.96,0.7,0.46),(0.66,0.38,0.3),70,0.9); lights_at(C,900,260); bgclouds(C,7); bokeh(C,26,rr(7),[(1,0.8,0.6),(0.95,0.7,0.5),(1,0.85,0.7)])
    Rd=rr(70); NP=16
    for i in range(NP):
        a=Rd.uniform(0,6.28); b=Rd.uniform(-1,1); ctr=(C[0]+Rd.uniform(-5,5),C[1]+Rd.uniform(-1.5,1.5),C[2]+Rd.uniform(-5,5)); r_=Rd.uniform(0.35,0.55); tm=34.4+Rd.uniform(0,1.4)
        d=Vector((math.cos(a),0.0,math.sin(a))); sep=r_*1.8+3.0*(1-seg(34.0,tm)); 
        if T<tm: 
            inst('sph',(ctr[0]+d.x*sep,ctr[1],ctr[2]+d.z*sep),(r_,r_,r_),(0,0,0),drop); inst('sph',(ctr[0]-d.x*sep,ctr[1],ctr[2]-d.z*sep),(r_,r_,r_),(0,0,0),drop)
        else:
            k=1.0+0.26*math.exp(-(T-tm)*6)*math.sin((T-tm)*28)*0.8; rm=r_*1.26*k
            inst('sph',ctr,(rm,rm,rm),(0,0,0),drop)
    droplets_cloud(C,(9,3,7),80,rr(72),(0.0,0,0),None,0.05,0.1)
    camk=([(C[0]-5,C[1]-9,C[2]-1),(C[0]+2,C[1]-8,C[2]+0.5)],(C[0],C[1],C[2]))
if SID==11:
    C=(0,-70,-40); backdrop(C,(0.96,0.7,0.46),(0.64,0.36,0.28),70,0.9); lights_at(C,900,260); bgclouds(C,8); bokeh(C,26,rr(8),[(1,0.8,0.6),(0.95,0.7,0.5),(1,0.75,0.65)])
    Rb=0.7+1.7*seg(36.6,40.3); sph(C,Rb,dropBig,(1,1,1.0))
    Rd=rr(80)
    for i in range(520):
        d=Vector((Rd.gauss(0,1),Rd.gauss(0,1),Rd.gauss(0,1))); d.normalize(); d0=Rd.uniform(7,13); ta=Rd.uniform(36.7,40.2); r_=Rd.uniform(0.07,0.14)
        pr=clamp((T-(ta-2.0))/2.0)
        if 0<pr<1:
            e_=pr*pr; dd=lerp(d0,Rb,e_); inst('sph',(C[0]+d.x*dd,C[1]+d.y*dd,C[2]+d.z*dd),(r_*(1-0.3*e_),)*3,(0,0,0),drop)
    camk=([(C[0]-9,C[1]-11,C[2]+1),(C[0]-5,C[1]-9,C[2]+2.2)],C)
if SID==12:
    C=(70,-70,-40); backdrop(C,(0.94,0.66,0.44),(0.62,0.34,0.26),70,0.9); lights_at(C,900,260); bgclouds(C,9); bokeh(C,26,rr(9),[(1,0.75,0.55),(0.95,0.8,0.65)])
    t_=T-40.6; zz=C[2]+9-1.4*t_-1.8*t_*t_*0.5
    sph((C[0],C[1],zz),2.4,dropBig)
    for i,x in enumerate((-7,-4,4,7)):
        tube([(C[0]+x+0.5*math.sin(T*1.6+k*0.5+i),C[1]+2,zz-14+k*1.6) for k in range(14)],0.2,heat,0,1,8) if False else None
    Rd=rr(90)
    for i in range(140):
        x=Rd.uniform(-10,10); y=Rd.uniform(-3,6); z0=Rd.uniform(-14,14); ph=Rd.uniform(0,6.28); r_=Rd.uniform(0.05,0.12)
        inst('sph',(C[0]+x+0.3*math.sin(T+ph),C[1]+y,zz+((z0+0.9*T*6)%28)-14),(r_,r_,r_),(0,0,0),drop)
    camk=([(C[0]-9,C[1]-12,zz+1.2),(C[0]-8,C[1]-11,zz+0.6)],(C[0],C[1],zz-0.2))
if SID==13:
    G=(0,-120,40); backdrop(G,(1.0,0.82,0.55),(0.55,0.4,0.18),70,1.0); lights_at(G,1100,320); bokeh(G,34,rr(10),[(0.95,0.9,0.5),(0.5,0.75,0.3),(1,0.8,0.5)],18,45)
    pts=[(G[0]-8,G[1],G[2]-2.5),(G[0]-3,G[1],G[2]-0.6),(G[0]+3,G[1],G[2]-0.8),(G[0]+9,G[1],G[2]-3.4)]
    lf=sph(G,5.2,leafM,(1.5,0.9,0.1)); lf.rotation_euler=(0.1,-0.12,0.1)
    for k in range(-3,4): cyl((G[0]-6.5,G[1],G[2]-0.02),(G[0]+6.5,G[1]+k*1.2,G[2]-0.02+0.02),0.03,leafgold,6)
    cyl((G[0]-6.5,G[1],G[2]),(G[0]+6.5,G[1],G[2]),0.08,leafgold,8)
    tp=T-44.0; hit=47.0
    dz=G[2]+0.4+max(0.0,(hit-T)**2*1.3)
    if T<hit: sph((G[0]+0.5,G[1]-0.2,dz),0.8,dropBig)
    else:
        e=T-hit
        sph((G[0]+0.5,G[1]-0.2,G[2]+0.35),1.05*(1-0.3*seg(hit,hit+1.2)),dropBig,(1.4,1.4,0.6))
        Rd=rr(95)
        for i in range(26):
            a=Rd.uniform(0,6.28); v=Rd.uniform(0.8,2.6); hz=v*e*2.2-4.0*e*e
            if hz>0 and e<0.9: inst('sph',(G[0]+0.5+math.cos(a)*v*e*1.6,G[1]-0.2+math.sin(a)*v*e*1.6,G[2]+0.3+hz),(0.09,0.09,0.09),(0,0,0),drop)
    camk=([(G[0]-4.5,G[1]-7.5,G[2]+1.4),(G[0]-2.6,G[1]-6.2,G[2]+1.0)],(G[0]+0.5,G[1]-0.2,G[2]+0.7))
if SID==14:
    cloud((0,60,30),9.0,3)
    Rd=rr(100)
    for i in range(160):
        x=Rd.uniform(-30,30); y=Rd.uniform(-5,45); z0=Rd.uniform(0,28); sp=Rd.uniform(9,14)
        z=26-((T*sp+z0)%28)+1
        inst('sph',(x,y,z),(0.03,0.03,0.55),(0,0,0),drop)
    camk=([(-2,-4,1.6),(2,-6,3.0)],(0,40,18))
# ---- camera
if camk is None: camk=([(0,-10,3),(0,-10,3)],(0,30,10))
ks,tg=camk; t0=SHOT_T[SID-1]; t1=SHOT_T[SID]; u_=clamp((T-t0)/(t1-t0)); u_=ease(u_)
loc=tuple(lerp(a,b,u_) for a,b in zip(ks[0],ks[1]))
bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; S.camera=cam
cam.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=28 if SID in (1,2,7,8,9,14) else 40
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(tg)-Vector(loc)).length; cam.data.dof.aperture_fstop=9.0 if SID in (1,2,7,8,9,14) else 4.0
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.denoiser="OPENIMAGEDENOISE"; S.cycles.denoising_prefilter="ACCURATE"
S.cycles.max_bounces=6; S.cycles.transparent_max_bounces=10; S.cycles.transmission_bounces=8; S.cycles.glossy_bounces=4; S.cycles.diffuse_bounces=3
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=-0.35
S.render.filepath=OUT
if not os.environ.get("NORENDER"): bpy.ops.render.render(write_still=True)

# ---- self-check: report objects far from any plausible support
if os.environ.get("CHECK"):
    bad=[o.name for o in S.collection.objects if o.type=='MESH' and o.name.startswith("el") and o.location.z>1.0]
    print("CHECK floating elephants:",len(bad)," zmin",ZMIN[0]," placed z",[round(o.location.z,2) for o in S.collection.objects if o.name.startswith("el")][:3])
