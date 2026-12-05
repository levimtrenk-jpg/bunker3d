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
    c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
    return o
# ---------- world
S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True; wb=S.world.node_tree.nodes["Background"]
wt=S.world.node_tree; tcw=wt.nodes.new("ShaderNodeTexCoord"); sep=wt.nodes.new("ShaderNodeSeparateXYZ"); wt.links.new(tcw.outputs["Generated"],sep.inputs[0])
cr=wt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.30,0.15,0.08,1); cr.color_ramp.elements[1].color=(0.10,0.22,0.26,1); wt.links.new(sep.outputs["Z"],cr.inputs["Fac"]); wt.links.new(cr.outputs["Color"],wb.inputs["Color"]); wb.inputs["Strength"].default_value=0.45
# ---------- materials
M=dict(
 teal=mat("teal",(0.04,0.30,0.33),0.75), wood=mat("wood",(0.60,0.36,0.14),0.45,coat=0.2), door=mat("door",(0.42,0.18,0.08),0.5,coat=0.25),
 frame=mat("frame",(0.30,0.13,0.06),0.55), brass=mat("brass",(0.90,0.62,0.18),0.22,m=1.0), steel=mat("steel",(0.36,0.38,0.43),0.34,m=1.0),
 dark=mat("dark",(0.05,0.05,0.06),0.6), nickel=mat("nickel",(0.82,0.84,0.88),0.2,m=1.0),
 kpin=mat("kpin",(1.0,0.42,0.04),0.28,m=0.8), dpin=mat("dpin",(0.25,0.55,0.95),0.3,m=0.7),
 spool=mat("spool",(0.85,0.2,0.85),0.3,m=0.6,em=0.6,emc=(0.9,0.2,0.9)),
 red=mat("red",(0.95,0.1,0.08),0.3,m=0.4,em=2.5,emc=(1,0.1,0.05)),
 line=mat("line",(1,0.85,0.2),0.3,em=14,emc=(1,0.85,0.25)), glove=mat("glove",(0.07,0.07,0.08),0.7),
 skin=mat("skin",(0.85,0.54,0.38),0.45), white=mat("white",(0.95,0.95,0.95),0.4), hair=mat("hair",(0.40,0.25,0.11),0.5),
 plugm=mat("plugm",(0.50,0.30,0.10),0.4,m=1.0), pine=mat("pine",(0.42,0.24,0.10),0.55), jacket=mat("jacket",(0.10,0.14,0.26),0.7), green=mat("green",(0.12,0.42,0.18),0.6), pot=mat("pot",(0.75,0.35,0.2),0.6), mat_=mat("mat",(0.55,0.12,0.1),0.9), lamp=mat("lamp",(1,0.8,0.45),0.4,em=6,emc=(1,0.78,0.4)), hole=mat("hole",(0.01,0.01,0.012),0.9), plinth=mat("plinth",(0.55,0.33,0.15),0.4,coat=0.25),
 num=mat("num",(1,0.85,0.25),0.3,em=2.2,emc=(1,0.8,0.2)))
