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
def skin_detail(m,sc=500,st=0.12):
    t=m.node_tree; b=t.nodes["Principled BSDF"]
    try:
        b.inputs["Subsurface Weight"].default_value=0.25; b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2); b.inputs["Subsurface Scale"].default_value=0.01
    except Exception as e: print("sss",e)
    tc=t.nodes.new("ShaderNodeTexCoord"); nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=sc; nz.inputs["Detail"].default_value=6
    bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=st; bp.inputs["Distance"].default_value=0.0005
    t.links.new(tc.outputs["Object"],nz.inputs["Vector"]); t.links.new(nz.outputs["Fac"],bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"])
skin_detail(SK); skin_detail(SK2)
BODY=mat("pbody",(0.015,0.017,0.025),0.25,m=0.9,coat=0.4); FRAME=mat("pframe",(0.10,0.11,0.14),0.3,m=1.0)
GLS=mat("glass",(1,1,1),0.0,spec=1.0)
_gb=GLS.node_tree.nodes["Principled BSDF"]; _gb.inputs["Transmission Weight"].default_value=1.0; _gb.inputs["IOR"].default_value=1.38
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
def eye(loc,sc=1.0):
    ey=bpy.data.objects.new("eye",None); link(ey); ey.location=loc; ey.scale=(sc,sc,sc)
    P=[]
    P.append(sph("sclera",(0,0,0),0.0125,mat("scl",(0.90,0.84,0.80),0.3,spec=0.6)))
    ir=cyl("iris",(0,-0.0112,0),(0,-0.0120,0),0.0058,mat("iris",(0.3,0.15,0.05),0.35),64); P.append(ir)
    t=ir.data.materials[0].node_tree; b=t.nodes["Principled BSDF"]
    tc=t.nodes.new("ShaderNodeTexCoord"); sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0])
    at=t.nodes.new("ShaderNodeMath"); at.operation='ARCTAN2'; t.links.new(sp.outputs[2],at.inputs[0]); t.links.new(sp.outputs[0],at.inputs[1])
    am=t.nodes.new("ShaderNodeMath"); am.operation='MULTIPLY'; am.inputs[1].default_value=14.0; t.links.new(at.outputs[0],am.inputs[0])
    cx=t.nodes.new("ShaderNodeCombineXYZ"); t.links.new(sp.outputs[0],cx.inputs[0]); t.links.new(sp.outputs[2],cx.inputs[2])
    ln=t.nodes.new("ShaderNodeVectorMath"); ln.operation='LENGTH'; t.links.new(cx.outputs[0],ln.inputs[0])
    rm=t.nodes.new("ShaderNodeMath"); rm.operation='MULTIPLY'; rm.inputs[1].default_value=110.0; t.links.new(ln.outputs["Value"],rm.inputs[0])
    nv=t.nodes.new("ShaderNodeCombineXYZ"); t.links.new(am.outputs[0],nv.inputs[0]); t.links.new(rm.outputs[0],nv.inputs[1])
    nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.0; nz.inputs["Detail"].default_value=5; nz.inputs["Roughness"].default_value=0.65
    t.links.new(nv.outputs[0],nz.inputs["Vector"])
    rp=t.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=(0.06,0.025,0.01,1); rp.color_ramp.elements[1].color=(0.55,0.30,0.09,1)
    t.links.new(nz.outputs["Fac"],rp.inputs["Fac"])
    lm=t.nodes.new("ShaderNodeMapRange"); lm.inputs[1].default_value=0.0042; lm.inputs[2].default_value=0.0058; t.links.new(ln.outputs["Value"],lm.inputs[0])
    mx=t.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["B"].default_value=(0.015,0.008,0.005,1)
    t.links.new(lm.outputs[0],mx.inputs["Factor"]); t.links.new(rp.outputs["Color"],mx.inputs["A"]); t.links.new(mx.outputs[2],b.inputs["Base Color"])
    P.append(cyl("pupil",(0,-0.0126,0),(0,-0.0138,0),0.0027,mat("pup",(0,0,0),1.0,spec=0.0),40))
    P.append(sph("cornea",(0,-0.0085,0),0.0085,GLS,(1,0.55,1)))
    for p in P: p.parent=ey
    return ey
