import os, sys, math, random
import bpy, bmesh
from mathutils import Vector, Euler
SCN=int(os.environ.get("SCN","5")); RES=int(os.environ.get("RES","40")); SMP=int(os.environ.get("SMP","24"))
OUT=os.environ.get("OUT",f"s{SCN:02d}.png")
CT=float(os.environ.get("CT","0")); KEYX=float(os.environ.get("KEYX","0")); DOOR=float(os.environ.get("DOOR","55"))
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def sm(t): t=min(1.0,max(0.0,t)); return t*t*(3-2*t)
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='AgX'
try: S.view_settings.look='AgX - Medium High Contrast'
except Exception: pass
# ---------- helpers
def mat(n,c,r=0.5,m=0.0,em=0.0,emc=None,coat=0.0,spec=0.5):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Specular IOR Level"].default_value=spec
    if em>0:
        b.inputs["Emission Color"].default_value=(*(emc or c),1); b.inputs["Emission Strength"].default_value=em
    return x
def gmat(n,c,st,alpha=1.0):
    x=bpy.data.materials.new(n); x.use_nodes=True; t=x.node_tree
    for nd in list(t.nodes): t.nodes.remove(nd)
    em=t.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value=(*c,1); em.inputs["Strength"].default_value=st
    tr=t.nodes.new("ShaderNodeBsdfTransparent"); mx=t.nodes.new("ShaderNodeMixShader"); mx.inputs["Fac"].default_value=alpha
    o=t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs["Surface"]); return x