noise_bump(M["pine"],38,0.35,0.0025,"woodz"); noise_bump(M["mat_"],400,0.4,0.002); noise_bump(M["jacket"],250,0.2,0.001); noise_bump(M["wood"],8,0.35,0.004,"wood"); noise_bump(M["door"],12,0.4,0.004,"wood"); noise_bump(M["teal"],60,0.15,0.001); noise_bump(M["brass"],200,0.1,0.0004); noise_bump(M["steel"],300,0.12,0.0004)
# ---------- shared lock section
YP=[-0.09,-0.045,0.0,0.045,0.09]; DEP=[0.010,0.028,0.018,0.036,0.022]   # key cut depths
KP_BASE=-0.062
def lock_section(state="empty",key_x=0.0,wrong=None,spool=None,plug_rot=0.0):
    """state: empty | keyed | wrong | picking"""
    cutters=[]
    # housing
    H=box("housing",(0.03,0.0,-0.002),(0.06,0.27,0.226),M["steel"],0.004)
    ch=[cyl("hb",(0,-0.2,-0.05),(0,0.2,-0.05),0.0502,M["steel"],64)]
    ch.append(box("cut",(-0.06,0,0),(0.12,0.6,0.6),M["steel"]))
    for y in YP: ch.append(cyl("dc",(0,y,-0.003),(0,y,0.092),0.0090,M["steel"],24))
    bool_diff(H,ch)
    # plug
    P=cyl("plug",(0,-0.15,-0.05),(0,0.125,-0.05),0.05,M["plugm"],64)
    pc=[box("cut2",(-0.06,0,0),(0.12,0.6,0.4),M["brass"]),
        box("kw",(0,-0.0,-0.0525),(0.0095,0.6,0.085),M["brass"])]
    for y in YP: pc.append(cyl("pc",(0,y,-0.095),(0,y,0.004),0.0090,M["brass"],24))
    bool_diff(P,pc)
    parts=[H]
    for sy in (-0.09,0.09):
        for sx in (0.02,0.045):
            sc_=cyl("hs",(sx,sy,0.111),(sx,sy,0.117),0.0075,M["nickel"],16); sl_=box("hsl",(sx,sy,0.1175),(0.011,0.0016,0.0018),M["dark"]); parts+=[sc_,sl_]
    parts.append(box("plate",(0.0305,-0.0,0.1112),(0.058,0.13,0.0016),M["brass"],0.0008))
    # shear line marker
    # pins + springs
    for i,y in enumerate(YP):
        Lk=0.012+DEP[i]; Ld=0.028
        if state=="empty": top=KP_BASE+Lk
        elif state=="keyed": top=0.0
        elif state=="anim": top=(KP_BASE+Lk)*(1-sm(((0.115+key_x)-y+0.012)/0.035))
        elif state=="wrong": top=0.0 + (0.014 if i==wrong else 0.0)
        else: top=[0.0,0.0,-0.004,KP_BASE+Lk,KP_BASE+Lk][i]
        kp=cyl("kp%d"%i,(0,y,top-Lk),(0,y,top),0.0072,M["red"] if (state=="wrong" and i==wrong) else M["kpin"],24)
        sp_i=(spool==i)
        dtop=top+Ld
        dm=M["spool"] if sp_i else M["dpin"]
        if sp_i:
            # hourglass driver
            a=cyl("dpA%d"%i,(0,y,top),(0,y,top+0.009),0.0072,dm,24); b=cyl("dpB%d"%i,(0,y,top+0.009),(0,y,top+0.019),0.0036,dm,24); c=cyl("dpC%d"%i,(0,y,top+0.019),(0,y,top+0.028),0.0072,dm,24)
            parts+=[a,b,c]
        else: parts.append(cyl("dp%d"%i,(0,y,top),(0,y,dtop),0.0072,dm,24))
        parts.append(kp)
        cch=cyl("kpc%d"%i,(0,y,top-Lk-0.0035),(0,y,top-Lk),0.0052,(M["red"] if (state=="wrong" and i==wrong) else M["kpin"]),24); parts.append(cch)
        helix("spr%d"%i,0,y,dtop,0.090,0.0058,6,0.0011,M["steel"])
    # ---- glow: per-pin ring + shear line
    if state=="empty": lit=[0]*5; bad=[0]*5
    elif state=="keyed": lit=[1]*5; bad=[0]*5
    elif state=="wrong": lit=[0 if i==wrong else 1 for i in range(5)]; bad=[1 if i==wrong else 0 for i in range(5)]
    elif state=="anim": lit=[sm(((0.115+key_x)-y+0.012)/0.035) for y in YP]; bad=[0]*5
    else: lit=[1,1,0,0,0]; bad=[0,0,1,0,0]
    allg=min(lit) if state!="wrong" else 0.0
    anyb=max(bad)
    gcol=(0.10,1.0,0.25); rcol=(1.0,0.08,0.05)
    for i,y in enumerate(YP):
        if lit[i]>0.03:
            m=gmat("gr%d"%i,gcol,14*lit[i]**2,min(1,lit[i]*1.1)); r=cyl("ring%d"%i,(-0.0,y,-0.0012),(0.0,y,0.0012),0.0110,m,32)
            # flat ring facing camera: thin annular disc on cut face
            parts.append(r)
            halo=gmat("gh%d"%i,gcol,4*lit[i]**2,0.35*lit[i]); parts.append(cyl("halo%d"%i,(-0.0015,y,-0.0008),(-0.0012,y,0.0008),0.0200,halo,32))
        if bad[i]>0.03:
            m=gmat("rr%d"%i,rcol,16,1.0); parts.append(cyl("rring%d"%i,(0.0,y,-0.0012),(0.0,y,0.0012),0.0110,m,32))
            halo=gmat("rh%d"%i,rcol,5,0.4); parts.append(cyl("rhalo%d"%i,(-0.0015,y,-0.0008),(-0.0012,y,0.0008),0.0200,halo,32))
    # shear line: yellow idle -> green when all aligned -> red when wrong/picking fail
    if anyb>0: lc=rcol; ls=12
    elif allg>0.97: lc=gcol; ls=18
    else:
        lc=(1.0,0.75+0.25*allg*0,0.2); lc=tuple(lc[j]*(1-allg)+gcol[j]*allg for j in range(3)); ls=5+10*allg
    lnm=gmat("shl",lc,ls,1.0); parts.append(box("shear",(-0.0012,0.0,0.0),(0.0022,0.26,0.0030),lnm))
    lng=gmat("shg",lc,ls*0.35,0.30); parts.append(box("shearglow",(-0.0016,0.0,0.0),(0.0014,0.28,0.012),lng))
    parts.append(P)
    # key
    keyparts=[]
    if state in("keyed","wrong","anim"):
        K=bpy.data.meshes.new("key"); bm=bmesh.new()
        pts=[(-0.31,-0.085),(-0.15,-0.085),(0.115,-0.085),(0.115,-0.012-0.004)]
        # top contour from tip back to shoulder
        prof=[(0.115,-0.085),(0.115,-0.040),(0.105,-0.012)]
        for i in (4,3,2,1,0):
            y=YP[i]; d=DEP[i]-(0.012 if (state=="wrong" and i==wrong) else 0.0)
            z=-0.012-d if not (state=="wrong" and i==wrong) else -0.012-DEP[i]+0.014
            dd=(-0.012-z); prof+= [(y+0.0055+0.4*dd,-0.012),(y+0.0055,z),(y-0.0055,z),(y-0.0055-0.4*dd,-0.012)]
        prof+=[(-0.14,-0.012),(-0.14,-0.085)]
        vs=[bm.verts.new((-0.0035,p[0],p[1])) for p in prof]; vs2=[bm.verts.new((0.0035,p[0],p[1])) for p in prof]
        bm.faces.new(vs); bm.faces.new(list(reversed(vs2)))
        n=len(vs)
        for i in range(n): bm.faces.new([vs[i],vs[(i+1)%n],vs2[(i+1)%n],vs2[i]])
        bm.to_mesh(K); bm.free(); ko=bpy.data.objects.new("key",K); link(ko); ko.data.materials.append(M["nickel"])
        for p in ko.data.polygons: p.use_smooth=False
        bow=box("bow",(0,-0.24,-0.05),(0.008,0.15,0.11),M["nickel"],0.012,4)
        hole=cyl("bh",(-0.02,-0.255,-0.05),(0.02,-0.255,-0.05),0.012,M["dark"],24); hole.rotation_euler=(0,math.pi/2,0)
        sh=box("shoulder",(0,-0.162,-0.05),(0.011,0.02,0.07),M["nickel"],0.003)
        bv=ko.modifiers.new("bv","BEVEL"); bv.width=0.0007; bv.segments=2
        for gy in (0.0,):
            pass
        g1=box("grv1",(-0.0036,-0.02,-0.050),(0.0012,0.40,0.0016),M["nickel"]); g2=box("grv2",(-0.0036,-0.02,-0.066),(0.0012,0.40,0.0016),M["nickel"])
        g3=box("grv3",(0.0036,-0.02,-0.058),(0.0012,0.40,0.0016),M["nickel"])
        bool_diff(ko,[g1,g2,g3]) if False else None
        gl=[box("gl%d"%q,(xx,-0.02,zz),(0.0010,0.34,0.0012),M["dark"]) for q,(xx,zz) in enumerate([(-0.0033,-0.050),(-0.0033,-0.068),(0.0033,-0.058)])]
        for o in (g1,g2,g3): bpy.data.objects.remove(o,do_unlink=True)
        eng=text("keytxt","KEY 5",(-0.0042,-0.20,-0.03),0.022,M["dark"],0.0008,rot=(math.pi/2,0,-math.pi/2))
        bowring=cyl("bowring",(-0.0045,-0.255,-0.05),(0.0045,-0.255,-0.05),0.019,M["nickel"],40); bowring.rotation_euler=(0,math.pi/2,0)
        keyparts=[ko,bow,sh,bowring,eng]+gl
        for o in keyparts: o.location.y+=key_x
    return parts,keyparts,P