def lids(loc,gap=0.014):
    sk=sph("lidskin",(loc[0],loc[1]+0.006,loc[2]),1.0,SK,(0.07,0.0225,0.055))
    cut=sph("cut",(loc[0],loc[1]-0.004,loc[2]),1.0,SK,(0.019,0.03,gap/2))
    bool_diff(sk,[cut])
    sph("brow",(loc[0],loc[1]-0.0150,loc[2]+0.036),1.0,mat("brw",(0.05,0.03,0.02),0.7),(0.03,0.0035,0.0065))
    sph("lash",(loc[0],loc[1]-0.0158,loc[2]+gap/2),1.0,mat("lsh",(0.02,0.015,0.012),0.6),(0.019,0.0016,0.0010))
    return sk
def pixels(nx,ny,pitch,onmask=None,z=0.0,y=0.0,seed=1,st=1.1):
    random.seed(seed); outs=[]
    for ch,(c,off) in enumerate([((1,0.08,0.08),-0.30),((0.1,1,0.2),0.0),((0.12,0.28,1),0.30)]):
        bm=bmesh.new()
        for i in range(nx):
            for j in range(ny):
                if onmask is not None and not onmask(i,j): continue
                cx=(i-nx/2)*pitch+off*pitch; cz=(j-ny/2)*pitch
                bmesh.ops.create_cube(bm,size=1.0,matrix=__import__("mathutils").Matrix.Translation((cx,y,cz))@__import__("mathutils").Matrix.Diagonal((pitch*0.20,pitch*0.10,pitch*0.66,1.0)))
        me=bpy.data.meshes.new("px%d"%ch); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("px%d"%ch,me); link(o); o.data.materials.append(emi("pxm%d"%ch,c,st)); outs.append(o)
    return outs
def housing(nx,ny,pitch,y=0.0):
    return box("matrix",(0,y+pitch*0.1,0),(nx*pitch*1.1,pitch*0.12,ny*pitch*1.1),mat("blk",(0.004,0.004,0.006),0.5),0.0)
# ---- scenes
CTT=CT
if SCN==1:
    bg_floor(); kn=0.9-0.7*sm(CTT)
    phone((0,0,0),(math.radians(-8),0,math.radians(0)),bright=0.15+3.2*kn,knob=kn)
    finger((-0.026+0.052*kn,-0.0125,-0.050),(0.05,0.5,0.8),0.07)
    area("rim",(0.25,0.35,0.25),(0,0,0),30,0.3,(0.2,0.4,1.0)); area("kick",(-0.3,-0.4,0.1),(0,0,0),6,0.3,(0.4,0.5,1.0)); area("warmf",(0.15,-0.30,-0.12),(0,-0.02,-0.04),6,0.2,(1.0,0.62,0.4))
    camera(lerp((0.06,-0.42,0.03),(0.03,-0.30,0.01),CTT),(0,0,0.0),lens=50,fstop=3.5)