def noise_bump(x,scale,st,dist=0.002,kind="noise"):
    t=x.node_tree; b=t.nodes["Principled BSDF"]; tc=t.nodes.new("ShaderNodeTexCoord")
    if kind in("wood","woodz"):
        w=t.nodes.new("ShaderNodeTexWave"); w.wave_type='BANDS'; w.bands_direction=('Z' if kind=='woodz' else 'X'); w.inputs["Scale"].default_value=scale; w.inputs["Distortion"].default_value=6; w.inputs["Detail"].default_value=4
        t.links.new(tc.outputs["Object"],w.inputs["Vector"]); h=w.outputs["Fac"]
    else:
        n=t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=8
        t.links.new(tc.outputs["Object"],n.inputs["Vector"]); h=n.outputs["Fac"]
    bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=st; bp.inputs["Distance"].default_value=dist
    t.links.new(h,bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"]); return h
def link(o): 
    S.collection.objects.link(o); return o
def box(n,c,sz,m,bev=0.0,seg=3,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=c,rotation=rot); o=bpy.context.object; o.name=n; o.scale=(sz[0]/2,sz[1]/2,sz[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bev>0:
        b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=seg; b.limit_method='NONE'
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
def cyl(n,p0,p1,r,m,v=40,cap=True):
    p0=Vector(p0); p1=Vector(p1); d=p1-p0; L=d.length
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=L,location=(p0+p1)/2); o=bpy.context.object; o.name=n
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
def sph(n,c,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=48,ring_count=24); o=bpy.context.object; o.name=n; o.scale=sc
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
def bool_diff(o,cutters):
    for c in cutters:
        m=o.modifiers.new("bd","BOOLEAN"); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(c,do_unlink=True)
    for p in o.data.polygons: p.use_smooth=True
    return o
def helix(n,x,y,z0,z1,r,turns,wire,m):
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=wire; cu.bevel_resolution=3; cu.resolution_u=2
    sp=cu.splines.new('POLY'); N=int(turns*14)+1; sp.points.add(N-1)
    for i,p in enumerate(sp.points):
        t=i/(N-1); a=t*turns*2*math.pi
        p.co=(x+r*math.cos(a), y+r*math.sin(a), z0+(z1-z0)*t, 1)
    o=bpy.data.objects.new(n,cu); link(o); cu.materials.append(m); return o
def text(n,s,loc,size,m,ext=0.01,rot=(math.pi/2,0,0)):
    cu=bpy.data.curves.new(n,'FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.bevel_depth=ext*0.25; cu.align_x='CENTER'; cu.align_y='CENTER'
    o=bpy.data.objects.new(n,cu); link(o); o.location=loc; o.rotation_euler=rot; cu.materials.append(m); return o
def area(n,loc,tgt,energy,size,col):
    l=bpy.data.lights.new(n,'AREA'); l.energy=energy; l.size=size; l.color=col; o=bpy.data.objects.new(n,l); link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def spot(n,loc,tgt,energy,deg,col,rad=0.01):
    l=bpy.data.lights.new(n,'SPOT'); l.energy=energy; l.spot_size=math.radians(deg); l.spot_blend=0.5; l.color=col; l.shadow_soft_size=rad
    o=bpy.data.objects.new(n,l); link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,tgt,lens=50,fstop=4.0,focus=None):
    c=bpy.data.cameras.new("cam"); c.lens=lens; c.sensor_width=36; o=bpy.data.objects.new("cam",c); link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    c.clip_start=0.002; c.clip_end=50
    c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
    return o
# ================= FLICKER VIDEO =================
S.render.resolution_x=1080; S.render.resolution_y=1920
S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True; wb=S.world.node_tree.nodes["Background"]
wb.inputs["Color"].default_value=(0.004,0.010,0.03,1); wb.inputs["Strength"].default_value=1.0
SK=mat("skin",(0.80,0.55,0.42),0.55,spec=0.4); SK2=mat("skin2",(0.62,0.40,0.30),0.6)
BODY=mat("pbody",(0.015,0.017,0.025),0.25,m=0.9,coat=0.4); FRAME=mat("pframe",(0.10,0.11,0.14),0.3,m=1.0)
GLS=mat("glass",(1,1,1),0.0,spec=1.0)
def emi(n,c,st): return gmat(n,c,st,1.0)
def bg_floor(col=(0.01,0.02,0.05),y=0.0,sz=3.0,r=0.35):
    return box("floor",(0,y,-0.080),(sz,sz,0.01),mat("fl",col,r,m=0.0,coat=0.3),0.002)
def screen_mat(bright, hue=(0.10,0.35,0.95), bands=0.0, scroll=0.0):
    x=bpy.data.materials.new("scr"); x.use_nodes=True; t=x.node_tree
    for nd in list(t.nodes): t.nodes.remove(nd)
    tc=t.nodes.new("ShaderNodeTexCoord"); sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0])
    gr=t.nodes.new("ShaderNodeValToRGB"); gr.color_ramp.elements[0].color=(hue[0]*0.2,hue[1]*0.2,hue[2]*0.6,1); gr.color_ramp.elements[1].color=(hue[0],hue[1],hue[2],1)
    mp=t.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value=-0.08; mp.inputs[2].default_value=0.08; t.links.new(sp.outputs[2],mp.inputs[0]); t.links.new(mp.outputs[0],gr.inputs["Fac"])
    col=gr.outputs["Color"]
    if bands>0:
        w=t.nodes.new("ShaderNodeTexWave"); w.wave_type='BANDS'; w.bands_direction='Z'; w.inputs["Scale"].default_value=60; w.inputs["Distortion"].default_value=0.0
        w.inputs["Phase Offset"].default_value=scroll
        t.links.new(tc.outputs["Object"],w.inputs["Vector"])
        cr=t.nodes.new("ShaderNodeMapRange"); cr.inputs[1].default_value=0.55; cr.inputs[2].default_value=0.60; cr.inputs[3].default_value=1.0; cr.inputs[4].default_value=1.0-bands
        t.links.new(w.outputs["Fac"],cr.inputs[0])
        mu=t.nodes.new("ShaderNodeMix"); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs["Factor"].default_value=1.0
        t.links.new(col,mu.inputs["A"]); t.links.new(cr.outputs[0],mu.inputs["B"]) if False else None
        # grayscale multiplier via RGB from float
        cm=t.nodes.new("ShaderNodeCombineColor"); [t.links.new(cr.outputs[0],cm.inputs[i]) for i in range(3)]
        t.links.new(cm.outputs[0],mu.inputs["B"]); col=mu.outputs[2]
    em=t.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value=bright*0.42; t.links.new(col,em.inputs["Color"])
    o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(em.outputs[0],o.inputs["Surface"]); return x