BOLT_Y=(0.125,0.178); BOLT_Z=(-0.075,-0.025)
def cut_door(bolt_out=True):
    core=box("core",(0.16,0.02,0.0),(0.32,0.32,1.3),M["pine"])
    cav=[box("cav",(0.025,-0.007,-0.002),(0.07,0.275,0.228),M["pine"]),
         box("chan",(0.16,0.1515,-0.05),(0.34,0.053,0.058),M["pine"])]
    bool_diff(core,cav)
    # veneer skins
    fs=box("skinF",(0.16,-0.1575,0.0),(0.32,0.031,1.3),M["door"]); bs=box("skinB",(0.16,0.1965,0.0),(0.32,0.031,1.3),M["door"])
    bool_diff(fs,[cyl("bore",(0,-0.2,-0.05),(0,-0.1,-0.05),0.0545,M["door"],64),box("cutx",(-0.06,0,0),(0.12,1,1.4),M["door"])])
    # edge strip + frame/strike side
    box("edge",(0.325,0.02,0.0),(0.012,0.40,1.3),M["frame"],0.002)
    fr=box("frame",(0.43,0.02,0.0),(0.19,0.46,1.4),M["frame"],0.004)
    bool_diff(fr,[box("hole",(0.37,0.1515,-0.05),(0.10,0.058,0.062),M["frame"])])
    box("wallx",(0.70,0.0,0.0),(0.10,3,3),M["teal"])
    # escutcheon + screws
    esc=cyl("esc",(0,-0.1895,-0.05),(0,-0.1725,-0.05),0.085,M["brass"],64); bool_diff(esc,[box("cx",(-0.1,0,0),(0.2,1,1),M["brass"]),cyl("eb",(0,-0.2,-0.05),(0,-0.1,-0.05),0.0525,M["brass"],64)])
    for sz in (0.03,-0.13):
        sc=cyl("scr",(0.0,-0.1895,sz),(0.0,-0.1935,sz),0.007,M["nickel"],16); sc.rotation_euler=(math.pi/2,0,0)
    # bolt + cam
    x0=0.12 if bolt_out else 0.0
    bolt=box("bolt",(x0+0.13,0.1515,-0.05),(0.26,0.052,0.050),M["steel"],0.004)
    box("boltface",(x0+0.262,0.1515,-0.05),(0.004,0.054,0.052),M["brass"],0.001)
    return bolt
