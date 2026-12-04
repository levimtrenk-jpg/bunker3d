import bpy, bmesh, math, sys, os, random, json
from mathutils import Vector
FRAME=float(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4])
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
def lerp(a,b,u): return a+(b-a)*u
def mix3(a,b,u): return tuple(lerp(x,y,u) for x,y in zip(a,b))
def rr(seed): return random.Random(seed)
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
# ================================================================== F1 DOWNFORCE FILM (Hebrew remake) - body
CD=0.0
SHOT_T=[0,4.6,8.2,13.1,16.6,18.6,21.1,25.0,30.1,34.8,38.2,42.5,44.7,47.4]
_sj=os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'shots.json')
if os.path.exists(_sj): SHOT_T=json.load(open(_sj))
NS=len(SHOT_T)-1
SID=max(i for i in range(NS) if SHOT_T[i]<=T)+1 if T<SHOT_T[-1] else NS
TUN=SID in (1,2,3,11,12,13)
t0_=SHOT_T[SID-1]; t1_=SHOT_T[SID]; TC=T-t0_; DUR=t1_-t0_; U=ease(clamp(TC/DUR))
# ------------------------------------------------------------ materials
def livery():
    m=mat("livery",(0.5,0.02,0.04),0.3,coat=1.0,metal=0.25); n,l,b=nodes(m)
    tc=n.new("ShaderNodeTexCoord"); sx=n.new("ShaderNodeSeparateXYZ"); ab=n.new("ShaderNodeMath"); ab.operation='ABSOLUTE'
    ra=n.new("ShaderNodeValToRGB"); ra.color_ramp.interpolation='CONSTANT'; e=ra.color_ramp.elements
    e[0].position=0.0; e[0].color=(0.92,0.9,0.84,1); e[1].position=0.05; e[1].color=(0.42,0.012,0.03,1)
    q=e.new(0.075); q.color=(0.85,0.6,0.15,1); q=e.new(0.092); q.color=(0.42,0.012,0.03,1)
    l.new(tc.outputs["Object"],sx.inputs[0]); l.new(sx.outputs["X"],ab.inputs[0]); l.new(ab.outputs["Value"],ra.inputs["Fac"]); l.new(ra.outputs["Color"],b.inputs["Base Color"])
    return m