def phone(loc,rot=(0,0,0),bright=2.0,bands=0.0,scroll=0.0,hue=(0.10,0.35,0.95),ui=True,knob=None):
    pb=bpy.data.objects.new("ph",None); link(pb); pb.location=loc; pb.rotation_euler=rot
    parts=[]
    parts.append(box("body",(0,0,0),(0.075,0.0082,0.156),BODY,0.0045,4))
    scr=box("screen",(0,-0.0042,0),(0.069,0.0006,0.150),screen_mat(bright,hue,bands,scroll),0.0)
    parts.append(scr)
    parts.append(box("cam",(0,0.0058,0.060),(0.026,0.003,0.026),FRAME,0.004,3))
    for i,(dx,dz) in enumerate([(-0.006,0.066),(0.006,0.066),(-0.006,0.054),(0.006,0.054)]):
        parts.append(cyl("lens%d"%i,(dx,0.0075,dz),(dx,0.0092,dz),0.0048,mat("lens%d"%i,(0.02,0.03,0.08),0.1,m=0.5,coat=1.0),24))
    parts.append(box("btn",(0.0385,0,0.03),(0.0014,0.003,0.022),FRAME,0.0006,2))
    parts.append(box("notch",(0,-0.0049,0.070),(0.014,0.0006,0.0036),mat("nt",(0.0,0.0,0.0),0.2),0.0015,2))
    if ui:
        for k,(z,w) in enumerate([(0.038,0.058),(0.014,0.058),(-0.010,0.058)]):
            parts.append(box("card%d"%k,(0,-0.0047,z),(w,0.0004,0.020),emi("cd%d"%k,(0.35,0.5,0.9),bright*0.25),0.003,2))
    if knob is not None:
        parts.append(box("track",(0,-0.0047,-0.050),(0.052,0.0004,0.004),emi("trk",(0.2,0.3,0.5),1.5),0.002,2))
        kx=-0.026+0.052*knob
        parts.append(sph("knob",(kx,-0.0052,-0.050),0.0042,emi("knb",(1,1,1),6),(1,0.4,1)))
        parts.append(box("fill",(-0.026+0.026*knob,-0.0049,-0.050),(0.052*knob,0.0004,0.004),emi("fil",(0.3,0.6,1.0),4),0.002,2))
    for p in parts: p.parent=pb
    return pb
def finger(tip,dirv=(0,-1,0.35),L=0.06,r=0.0075):
    d=Vector(dirv).normalized(); base=Vector(tip)-d*L
    f=cyl("fing",base,tip,r,SK,32); s=sph("ftip",tip,r,SK); n=sph("nail",Vector(tip)-d*0.0015+Vector((0,0.0035,0.0035)),r*0.8,mat("nail",(0.9,0.7,0.65),0.3),(1,0.6,0.9))
    hand=sph("palm",base-d*0.03,0.026,SK,(1.2,1,0.9)); return f
def eye(loc,look=(0,0,0),open_=1.0):
    ey=bpy.data.objects.new("eye",None); link(ey); ey.location=loc
    P=[]
    P.append(sph("sclera",(0,0,0),0.0125,mat("scl",(0.92,0.86,0.84),0.35,spec=0.6)))
    ir=cyl("iris",(0,-0.0113,0),(0,-0.0121,0),0.0062,mat("iris",(0.25,0.45,0.35),0.4),48); P.append(ir)
    im=ir.data.materials[0]; t=im.node_tree; b=t.nodes["Principled BSDF"]; tc=t.nodes.new("ShaderNodeTexCoord"); nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=90; nz.inputs["Detail"].default_value=10
    rp=t.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=(0.10,0.22,0.12,1); rp.color_ramp.elements[1].color=(0.55,0.60,0.30,1); t.links.new(tc.outputs["Object"],nz.inputs["Vector"]); t.links.new(nz.outputs["Fac"],rp.inputs["Fac"]); t.links.new(rp.outputs["Color"],b.inputs["Base Color"])
    P.append(cyl("pupil",(0,-0.0121,0),(0,-0.0128,0),0.0028,mat("pup",(0,0,0),0.2),32))
    P.append(sph("cornea",(0,-0.0085,0),0.0085,GLS,(1,0.55,1)))
    for p in P: p.parent=ey
    return ey