if SCN in (5,6,7,8,9,10):
    cut_door(bolt_out=(SCN!=7 or CT<0.6))
def load_avatar():
    src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","blender","avatar.py")).read()
    code=src[:src.index("def area(n,loc")]
    code=code.replace("bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene","S=bpy.context.scene")
    code=code.replace("ANG=float(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]);","ANG=0.0; OUT=''; RES=1; SMP=1;")
    code=code.replace('STYLE=sys.argv[6] if len(sys.argv)>6 else "strands"','STYLE="s2"')
    ns={"__name__":"avatar_ns"}; exec(compile(code,"avatar_lib","exec"),ns); return ns
def make_thief(X,Y,arm_deg=40):
    ns=load_avatar()
    jk=ns["cmat"]("jk",(0.12,0.15,0.26),"knit",0.85,220,0.5); pd=ns["cmat"]("pd",(0.09,0.09,0.12),"n",0.85,900,0.4)
    fig=ns["person"]("th_",X,Y,1.0,jk,pd,ns["hair"],ns["skin"])
    import bmesh
    HF=(0.155,0.1425,0.15); RR=0.085
    def sdf(p):
        q=[abs(p[i])-(HF[i]-RR) for i in range(3)]
        return math.sqrt(sum(max(c,0)**2 for c in q))+min(max(q),0)-RR
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=128,ring_count=90,location=(0,0,0)); mk=bpy.context.object; mk.name="balaclava"
    for v in mk.data.vertices:
        d=Vector(v.co); d.normalize(); lo,hi=0.0,0.5
        for _ in range(24):
            m=(lo+hi)/2
            if sdf((d.x*m,d.y*m,d.z*m))>0: hi=m
            else: lo=m
        p0=d*lo; off=0.011
        if p0.y<0: off+=0.024*math.exp(-((p0.x/0.030)**2+((p0.z+0.035)/0.032)**2))
        r=lo+off; v.co=Vector((d.x*r,d.y*r,1.37+d.z*r))
    bm=bmesh.new(); bm.from_mesh(mk.data)
    def inwin(c): return c.y<-0.05 and abs(c.x)<0.118 and 1.358<c.z<1.414
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<1.215 or inwin(f.calc_center_median())],context='FACES')
    bm.to_mesh(mk.data); bm.free()
    for p in mk.data.polygons: p.use_smooth=True
    sl=mk.modifiers.new("sol","SOLIDIFY"); sl.thickness=0.007; sl.offset=-1; ss=mk.modifiers.new("ss","SUBSURF"); ss.levels=1; ss.render_levels=1
    bk=ns["cmat"]("bn",(0.13,0.15,0.22),"knit",0.9,380,0.9); mk.data.materials.append(bk); mk.parent=fig["root"]
    dk=mat("brow_dark",(0.02,0.015,0.015),0.6)
    for sd in (-1,1):
        o=cyl("abrow%d"%sd,(sd*0.020,-0.160,1.428),(sd*0.098,-0.158,1.462),0.0095,dk,16); o.parent=fig["root"]
        for e in ((sd*0.020,-0.160,1.428),(sd*0.098,-0.158,1.462)): q=sph("abe",e,0.0095,dk); q.parent=fig["root"]
        lid=box("lid%d"%sd,(sd*0.066,-0.1575,1.4085),(0.075,0.010,0.022),bk,0.004,3,rot=(0,math.radians(-sd*24),0)); lid.parent=fig["root"]
    for o in list(bpy.data.objects):
        if o.name.startswith(("th_cap","th_sm","th_lowlip","th_nostril","th_hair")) or o.name.startswith("th_hr"):
            bpy.data.objects.remove(o,do_unlink=True)
    fig["arm"][1].rotation_euler=(math.radians(-arm_deg),0,0)
    return fig
