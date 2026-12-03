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