elif SCN==2:
    bg_floor((0.02,0.025,0.05),sz=4)
    wood=mat("wd",(0.22,0.12,0.06),0.5,coat=0.2); lin=mat("lin",(0.30,0.34,0.50),0.9); blk_=mat("blkt",(0.07,0.12,0.30),0.85); wall=mat("wall",(0.05,0.07,0.13),0.8)
    box("wall",(0,0.60,0.10),(2.6,0.02,1.2),wall,0.01,2)
    box("headboard",(0,0.52,0.05),(1.0,0.05,0.6),wood,0.02,3)
    box("mattress",(0,0.18,-0.28),(1.3,0.80,0.14),lin,0.04,3)
    sph("pillow",(0,0.40,-0.04),0.22,mat("pil",(0.55,0.58,0.72),0.9),(1.3,0.5,0.75))
    sph("pillow2",(0.30,0.42,-0.10),0.18,mat("pil2",(0.42,0.46,0.66),0.9),(1.2,0.45,0.7))
    sph("blanket",(0,-0.10,-0.14),0.55,blk_,(1.2,0.8,0.28))
    box("night",(0.82,0.38,-0.20),(0.30,0.28,0.45),wood,0.01,3)
    cyl("glassw",(0.82,0.34,0.04),(0.82,0.34,0.10),0.025,mat("gl2",(0.7,0.8,1.0),0.05,spec=1.0),32)
    box("book",(0.80,0.42,0.035),(0.14,0.10,0.025),mat("bk",(0.5,0.1,0.1),0.7),0.004,2)
    cyl("clk",(0.9,0.30,0.035),(0.9,0.30,0.075),0.03,emi("clkm",(1.0,0.2,0.1),2.0),24)
    box("window",(-0.9,0.58,0.15),(0.5,0.01,0.7),emi("win",(0.15,0.25,0.6),1.2),0.005,2)
    hx,hz=0.0,0.25
    HR=mat("hr",(0.05,0.03,0.02),0.7); DK=mat("dkc",(0.42,0.28,0.28),0.7); BR=mat("brw2",(0.05,0.03,0.02),0.8)
    sph("head",(hx,0.36,hz-0.005),0.092,SK,(0.88,1.0,1.18))
    for sx in (-1,1):
        sph("earS%d"%sx,(hx+sx*0.083,0.37,hz-0.01),0.020,SK,(0.4,0.8,1.2))
    sph("hair",(hx,0.405,hz+0.035),0.104,HR,(0.95,1.0,1.06)); sph("fringe",(hx,0.292,hz+0.082),0.050,HR,(1.5,0.35,0.45))
    sph("nbridge",(hx,0.274,hz+0.012),0.010,SK,(0.7,0.9,2.2)); sph("ntip",(hx,0.262,hz-0.020),0.0105,SK,(1.0,1.1,1.0))
    for sx in (-1,1):
        sph("nal%d"%sx,(hx+sx*0.010,0.267,hz-0.026),0.0065,SK,(1,0.9,0.9)); sph("nos%d"%sx,(hx+sx*0.0055,0.2575,hz-0.0275),0.0027,mat("nos",(0.02,0.01,0.01),0.8),(1,0.6,1))
    # mouth: slightly open, pulled down (discomfort)
    sph("mouthin",(hx,0.273,hz-0.058),0.010,mat("mth",(0.03,0.005,0.005),0.9),(1.6,0.4,0.55))
    sph("lipU",(hx,0.270,hz-0.052),0.011,mat("lpu",(0.50,0.22,0.22),0.5),(1.5,0.55,0.4)); sph("lipL",(hx,0.271,hz-0.064),0.012,mat("lpl",(0.55,0.25,0.25),0.5),(1.4,0.55,0.45))
    cyl("neck",(hx,0.38,hz-0.07),(hx,0.40,hz-0.17),0.036,SK,28)
    sph("torso",(hx,0.40,hz-0.27),0.17,mat("tsh",(0.16,0.17,0.24),0.85),(1.6,0.75,0.9))
    for sgn,ex in ((-1,-0.031),(1,0.031)):
        ey=eye((hx+ex,0.276,hz+0.020),0.78); ey.rotation_euler=(0.38,0,0)
        # squinting: heavy upper lid, raised lower lid, dark circles
        sph("lidU%d"%sgn,(hx+ex,0.2675,hz+0.0220),0.0128,SK,(1.2,0.7,0.36)); sph("lidL%d"%sgn,(hx+ex,0.2685,hz+0.0095),0.0120,SK,(1.15,0.7,0.22))
        sph("lash%d"%sgn,(hx+ex,0.2650,hz+0.0170),0.010,mat("lsh2",(0.02,0.015,0.012),0.6),(1.15,0.18,0.12))
        sph("bag%d"%sgn,(hx+ex,0.2705,hz+0.0),0.009,DK,(1.5,0.15,0.35))
        box("brw%d"%sgn,(hx+ex*1.15,0.268,hz+0.046),(0.034,0.008,0.006),BR,0.003,2,rot=(0,math.radians(sgn*-10),0))
    # phone held in two hands, screen facing the face (screen faces +Y)
    phone((0,0.06,0.0),(math.radians(-12),0,math.radians(180)),bright=2.2,ui=True)
    for k,(zz) in enumerate([0.040,0.012,-0.016,-0.044]):
        cyl("fR%d"%k,(0.068,0.050,zz),(0.010,0.052,zz),0.0085,SK,24); sph("fRt%d"%k,(0.010,0.052,zz),0.0085,SK)
        cyl("fL%d"%k,(-0.068,0.050,zz),(-0.010,0.052,zz),0.0085,SK,24); sph("fLt%d"%k,(-0.010,0.052,zz),0.0085,SK)
    for sx in (1,-1):
        sph("palm%d"%sx,(sx*0.075,0.056,-0.003),0.034,SK,(0.8,1.1,1.5)); cyl("arm%d"%sx,(sx*0.085,0.058,-0.04),(sx*0.16,0.14,-0.30),0.024,SK,28)
        sph("thumb%d"%sx,(sx*0.040,0.075,0.040),0.009,SK,(1,1.5,1.0))
    area("pglow",(0,0.11,0.06),(0,0.34,0.22),1.0,0.10,(0.5,0.65,1.0)); area("warm",(0.35,-0.3,0.25),(0,0.3,0.2),0.9,0.4,(1.0,0.6,0.35)); area("rim",(0.9,-0.4,0.4),(0,0.3,0.1),4,0.8,(0.2,0.3,0.8)); area("moon",(-0.9,0.40,0.35),(0,0.3,0.1),6,0.6,(0.25,0.35,0.7))
    a=math.radians(-28+56*sm(CTT)); R=0.68
    camera((R*math.sin(a),0.26-R*math.cos(a),0.08),(0,0.26,0.13),lens=40,fstop=4.0)