# ---------- door set
def decor():
    box("skirtL",(-2.27,0.07,0.06),(3.46,0.02,0.12),M["frame"],0.004); box("skirtR",(2.27,0.07,0.06),(3.46,0.02,0.12),M["frame"],0.004)
    box("doormat",(0,-0.55,0.012),(0.8,0.5,0.024),M["mat_"],0.008,3)
    cyl("pot",(0.85,-0.2,0.0),(0.85,-0.2,0.28),0.13,M["pot"],32)
    for i in range(9):
        a=i*0.7; sph("leaf%d"%i,(0.85+0.12*math.cos(a),-0.2+0.12*math.sin(a),0.42+0.05*(i%3)),0.09,M["green"],(0.7,0.7,1.6))
    cyl("lampb",(-0.85,0.04,1.55),(-0.85,0.075,1.55),0.05,M["brass"],24); sph("lampg",(-0.85,0.03,1.55),0.06,M["lamp"])
def door_room(open_deg=0.0):
    decor()
    box("floor",(0,0.5,-0.05),(8,6,0.1),M["wood"])
    box("wallL",(-2.27,0.12,1.3),(3.46,0.1,2.6),M["teal"]); box("wallR",(2.27,0.12,1.3),(3.46,0.1,2.6),M["teal"]); box("wallT",(0,0.12,2.35),(1.1,0.1,0.55),M["teal"])
    box("frameL",(-0.50,0.04,1.02),(0.07,0.12,2.05),M["frame"],0.006); box("frameR",(0.50,0.04,1.02),(0.07,0.12,2.05),M["frame"],0.006); box("frameT",(0,0.04,2.06),(1.07,0.12,0.07),M["frame"],0.006)
    pivot=bpy.data.objects.new("pv",None); link(pivot); pivot.location=(-0.455,0,0); pivot.rotation_euler=(0,0,math.radians(-open_deg))
    d=box("doorslab",(0.455,-0.015,1.0),(0.91,0.045,2.0),M["door"],0.01,3); d.parent=pivot
    # panels
    for zc,h in ((0.55,0.7),(1.55,0.7)):
        for xc in (0.25,0.67):
            p=box("pan",(xc,-0.042,zc),(0.30,0.012,h),M["frame"],0.004); p.parent=pivot
    return pivot