def lids(loc,gap=0.014):
    sk=box("lidblock",(loc[0],loc[1]+0.004,loc[2]),(0.09,0.016,0.07),SK2,0.01,3)
    cut=sph("cut",(loc[0],loc[1]-0.004,loc[2]),0.0185,SK,(1.45,1.0,gap/0.0185*0.5+0.0))
    bool_diff(sk,[cut]); return sk
def pixels(nx,ny,pitch,onmask=None,z=0.0,y=0.0,seed=1):
    random.seed(seed); outs=[]
    for ch,(c,off) in enumerate([((1,0.1,0.1),-0.28),((0.1,1,0.2),0.0),((0.15,0.3,1),0.28)]):
        bm=bmesh.new()
        for i in range(nx):
            for j in range(ny):
                if onmask is not None and not onmask(i,j): continue
                cx=(i-nx/2)*pitch+off*pitch*0.8; cz=(j-ny/2)*pitch
                bmesh.ops.create_cube(bm,size=1.0,matrix=__import__("mathutils").Matrix.Translation((cx,y,cz))@__import__("mathutils").Matrix.Diagonal((pitch*0.24,pitch*0.10,pitch*0.78,1.0)))
        me=bpy.data.meshes.new("px%d"%ch); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("px%d"%ch,me); link(o); o.data.materials.append(emi("pxm%d"%ch,c,2.0)); outs.append(o)
    return outs
def housing(nx,ny,pitch,y=0.0):
    return box("matrix",(0,y+pitch*0.1,0),(nx*pitch*1.1,pitch*0.12,ny*pitch*1.1),mat("blk",(0.004,0.004,0.006),0.5),0.0)
# ---- scenes
CTT=CT
if SCN==1:
    bg_floor(); kn=0.9-0.7*sm(CTT)
    phone((0,0,0),(math.radians(-8),0,math.radians(0)),bright=0.15+3.2*kn,knob=kn)
    finger((-0.026+0.052*kn,-0.012,-0.050),(0.05,-0.55,0.75),0.07)
    area("rim",(0.25,0.35,0.25),(0,0,0),30,0.3,(0.2,0.4,1.0)); area("kick",(-0.3,-0.4,0.1),(0,0,0),6,0.3,(0.4,0.5,1.0))
    camera(lerp((0.06,-0.42,0.03),(0.03,-0.30,0.01),CTT),(0,0,0.0),lens=50,fstop=3.5)
