# Stop-at-the-right-frame: toast. Units = cm. Run: python3 sfscene.py OUT.png FRAME [RES%] [SAMPLES]
import bpy, bmesh, math, sys, random, os
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT=sys.argv[1]; FR=int(sys.argv[2]); RES=int(sys.argv[3]) if len(sys.argv)>3 else 50; SMP=int(sys.argv[4]) if len(sys.argv)>4 else 32
N=92; NF=150
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=SMP; sc.cycles.use_denoising=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=RES
sc.render.fps=30; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True
W.node_tree.nodes['Background'].inputs[0].default_value=(0.02,0.06,0.04,1); W.node_tree.nodes['Background'].inputs[1].default_value=0.6
WORLD_STR=0.15
def N_(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items(): n.inputs[k].default_value=v
    return n
def L(nt,a,b): nt.links.new(a,b)
def mat(name,col,rough=0.5,metal=0.0,coat=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    return m
def light(kind,loc,energy,col,size=10,rot=(0,0,0)):
    d=bpy.data.lights.new('l',kind); d.energy=energy; d.color=col
    if kind=='AREA': d.size=size
    o=bpy.data.objects.new('l',d); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o); return o
def aim(o,t):
    d=Vector(t)-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
# ---------- stage (our giant table + pine backdrop)
from common.stage import build_stage, TOP
def put(o): return o
build_stage(W,sc,mat,put,lambda *a,**k: None)   # lights are ours below
STAGE_OBJS=set(bpy.data.objects)
for o in list(bpy.data.objects):
    if o.type in ('MESH','CURVE') and o.location.z>-1 and max(o.dimensions)<25 and abs(o.location.x)<31: bpy.data.objects.remove(o)
for o in list(bpy.data.objects):   # remove scale props from stage near our set (pencil/coin/eraser/pins)
    if o.type=='MESH' and o.data.materials and o.data.materials[0].name.split('.')[0] in ('pen','wd','coin','eras','pp','nail','crack','stain','stain2'):
        if o.location.z>-0.5 and abs(o.location.x)<30 and abs(o.location.y)<20: bpy.data.objects.remove(o)
for m in bpy.data.materials:
    if m.name.startswith('dome'):
        for n in m.node_tree.nodes:
            if n.type=='EMISSION': n.inputs[1].default_value=0.22
for o in bpy.data.objects:
    if o.type=='MESH' and o.location.z<-17 and max(o.dimensions)>500: o.visible_camera=False
for o in bpy.data.objects:
    if o.type=='MESH' and o.location.z<-1.0 and max(o.dimensions)<200: o.visible_camera=False
# ---------- materials
def steel():
    m=bpy.data.materials.new('steel'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=N_(nt,'ShaderNodeTexCoord'); mp=N_(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(0.02,1,1); L(nt,tc.outputs['Object'],mp.inputs['Vector'])
    nz=N_(nt,'ShaderNodeTexNoise',Scale=900.0,Detail=6.0); L(nt,mp.outputs['Vector'],nz.inputs['Vector'])
    sv=N_(nt,'ShaderNodeTexVoronoi',Scale=0.9,Randomness=1.0); L(nt,tc.outputs['Object'],sv.inputs['Vector'])
    smg=nt.nodes.new('ShaderNodeMapRange'); smg.inputs['From Min'].default_value=0.0; smg.inputs['From Max'].default_value=0.35; smg.inputs['To Min'].default_value=0.62; smg.inputs['To Max'].default_value=0.0; L(nt,sv.outputs['Distance'],smg.inputs['Value'])
    sm=N_(nt,'ShaderNodeTexNoise',Scale=0.4,Detail=8.0); L(nt,tc.outputs['Object'],sm.inputs['Vector'])
    rr=nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=0.38; rr.inputs['To Max'].default_value=0.55; L(nt,sm.outputs['Fac'],rr.inputs['Value'])
    ad=nt.nodes.new('ShaderNodeMath'); ad.operation='ADD'; L(nt,rr.outputs['Result'],ad.inputs[0]); fm=nt.nodes.new('ShaderNodeMath'); fm.operation='MULTIPLY'; fm.inputs[1].default_value=0.35; L(nt,smg.outputs['Result'],fm.inputs[0]); L(nt,fm.outputs[0],ad.inputs[1]); L(nt,ad.outputs[0],b.inputs['Roughness'])
    bm=N_(nt,'ShaderNodeBump',Strength=0.5,Distance=0.003); L(nt,nz.outputs['Fac'],bm.inputs['Height']); L(nt,bm.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Base Color'].default_value=(0.62,0.62,0.6,1); b.inputs['Metallic'].default_value=0.85
    b.inputs['Anisotropic'].default_value=0.6
    return m
def ceramic():
    m=bpy.data.materials.new('ceramic'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(0.86,0.83,0.77,1); b.inputs['Roughness'].default_value=0.42; b.inputs['Coat Weight'].default_value=0.25; b.inputs['Coat Roughness'].default_value=0.35
    tc=N_(nt,'ShaderNodeTexCoord'); nz=N_(nt,'ShaderNodeTexNoise',Scale=6.0,Detail=10.0); L(nt,tc.outputs['Object'],nz.inputs['Vector'])
    bm=N_(nt,'ShaderNodeBump',Strength=0.08,Distance=0.01); L(nt,nz.outputs['Fac'],bm.inputs['Height']); L(nt,bm.outputs['Normal'],b.inputs['Normal'])
    return m
def bread():
    m=bpy.data.materials.new('bread'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=N_(nt,'ShaderNodeTexCoord'); at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='crust'
    # crumb: fine high-detail noise thresholded into irregular small holes
    c1=N_(nt,'ShaderNodeTexNoise',Scale=3.2,Detail=15.0,Roughness=0.72,Distortion=0.6); L(nt,tc.outputs['Object'],c1.inputs['Vector'])
    holes=nt.nodes.new('ShaderNodeMapRange'); holes.inputs['From Min'].default_value=0.36; holes.inputs['From Max'].default_value=0.46; L(nt,c1.outputs['Fac'],holes.inputs['Value'])
    # broad browning: golden centre to pale patches
    br=N_(nt,'ShaderNodeTexNoise',Scale=0.18,Detail=4.0); L(nt,tc.outputs['Object'],br.inputs['Vector'])
    rmp=nt.nodes.new('ShaderNodeValToRGB'); e=rmp.color_ramp.elements
    e[0].position=0.3; e[0].color=(0.42,0.17,0.04,1); e[1].position=0.72; e[1].color=(0.72,0.42,0.14,1)
    L(nt,br.outputs['Fac'],rmp.inputs[0])
    # edge toasting gradient from crust attribute
    eg=nt.nodes.new('ShaderNodeMix'); eg.data_type='RGBA'; eg.inputs[7].default_value=(0.3,0.12,0.03,1)
    egf=nt.nodes.new('ShaderNodeMath'); egf.operation='POWER'; egf.inputs[1].default_value=0.6; L(nt,at.outputs['Fac'],egf.inputs[0])
    L(nt,egf.outputs[0],eg.inputs[0]); L(nt,rmp.outputs['Color'],eg.inputs[6])
    cr=nt.nodes.new('ShaderNodeMix'); cr.data_type='RGBA'; cr.inputs[7].default_value=(0.13,0.045,0.015,1)
    crf=nt.nodes.new('ShaderNodeMapRange'); crf.inputs['From Min'].default_value=0.8; crf.inputs['From Max'].default_value=1.0; L(nt,at.outputs['Fac'],crf.inputs['Value'])
    L(nt,crf.outputs['Result'],cr.inputs[0]); L(nt,eg.outputs[2],cr.inputs[6])
    hd=nt.nodes.new('ShaderNodeMix'); hd.data_type='RGBA'; hd.blend_type='MULTIPLY'
    hc=nt.nodes.new('ShaderNodeValToRGB'); hc.color_ramp.elements[0].color=(0.32,0.17,0.07,1); hc.color_ramp.elements[1].color=(1,1,1,1)
    L(nt,holes.outputs['Result'],hc.inputs[0]); hd.inputs[0].default_value=1.0; L(nt,cr.outputs[2],hd.inputs[6]); L(nt,hc.outputs['Color'],hd.inputs[7])
    L(nt,hd.outputs[2],b.inputs['Base Color'])
    bm=N_(nt,'ShaderNodeBump',Strength=0.8,Distance=0.12); L(nt,holes.outputs['Result'],bm.inputs['Height']); L(nt,bm.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=0.9; b.inputs['Subsurface Weight'].default_value=0.04
    return m
# ---------- toast profile (cm) and objects
def _catmull(P,n):
    out=[]; m=len(P)
    for i in range(m):
        p0,p1,p2,p3=P[(i-1)%m],P[i],P[(i+1)%m],P[(i+2)%m]
        for j in range(n):
            t=j/n; t2=t*t; t3=t2*t
            out.append(tuple(0.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in range(2)))
    return out
def toast_profile():
    half=[(0,-5.6),(4.3,-5.6),(5.0,-5.0),(5.15,-3.0),(5.05,1.6),(5.5,2.5),(6.2,3.3),(6.25,4.5),(5.3,5.6),(3.1,6.25)]
    full=half+[(0,6.45)]+[(-x,y) for x,y in reversed(half[1:])]
    return _catmull(full,5)
TP=toast_profile()
def _edge(co):
    return min((co.x-x)**2+(co.y-y)**2 for x,y in TP)<0.05
def toast_obj(name):
    cx=sum(x for x,y in TP)/len(TP); cy=sum(y for x,y in TP)/len(TP)
    rings=[1.0,0.96,0.9,0.8,0.68,0.54,0.38,0.2]
    bm=bmesh.new(); n=len(TP); layers=[]
    for z in (0.0,1.6):  # thickness 1.6 (centre 0.8)
        R=[[bm.verts.new((cx+(x-cx)*r,cy+(y-cy)*r,z)) for x,y in TP] for r in rings]
        layers.append(R)
        for ra,rb in zip(R,R[1:]):
            for i in range(n):
                f=bm.faces.new((ra[i],ra[(i+1)%n],rb[(i+1)%n],rb[i]) if z>0 else (rb[i],rb[(i+1)%n],ra[(i+1)%n],ra[i]))
        c=bm.verts.new((cx,cy,z)); last=R[-1]
        for i in range(n): bm.faces.new((last[i],last[(i+1)%n],c) if z>0 else (c,last[(i+1)%n],last[i]))
    A,B=layers[0][0],layers[1][0]
    for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me)
    crust=[]
    for z in (0,1):
        for ri,r in enumerate(rings):
            crust+= [ {0:1.0,1:1.0,2:0.6,3:0.35,4:0.15,5:0.05}.get(ri,0.0) ]*n
        crust.append(0.0)
    bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    sd=o.modifiers.new('ss','SUBSURF'); sd.levels=1; sd.render_levels=2
    tx=bpy.data.textures.new('tn','CLOUDS'); tx.noise_scale=1.4
    dp=o.modifiers.new('dp','DISPLACE'); dp.texture=tx; dp.strength=0.22; dp.mid_level=0.5
    at=me.attributes.new('crust','FLOAT','POINT')
    for i,v in enumerate(crust): at.data[i].value=v
    o.data.materials.append(bread()); return o
def outline_obj(name,s=1.03,w=0.1):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(TP)-1)
    for i,(x,y) in enumerate(TP): sp.points[i].co=(x*s,y*s,0.65,1)
    sp.use_cyclic_u=True; cu.bevel_depth=w; cu.bevel_resolution=3
    o=bpy.data.objects.new(name,cu); sc.collection.objects.link(o)
    m=bpy.data.materials.new('outline'); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=1.4; out=nt.nodes.new('ShaderNodeOutputMaterial'); L(nt,em.outputs[0],out.inputs[0])
    o.data.materials.append(m); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    return o,em
# ---------- toaster (two-slot, brushed steel, black base)
def rbox(name,size,loc,bw,m,seg=6):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name; o.scale=(size[0]/2,size[1]/2,size[2]/2); bpy.ops.object.transform_apply(scale=True)
    md=o.modifiers.new('b','BEVEL'); md.width=bw; md.segments=seg; md.limit_method='NONE'
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
TX,TY=-9.0,20.0   # toaster centre on table
ST=steel(); BLK=mat('blk',(0.025,0.025,0.027),0.55); 
body=rbox('toaster',(17,28,18),(TX,TY,10.4),3.2,ST,8)
base=rbox('tbase',(18.2,29.2,1.6),(TX,TY,0.8),0.7,BLK)
for dx in (-3.4,3.4):   # slots cut into the body, orange glow deep inside
    bpy.ops.mesh.primitive_cube_add(location=(TX+dx,TY,19.0)); ct=bpy.context.object; ct.scale=(1.3,11.2,2.5); ct.hide_render=True; ct.display_type='WIRE'
    bo=body.modifiers.new('cut','BOOLEAN'); bo.object=ct; bo.operation='DIFFERENCE'
    body.modifiers.move(len(body.modifiers)-1,0)
    rbox('slotfloor',(2.5,22.2,0.3),(TX+dx,TY,16.6),0.05,mat('slotin',(0.02,0.015,0.012),0.9))
    for sy in (-1,1):
        g=rbox('coil',(0.25,21,3.0),(TX+dx+sy*1.05,TY,17.4),0.05,mat('gl',(0,0,0),1))
        gb=g.data.materials[0].node_tree.nodes['Principled BSDF']; gb.inputs['Emission Color'].default_value=(1.0,0.3,0.05,1); gb.inputs['Emission Strength'].default_value=4
lev=rbox('lever',(5.5,2.2,1.6),(TX,TY-14.9,13.5),0.5,BLK)
bpy.ops.mesh.primitive_cylinder_add(radius=1.5,depth=1.4,location=(TX+4.5,TY-14.4,6.5),rotation=(math.pi/2,0,0),vertices=48); kb=bpy.context.object; kb.data.materials.append(BLK)
rbox('trayslot',(10,0.4,0.6),(TX,TY-14.0,2.6),0.15,BLK)
FY=TY-14.0   # front face y
DK=mat('groove',(0.015,0.015,0.017),0.7)
rbox('levgroove',(1.3,0.6,11.0),(TX,FY-0.05,11.5),0.25,DK)               # vertical slot the lever rides in
rbox('seam',(17.25,28.25,0.14),(TX,TY,5.2),2.9,DK,6)                     # panel seam around the body
CH=mat('chrome',(0.9,0.9,0.9),0.12,metal=1.0)
bpy.ops.mesh.primitive_torus_add(major_radius=1.75,minor_radius=0.22,location=(TX+4.5,FY-0.15,6.5),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(CH)
rbox('ind',(0.25,0.2,1.0),(TX+4.5,FY-1.62,7.3),0.05,mat('ind',(0.9,0.9,0.88),0.4))
LED=mat('led',(0,0,0),0.5); lb=LED.node_tree.nodes['Principled BSDF']; lb.inputs['Emission Color'].default_value=(1.0,0.55,0.1,1); lb.inputs['Emission Strength'].default_value=5
for k,z in enumerate((12.2,10.4,8.6)):   # cancel / defrost / bagel buttons
    rbox('btn',(1.9,0.6,1.2),(TX-4.6,FY-0.25,z),0.25,BLK,3)
    rbox('ledd',(0.35,0.2,0.35),(TX-3.2,FY-0.25,z),0.1,LED if k==0 else mat('ledoff',(0.08,0.05,0.03),0.5),2)
rbox('badge',(5.0,0.15,1.0),(TX,FY-0.08,3.9),0.2,mat('badge',(0.12,0.12,0.13),0.35,metal=0.6))
for sx in (-1,1):
    for sy in (-1,1): rbox('foot',(1.6,1.6,0.6),(TX+sx*7.5,TY+sy*12.5,0.3),0.3,BLK,3)
base.location.z=1.1
# cord removed: from this camera it reads as a floating stick
# ---------- plate
def plate(loc):
    prof=[(0,0.0),(7.5,0.0),(8.2,0.25),(8.6,0.6),(11.5,1.4),(12.4,1.9),(12.5,2.05),(12.2,2.05),(11.3,1.6),(8.4,0.95),(7.9,0.7),(0,0.7)]
    bm=bmesh.new(); prev=None
    vs=[bm.verts.new((r,0,z)) for r,z in prof]
    for a,b_ in zip(vs,vs[1:]): bm.edges.new((a,b_))
    bmesh.ops.spin(bm,geom=bm.verts[:]+bm.edges[:],cent=(0,0,0),axis=(0,0,1),angle=2*math.pi,steps=96,use_duplicate=False)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.001)
    me=bpy.data.meshes.new('plate'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('plate',me); sc.collection.objects.link(o); o.location=loc
    for p in me.polygons: p.use_smooth=True
    o.modifiers.new('ss','SUBSURF').levels=2
    o.data.materials.append(ceramic()); return o
PX,PY=12.5,14.0
plate((PX,PY,0))
# crumbs on plate + table near toaster
cm=mat('crumb',(0.45,0.22,0.08),0.9); random.seed(5)
for i in range(26):
    cx,cy=(TX+random.uniform(-10,12),TY-15+random.uniform(-4,2)) if i<12 else (PX+random.uniform(-7,7),PY+random.uniform(-7,7))
    cz=0.12 if i<12 else 0.85
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=random.uniform(0.08,0.22),location=(cx,cy,cz)); c=bpy.context.object; c.scale=(1,random.uniform(0.6,1.3),0.6); c.data.materials.append(cm)
# butter knife + small butter dish for story/scale

# ---------- flight path: slot -> target (on rising leg) -> apex -> plate
import mathutils
P0=Vector((TX+3.4,TY,17.0)); LAND=Vector((PX,PY,1.6))
L0,LA,LH,LF=20,60,66,110   # flick, apex, hang end, landing
ZA=108.0
GRAV=(ZA-LAND.z)/float((LF-LH)**2)
def ease_launch(f):
    if f<=L0:   # toast peeks and creeps, small fake hop at 9-14
        k=max(0.0,f/L0); z=P0.z+3.0*k**1.5
        if 9<=f<=14: z+=2.0*math.sin(math.pi*(f-9)/5.0)
        return Vector((P0.x,P0.y,z)), None
    z0=P0.z+3.0
    x0,xl=P0.x,LAND.x
    if f<=LA:   # flick: very fast up, decelerating (ballistic)
        k=(f-L0)/(LA-L0); z=z0+(ZA-z0)*(1-(1-k)**2)
        x=x0+(xl-x0)*0.45*k
    elif f<=LH:  # brief hang at the top
        z=ZA-0.6*((f-LA)/(LH-LA))**2; x=x0+(xl-x0)*(0.45+0.05*(f-LA)/(LH-LA))
    else:        # sudden accelerating drop to the plate
        k=min(1.0,(f-LH)/(LF-LH)); z=ZA-0.6-(ZA-0.6-LAND.z)*k*k
        x=x0+(xl-x0)*(0.5+0.5*k)
    y=P0.y+(LAND.y-P0.y)*_smooth((f-L0)/(LF-L0))
    return Vector((x,y,z)), None
def toast_pose(f):
    p,_=ease_launch(f)
    if f<=L0: ang=0.0
    else: ang=math.radians(2.2*360)*_smooth((f-L0)/(LF-L0)) + math.radians(30)*math.sin((f-L0)/12.0)
    return p, ang
def _smooth(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
TO=toast_obj('toast')
FLAT=Matrix.Identity(4)
def toast_matrix(f):
    p,ang=toast_pose(f)
    base=Euler((math.radians(90),0,0)).to_matrix().to_4x4()      # profile XY -> XZ (faces camera), thickness along Y
    w=_smooth((f-L0)/5.0)                                           # 0 in the slot, 1 from frame 45 (before N=46)
    yaw=math.radians(90)*(1-w)                                      # in the slot the slice is turned to fit the slot
    tilt=math.radians(-28)*w
    R=Matrix.Rotation(ang*w,4,'Y')@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(tilt,4,'X')@base
    if f>=LF-8:   # blend into lying flat on the plate, then a small bounce
        q=R.to_quaternion().slerp(FLAT.to_quaternion(),_smooth((f-(LF-8))/8.0)); R=q.to_matrix().to_4x4()
    if f>=LF:
        k=f-LF; p=Vector((LAND.x,LAND.y,LAND.z+max(0.0,1.3*math.sin(min(k,9)/9*math.pi))*(1 if k<9 else 0)))
    return Matrix.Translation(p)@R@Matrix.Translation((0,0,-0.8))
TO.rotation_mode='QUATERNION'
def place_toast(f): TO.matrix_world=toast_matrix(f)
for ff in (FR-1,FR+1,FR):
    place_toast(ff); TO.keyframe_insert('location',frame=ff); TO.keyframe_insert('rotation_quaternion',frame=ff)
sc.frame_set(FR); place_toast(FR)
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=0.12
# outline = toast pose at N (exact match by construction)
OL,OEM=outline_obj('outline')
pN,aN=toast_pose(N)
OL.matrix_world=toast_matrix(N)
OL.hide_render=True
if FR==N: OEM.inputs[0].default_value=(0.02,1.0,0.12,1); OEM.inputs[1].default_value=1.4
else: OEM.inputs[0].default_value=(1,1,1,1)
# ---------- camera: slow push-in + slight arc (outline is a 3D object, so it stays matched)
cd=bpy.data.cameras.new('c'); cd.lens=56; cd.dof.use_dof=True; cd.dof.aperture_fstop=1.4; cd.sensor_width=36
cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam
t=FR/NF
fz=20.0
for ff in range(0,FR+1):
    tz=max(20.0,ease_launch(ff)[0].z-6.0); fz+= (tz-fz)*0.16
cam.location=Vector((-12+8*t, -98+8*t+0.0*fz, 46+fz*1.0))
tgt=Vector((1.5,15.0,fz)); aim(cam,tgt)
cd.dof.focus_distance=(cam.location-ease_launch(FR)[0]).length
if os.environ.get('CLOSE'):
    cam.location=pN+Vector((0,-30,4)); aim(cam,pN); cd.dof.focus_distance=30
# ---------- lights: one warm key from left (window), soft cool fill right, warm rim behind
light('AREA',(-80,-20,55),230000,(1.0,0.86,0.7),size=34,rot=(0,0,0)); aim(bpy.data.objects[-1],(0,0,15))
light('AREA',(-90,-40,110),260000,(1.0,0.86,0.7),size=40); aim(bpy.data.objects[-1],(0,10,70))
light('AREA',(-60,-70,175),380000,(1.0,0.88,0.74),size=50); aim(bpy.data.objects[-1],(5,13,100))
light('AREA',(50,40,150),90000,(1.0,0.8,0.6),size=16); aim(bpy.data.objects[-1],(5,13,100))
_tp=ease_launch(FR)[0]
light('AREA',tuple(cam.location+Vector((-25,0,25))),70000,(1.0,0.9,0.8),size=40); aim(bpy.data.objects[-1],tuple(_tp))
light('AREA',(60,-50,30),3500,(0.75,0.88,1.0),size=50); aim(bpy.data.objects[-1],(0,0,15))
light('AREA',(10,60,60),22000,(1.0,0.7,0.45),size=30); aim(bpy.data.objects[-1],(0,0,20))
light('AREA',(45,55,95),60000,(1.0,0.82,0.6),size=14); aim(bpy.data.objects[-1],(5,13,70))
W.node_tree.nodes['Background'].inputs[1].default_value=WORLD_STR
sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'
if os.environ.get('NOCORD'):
    for o in bpy.data.objects:
        if o.name.startswith('cord'): o.hide_render=True
if os.environ.get('LIST2'):
    for o in bpy.data.objects:
        if o.type in ('MESH','CURVE') and o.visible_camera and o.location.z<0: print('VIS',o.name,tuple(round(v,1) for v in o.location),tuple(round(v,1) for v in o.dimensions))
if os.environ.get('LIST'):
    import mathutils
    for o in bpy.data.objects:
        if o.type in ('MESH','CURVE') and 5<o.location.x-TX<14 and o.location.z>8: print('OBJ',o.name,tuple(round(v,1) for v in o.location),tuple(round(v,1) for v in o.dimensions))
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view
import json
pts=[]
mw=OL.matrix_world
for x,y in TP:
    v=mw@Vector((x*1.03,y*1.03,0.8)); c=world_to_camera_view(sc,cam,v); pts.append((c.x*1080,(1-c.y)*1920))
json.dump({'pts':pts,'green':FR==N},open(OUT+'.json','w'))
bpy.ops.render.render(write_still=True)
print('OK',FR)