# ---------- scenes
if SCN==1:
    pv=door_room(DOOR)
    box("intwall",(0,2.4,1.2),(6,0.1,3),mat("intw",(0.62,0.45,0.34),0.8)); box("intfloor",(0,1.3,-0.05),(6,3.4,0.1),M["wood"]); box("intwallL",(-2.5,1.3,1.2),(0.1,3.4,3),mat("intw2",(0.55,0.4,0.3),0.8))
    box("pic",(0.55,2.33,1.5),(0.5,0.03,0.38),M["frame"],0.01); box("picin",(0.55,2.31,1.5),(0.42,0.01,0.30),mat("picc",(0.2,0.45,0.5),0.5))
    area("lamp",(-0.85,-0.2,1.6),(-0.5,0.0,1.3),25,0.5,(1.0,0.75,0.4)); area("k",(-1.8,-2.0,2.6),(0.2,0,1.2),110,3,(0.7,0.8,1.0)); area("rim",(1.8,-1.2,2.0),(0,0,1.1),40,2,(1.0,0.75,0.5)); area("fill",(0.3,-1.8,0.5),(0,0,1),16,3,(0.8,0.6,0.4)); area("in",(0.1,1.4,1.6),(0.1,0.3,1.4),60,1.5,(1.0,0.8,0.5))
    make_thief(0.02,0.42,35)
    sph("sack",(-0.30,0.55,0.95),0.17,mat("sack",(0.55,0.42,0.25),0.9),(1,1,1.2)); sph("sacktie",(-0.30,0.55,1.15),0.05,mat("sacktie",(0.3,0.2,0.1),0.8))
    camera(lerp((0.9,-2.6,1.55),(0.35,-1.7,1.45),CT),lerp((0.05,0.0,1.3),(0.0,0.1,1.3),CT),lens=40,fstop=3.2)
elif SCN==2:
    door_room(0)
    # slide bolt
    box("plate",(0,-0.045,1.45),(0.30,0.012,0.08),M["brass"],0.003)
    SH=-0.08*sm(CT)
    cyl("rod",(-0.12+SH,-0.062,1.45),(0.17+SH,-0.062,1.45),0.011,M["steel"]); 
    for sx in (-0.13,-0.03,0.07): box("guide",(sx,-0.056,1.45),(0.03,0.03,0.04),M["brass"],0.004)
    sph("knob",(0.10+SH,-0.085,1.45),0.018,M["brass"]); 
    for sx in (-0.14,0.14): sph("scr",(sx,-0.053,1.45),0.007,M["nickel"])
    box("strike",(-0.20,-0.04,1.45),(0.05,0.02,0.07),M["brass"],0.003)
    sph("finger",(0.20+SH,-0.12,1.43),0.022,M["skin"],(1,1.4,1))
    area("k",(-1.2,-1.4,2.2),(0,0,1.4),45,2,(1.0,0.82,0.6)); area("f",(1.0,-1.0,1.2),(0,0,1.4),12,2,(0.6,0.8,1.0))
    camera((0.28,-0.55,1.50),(-0.01,-0.05,1.45),lens=50,fstop=2.8)
elif SCN==3:
    door_room(0)
    box("escut",(0.26,-0.04,1.15),(0.15,0.012,0.15),M["brass"],0.01,4)
    cyl("cylface",(0.26,-0.047,1.15),(0.26,-0.075,1.15),0.036,M["brass"],64).rotation_euler=(math.pi/2,0,0)
    cyl("ring",(0.26,-0.0755,1.15),(0.26,-0.0765,1.15),0.027,M["nickel"],64).rotation_euler=(math.pi/2,0,0)
    box("kw",(0.26,-0.0775,1.15),(0.004,0.002,0.034),M["hole"])
    for i in range(5): box("pinhole",(0.26+0.0,-0.0775,1.15+0.012-i*0.0),(0.001,0.001,0.001),M["hole"])
    # key about to enter
    ky=-0.185-0.16*(1-sm(CT*1.1))
    kb=box("kblade",(0.26,ky,1.15),(0.004,0.16,0.026),M["nickel"],0.001)
    box("kbow",(0.26,ky-0.125,1.15),(0.006,0.07,0.08),M["nickel"],0.012,4)
    area("k",(-1.0,-1.2,1.8),(0.26,0,1.15),28,1.5,(1.0,0.82,0.6)); area("f",(1.2,-0.8,1.0),(0.26,0,1.15),8,1.5,(0.6,0.8,1.0))
    camera(lerp((0.80,-0.80,1.30),(0.45,-0.62,1.22),CT),(0.26,-0.09,1.15),lens=55,fstop=2.4)