elif SCN==2:
    bg_floor((0.03,0.03,0.07),sz=4)
    box("mattress",(0,0.0,-0.25),(1.5,0.8,0.18),mat("mat",(0.12,0.16,0.30),0.8),0.05,3)
    box("pillow",(-0.20,0.0,-0.115),(0.40,0.30,0.09),mat("pil",(0.55,0.58,0.75),0.8),0.04,3)
    sph("blanket",(0.30,0.0,-0.12),0.22,mat("bl",(0.10,0.22,0.55),0.85),(2.0,1.7,0.34))
    sph("head",(-0.20,0.0,-0.02),0.082,SK,(1,1.0,1.0)); sph("hair",(-0.20,0.022,-0.045),0.086,mat("hr",(0.04,0.03,0.025),0.7),(1,0.95,0.9))
    sph("nose",(-0.20,0.0,0.062),0.011,SK); 
    for ex in(-0.036,0.036): sph("ew%d"%int(ex*1000),(-0.20+ex,-0.032,0.050),0.012,mat("ew",(0.9,0.9,0.9),0.3),(1,1,0.6)); sph("pu%d"%int(ex*1000),(-0.20+ex,-0.032,0.0545),0.0055,mat("pu",(0.05,0.03,0.02),0.3),(1,1,0.4))
    sph("lipf",(-0.20,-0.045,0.035),0.012,mat("lp",(0.6,0.25,0.25),0.5),(1.6,0.5,0.5))
    sph("shoulder",(-0.20,0.0,-0.12),0.11,mat("tsh",(0.2,0.2,0.28),0.8),(2.4,1.2,0.5))
    phone((-0.20,0.0,0.27),(math.radians(90),0,0),bright=1.5,ui=True)
    box("hl",(-0.275,0.0,0.19),(0.02,0.03,0.12),SK,0.008,2,rot=(0,math.radians(18),0)); box("hr_",(-0.125,0.0,0.19),(0.02,0.03,0.12),SK,0.008,2,rot=(0,math.radians(-18),0))
    area("pglow",(-0.20,0.0,0.25),(-0.20,0,0.0),9,0.16,(0.3,0.55,1.0)); area("rim",(0.6,-0.5,0.4),(0,0,0),3,0.8,(0.2,0.3,0.8))
    a=math.radians(-30+60*sm(CTT)); R=0.62
    camera((-0.20+R*math.sin(a),-R*math.cos(a),0.10),(-0.20,0.0,0.09),lens=40,fstop=3.0)
elif SCN in (3,4):
    nx,ny,p=34,46,0.0016; housing(nx,ny,p)
    if SCN==3: pixels(nx,ny,p)
    else:
        ph=int(CTT*14); pixels(nx,ny,p,lambda i,j:((i*7+j*13+ph)%3!=0)==((ph%2)==0 or True),seed=ph)
    area("amb",(0,-0.2,0.1),(0,0,0),0.4,0.3,(0.3,0.4,0.9))
    z=lerp((0.0,-0.075,0.045),(0.012,-0.025,0.012),sm(CTT)) if SCN==3 else lerp((0.01,-0.06,0.03),(0.0,-0.03,0.0),CTT)
    camera(z,(0.0,0,0.0),lens=50,fstop=2.4)
elif SCN==5:
    bg_floor()
    box("panel",(0,0.03,0),(0.60,0.01,0.90),mat("pn",(0.01,0.02,0.05),0.3,coat=0.4),0.01,3)
    for k in range(-4,5): box("gh%d"%k,(0,0.022,k*0.09),(0.56,0.0008,0.0012),emi("gl",(0.1,0.25,0.5),0.8),0)
    duty=0.80-0.55*sm(CTT); P=0.18
    for k in range(3):
        x0=-0.26+k*P; on=P*duty
        box("hi%d"%k,(x0+on/2,0.018,0.16),(on,0.004,0.006),emi("wv",(0.2,0.8,1.0),9),0.001,2)
        box("lo%d"%k,(x0+on+(P-on)/2,0.018,-0.16),(P-on,0.004,0.006),emi("wv2",(0.2,0.8,1.0),9),0.001,2)
        box("up%d"%k,(x0,0.018,0),(0.006,0.004,0.32),emi("wv3",(0.2,0.8,1.0),9),0.001,2); box("dn%d"%k,(x0+on,0.018,0),(0.006,0.004,0.32),emi("wv4",(0.2,0.8,1.0),9),0.001,2)
    box("sl",(0.40,0.02,0),(0.012,0.006,0.5),emi("sl",(0.2,0.3,0.5),1.5),0.004,2); box("slk",(0.40,0.016,-0.25+0.5*(1-sm(CTT))),(0.05,0.01,0.025),emi("slk",(1,1,1),6),0.008,2)
    area("amb",(0.3,-0.6,0.5),(0,0,0),8,1.0,(0.3,0.4,0.9))
    camera(lerp((-0.15,-1.45,0.12),(0.0,-1.25,0.05),CTT),(0,0,0),lens=40,fstop=4.5)