liv=livery()
crim=mat("crim",(0.42,0.012,0.03),0.3,coat=1.0,metal=0.25)
carbon=bump(mat("carbon",(0.02,0.02,0.025),0.3,coat=0.6),"checker",260,0.5,0.0008,c1=(0.012,0.012,0.015),c2=(0.05,0.05,0.056))
tire=bump(mat("tire",(0.025,0.025,0.028),0.85),"noise",260,0.5,0.004,color=((0.015,0.015,0.017),(0.06,0.06,0.065)))
rimc=mat("rimc",(0.85,0.58,0.2),0.28,metal=1.0); rimd=mat("rimd",(0.05,0.05,0.06),0.4,metal=0.6)
gold=mat("gold",(0.95,0.68,0.2),0.25,metal=1.0); chromeF=mat("chromeF",(0.9,0.9,0.92),0.12,metal=1.0)
titan=mat("titan",(0.6,0.62,0.66),0.3,metal=1.0)
helm=mat("helm",(0.92,0.9,0.85),0.25,coat=1.0); visor=mat("visor",(0.95,0.7,0.2),0.04,metal=1.0)
suit=bump(mat("suit",(0.06,0.06,0.08),0.8),"noise",300,0.4,0.002)
redlight=mat("redlight",(1,0.1,0.05),0.4,emit=((1,0.1,0.04),4)); headlt=mat("headlt",(1,0.95,0.85),0.3,emit=((1,0.95,0.85),10))
fixm=mat("fixm",(1,0.75,0.45),0.5,emit=((1,0.72,0.38),20)); glowend=mat("glowend",(1,0.9,0.7),0.5,emit=((1,0.88,0.65),30))
tunw=bump(mat("tunw",(0.72,0.56,0.4),0.55,coat=0.35),"brick",5,0.5,0.004,rot=(math.pi/2,0,0),off=0.0,c1=(0.74,0.58,0.42),c2=(0.64,0.48,0.33),cm=(0.3,0.24,0.18),mort=0.02,bw=0.6,rh=0.3)
tunc=bump(mat("tunc",(0.5,0.45,0.4),0.9),"noise",40,0.7,0.01,color=((0.2,0.15,0.11),(0.48,0.36,0.27)))
kerb=bump(mat("kerb",(0.8,0.2,0.15),0.6),"checker",2.2,0.3,0.004,c1=(0.8,0.12,0.1),c2=(0.9,0.86,0.8))
lane=mat("lane",(0.92,0.9,0.85),0.6); lanes=mat("lanes",(0.9,0.7,0.2),0.6)
glassd=mat("glassd",(0.02,0.03,0.04),0.05,coat=1.0,metal=0.4)
sedm=mat("sedm",(0.4,0.58,0.64),0.3,coat=1.0,metal=0.2)
skin=bump(mat("skin",(0.92,0.62,0.42),0.48,coat=0.12,sss=0.5),"noise",260,0.7,0.0022,color=((0.82,0.5,0.33),(0.95,0.7,0.5)))
darkskin=mat("darkskin",(0.45,0.26,0.2),0.7); veinm=mat("veinm",(0.62,0.62,0.74),0.5,sss=0.2); scratch=mat("scratch",(0.55,0.15,0.12),0.6); hairskin=mat("hairskin",(0.5,0.34,0.2),0.5)
nail=mat("nail",(0.95,0.78,0.72),0.2,coat=0.8)
cloth=bump(mat("cloth",(0.12,0.22,0.3),0.9),"noise",300,0.5,0.003)
floorg=mat("floorg",(0.03,0.12,0.13),0.45,coat=0.0)
arrD=mat("arrD",(1.0,0.3,0.12),0.4,emit=((1.0,0.25,0.08),3.0)); arrU=mat("arrU",(1,0.9,0.55),0.4,emit=((1.0,0.85,0.45),5.0))
arrC=mat("arrC",(0.7,0.95,1.0),0.4,emit=((0.55,0.9,1.0),4.0))
windm=mat("windm",(1,1,1),0.5,emit=((0.9,0.97,1.0),3.0)); windw=mat("windw",(1,1,1),0.5,alpha=0.35,emit=((0.9,0.97,1.0),0.8))
planew=mat("planew",(0.97,0.95,0.9),0.3,coat=1.0); planeg=mat("planeg",(0.55,0.56,0.6),0.35,metal=0.6)
gaugef=mat("gaugef",(0.05,0.045,0.05),0.5,coat=0.5); needle=mat("needle",(1,0.2,0.1),0.3,emit=((1,0.15,0.05),2.0))
w=S.world=bpy.data.worlds.new("w"); w.use_nodes=True; bgn=w.node_tree.nodes["Background"]
bgn.inputs[0].default_value=(0.03,0.025,0.02,1) if TUN else (0.1,0.12,0.13,1); bgn.inputs[1].default_value=1.0
# ------------------------------------------------------------ geometry
def loft(secs,m,nseg=32,n=2.6,xoff=0.0):
    bm=bmesh.new(); rings=[]
    for (y,hw,zb,zt) in secs:
        ring=[]
        for k in range(nseg):
            a=2*math.pi*k/nseg; c=math.cos(a); s_=math.sin(a)
            ex=math.copysign(abs(c)**(2/n),c); ez=math.copysign(abs(s_)**(2/n),s_)
            ring.append(bm.verts.new((xoff+hw*ex,y,(zb+zt)/2+(zt-zb)/2*ez)))
        rings.append(ring)
    for r0,r1 in zip(rings,rings[1:]):
        for k in range(nseg): bm.faces.new((r0[k],r0[(k+1)%nseg],r1[(k+1)%nseg],r1[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new("lf"); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("lf",me); S.collection.objects.link(o)
    sm=o.modifiers.new("s",'SUBSURF'); sm.levels=1; sm.render_levels=2
    return fin(o,m)
def foil(chord,thick,camber,span,loc,rot,m,taper=1.0,n=14):
    xs=[(1-math.cos(math.pi*i/n))/2 for i in range(n+1)]; up=[]; lo=[]
    for x in xs:
        yt=5*thick*(0.2969*math.sqrt(x)-0.126*x-0.3516*x*x+0.2843*x**3-0.1015*x**4); yc=camber*4*x*(1-x)
        up.append((chord/2-x*chord,yc+yt)); lo.append((chord/2-x*chord,yc-yt))
    prof=up+lo[::-1][1:-1]
    bm=bmesh.new(); rings=[]
    for xk,sc in ((-span/2,1.0),(span/2,taper)):
        rings.append([bm.verts.new((xk,py*sc,pz*sc)) for py,pz in prof])
    N=len(prof)
    for k in range(N): bm.faces.new((rings[0][k],rings[0][(k+1)%N],rings[1][(k+1)%N],rings[1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new("fo"); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("fo",me); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    return fin(o,m)
def arrow(base,d,L,r,m):
    d=Vector(d).normalized(); b=Vector(base); hl=r*3.6; sl=max(0.01,L-hl)
    cyl(b,b+d*sl,r,m,24)
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r*2.3,radius2=0,depth=hl,location=b+d*(sl+hl/2)); o=bpy.context.object
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); fin(o,m)
def txt(s,loc,size,m,rot=(math.pi/2,0,0),ext=0.004):
    bpy.ops.object.text_add(location=loc,rotation=rot); o=bpy.context.object; o.data.body=s; o.data.size=size
    o.data.align_x='CENTER'; o.data.align_y='CENTER'; o.data.extrude=ext; o.data.materials.append(m); return o
def wheel(pos,R,w_,spin,rimm):
    e=bpy.data.objects.new("we",None); S.collection.objects.link(e); e.location=pos; e.rotation_euler=(0,math.pi/2,0)
    g=bpy.data.objects.new("wg",None); S.collection.objects.link(g); g.parent=e; g.rotation_euler=(0,0,spin)
    hw=w_/2
    prof=[(R*0.5,-hw*0.9),(R*0.7,-hw),(R*0.92,-hw*0.86),(R*0.995,-hw*0.4),(R,0),(R*0.995,hw*0.4),(R*0.92,hw*0.86),(R*0.7,hw),(R*0.5,hw*0.9)]
    t=lathe(prof,(0,0,0),tire,72,cut=False); t.parent=e
    d=cyl((0,0,-hw*0.8),(0,0,hw*0.8),R*0.56,rimd,48); d.parent=g
    for sgn in (-1,1):
        for k in range(5):
            a=k*2*math.pi/5; b=box((R*0.3*math.cos(a),R*0.3*math.sin(a),sgn*hw*0.84),(R*0.6,R*0.13,hw*0.14),rimm,0.004,rot=(0,0,a)); b.parent=g
        bpy.ops.mesh.primitive_torus_add(major_radius=R*0.57,minor_radius=0.012,location=(0,0,sgn*hw*0.82)); r_=bpy.context.object; fin(r_,rimm); r_.parent=g
        nutm=cyl((0,0,sgn*hw*0.8),(0,0,sgn*hw*0.97),R*0.09,yel,24); nutm.parent=g
    return e
def wrinkle(m,scale,strength):
    n,l,b=nodes(m); t=n.new("ShaderNodeTexWave"); t.wave_type='BANDS'; t.bands_direction='X'; t.inputs["Scale"].default_value=scale; t.inputs["Distortion"].default_value=4.0; t.inputs["Detail"].default_value=3
    tc=n.new("ShaderNodeTexCoord"); l.new(tc.outputs["Object"],t.inputs["Vector"])
    bp=n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=0.001
    l.new(t.outputs["Fac"],bp.inputs["Height"])
    for lk in list(l):
        if lk.to_socket==b.inputs["Normal"]: l.new(lk.from_socket,bp.inputs["Normal"]); l.remove(lk)
    l.new(bp.outputs["Normal"],b.inputs["Normal"])
def build_f1(loc,rot,spin=0.0):
    before=set(S.collection.objects)
    loft([(2.55,.05,.18,.25),(2.1,.14,.17,.31),(1.5,.24,.16,.42),(.9,.31,.14,.55),(.3,.34,.13,.62),(-.3,.3,.12,.74),(-1,.24,.14,.82),(-1.8,.14,.2,.62),(-2.45,.09,.3,.5)],liv)
    loft([(-.05,.07,.58,.64),(-.35,.16,.6,1.0),(-.9,.15,.56,.96),(-1.5,.06,.5,.7)],liv)
    for sx in (-1,1):
        loft([(1.0,.15,.1,.34),(.4,.21,.08,.5),(-.3,.23,.08,.5),(-1.0,.18,.09,.4),(-1.75,.09,.11,.28)],crim,n=3.4,xoff=sx*.6)
        box((sx*.62,1.0,.22),(.27,.05,.15),blk,0.01)
        box((sx*.5,0.9,.13),(.5,1.1,.02),carbon,0.004)
        # bargeboards + mirrors
        foil(.7,.02,0.0,.02,(sx*.42,.95,.3),(0,0,0),carbon); box((sx*.43,.62,.28),(.02,.5,.3),carbon,0.004)
        box((sx*.44,.55,.7),(.15,.07,.08),carbon,0.01); cyl((sx*.36,.52,.58),(sx*.42,.55,.68),.01,carbon,8)
    box((0,-.15,.055),(1.85,3.75,.03),carbon,0.006)
    box((0,-2.15,.17),(1.0,.7,.025),carbon,0.004,rot=(-.25,0,0))
    for x in (-.4,-.15,.15,.4): box((x,-2.15,.2),(.012,.7,.16),carbon,0.003,rot=(-.25,0,0))
    # front wing
    for i,(ch,th,cm,z) in enumerate([(.34,.03,-.02,.1),(.28,.028,-.025,.17),(.22,.025,-.03,.24),(.16,.02,-.03,.30)]):
        foil(ch,th,cm,1.9,(0,2.78-.04*i,z),(-.1-.05*i,0,0),carbon)
    for sx in (-1,1):
        box((sx*.96,2.72,.2),(.025,.62,.3),carbon,0.008); box((sx*.972,2.72,.27),(.006,.45,.04),gold,0.002)
        box((sx*.1,2.45,.17),(.04,.3,.07),carbon,0.005)
    # rear wing
    foil(.38,.035,-.04,1.0,(0,-2.4,.92),(-.28,0,0),carbon); foil(.3,.03,-.05,1.0,(0,-2.46,1.1),(-.42,0,0),liv)
    foil(.28,.03,-.03,.8,(0,-2.3,.55),(-.2,0,0),carbon)
    for sx in (-1,1):
        box((sx*.5,-2.42,.95),(.025,.78,.58),carbon,0.008); box((sx*.512,-2.42,1.05),(.006,.6,.06),gold,0.002)
    box((0,-2.2,.7),(.07,.22,.28),carbon,0.01); box((0,-2.6,.5),(.06,.015,.05),redlight,0.002)
    # cockpit, driver, halo
    box((0,.2,.63),(.4,.75,.05),blk,0.01); sph((0,-.22,.66),.17,suit,(1.35,1.0,.6)); sph((0,0.0,.74),.135,helm,(1,1.12,.96)); sph((0,.09,.755),.1,visor,(.92,.62,.62))
    tube(chaikin([(-.19,-.3,.66),(-.2,-.1,.85),(-.14,.35,.85),(0,.6,.76)],2)+chaikin([(0,.6,.76),(.14,.35,.85),(.2,-.1,.85),(.19,-.3,.66)],2),.017,titan,0,1,8)
    cyl((0,.6,.76),(0,.64,.52),.016,titan,12)
    # suspension and wheels
    for sx in (-1,1):
        for (xw,yw,wd) in ((.78,1.7,.3),(.76,-1.7,.42)):
            hx=sx*(xw-wd/2-.03)
            for (bx,by,bz) in ((.2,.26,.45),(.2,-.26,.42),(.2,.22,.17),(.2,-.22,.15),(.2,.1,.28)):
                cyl((hx,yw,.36),(sx*bx,yw+by,bz),.013,carbon,8)
            cyl((sx*(xw-wd/2),yw,.36),(sx*(xw-wd/2-.16),yw,.36),.15,carbon,32)
            wheel((sx*xw,yw,.36),.36,wd,spin*(1 if True else 1),rimc)
    root=bpy.data.objects.new("car",None); S.collection.objects.link(root); root.location=loc; root.rotation_euler=rot
    for o in list(S.collection.objects):
        if o not in before and o.parent is None and o is not root: o.parent=root
    return root
def build_sedan(loc,rot,spin=0.0):
    before=set(S.collection.objects)
    loft([(2.3,.75,.38,.72),(1.7,.88,.3,.88),(.6,.92,.28,.98),(-.9,.92,.28,.98),(-1.9,.86,.3,.92),(-2.3,.7,.38,.8)],sedm,n=3.0)
    loft([(.95,.78,.9,.98),(.5,.8,.92,1.52),(-.7,.8,.92,1.5),(-1.4,.76,.92,1.04)],glassd,n=3.0)
    for sx in (-1,1):
        wheel((sx*.84,1.4,.33),.33,.22,spin,rimd); wheel((sx*.84,-1.4,.33),.33,.22,spin,rimd)
        box((sx*.6,-2.3,.72),(.34,.04,.1),redlight,0.004); box((sx*.6,2.3,.7),(.3,.04,.09),headlt,0.004)
    box((0,-2.31,.56),(.38,.02,.1),paintW,0.002)
    root=bpy.data.objects.new("sed",None); S.collection.objects.link(root); root.location=loc; root.rotation_euler=rot
    for o in list(S.collection.objects):
        if o not in before and o.parent is None and o is not root: o.parent=root
    return root
# ------------------------------------------------------------ tunnel
TW=4.8; TH=1.6; TY0=-30; TY1=260; ZTOP=TH+TW
def extrude_poly(pts,y0,y1,m):
    bm=bmesh.new(); a=[bm.verts.new((x,y0,z)) for x,z in pts]; b=[bm.verts.new((x,y1,z)) for x,z in pts]
    for k in range(len(pts)-1): bm.faces.new((a[k],a[k+1],b[k+1],b[k]))
    me=bpy.data.meshes.new("ex"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("ex",me); S.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=False
    me.materials.append(m); return o
def tunnel():
    arc=[(TW*math.cos(a),TH+TW*math.sin(a)) for a in [math.pi-math.pi*i/36 for i in range(37)]]
    extrude_poly(arc,TY0,TY1,tunc); extrude_poly([(-TW,0),(-TW,TH)],TY0,TY1,tunw); extrude_poly([(TW,TH),(TW,0)],TY0,TY1,tunw)
    box((0,(TY0+TY1)/2,-.06),(2*TW,TY1-TY0,.12),asph,0)
    for sx in (-1,1):
        box((sx*3.95,(TY0+TY1)/2,.1),(.9,TY1-TY0,.2),kerb,0.01); box((sx*3.4,(TY0+TY1)/2,.01),(.08,TY1-TY0,.012),lane,0)
        cyl((sx*(TW-.08),TY0,2.7),(sx*(TW-.08),TY1,2.7),.05,metal,8); cyl((sx*(TW-.1),TY0,2.35),(sx*(TW-.1),TY1,2.35),.035,copper,8)
    for y in range(TY0,TY1,5): box((0,y+1.5,.011),(.14,2.5,.012),lane,0)
    for y in range(TY0,TY1,12):
        ap=[(TW*math.cos(a)*0.985,TH+TW*math.sin(a)*0.985) for a in [math.pi-math.pi*i/24 for i in range(25)]]
        extrude_poly(ap,y,y+.45,tunc)
    for y in range(TY0,TY1,6):
        for sx in (-1,1):
            x=2.4*sx; z=TH+math.sqrt(TW**2-x**2)-.1; box((x,y+1.5,z),(.4,2.6,.08),fixm,0,rot=(0,math.asin(x/TW),0))
    for yy in (TY0+1,TY1-1):
        pl=box((0,yy,3.3),(2*TW-.4,.05,TH+TW-.4),glowend,0)
    return
def tun_lights(cx,cy,cz=5.0,en=2200):
    en=en*0.42
    area((cx,cy,cz),(0,0,0),en,5,(1.0,0.76,0.5)); area((cx-4,cy,2.2),(0,math.radians(75),0),en*0.5,4,(0.45,0.8,0.95)); area((cx+4,cy+2,2.2),(0,math.radians(-75),0),en*0.18,4,(1.0,0.7,0.4))
def studio(C,top=(0.07,0.36,0.4),bot=(0.02,0.1,0.12),key=1600,fill=420):
    backdrop(C,top,bot,60,1.0); lights_at(C,key,fill)
    bpy.ops.mesh.primitive_circle_add(vertices=64,radius=40,fill_type='NGON',location=(C[0],C[1],0.0)); f=bpy.context.object; f.data.materials.append(floorg)
def setcam(a,b,ta,tb,lens=35,fs=6.0):
    loc=tuple(lerp(x,y,U) for x,y in zip(a,b)); tg=tuple(lerp(x,y,U) for x,y in zip(ta,tb))
    bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; S.camera=cam
    cam.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(tg)-Vector(loc)).length; cam.data.dof.aperture_fstop=fs
V=30.0
def ry(y,off=0.0): return (y+off)/0.36   # wheel rolling angle
# ------------------------------------------------------------ shots
if TUN:
    tunnel()
if SID==1:                                    # HOOK: car speeds in, rolls up the tunnel wall onto the ceiling
    cy=20+V*TC
    L1=TW-1.2; L2=TH; L3=TW*math.pi/2; LT=L1+L2+L3
    d=LT*ease(clamp((TC-0.9)/3.6))
    if d<L1: px,pz=-1.2-d,0.0; bt=0.0
    elif d<L1+L2: px,pz=-TW,d-L1; bt=math.pi/2*min(1,(d-L1)/L2*0.0+0.0)+0.0
    else:
        aa=math.pi-(d-L1-L2)/TW; px,pz=TW*math.cos(aa),TH+TW*math.sin(aa); bt=math.atan2(-math.cos(aa),-math.sin(aa))
    if d<L1+L2: bt=math.pi/2*clamp((d-L1*0.55)/(L1*0.45+L2))
    pz+=0.0
    build_f1((px,cy,pz),(0,bt,0),ry(cy)); tun_lights(px*0.5,cy+2,3.4,2600)
    kk=ease(clamp(TC/DUR))
    setcam((1.0,cy+10.5-3.0*kk,2.1+0.3*kk),(1.0,cy+10.5-3.0*kk,2.1+0.3*kk),(px*0.8,cy+0.4,pz+ (0.5 if pz<3 else -0.4)),(px*0.8,cy+0.4,pz+ (0.5 if pz<3 else -0.4)),24,5.6)
if SID==2:                                    # side tracking
    cy=70+V*TC; cx=-2.0; build_f1((cx,cy,0),(0,0,0),ry(cy)); tun_lights(cx,cy,5.0,2400)
    setcam((4.2,cy-4.2,0.6),(4.0,cy+3.0,0.8),(cx,cy+.1,.5),(cx,cy+.3,.5),20,6.3)
if SID==3:                                    # upside down on the ceiling, seen from the road
    cy=40+V*TC; build_f1((0,cy,ZTOP),(0,math.pi,0),ry(cy)); tun_lights(0,cy,3.2,2600)
    setcam((1.1,cy+8.5,0.75),(0.5,cy+4.5,1.0),(0,cy,ZTOP-.6),(0,cy+.2,ZTOP-.6),30,5.6)
if SID==4:                                    # rear wing hero, studio
    C=(0,-150,0); studio(C); build_f1((C[0],C[1],0),(0,0,math.radians(-18)),T*30/0.36)
    setcam((C[0]-2.4,C[1]-5.6,0.9),(C[0]-1.2,C[1]-3.6,1.15),(C[0],C[1]-1.8,0.75),(C[0],C[1]-2.1,0.9),42,4.5)
if SID==5:                                    # airliner wing profile with lift
    C=(0,-300,60); backdrop(C,(0.03,0.18,0.6),(0.2,0.48,0.88),90,1.0)
    area((C[0]-8,C[1]-10,C[2]+14),(math.radians(50),0,math.radians(-30)),2600,10,(1.0,0.88,0.7)); area((C[0]+10,C[1]-6,C[2]-3),(math.radians(80),0,math.radians(60)),700,10,(0.7,0.84,1.0))
    for i in range(3): cloud((C[0]+(-50+50*i),C[1]+40,C[2]-24+6*i),6.0,5+i,None,0.5)
    loft_=lathe([(0,0),(.55,.5),(.92,2),(1,4),(1,14),(.9,18),(.4,21),(.12,22.5)],(C[0],C[1]+2,C[2]-3),planew,48,cut=False); loft_.rotation_euler=(-math.pi/2,0,0)
    for sx in (-1,1):
        o=foil(3.0,.06,.03,15,(C[0]+sx*8.4,C[1]+7.5+abs(sx)*3.0,C[2]-2.3),(0.03,0.0,sx*.45),planew,0.4);
        cyl((C[0]+sx*5,C[1]+5.5,C[2]-3.4),(C[0]+sx*5,C[1]+8.5,C[2]-3.4),.6,planeg,24)
    foil(3.6,.06,0,4.5,(C[0],C[1]+21.2,C[2]+2.2),(0,math.pi/2,0),planew,0.5); foil(1.8,.05,0,6.5,(C[0],C[1]+21.0,C[2]-.6),(0,0,0),planew,0.6)
    for k in range(12):
        for sx in (-1,1): sph((C[0]+sx*1.0,C[1]+4.5+k*1.0,C[2]-.4),.12,glassd,(.4,1.0,1.1))
    # airflow around the wing section (tip is at x=+15.8): upper dashes faster, lower slower
    Rw=rr(51)
    for k in range(18):
        up=k%2==0; z0=C[2]-2.3+(0.35+0.2*(k//2) if up else -0.3-0.18*(k//2))*1.0; x=C[0]+Rw.uniform(7,15)
        v=7.0 if up else 4.5; yy=C[1]+16-((T*v+Rw.uniform(0,18))%18)
        bump_=(0.22 if up else -0.1)*math.exp(-((yy-(C[1]+11))/1.6)**2)
        inst('sph',(x,yy,z0+bump_),(0.03,0.45,0.03),(0,0,0),windm)
    arrow((C[0]+8,C[1]+11,C[2]-1.5),(0,0,1),4.0+2.0*seg(t0_+.2,t0_+1.4),.22,arrU)
    setcam((C[0]+15,C[1]-4,C[2]-5.5),(C[0]+11,C[1]-1,C[2]-5.0),(C[0]+3,C[1]+9,C[2]-1.5),(C[0]+3,C[1]+9,C[2]-1.5),22,8.0)
if SID==6:                                    # F1 wing pushes down
    C=(150,-150,0); studio(C)
    for i,(ch,th,cm,z,dy) in enumerate([(1.2,.045,-.05,1.2,0),(.95,.04,-.06,1.55,-.45)]):
        foil(ch,th,cm,2.0,(C[0],C[1]+dy,z),(-.28-.12*i,0,0),carbon if i==0 else liv)
    for sx in (-1,1): box((C[0]+sx*1.02,C[1]-.2,1.38),(.03,1.3,.7),carbon,0.01); box((C[0]+sx*1.03,C[1]-.2,1.55),(.008,1.0,.08),gold,0.002)
    box((C[0],C[1]+.5,.7),(.14,.2,1.0),carbon,0.01); box((C[0],C[1]+.5,.18),(1.6,1.0,.34),liv,0.02)
    Rw=rr(61)
    for k in range(22):
        up=k%2==0; zb=1.0+(0.55+0.18*(k//2) if up else -0.5-0.15*(k//2)); x=C[0]+Rw.uniform(-.9,.9)
        yy=C[1]+3.2-((T*8+Rw.uniform(0,6.4))%6.4)
        bump_=(0.25 if up else -0.2)*math.exp(-((yy-C[1])/.9)**2)
        inst('sph',(x,yy,zb+bump_),(0.012,0.3,0.012),(0,0,0),windm)
    arrow((C[0]+1.4,C[1]-.3,2.9),(0,0,-1),1.6+0.5*seg(t0_,t0_+1.0),.07,arrC)
    setcam((C[0]+2.6,C[1]-4.4,2.6),(C[0]+1.9,C[1]-3.4,2.3),(C[0],C[1]-.2,1.35),(C[0],C[1]-.2,1.35),38,5.5)
if SID==7:                                    # hand out of the car window
    C=(0,-450,0); backdrop(C,(0.42,0.62,0.9),(1.0,0.72,0.5),90,1.0)
    area((C[0]-6,C[1]-8,C[2]+6),(math.radians(55),0,math.radians(-35)),700,6,(1.0,0.85,0.62)); area((C[0]+8,C[1]-7,C[2]+1),(math.radians(80),0,math.radians(50)),160,8,(0.7,0.82,1.0))
    bpy.ops.mesh.primitive_plane_add(size=300,location=(C[0],C[1]+40,-2.2)); g=bpy.context.object; g.data.materials.append(mat('gnd',(0.55,0.4,0.25),0.9))
    box((C[0]+2.2,C[1]+40,-2.18),(3.0,300,.02),lane,0)
    tilt=0.5*seg(t0_+1.0,t0_+2.4)-0.05
    H=bpy.data.objects.new("hand",None); S.collection.objects.link(H); H.location=(C[0],C[1],C[2]); H.rotation_euler=(0,-tilt,0)
    before=set(S.collection.objects)
    wrinkle(skin,700,0.45)
    mb=bpy.data.metaballs.new("hmb"); mb.resolution=0.003; mb.render_resolution=0.0012; mb.threshold=0.6
    def ball(p,rs):
        e=mb.elements.new(type='BALL'); e.co=p; e.radius=rs/0.5; e.stiffness=2.0
    def line(a,b,r0,r1,step=0.006):
        n=max(1,int(math.dist(a,b)/step))
        for i in range(n+1):
            u=i/n; ball(tuple(lerp(x,y,u) for x,y in zip(a,b)),lerp(r0,r1,u))
    for xx in [.012+.011*i for i in range(8)]:
        for yy in [-.033+.0105*j for j in range(7)]:
            if ((xx-.052)/.06)**2+(yy/.042)**2<=1.0: ball((xx,yy,0.0),.0125)
    for xx in [-.07+.011*i for i in range(9)]:
        for yy in (-.014,0.0,.014): ball((xx,yy,0.0),.0115)
    tips=[]
    for (y,xm,segs,r0,yaw,bend) in [(-.037,.097,(.042,.024,.019),.0075,-.16,.12),(-.0125,.100,(.046,.027,.020),.0080,-.04,.15),(.0125,.096,(.043,.025,.020),.0075,.06,.18),(.037,.088,(.034,.019,.018),.0064,.2,.22)]:
        x=xm; yy=y; z=0.0; prev=(x,yy,z); rp_=r0*1.1; ball((x,yy,.002),r0*1.12)
        for k,L in enumerate(segs):
            ang=yaw+0.02*k; x+=L*math.cos(ang); yy+=L*math.sin(ang); z-=L*math.sin(bend*(k+1)); cur=(x,yy,z); rn=r0*(0.92,0.84,0.74)[k]
            line(prev,cur,rp_,rn); prev=cur; rp_=rn
        tips.append((x,yy,z,rp_))
    th=[(.012,-.022,-.006),(.056,-.052,-.009),(.083,-.063,-.006),(.103,-.068,-.004)]
    line(th[0],th[1],.0105,.0098); line(th[1],th[2],.0098,.0088); line(th[2],th[3],.0088,.0076)
    ho=bpy.data.objects.new("hmb",mb); S.collection.objects.link(ho); mb.materials.append(skin)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me_=bpy.data.meshes.new_from_object(ho.evaluated_get(dg),depsgraph=dg)
    top={}
    for v in me_.vertices:
        k=(round(v.co.x/.003),round(v.co.y/.003))
        if v.co.z>top.get(k,-9): top[k]=v.co.z
    def zs(x,y): return top.get((round(x/.003),round(y/.003)),None)
    cyl((-.5,0,0),(-.06,0,0),.047,cloth,32)
    bpy.ops.mesh.primitive_torus_add(major_radius=.047,minor_radius=.0045,location=(-.06,0,0),rotation=(0,math.pi/2,0)); fin(bpy.context.object,cloth)
    for (tx,ty,tz,rr_) in tips: sph((tx-.0072,ty,tz+rr_*0.78),1.0,nail,(.0068,.0056,.0013))
    Rh=rr(33); nh=0
    for i in range(700):
        hx=Rh.uniform(.008,.092); hy=Rh.uniform(-.036,.036); hz=zs(hx,hy)
        if hz is None or hz<.01: continue
        inst('cone',(hx,hy,hz-.0006),(.022,.022,.0028),(0,1.38+Rh.uniform(-.12,.12),Rh.uniform(-.3,.3)),hairskin); nh+=1
    print("HAIRS",nh)
    for (x,y,L) in [(.075,-.012,.011),(.05,.026,.008)]:
        hz=zs(x,y)
        if hz: box((x,y,hz-.0001),(L,.0004,.0003),scratch,0)
    for o in list(S.collection.objects):
        if o not in before and o.parent is None and o is not H: o.parent=H
    box((C[0]-.62,C[1],C[2]-.35),(.4,.16,.5),sedm,0.02); box((C[0]-.62,C[1],C[2]-.05),(.4,.2,.06),carbon,0.02)
    Rw=rr(71)
    for k in range(60):
        zz=C[2]+Rw.uniform(-.22,.24); yy=C[1]+Rw.uniform(-.28,.28)
        d0=-((T*5.0+Rw.uniform(0,3))%3.0)+1.5
        near=math.exp(-((d0-.15)/.15)**2)
        zz2=zz+(0.04 if zz>0 else -0.03)*near
        inst('sph',(C[0]+d0,yy,zz2),(0.09,0.0025,0.0025),(0,0,0),windm)
    if os.environ.get('HANDCLOSE'): setcam((C[0]+.24,C[1]-.22,C[2]+.2),(C[0]+.22,C[1]-.2,C[2]+.18),(C[0]+.1,C[1],C[2]),(C[0]+.1,C[1],C[2]),60,3.0)
    else: setcam((C[0]+.36,C[1]-.3,C[2]+.26),(C[0]+.3,C[1]-.25,C[2]+.22),(C[0]+.1,C[1],C[2]),(C[0]+.1,C[1],C[2]),42,4.0)
if SID==8:                                    # under the floor, air rushes
    C=(0,-600,0); studio(C,(0.08,0.3,0.34),(0.02,0.09,0.1),1500,400)
    build_f1((C[0],C[1],0),(0,0,math.radians(-8)),T*30/0.36)
    Rw=rr(81)
    for k in range(46):
        x=Rw.uniform(-.8,.8); zg=Rw.choice([0.03,0.045,.1,.5,.9])*1.0; ph=Rw.uniform(0,7.0); v=6.0*(1.7 if zg<.1 else 1.0)
        yy=C[1]+4.0-((T*v+ph)%8.0)
        z=zg if abs(yy-C[1])<2.2 else lerp(zg,1.2 if zg>.2 else .35,clamp((abs(yy-C[1])-2.2)/1.2))
        inst('sph',(C[0]+x,yy,z),(0.012,0.42 if zg<.1 else 0.3,0.012),(0,0,0),arrC if zg<.1 else windm)
    for k in range(5): arrow((C[0]-.7+k*.35,C[1]-1.0+k*.4,.18),(0,0,-1),.3,.014,arrC)
    setcam((C[0]+4.6,C[1]+5.2,.35),(C[0]+3.6,C[1]+3.0,.45),(C[0],C[1]-.2,.2),(C[0],C[1]-.4,.2),24,5.0)
if SID==9:                                    # speedometer to 200
    C=(150,-600,0); studio(C,(0.07,0.36,0.4),(0.02,0.1,0.12),1500,400)
    for p_ in list(S.collection.objects):
        if p_.type=='MESH' and p_.location.z==0.0 and abs(p_.location.x-C[0])<1 and abs(p_.location.y-C[1])<1: p_.location.z=-3.0
    G=(C[0],C[1],1.5); f=seg(t0_+.3,t0_+3.6); v_=200*f
    cyl((G[0],G[1]+.02,G[2]),(G[0],G[1]+.07,G[2]),1.0,gaugef,64)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.04,minor_radius=0.075,location=(G[0],G[1]-.01,G[2]),rotation=(math.pi/2,0,0)); fin(bpy.context.object,chromeF)
    for i in range(61):
        a=math.radians(225-270*i/60); big=i%10==0; mid=i%5==0
        L=.14 if big else (.09 if mid else .05); r0=.9
        box((G[0]+(r0-L/2)*math.cos(a),G[1]-.01,G[2]+(r0-L/2)*math.sin(a)),(L,.015,.02 if big else .01),gold if big else titan,0.002,rot=(0,-a,0))
    for i in range(0,7):
        a=math.radians(225-270*i/6); txt(str(i*50),(G[0]+.66*math.cos(a),G[1]-.02,G[2]+.66*math.sin(a)),.13,gold)
    txt("%d"%v_,(G[0],G[1]-.02,G[2]-.35),.34,arrU); txt("KM/H",(G[0],G[1]-.02,G[2]-.6),.1,gold)
    a=math.radians(225-270*v_/300.0)
    box((G[0]+.38*math.cos(a),G[1]-.03,G[2]+.38*math.sin(a)),(.8,.022,.03),needle,0.004,rot=(0,-a,0)); sph((G[0],G[1]-.03,G[2]),.07,chromeF)
    setcam((G[0]+1.4,G[1]-3.4,G[2]+.5),(G[0]+.5,G[1]-2.6,G[2]+.2),(G[0],G[1],G[2]-.1),(G[0],G[1],G[2]-.1),50,4.0)
if SID==10:                                   # twice as fast -> four times the push
    C=(-150,-150,0); studio(C,(0.07,0.36,0.4),(0.02,0.1,0.12),1700,450)
    for sx,n_ in ((-1.9,1),(1.9,4)):
        build_f1((C[0]+sx,C[1],0),(0,0,math.radians(-12 if sx<0 else 12)),T*30/0.36*(1 if n_==1 else 2))
        for i in range(n_):
            gx=0.0 if n_==1 else (-.35+.7*(i%2)); gy=0.0 if n_==1 else (-.5+.9*(i//2))
            arrow((C[0]+sx+gx,C[1]+gy,2.6+.5*seg(t0_,t0_+1.0)),(0,0,-1),1.5,.09,arrC if n_==1 else arrU)
    setcam((C[0]-.8,C[1]-8.2,1.2),(C[0]+.8,C[1]-7.2,1.7),(C[0],C[1],1.1),(C[0],C[1],1.2),30,6.0)
if SID==11:                                   # on the ceiling: push up beats weight
    cy=110+V*0.6*TC; build_f1((0,cy,ZTOP),(0,math.pi,0),ry(cy)); tun_lights(0,cy,3.4,2600)
    arrow((0,cy,ZTOP-.6),(0,0,-1),1.0,.06,arrD)
    for sx in (-1,1):
        for dy in (-.8,.8): arrow((sx*.5,cy+dy,ZTOP-.65),(0,0,1),.75,.045,arrU)
    arrow((0,cy-.8,ZTOP-.05),(0,0,1),0.001+.9*seg(t0_,t0_+1.5),.1,arrU)
    setcam((3.9,cy-5.0,1.2),(3.6,cy-3.2,1.6),(0,cy,ZTOP-.6),(0,cy,ZTOP-.6),22,6.0)
if SID==12:                                   # never slow down (seen from behind)
    cy=150+V*1.3*TC; build_f1((0,cy,ZTOP),(0,math.pi,0),ry(cy)); tun_lights(0,cy,3.4,2600)
    setcam((.5,cy-8.5,1.9),(-.4,cy-6.2,2.6),(0,cy+2,ZTOP-.6),(0,cy+2,ZTOP-.6),30,5.6)
if SID==13:                                   # the slow sedan below
    cy=60+V*0.35*TC; build_sedan((-1.2,cy,0),(0,0,0),ry(cy)*1.0); tun_lights(-1.2,cy+4,5.0,2600)
    build_f1((0,cy+16+V*1.4*TC,ZTOP),(0,math.pi,0),ry(cy)*3)
    setcam((.4,cy-6.0,1.5),(.9,cy-4.8,1.4),(-1.0,cy+8,3.0),(-.6,cy+9,3.3),28,5.6)
# ------------------------------------------------------------ render
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.denoiser="OPENIMAGEDENOISE"; S.cycles.denoising_prefilter="ACCURATE"
S.cycles.max_bounces=7; S.cycles.transparent_max_bounces=10; S.cycles.transmission_bounces=8; S.cycles.glossy_bounces=5; S.cycles.diffuse_bounces=3
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=(-0.05 if TUN else -0.35)
S.render.filepath=OUT
if not os.environ.get("NORENDER"): bpy.ops.render.render(write_still=True)