elif SCN in (3,4):
    nx,ny,p=34,46,0.0016; housing(nx,ny,p)
    if SCN==3: pixels(nx,ny,p,st=0.9)
    else:
        ph=int(CTT*14); pixels(nx,ny,p,lambda i,j:(ph%3!=0) or ((i+j)%5==0),seed=ph,st=0.9)
    area("amb",(0,-0.2,0.1),(0,0,0),0.15,0.3,(0.3,0.4,0.9))
    z=lerp((0.0,-0.075,0.045),(0.012,-0.025,0.012),sm(CTT)) if SCN==3 else lerp((0.01,-0.06,0.03),(0.0,-0.03,0.0),CTT)
    camera(z,(0.0,0,0.0),lens=50,fstop=9.0)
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
    lids((0,0,0),0.0165 if SCN==6 else 0.0125+0.004*sm(CTT)); eye((0,0,0))
    _a=area("scr",(0.0,-0.14,-0.03),(0,0,0),0.12,0.035,(0.4,0.6,1.0)); _a.data.shape="DISK"; area("fill",(-0.10,-0.12,0.05),(0,0,0),0.10,0.10,(1.0,0.8,0.7)); _b=area("hi",(0.06,-0.11,0.05),(0,0,0),0.03,0.012,(1,1,1)); _b.data.shape="DISK"
    if SCN==6: camera(lerp((0.0,-0.17,0.0),(0.0,-0.09,0.0),sm(CTT)),(0,0,0),lens=50,fstop=4.0)
    else: camera(lerp((0.0,-0.075,0.0),(0.0,-0.062,0.0),CTT),(0,-0.005,0),lens=50,fstop=5.6)
elif SCN==8:
    bg_floor()
    phone((-0.055,0,0),(0,0,0.03),bright=1.2,bands=0.85,scroll=CTT*3,ui=True); phone((0.055,0,0),(0,0,-0.03),bright=1.8,ui=True)
    cyl("rr",(-0.055,0.002,0.098),(-0.055,0.0035,0.098),0.011,emi("rr",(1,0.08,0.04),3.5),40); cyl("gr",(0.055,0.002,0.098),(0.055,0.0035,0.098),0.011,emi("gr",(0.05,1,0.15),3.5),40)
    area("rim",(0.0,0.3,0.3),(0,0,0),20,0.5,(0.2,0.4,1.0))
    camera(lerp((0.0,-0.55,0.02),(0.0,-0.46,0.01),CTT),(0,0,0.01),lens=45,fstop=4.0)
elif SCN==9:
    bg_floor()
    phone((0,0,0),(0,0,0),bright=2.6,bands=0.8,scroll=CTT*5)
    fp=phone((0.062,-0.075,-0.085),(math.radians(-6),0,math.radians(10)),bright=0.5,ui=False)
    cyl("rec",(0.062,-0.0815,-0.060),(0.062,-0.0825,-0.060),0.004,emi("recm",(1.0,0.05,0.05),12),24)
    finger((0.050,-0.083,-0.138),(0.1,-0.3,0.9),0.06)
    area("rim",(0.25,0.3,0.25),(0,0,0),25,0.4,(0.2,0.4,1.0))
    camera(lerp((0.01,-0.42,0.0),(0.0,-0.34,0.0),CTT),(0,0,0.0),lens=50,fstop=4.5)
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