elif SCN==11:
    door_room(0)
    area("k",(-1.5,-2.2,2.4),(0,0,1.2),90,3,(1.0,0.8,0.55)); area("f",(1.5,-1.5,1.2),(0,0,1.2),20,3,(0.6,0.8,1.0))
    camera(lerp((0.3,-0.9,1.25),(0.9,-3.2,1.55),CT),(0.1,0,1.2),lens=40,fstop=3.2)
elif SCN==4:
    door_room(0)
    box("escut",(0.0,-0.04,1.15),(0.18,0.012,0.18),M["brass"],0.01,4)
    cyl("cylface",(0,-0.047,1.15),(0,-0.075,1.15),0.04,M["brass"],64).rotation_euler=(math.pi/2,0,0)
    box("kw",(0,-0.0765,1.15),(0.004,0.002,0.036),M["hole"])
    text("q","?",(0.0,-0.20,1.46),0.30,M["num"],0.03)
    area("k",(-1.0,-1.2,1.8),(0,0,1.2),28,1.5,(1.0,0.82,0.6)); area("f",(1.2,-0.8,1.0),(0,0,1.2),8,1.5,(0.6,0.8,1.0))
    camera((0.2,-0.85,1.28),(0,-0.05,1.28),lens=45,fstop=2.8)
else:
    st={5:"empty",6:"keyed",7:"keyed",8:"wrong",9:"picking",10:"keyed"}[SCN]
    parts,kp,P=lock_section(("anim" if (SCN==6 and os.environ.get("ANIM")) else st),key_x=(KEYX if SCN==6 else 0.0),wrong=(2 if SCN==8 else None),spool=(3 if SCN==9 else None))
    if SCN==7:
        piv=bpy.data.objects.new("pv",None); link(piv); piv.location=(0,0,-0.05)
        for o in [P]+kp+[x for x in parts if x.name.startswith("kp")]: 
            o.parent=piv
        piv.rotation_euler=(0,math.radians(28*sm(CT)),0)
    camarm=box("camarm",(0.03,0.145,-0.05),(0.06,0.014,0.014),M["brass"],0.003)
    if SCN==7:
        camarm.parent=piv; camarm.location=(0.03,0.145,0.0)
    if SCN==9:
        cyl("pick",(0,-0.30,-0.115),(0,0.045,-0.025),0.0028,M["nickel"],16); cyl("tens",(0,-0.20,-0.095),(0,-0.14,-0.09),0.0022,M["nickel"],16)
    if SCN==10:
        digs=[1,3,2,4,2]
        for i,y in enumerate(YP): text("n%d"%i,str(round(digs[i]*min(1,CT*2.2))),(-0.06,y,0.10),0.04,M["num"],0.006,rot=(math.pi/2,0,-math.pi/2))
    spot("key",(-0.55,-0.50,0.55),(0,0,-0.02),38,34,(1.0,0.82,0.6),0.012); area("rim",(0.30,0.55,0.30),(0,0,0),12,0.4,(1.0,0.7,0.45)); area("fill",(-0.8,0.5,-0.1),(0,0,0),3,0.8,(0.55,0.8,1.0)); area("under",(-0.5,-0.1,-0.45),(0,0,0),2.5,0.6,(1.0,0.75,0.5))
    cams={5:((-0.85,-0.20,0.10),(0,0.02,-0.01)),6:((-0.85,-0.20,0.10),(0,0.02,-0.02)),7:((-0.75,-0.02,0.28),(0.10,0.13,-0.05)),
          8:((-0.85,-0.20,0.10),(0,0.02,-0.02)),9:((-0.85,-0.22,0.10),(0,0.02,-0.02)),10:((-0.88,-0.20,0.12),(0,0.02,-0.02))}[SCN]
    cams2={7:((-0.75,-0.02,0.28),(-0.60,-0.10,0.22)),8:((-0.9,-0.25,0.12),(-0.7,-0.1,0.06)),9:((-0.9,-0.25,0.12),(-0.65,-0.12,0.06)),10:((-0.95,-0.3,0.14),(-0.75,-0.1,0.08)),5:((-0.95,-0.30,0.14),(-0.70,-0.12,0.08)),6:((-0.80,-0.28,0.12),(-0.62,-0.08,0.06))}
    c0=cams[0]
    if SCN in cams2: c0=lerp(cams2[SCN][0],cams2[SCN][1],CT)
    camera(c0,cams[1],lens=(35 if SCN==7 else 46),fstop=3.0)
S.render.filepath=OUT; bpy.ops.render.render(write_still=True); print("saved",OUT)