elif SCN in (6,7):
    lids((0,0,0),0.011+0.006*sm(CTT) if SCN==7 else 0.020); eye((0,0,0))
    area("scr",(0.0,-0.18,0.0),(0,0,0),0.35,0.10,(0.4,0.6,1.0)); area("rim",(0.1,-0.08,0.10),(0,0,0),0.02,0.1,(1.0,0.8,0.7))
    if SCN==6: camera(lerp((0.0,-0.30,0.0),(0.0,-0.14,0.0),sm(CTT)),(0,0,0),lens=50,fstop=2.8)
    else: camera(lerp((0.0,-0.11,0.0),(0.0,-0.085,0.0),CTT),(0,-0.005,0),lens=50,fstop=2.8)
elif SCN==8:
    bg_floor()
    phone((-0.055,0,0),(0,0,0.03),bright=1.2,bands=0.85,scroll=CTT*3,ui=True); phone((0.055,0,0),(0,0,-0.03),bright=1.8,ui=True)
    cyl("rr",(-0.055,0.002,0.098),(-0.055,0.0035,0.098),0.011,emi("rr",(1,0.1,0.05),12),40); cyl("gr",(0.055,0.002,0.098),(0.055,0.0035,0.098),0.011,emi("gr",(0.1,1,0.2),12),40)
    area("rim",(0.0,0.3,0.3),(0,0,0),20,0.5,(0.2,0.4,1.0))
    camera(lerp((0.0,-0.55,0.02),(0.0,-0.46,0.01),CTT),(0,0,0.01),lens=45,fstop=4.0)
elif SCN==9:
    bg_floor()
    phone((0,0,0),(0,0,0),bright=2.6,bands=0.8,scroll=CTT*5)
    phone((0.11,-0.20,-0.07),(math.radians(-5),0,math.radians(-14)),bright=0.4,ui=False)
    finger((0.075,-0.20,-0.02),(-0.3,0.2,0.9),0.07)
    area("rim",(0.25,0.3,0.25),(0,0,0),25,0.4,(0.2,0.4,1.0))
    camera(lerp((0.01,-0.42,0.0),(0.0,-0.34,0.0),CTT),(0,0,0.0),lens=50,fstop=3.0)
else:
    bg_floor((0.06,0.04,0.035),r=0.5)
    box("table",(0,0,-0.082),(1.5,0.6,0.012),mat("tb",(0.32,0.17,0.08),0.45,coat=0.2),0.004,3)
    phone((0.0,-0.02,-0.055),(math.radians(-82),0,math.radians(12)),bright=1.4,ui=True)
    cyl("lb",(0.14,0.04,-0.076),(0.14,0.04,-0.05),0.035,mat("lbm",(0.5,0.35,0.2),0.3,m=0.6),40); cyl("ls",(0.14,0.04,-0.05),(0.14,0.04,0.045),0.007,mat("lsm",(0.6,0.5,0.3),0.3,m=0.9),24)
    cyl("sh",(0.14,0.04,0.02),(0.14,0.04,0.075),0.05,gmat("shd",(1.0,0.6,0.25),6),48)
    pt=bpy.data.lights.new("lamp",'POINT'); pt.energy=40*(0.3+0.7*sm(CTT)); pt.color=(1.0,0.65,0.35); pt.shadow_soft_size=0.02; o=bpy.data.objects.new("lamp",pt); link(o); o.location=(0.14,0.0,0.05)
    area("rim",(-0.3,0.3,0.2),(0,0,0),3,0.5,(0.2,0.3,0.7))
    camera(lerp((0.0,-0.58,0.05),(0.05,-0.48,0.03),CTT),(0.04,0.0,-0.02),lens=40,fstop=3.2)
S.render.filepath=OUT; S.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
