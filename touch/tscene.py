# touchscreen / hot-dog video - Blender bpy scenes (SCN 1..12). argv: SCN OUT RES SMP [T]
import bpy, math, sys, random
from mathutils import Vector
SCN=int(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]); T=float(sys.argv[5]) if len(sys.argv)>5 else 0.6; DUR=float(sys.argv[6]) if len(sys.argv)>6 else 3.0
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Standard'; S.view_settings.exposure=-0.9

S.cycles.max_bounces=8; S.cycles.transmission_bounces=8; S.cycles.sample_clamp_indirect=3
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True
bg=W.node_tree.nodes["Background"]; bg.inputs["Color"].default_value=(0.054,0.44,0.77,1); bg.inputs["Strength"].default_value=0.55

def mat(n,col,rough=0.4,metal=0,coat=0,trans=0,ior=1.45,emis=None,es=0,sss=0,alpha=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Transmission Weight"].default_value=trans; b.inputs["IOR"].default_value=ior
    b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Scale"].default_value=0.03; b.inputs["Alpha"].default_value=alpha
    if emis: b.inputs["Emission Color"].default_value=(*emis,1); b.inputs["Emission Strength"].default_value=es
    return m
def bump(m,scale,strength,dist=0.003,kind="noise"):
    nd=m.node_tree.nodes; lk=m.node_tree.links; b=nd["Principled BSDF"]
    t=nd.new("ShaderNodeTexNoise" if kind=="noise" else "ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value=scale
    if kind=="noise": t.inputs["Detail"].default_value=8
    bp=nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=dist
    lk.new(t.outputs[0],bp.inputs["Height"]); lk.new(bp.outputs["Normal"],b.inputs["Normal"]); return m
def ramp_col(m,scale,c1,c2):
    nd=m.node_tree.nodes; lk=m.node_tree.links; b=nd["Principled BSDF"]
    t=nd.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=scale; t.inputs["Detail"].default_value=4
    r=nd.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1)
    lk.new(t.outputs[0],r.inputs[0]); lk.new(r.outputs[0],b.inputs["Base Color"])
SAUS=mat("saus",(0.45,0.08,0.02),0.22,coat=0.9,sss=0.2)
_n=SAUS.node_tree.nodes; _l=SAUS.node_tree.links; _b=_n["Principled BSDF"]; _b.inputs["Coat Roughness"].default_value=0.12; _b.inputs["Subsurface Radius"].default_value=(1,0.3,0.15)
_tc=_n.new("ShaderNodeTexCoord"); _sep=_n.new("ShaderNodeSeparateXYZ"); _l.new(_tc.outputs["Object"],_sep.inputs[0])
_ab=_n.new("ShaderNodeMath"); _ab.operation='ABSOLUTE'; _l.new(_sep.outputs[0],_ab.inputs[0])
_rp=_n.new("ShaderNodeValToRGB"); _rp.color_ramp.elements[0].position=0.25; _rp.color_ramp.elements[0].color=(0.50,0.11,0.03,1); _rp.color_ramp.elements[1].position=0.52; _rp.color_ramp.elements[1].color=(0.20,0.035,0.012,1); _l.new(_ab.outputs[0],_rp.inputs[0])
_gm=_n.new("ShaderNodeTexWave"); _gm.bands_direction='DIAGONAL'; _gm.inputs["Scale"].default_value=1.6; _gm.inputs["Distortion"].default_value=3.0; _l.new(_tc.outputs["Object"],_gm.inputs["Vector"])
_gr=_n.new("ShaderNodeValToRGB"); _gr.color_ramp.elements[0].position=0.0; _gr.color_ramp.elements[0].color=(0.55,0.45,0.42,1); _gr.color_ramp.elements[1].position=0.06; _gr.color_ramp.elements[1].color=(1,1,1,1); _l.new(_gm.outputs["Fac"],_gr.inputs[0])
_mx=_n.new("ShaderNodeMix"); _mx.data_type='RGBA'; _mx.blend_type='MULTIPLY'; _mx.inputs[0].default_value=1; _l.new(_rp.outputs[0],_mx.inputs[6]); _l.new(_gr.outputs[0],_mx.inputs[7]); _l.new(_mx.outputs[2],_b.inputs["Base Color"])
_wr=_n.new("ShaderNodeTexNoise"); _wr.inputs["Scale"].default_value=35; _wr.inputs["Detail"].default_value=10; _wr.inputs["Distortion"].default_value=1.5; _l.new(_tc.outputs["Object"],_wr.inputs["Vector"])
_bp=_n.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=0.45; _bp.inputs["Distance"].default_value=0.004; _l.new(_wr.outputs[0],_bp.inputs["Height"]); _l.new(_bp.outputs[0],_b.inputs["Normal"])
SKIN=mat("skin",(0.50,0.27,0.17),0.45,coat=0.1,sss=0.5); ramp_col(SKIN,5,(0.36,0.17,0.10),(0.50,0.26,0.16)); bump(SKIN,500,0.2,0.001)
nd=SKIN.node_tree.nodes; wv=nd.new("ShaderNodeTexWave"); wv.wave_type="RINGS"; wv.inputs["Scale"].default_value=45; wv.inputs["Distortion"].default_value=2.5
bp=nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.35; bp.inputs["Distance"].default_value=0.002; SKIN.node_tree.links.new(wv.outputs[0],bp.inputs["Height"]); SKIN.node_tree.links.new(bp.outputs[0],nd["Principled BSDF"].inputs["Normal"])
NAIL=mat("nail",(0.80,0.36,0.38),0.15,coat=1.0,sss=0.5)
NAIL.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value=(1,0.3,0.3)
PENB=mat("penb",(0.03,0.07,0.32),0.25,coat=1.0); PENG=mat("peng",(0.95,0.70,0.25),0.2,metal=1); PENT=mat("pent",(0.02,0.02,0.025),0.3)
BODY=mat("body",(0.10,0.11,0.13),0.25,metal=0.9); bump(BODY,800,0.05)
GLASS=mat("glass",(0.9,0.97,1.0),0.02,trans=1.0,ior=1.5)
SCR=mat("scr",(0.008,0.01,0.02),0.05,coat=1.0,emis=(0.05,0.07,0.15),es=0.3)
SCRL=mat("scrl",(0.02,0.03,0.06),0.05,coat=1.0,emis=(0.30,0.16,0.07),es=0.30)
GOLD=mat("gold",(1.0,0.55,0.12),0.25,metal=1,emis=(1.0,0.36,0.03),es=1.5)
CYAN=mat("cyan",(0.4,0.9,1.0),0.25,metal=0.5,emis=(0.05,0.6,1.0),es=3)
DOT=mat("dot",(1,1,1),0.3,emis=(1.0,0.92,0.75),es=6)
DOTD=mat("dotd",(0.05,0.05,0.07),0.4,emis=(0.3,0.08,0.02),es=0.4)
BOLT=mat("bolt",(1,0.4,0.05),0.3,emis=(1.0,0.32,0.01),es=4)
RIP=mat("rip",(1,0.5,0.1),0.3,emis=(1.0,0.38,0.03),es=2.2)
WATER=mat("water",(0.85,0.95,1.0),0.0,trans=1.0,ior=1.33)
SALT=mat("salt",(0.95,0.95,0.97),0.15,trans=0.5)
ION=mat("ion",(0.3,0.8,1.0),0.2,emis=(0.3,0.8,1.0),es=4)
GLOVE=mat("glove",(0.30,0.004,0.015),0.95,sss=0.05)
_n=GLOVE.node_tree.nodes; _w=_n.new("ShaderNodeTexWave"); _w.wave_type='BANDS'; _w.bands_direction='X'; _w.wave_profile='SAW'; _w.inputs["Scale"].default_value=60; _w.inputs["Distortion"].default_value=0.4
_k=_n.new("ShaderNodeTexWave"); _k.bands_direction='Z'; _k.inputs["Scale"].default_value=140
_m=_n.new("ShaderNodeMath"); GLOVE.node_tree.links.new(_w.outputs[0],_m.inputs[0]); GLOVE.node_tree.links.new(_k.outputs[0],_m.inputs[1])
_bp=_n.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=0.9; _bp.inputs["Distance"].default_value=0.006; GLOVE.node_tree.links.new(_m.outputs[0],_bp.inputs["Height"]); GLOVE.node_tree.links.new(_bp.outputs[0],_n["Principled BSDF"].inputs["Normal"])
_n["Principled BSDF"].inputs["Sheen Weight"].default_value=0.6; _n["Principled BSDF"].inputs["Sheen Tint"].default_value=(1,0.3,0.3,1)
CUFF=mat("cuff",(0.38,0.01,0.03),0.95); bump(CUFF,400,0.8,0.005)
WHITEK=mat("whitek",(0.9,0.9,0.88),0.9)
SNOW=mat("snow",(1,1,1),0.6,emis=(1,1,1),es=0.8)
XRAY=mat("xray",(0.35,0.6,1.0),0.15,trans=0.85,ior=1.33,emis=(0.15,0.35,1.0),es=0.6)
XRAYN=mat("xrayn",(0.9,0.85,0.9),0.2,trans=0.5)
SPARK=mat("spark",(1,1,1),0.3,emis=(0.9,0.95,1.0),es=1.6)
WHITE=mat("white",(1,1,1),0.3,emis=(1,1,1),es=3)
TILE=mat("tile",(0.02,0.025,0.045),0.12,coat=1.0); bump(TILE,30,0.03)
RED=mat("red",(1,0.1,0.1),0.3,emis=(1,0.1,0.08),es=6)
TABLE=mat("table",(0.06,0.32,0.55),0.5); bump(TABLE,40,0.05)

def link(o,m=None):
    if m: o.data.materials.append(m)
    return o
def smooth(o,lvl=2):
    for p in o.data.polygons: p.use_smooth=True
    if lvl: o.modifiers.new("s","SUBSURF").levels=lvl; o.modifiers["s"].render_levels=lvl
    return o
def capsule(L,R,m,loc=(0,0,0),rot=(0,0,0),bend=0.0,seg=40,ring=32,flat=1.0,tipR=None):
    vs=[];fs=[]; tot=L+2*R; n=seg
    for i in range(n+1):
        s=-tot/2+tot*i/n; a=abs(s)
        r=R if a<=L/2 else R*math.sqrt(max(0,1-((a-L/2)/R)**2))
        if tipR and s>0: r*= 1-(1-tipR)*(s/(tot/2))
        z=bend*(s/(tot/2))**2
        for j in range(ring):
            t=2*math.pi*j/ring; vs.append((s,r*math.cos(t),z+r*math.sin(t)*flat))
    for i in range(n):
        for j in range(ring):
            a=i*ring+j; b=i*ring+(j+1)%ring; fs.append((a,b,b+ring,a+ring))
    me=bpy.data.meshes.new("cap"); me.from_pydata(vs,[],fs); o=bpy.data.objects.new("cap",me); S.collection.objects.link(o)
    o.location=loc; o.rotation_euler=rot; link(o,m); smooth(o,1); return o
def box(sz,loc,m,bev=0.02,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.scale=(sz[0]/2,sz[1]/2,sz[2]/2)
    bpy.ops.object.transform_apply(scale=True); b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=6; link(o,m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def sphere(r,loc,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=32,ring_count=16); o=bpy.context.object; o.scale=sc; link(o,m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def cyl(r,d,loc,m,rot=(0,0,0),v=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v); o=bpy.context.object; link(o,m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def torus(R,r,loc,m):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,major_segments=64,minor_segments=12); o=bpy.context.object; link(o,m); return o
def poly(pts,r,m):
    cu=bpy.data.curves.new("c","CURVE"); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new("c",cu); S.collection.objects.link(o); link(o,m); return o
def bolt(a,b,r=0.006,n=12,jit=0.04):
    a=Vector(a);b=Vector(b); pts=[]
    for i in range(n+1):
        p=a.lerp(b,i/n)
        if 0<i<n: p+=Vector((random.uniform(-jit,jit),random.uniform(-jit,jit),random.uniform(-jit,jit)*0.3))
        pts.append(p)
    poly(pts,r,BOLT)
    for k in range(2):
        i=random.randint(3,n-3); p=pts[i]; q=p+Vector((random.uniform(-0.12,0.12),random.uniform(-0.12,0.12),-0.05))
        poly([p,p.lerp(q,0.5)+Vector((0.02,-0.02,0)),q],r*0.5,BOLT)
def light(kind,loc,e,col=(1,0.95,0.9),size=1.0,target=(0,0,0)):
    l=bpy.data.lights.new("l",kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    o=bpy.data.objects.new("l",l); S.collection.objects.link(o); o.location=loc
    d=Vector(target)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,tgt,lens=50,fstop=2.8,ortho=None):
    c=bpy.data.cameras.new("c"); c.lens=lens;
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    c.sensor_width=36; c.clip_start=0.005; c.clip_end=100
    o=bpy.data.objects.new("c",c); S.collection.objects.link(o); o.location=loc
    d=Vector(tgt)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); S.camera=o
    c.dof.use_dof=True; c.dof.focus_distance=d.length; c.dof.aperture_fstop=fstop
def lights():
    light('AREA',(2.2,-2.2,3.2),430,(1,0.92,0.80),1.2)      # warm key (hard-ish -> crisp shadows)
    light('AREA',(-3.2,-0.5,2.4),260,(0.55,0.75,1.0),1.5)   # cool rim from the left
    light('AREA',(0.5,3.2,1.6),260,(0.85,0.95,1.0),1.0)     # back kicker
    light('AREA',(0,-1.5,0.2),40,(1.0,0.85,0.6),2.0)        # low warm fill (grid glow bounce)

HALO=mat("halo",(1,0.5,0.1),0.3,emis=(1.0,0.35,0.03),es=3,alpha=0.25)
HALO.blend_method='BLEND' if hasattr(HALO,'blend_method') else None
def pull(tip,cen,n=16,rad=0.40):
    """electricity visibly climbing from grid dots into the fingertip"""
    tip=Vector(tip); pts=[]
    for k in range(n):
        a=2*math.pi*k/n+random.uniform(-0.2,0.2); r=random.uniform(0.06,rad)
        pts.append(Vector((cen[0]+r*math.cos(a),cen[1]+0.8*r*math.sin(a),0.006)))
    for k,p in enumerate(pts):
        h=0.04+0.35*(p-Vector((cen[0],cen[1],0.006))).length
        side=Vector((random.uniform(-1,1),random.uniform(-1,1),0))*0.04
        c=[]
        for i in range(21):
            t=i/20; q=p.lerp(tip,t**1.2)
            q.z+=h*math.sin(math.pi*t)*(1-t*0.4)
            q+=side*math.sin(math.pi*t)+Vector((0.012*math.sin(t*25+k),0.012*math.cos(t*21+k),0.008*math.sin(t*30)))*(1-t)
            c.append(q)
        poly(c,0.0026,BOLT)
        for i in (8,14): sphere(0.005,c[i],BOLT)
    sphere(0.026,tip,HALO); sphere(0.008,tip,BOLT)
    for k in range(4): sphere(random.uniform(0.002,0.004),tip+Vector((random.uniform(-0.07,0.07),random.uniform(-0.07,0.07),random.uniform(-0.03,0.09))),BOLT)
def ripples_on_screen(p,n=3,r0=0.06,rot=(1.25,0,0)):
    for k in range(n):
        bpy.ops.mesh.primitive_torus_add(major_radius=r0+k*0.07,minor_radius=0.0035,location=p,rotation=rot,major_segments=64,minor_segments=8); link(bpy.context.object,RIP)

# ---------- shared props
PW,PH=0.76,1.58
def phone(loc=(0,0,0),rot=(0,0,0),lit=False,lock=False,glass_lift=0.0):
    body=box((PW,PH,0.08),(0,0,-0.04),BODY,0.07); body.parent=None
    sc=box((PW-0.05,PH-0.05,0.004),(0,0,0.002+glass_lift),SCRL if lit else SCR,0.05)
    cam_=box((0.18,0.05,0.006),(0,PH/2-0.08,0.004+glass_lift),PENT,0.025)
    objs=[body,sc,cam_]
    if lock:
        bpy.ops.object.text_add(location=(0,0.22,0.006)); t=bpy.context.object; t.data.body="8:14"; t.data.align_x='CENTER'; t.data.size=0.20; t.data.extrude=0.002; link(t,WHITE); objs.append(t)
        bpy.ops.object.text_add(location=(0,0.47,0.006)); t=bpy.context.object; t.data.body="Saturday, January 9"; t.data.align_x='CENTER'; t.data.size=0.035; link(t,WHITE); objs.append(t)
    e=bpy.data.objects.new("phone",None); S.collection.objects.link(e)
    for o in objs: o.parent=e
    e.location=loc; e.rotation_euler=rot; return e
def grid(n=9,sp=0.08,z=0.0,cx=0,cy=0,rows=1.0,cols=1.0,dots=True,dim=None,scan=None,tip=None,tr=0.30,pw=1.0):
    L=(n-1)*sp
    for i in range(n-1):
        for j in range(n-1):
            box((sp*0.94,sp*0.94,0.01),(cx-L/2+(i+0.5)*sp,cy-L/2+(j+0.5)*sp,z-0.012),TILE,sp*0.08)
    for i in range(n):
        y=cy-L/2+i*sp; ln=L*rows
        if ln>0: cyl(0.0035,ln+0.04,(cx-L/2+ln/2-0.02,y,z),GOLD,(0,math.pi/2,0),12)
    for i in range(n):
        x=cx-L/2+i*sp; ln=L*cols
        if ln>0: cyl(0.0030,ln+0.04,(x,cy+L/2-ln/2+0.02,z-0.006),CYAN,(math.pi/2,0,0),12)
    if dots:
        for i in range(n):
            for j in range(n):
                x=cx-L/2+i*sp; y=cy-L/2+j*sp; m=DOT; rr=0.010
                if dim and (Vector((x,y))-Vector(dim[:2])).length<dim[2]: m=DOTD; rr=0.006
                if scan is not None and abs(y-scan)<sp*0.6: rr=0.015
                sphere(rr,(x,y,z+0.004),m)
                rr_=sp*0.32; ctr=Vector((x+sp*0.5,y,z)); w=0.0; arch=[]
                if tip is not None: w=pw*math.exp(-((ctr.xy-Vector(tip[:2])).length/tr)**2)
                for k in range(13):
                    t=k/12; B=Vector((x+sp*0.5+rr_*math.cos(math.pi*t),y,z+rr_*math.sin(math.pi*t)*(1+1.2*w)))
                    if tip is not None and w>0.02: d_=(Vector(tip)-B); d_.y*=0.25; B=B+d_*min(1.0,w*1.25)*0.95*math.sin(math.pi*t)
                    arch.append(B)
                if m is DOT or w>0.05:
                    for q in range(5):
                        f_=0.62+0.085*q; off=(q-2)*0.0065
                        pts=[Vector((P.x+off*(1-math.sin(math.pi*i/12)),P.y+0.0030*(q-2),z+(P.z-z)*f_)) for i,P in enumerate(arch)]
                        poly(pts,0.00050+0.0004*w,BOLT if w>0.4 else RIP)
    return L
def finger(loc,rot,L=0.9,R=0.11):
    f=capsule(L,R,SKIN,loc,rot,bend=0.0,flat=0.92)
    # nail on top (+z local) near tip (+x)
    n=sphere(1,(L/2+R*0.15,0,R*0.82),NAIL,(R*0.75,R*0.62,R*0.14)); n.parent=f
    return f
def hotdog(loc,rot,L=0.9,R=0.075):
    h=capsule(L,R,SAUS,loc,rot,bend=-0.05,flat=1.0)
    for sg in (-1,1):
        n=sphere(R*0.22,(sg*(L/2+R*1.02),0,-0.03),SAUS,(1.3,1,1)); n.parent=h
    return h
def pen(loc,rot,L=1.2):
    e=bpy.data.objects.new("pen",None); S.collection.objects.link(e)
    b=cyl(0.028,L,(0,0,L/2+0.08),PENB); b.parent=e
    cl=box((0.012,0.02,0.32),(0.03,0,L-0.1),PENG,0.005); cl.parent=e
    bpy.ops.mesh.primitive_cone_add(radius1=0.028,radius2=0.004,depth=0.09,location=(0,0,0.035),rotation=(math.pi,0,0),vertices=24); c=bpy.context.object; link(c,PENG); c.parent=e
    for p in c.data.polygons: p.use_smooth=True
    e.location=loc; e.rotation_euler=rot; return e
def ripples(c,n=3,r0=0.05):
    for k in range(n): torus(r0+k*0.06,0.004,(c[0],c[1],c[2]+0.004),RIP)
def drop(loc,r): sphere(r,(loc[0],loc[1],loc[2]+r*0.35),WATER,(1,1,0.55))
def table(): box((8,8,0.1),(0,0,-0.6),TABLE,0.0)


# ======== v4 realistic finger + hot dog + mitten ========
def fsurf(s,th,L,R):
    tot=L/2+R; t=(s+L/2)/(L+R)                       # 0 base -> 1 tip
    r=R*(1.10-0.14*t)
    for sj,dep in ((-L*0.18,0.035),(L*0.22,0.025)):   # knuckle creases
        r*=1-dep*math.exp(-((s-sj)/(R*0.10))**2)*(0.6+0.4*math.sin(th))
    if s>L/2: r*=math.sqrt(max(0,1-((s-L/2)/R)**2))
    hf=0.86; pad=0.0
    if math.sin(th)<0: pad=0.10*R*math.exp(-((s-L*0.38)/(R*0.9))**2)*(-math.sin(th))   # fingertip pad
    return Vector((s,r*math.cos(th),r*math.sin(th)*hf-pad))
def finger(loc,rot,L=0.9,R=0.11):
    vs=[];fs=[]; n=90; ring=48; s0=-L/2-0.0; s1=L/2+R
    for i in range(n+1):
        s=s0+(s1-s0)*(1-(1-i/n)**1.0)
        for j in range(ring): vs.append(tuple(fsurf(s,2*math.pi*j/ring,L,R)))
    for i in range(n):
        for j in range(ring):
            a=i*ring+j;b=i*ring+(j+1)%ring; fs.append((a,b,b+ring,a+ring))
    tip=len(vs); vs.append((s1,0,0))
    for j in range(ring): fs.append((n*ring+j,n*ring+(j+1)%ring,tip))
    me=bpy.data.meshes.new("f"); me.from_pydata(vs,[],fs); o=bpy.data.objects.new("finger",me); S.collection.objects.link(o)
    link(o,SKIN); smooth(o,1)
    # nail plate following the surface
    nv=[];nf=[]; NU,NV=24,16; sN=L/2-0.30*R; lN=0.62*R
    for i in range(NU+1):
        u=-1+2*i/NU; w=math.sqrt(max(0.05,1-max(0,u)**4))*math.sqrt(max(0.05,1-max(0,-u)**8))
        for j in range(NV+1):
            v=(-1+2*j/NV)*w; th=math.pi/2+v*0.95
            p=fsurf(sN+u*lN,th,L,R); nrm=Vector((0,math.cos(th),math.sin(th)))
            nv.append(tuple(p+nrm*(0.0015*R/0.11+0.002*(1-v*v)*R/0.11)))
    for i in range(NU):
        for j in range(NV):
            a=i*(NV+1)+j; nf.append((a,a+1,a+NV+2,a+NV+1))
    me=bpy.data.meshes.new("n"); me.from_pydata(nv,[],nf); nl=bpy.data.objects.new("nail",me); S.collection.objects.link(nl)
    sd=nl.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.003*R/0.11; link(nl,NAIL); smooth(nl,1); nl.parent=o
    o.location=loc; o.rotation_euler=rot; return o
def hotdog(loc,rot,L=0.9,R=0.075):
    vs=[];fs=[]; n=120; ring=40; tot=L/2+R*1.25
    for i in range(n+1):
        s=-tot+2*tot*i/n; a=abs(s)
        if a<=L/2: r=R*(1+0.007*math.sin(s*41)+0.004*math.sin(s*97+1))
        elif a<=L/2+R*0.9: q=(a-L/2)/(R*0.9); r=R*math.sqrt(max(0,1-q**2.2))*(1-0.15*q)+R*0.10*q
        else: q=(a-L/2-R*0.9)/(R*0.35); r=R*0.10*(1+0.6*math.sin(q*math.pi))   # twisted tied end
        z=-0.012*R/0.075*(s/tot)**2*4
        for j in range(ring):
            t=2*math.pi*j/ring; rr=r*(1+0.003*math.sin(7*t+s*30))
            vs.append((s,rr*math.cos(t),z+rr*math.sin(t)))
    for i in range(n):
        for j in range(ring):
            a=i*ring+j;b=i*ring+(j+1)%ring; fs.append((a,b,b+ring,a+ring))
    me=bpy.data.meshes.new("hd"); me.from_pydata(vs,[],fs); o=bpy.data.objects.new("hotdog",me); S.collection.objects.link(o)
    link(o,SAUS); smooth(o,1); o.location=loc; o.rotation_euler=rot; return o
def mitten(loc,rot,sc=1.0):
    e=bpy.data.objects.new("mit",None); S.collection.objects.link(e)
    b=capsule(0.16*sc,0.15*sc,GLOVE,(0,0,0),(0,0,0),flat=0.7); b.parent=e
    t=capsule(0.10*sc,0.065*sc,GLOVE,(0.05*sc,-0.17*sc,0.10*sc),(0,-0.6,-0.9)); t.parent=e
    c=cyl(0.17*sc,0.16*sc,(-0.27*sc,0,0),CUFF,(0,math.pi/2,0),48); c.parent=e
    for k in range(9): d=sphere(0.012*sc,(random.uniform(-0.15,0.15)*sc,random.uniform(-0.12,0.12)*sc,0.19*sc),WHITEK); d.parent=e
    e.location=loc; e.rotation_euler=rot; return e


SPN=[]
def side_row(tip=None,n=15,sp=0.115,tr=0.24,x0=-0.82):
    """pure side cross-section like the reference: one row of arches, white feet, RGB strip, readout numbers"""
    PAN=mat("pan",(0.03,0.035,0.05),0.55); bump(PAN,60,0.02)
    box((3.0,0.5,0.5),(0,0.05,-0.31),PAN,0.02)
    cols=[(1,0.15,0.15),(0.2,1,0.3),(0.25,0.4,1)]
    for i in range(int(2.8/0.02)):
        c=cols[i%3]; m=mat("rg%d"%(i%3),c,0.3,emis=c,es=2.0) if i<3 else bpy.data.materials["rg%d"%(i%3)]
        box((0.011,0.01,0.011),(-1.4+i*0.02,-0.2,-0.085),m,0.002)
    for i in range(n):
        x=x0+i*sp; cen=x+sp*0.5; w=0.0
        if tip is not None: w=math.exp(-((cen-tip[0])/tr)**2)
        box((0.05,0.03,0.014),(x,-0.2,-0.012),WHITE,0.005)
        rr_=sp*0.40
        arch=[]
        for k in range(15):
            t=k/14; B=Vector((cen-sp*0.5+sp*0.5+rr_*math.cos(math.pi*(1-t))*-1 ,-0.2,0.0))
            B=Vector((x+sp*0.5+rr_*math.cos(math.pi*t),-0.2,rr_*math.sin(math.pi*t)*2.0*(1+1.2*w)))
            if tip is not None and w>0.02:
                d_=Vector(tip)-B; d_.y=0; B=B+d_*min(1.0,w*1.3)*0.9*math.sin(math.pi*t)
            arch.append(B)
        for q in range(9):
            f_=0.66+0.045*q; off=(q-4)*0.0032
            pts=[Vector((P.x+off*(1-math.sin(math.pi*i/14)),-0.2,P.z*f_)) for i,P in enumerate(arch)]
            poly(pts,0.0013+0.0005*w,BOLT if w>0.2 else GOLD)
        v=int(100-48*w) if tip is not None else 100
        bpy.ops.object.text_add(location=(x+sp*0.5,-0.2,-0.17),rotation=(math.pi/2,0,0)); tx=bpy.context.object
        tx.data.body=str(v); tx.data.align_x='CENTER'; tx.data.size=0.036; link(tx,WHITE)

def tipof(o,v):
    bpy.context.view_layer.update(); return o.matrix_world@Vector(v)

# ---------- scenes
lights()
def s1():   # hot dog touches the phone, golden ripple, screen wakes
    table(); phone(lit=True,lock=True)
    hotdog((0.42,-0.30,0.36),(0,-0.75,2.3)); ripples((0.10,-0.08,0.0))
    cam((1.15,-2.1,1.55),(0.0,-0.05,0.08),45,4)
def s2():   # pen presses hard, nothing happens
    table(); phone(lit=False)
    pen((0.05,-0.15,0.0),(0.35,0.15,0))
    for k in range(5):
        a=-0.9+0.45*k; poly([(0.05+0.09*math.cos(a),-0.15+0.09*math.sin(a),0.03),(0.05+0.16*math.cos(a),-0.15+0.16*math.sin(a),0.06)],0.004,WHITE)
    cam((0.9,-1.9,1.25),(0.05,-0.10,0.20),45,4)
def s3():   # glass lifts off, the grid of electricity underneath + spark
    table(); box((PW,PH,0.08),(0,0,-0.04),BODY,0.07)
    box((PW-0.05,PH-0.05,0.01),(0,0.05,0.42),GLASS,0.05)
    grid(n=10,sp=0.075,z=0.004)
    bolt((0.0,-0.1,0.02),(0.12,0.05,0.38),0.006,10,0.04)
    cam((1.3,-1.9,1.5),(0,0,0.15),40,5.6)
def s4():   # wires unroll: rows done, columns half-way
    grid(n=9,sp=0.14,z=0,rows=1.0,cols=0.55,dots=False)
    cam((0.95,-1.25,0.95),(0,0,0),40,4)
def s5():   # charge at every crossing + scan wave
    grid(n=9,sp=0.14,z=0,scan=-0.1)
    cam((0.95,-1.25,0.95),(0,0,0),40,4)
def s6():   # X-ray: the finger is salty water (translucent blue finger full of salt)
    f=finger((-0.25,0.0,0.30),(0,1.15,0.0),0.9,0.13); f.data.materials[0]=XRAY
    for c in f.children: c.data.materials[0]=XRAYN
    for k in range(140):
        sv=random.uniform(-0.45,0.5); th=random.uniform(0,6.283); rr=random.uniform(0,0.10)
        p=f.matrix_world @ Vector((sv,rr*math.cos(th),rr*math.sin(th)*0.85))
        if k%4==0: box((0.012,0.012,0.012),p,SALT,0.002,(random.random(),random.random(),0))
        else: sphere(random.uniform(0.004,0.008),p,SPARK)
    grid(n=9,sp=0.14,z=-0.30)
    cam((0.55,-1.45,0.30),(0.05,0,0.05),45,4)
    return
    finger((-0.55,0.05,0.25),(0,0.25,0.15),0.9,0.13)
    drop_c=Vector((0.18,-0.08,0.22)); sphere(0.17,drop_c,WATER)
    for k in range(9):
        p=drop_c+Vector((random.uniform(-0.1,0.1),random.uniform(-0.1,0.1),random.uniform(-0.1,0.1)))
        if k%3==0: box((0.028,0.028,0.028),p,SALT,0.004,(random.random(),random.random(),0))
        else: sphere(0.012,p,ION)
    cam((0.05,-1.3,0.5),(0.0,0,0.22),55,3.5)
def s7():   # finger hovers: arches next to it stretch toward the fingertip, the rest stay
    f=finger((-0.10,0.0,0.595),(0,1.25,0),0.9,0.12); tip=tipof(f,(0.56,0,-0.02))
    grid(n=15,sp=0.14,z=0,dim=(tip.x,tip.y,0.09),tip=tip,tr=0.26)
    cam((0.20,-1.0,0.34),(0.06,0,0.12),42,4)
def s8():   # the hot dog does the same
    h=hotdog((-0.08,0.0,0.52),(0,1.2,0),0.8,0.075); tip=tipof(h,(0.48,0,0.0))
    grid(n=15,sp=0.14,z=0,dim=(tip.x,tip.y,0.09),tip=tip,tr=0.26)
    cam((0.20,-1.0,0.34),(0.06,0,0.12),42,4)
def s9():   # Korea winter: red mitten holds a hot dog, taps the phone
    bg.inputs["Color"].default_value=(0.02,0.18,0.42,1)
    phone((0,0,0),(1.25,0,0),lit=True,lock=True)
    t=Vector((-0.55,0.55,0.35)).normalized(); e=bpy.data.objects.new("hand",None); S.collection.objects.link(e)
    hd=hotdog((0.20,0,0),(0,0,0),0.42,0.06); hd.parent=e
    b_=capsule(0.20,0.15,GLOVE,(-0.17,0,0),(0,0,0),flat=0.82); b_.parent=e
    th=capsule(0.09,0.06,GLOVE,(-0.02,-0.12,0.07),(0.3,0.0,-0.7)); th.parent=e
    cf=cyl(0.145,0.18,(-0.50,0,0),CUFF,(0,math.pi/2,0),48); cf.parent=e
    for k in range(14):
        d=sphere(0.010,(random.uniform(-0.33,0.0),random.uniform(-0.10,0.10),0.125),WHITEK); d.parent=e
    e.rotation_euler=t.to_track_quat('X','Z').to_euler(); e.location=Vector((0.0,-0.035,0.0))-t*0.52
    ripples_on_screen((0.0,-0.03,0.0),3,0.06)
    for k in range(190): sphere(random.uniform(0.005,0.014),(random.uniform(-1.4,1.4),random.uniform(-1.8,1.4),random.uniform(-1.6,1.6)),SNOW)
    cam((0.45,-2.7,0.35),(0.05,0,0.02),45,4)
def s10():  # pen + nail tap: dots stay lit, nothing is pulled
    grid(n=15,sp=0.14,z=0)
    pen((-0.42,0.0,0.0),(0.0,-0.30,0),0.9)
    f=finger((-0.04,0.0,0.62),(math.pi,1.25,0),0.9,0.11)
    cam((0.15,-1.35,0.30),(-0.12,0,0.16),42,4)
def s11():  # wet screen: drops pull charge, one icon presses itself
    table(); phone(lit=True)
    cols=[(0.2,0.8,0.4),(0.95,0.6,0.2),(0.9,0.3,0.5),(0.4,0.5,1.0),(1.0,0.85,0.3),(0.3,0.85,0.9)]
    k=0
    for i in range(3):
        for j in range(4):
            c=cols[k%6]; m=mat("ic%d"%k,c,0.25,coat=1,emis=c,es=(7 if k==5 else 2.2)); k+=1
            box((0.15,0.15,0.012 if k!=6 else 0.004),(-0.23+0.23*i,0.40-0.23*j,0.008),m,0.035)
    for (x,y,r) in [(0.0,-0.05,0.07),(0.23,0.17,0.055),(-0.2,-0.3,0.06),(0.15,-0.45,0.045),(-0.25,0.3,0.04),(0.28,-0.2,0.038),(0.02,0.25,0.05)]:
        drop((x,y,0.012),r*1.5); ripples((x,y,0.0),2,r*1.4)
    ripples((0.0,0.17,0.0),3,0.09)
    cam((0.75,-1.45,0.85),(0,-0.05,0.04),45,4)
def s12():  # close-up: arches reach up toward the fingertip
    f=finger((-0.10,0.0,0.58),(0,1.25,0),0.9,0.12); tip=tipof(f,(0.56,0,-0.02))
    grid(n=15,sp=0.14,z=0,dim=(tip.x,tip.y,0.09),tip=tip,tr=0.28)
    cam((0.16,-0.78,0.20),(0.10,0,0.12),45,3)

# ======== animated sample scenes (101-104): list of animations is in the commit message ========
def sm(u): u=max(0.0,min(1.0,u)); return u*u*(3-2*u)
def seg(t,a,b): return sm((t-a)/(b-a))
def lerpv(a,b,k): return Vector(a).lerp(Vector(b),k)
LENS=mat("lens",(0.02,0.03,0.05),0.05,coat=1.0,trans=0.0); RIMM=mat("rimm",(0.6,0.6,0.65),0.25,metal=1)
def phone_detail(z=0.0):
    for (y,h) in ((0.35,0.14),(0.12,0.09),(-0.05,0.09)):
        box((0.012,h,0.03),(PW/2+0.002,y,-0.045),RIMM,0.004)
    box((0.012,0.20,0.03),(-PW/2-0.002,0.30,-0.045),RIMM,0.004)
    for k,(x,y) in enumerate(((-0.14,PH/2-0.14),(0.0,PH/2-0.14),(-0.07,PH/2-0.23))):
        cyl(0.045,0.012,(x,y,0.006+z),RIMM,(0,0,0),32); cyl(0.032,0.016,(x,y,0.008+z),LENS,(0,0,0),32)
    box((0.14,0.014,0.004),(0.0,-PH/2+0.035,0.004+z),PENT,0.006)
def dust(n=40,spread=2.0,h=1.6):
    rnd=random.Random(3)
    for i in range(n):
        p=Vector((rnd.uniform(-spread,spread),rnd.uniform(-spread,spread*0.6),rnd.uniform(-0.2,h)))
        v=Vector((rnd.uniform(-0.04,0.04),rnd.uniform(-0.04,0.04),rnd.uniform(0.02,0.07)))
        sphere(rnd.uniform(0.003,0.007),p+v*(T*DUR),SPARK)
def zdir(d,up=(0,0,1)): return Vector(d).normalized().to_track_quat('X','Z').to_euler()
def wake_mat(k):
    SCRL.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=0.05+0.45*k
def a1():   # hot dog drops in, touches, ripples spread, screen wakes
    table(); wk=seg(T,0.42,0.62); wake_mat(wk); ph=phone(lit=True,lock=True); phone_detail()
    u=Vector((0.32,-0.22,0.92)).normalized(); Pc=Vector((0.10,-0.08,0.012)); L,R=0.9,0.075
    k=seg(T,0.02,0.42); P=lerpv(Pc+u*1.3,Pc,k); P.z-=0.012*seg(T,0.42,0.52)*(1-seg(T,0.52,0.7))
    h=hotdog(P+u*(L/2+R),(0,0,0),L,R); h.rotation_euler=zdir(-u)
    for q in range(3):
        kk=(T-0.42-0.07*q)/0.50
        if kk>0:
            r=0.04+0.40*sm(kk); bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=0.0035,location=(Pc.x,Pc.y,0.006),major_segments=64,minor_segments=8)
            link(bpy.context.object,RIP); bpy.context.object.scale=(1,1,1-0.0)
    dust(); cam(lerpv((1.45,-2.4,1.8),(1.0,-1.8,1.3),sm(T)),(0.0,-0.05,0.08),45,4)
def a2():   # pen presses three times, screen stays dark, pressure marks flick
    table(); wake_mat(0); phone(lit=False); phone_detail(); tp=Vector((0.05,-0.15,0.0))
    dip=lambda a:seg(T,a,a+0.06)*(1-seg(T,a+0.08,a+0.16))
    approach=seg(T,0.0,0.30); press=max(dip(0.36),dip(0.56),dip(0.76))
    z=lerp=0.55*(1-approach)+0.0+(-0.012)*press
    rot=(0.35,0.15,0); e=pen((tp.x,tp.y,z),rot,1.1)
    for a in (0.36,0.56,0.76):
        if T>a:
            for k in range(6):
                an=-0.9+0.36*k; rr=0.06+0.05*sm((T-a)/0.12)
                poly([(tp.x+rr*math.cos(an),tp.y+rr*math.sin(an),0.012),(tp.x+(rr+0.06)*math.cos(an),tp.y+(rr+0.06)*math.sin(an),0.03)],0.0035,WHITE if T-a<0.14 else DOTD)
    dust(); cam(lerpv((1.05,-2.1,1.45),(0.75,-1.6,1.05),sm(T)),(0.05,-0.10,0.16),45,4)
def a3():   # glass lifts and slides off; wire grid underneath draws itself in
    table(); box((PW,PH,0.08),(0,0,-0.04),BODY,0.07); phone_detail()
    lift=seg(T,0.05,0.6); g=box((PW-0.05,PH-0.05,0.01),(0.0+0.10*lift,0.05*lift,0.004+0.45*lift),GLASS,0.05); g.rotation_euler=(0.10*lift,0.0,-0.18*lift)
    draw=seg(T,0.25,0.85); grid(n=10,sp=0.075,z=0.004,rows=draw,cols=max(0.001,draw),dots=T>0.7)
    if 0.35<T<0.9: bolt((-0.10,-0.10,0.02),(0.10+0.10*lift,0.05,0.30+0.2*lift),0.005,10,0.04)
    dust(); cam(lerpv((1.6,-1.9,1.6),(1.1,-1.5,1.15),sm(T)),(0,0,0.12),40,5.6)
def a4():   # charge at every crossing; scan wave sweeps; electric flash at the end
    wy=-0.45+0.9*seg(T,0.0,0.85); grid(n=13,sp=0.10,z=0,scan=wy)
    if T>0.55:
        rnd=random.Random(int(T*DUR*15)); 
        for k in range(4):
            a=Vector((rnd.uniform(-0.55,0.55),rnd.uniform(-0.55,0.55),0.01)); b=a+Vector((rnd.uniform(-0.3,0.3),rnd.uniform(-0.3,0.3),0.20))
            bolt(a,b,0.004,8,0.03)
    dust(30,1.2,0.8); cam(lerpv((0.2,-1.55,0.55),(0.95,-1.2,0.95),sm(T)),(0,0,0.02),38,4)

def n105():  # wires unroll: rows, then columns
    grid(n=9,sp=0.14,z=0,rows=seg(T,0.05,0.5),cols=max(0.001,seg(T,0.4,0.9)),dots=T>0.85)
    dust(30,1.2,0.8); cam(lerpv((0.7,-1.5,0.7),(1.05,-1.2,1.0),sm(T)),(0,0,0),40,4)
def n106():  # scan wave over charge dots
    grid(n=13,sp=0.10,z=0,scan=-0.55+1.1*seg(T,0.0,0.9)); dust(30,1.2,0.8)
    cam(lerpv((1.0,-1.25,0.95),(0.25,-1.55,0.6),sm(T)),(0,0,0.02),38,4)
def n107():  # X-ray finger slides in, salt drifts
    x=-0.95+0.70*sm(T/0.6 if T<0.6 else 1); f=finger((x,0.0,0.30),(0,1.15,0.0),0.9,0.13); f.data.materials[0]=XRAY
    for c in f.children: c.data.materials[0]=XRAYN
    rnd=random.Random(5); ph=T*DUR
    for k in range(120):
        sv=rnd.uniform(-0.45,0.5); th=rnd.uniform(0,6.283); rr=rnd.uniform(0,0.10)
        p=f.matrix_world @ Vector((sv,rr*math.cos(th),rr*math.sin(th)*0.85))+Vector((0.012*math.sin(ph*2+k),0.012*math.cos(ph*1.7+k),0.008*math.sin(ph*2.3+k)))
        if k%4==0: box((0.012,0.012,0.012),p,SALT,0.002,(rnd.random(),rnd.random(),0))
        else: sphere(rnd.uniform(0.004,0.008),p,SPARK)
    grid(n=9,sp=0.14,z=-0.30); cam(lerpv((0.55,-1.45,0.30),(0.40,-1.35,0.28),sm(T)),(0.05,0,0.05),45,4)
def hov(kind,z0,z1,camA,camB,tgt,tr=0.26,lens=42):
    k=seg(T,0.05,0.75); z=z0+(z1-z0)*k
    if kind=="f": o=finger((-0.10,0.0,z),(0,1.25,0),0.9,0.12); tip=tipof(o,(0.56,0,-0.02))
    else: o=hotdog((-0.08,0.0,z),(0,1.2,0),0.8,0.075); tip=tipof(o,(0.48,0,0.0))
    grid(n=15,sp=0.14,z=0,dim=(tip.x,tip.y,0.09*k),tip=tip,tr=tr,pw=seg(T,0.2,0.8)); dust(24,1.2,0.8)
    cam(lerpv(camA,camB,sm(T)),tgt,lens,4)
def n108(): hov("f",0.95,0.595,(0.20,-1.0,0.34),(0.12,-0.92,0.30),(0.06,0,0.12))
def n109(): hov("h",0.90,0.52,(0.20,-1.0,0.34),(0.12,-0.92,0.30),(0.06,0,0.12))
def n110():  # Korea: mitten taps the phone, snow falls
    bg.inputs["Color"].default_value=(0.02,0.18,0.42,1)
    phone((0,0,0),(1.25,0,0),lit=True,lock=True)
    t=Vector((-0.55,0.55,0.35)).normalized(); e=bpy.data.objects.new("hand",None); S.collection.objects.link(e)
    hd=hotdog((0.20,0,0),(0,0,0),0.42,0.06); hd.parent=e
    b_=capsule(0.20,0.15,GLOVE,(-0.17,0,0),(0,0,0),flat=0.82); b_.parent=e
    th=capsule(0.09,0.06,GLOVE,(-0.02,-0.12,0.07),(0.3,0.0,-0.7)); th.parent=e
    cf=cyl(0.145,0.18,(-0.50,0,0),CUFF,(0,math.pi/2,0),48); cf.parent=e
    rnd=random.Random(2)
    for k in range(14):
        d=sphere(0.010,(rnd.uniform(-0.33,0.0),rnd.uniform(-0.10,0.10),0.125),WHITEK); d.parent=e
    pulse=0.5-0.5*math.cos(T*DUR*2*math.pi*0.9); gap=0.50+0.22*(1-pulse)
    e.rotation_euler=t.to_track_quat('X','Z').to_euler(); e.location=Vector((0.0,-0.035,0.0))-t*gap
    if pulse>0.7: ripples_on_screen((0.0,-0.03,0.0),3,0.06)
    rs=random.Random(4)
    for k in range(190): sphere(rs.uniform(0.004,0.011),(rs.uniform(-1.4,1.4),rs.uniform(-1.8,1.4),(rs.uniform(-1.6,1.6)-T*DUR*0.25)%3.2-1.6),SNOW)
    cam(lerpv((0.45,-2.7,0.35),(0.30,-2.4,0.40),sm(T)),(0.05,0,0.02),45,4)
def n111():  # pen + nail tap: nothing is pulled
    grid(n=15,sp=0.14,z=0); pen((-0.42,0.0,0.0),(0.0,-0.30,0),0.9)
    pulse=0.5-0.5*math.cos(T*DUR*2*math.pi*0.8); finger((-0.04,0.0,0.62-0.43*pulse),(math.pi,1.25,0),0.9,0.11)
    dust(24,1.2,0.8); cam(lerpv((0.15,-1.35,0.30),(0.05,-1.2,0.28),sm(T)),(-0.12,0,0.16),42,4)
def n112():  # wet screen: drops spread, icon presses itself
    table(); phone(lit=True)
    cols=[(0.2,0.8,0.4),(0.95,0.6,0.2),(0.9,0.3,0.5),(0.4,0.5,1.0),(1.0,0.85,0.3),(0.3,0.85,0.9)]
    k=0
    for i in range(3):
        for j in range(4):
            c=cols[k%6]; m=mat("ic%d"%k,c,0.25,coat=1,emis=c,es=(7 if k==5 else 2.2)); k+=1
            box((0.15,0.15,0.012 if k!=6 else 0.004),(-0.23+0.23*i,0.40-0.23*j,0.008),m,0.035)
    g=0.5+0.8*sm(T)
    for (x,y,r) in [(0.0,-0.05,0.07),(0.23,0.17,0.055),(-0.2,-0.3,0.06),(0.15,-0.45,0.045),(-0.25,0.3,0.04),(0.28,-0.2,0.038),(0.02,0.25,0.05)]:
        drop((x,y,0.012),r*1.5); ripples((x,y,0.0),2,r*1.4*g)
    ripples((0.0,0.17,0.0),3,0.09*g); cam(lerpv((0.75,-1.45,0.85),(0.45,-1.15,0.75),sm(T)),(0,-0.05,0.04),45,4)
def n113():  # close-up: finger descends, arches rise toward it
    k=seg(T,0.0,0.8); f=finger((-0.10,0.0,0.82-0.24*k),(0,1.25,0),0.9,0.12); tip=tipof(f,(0.56,0,-0.02))
    grid(n=15,sp=0.14,z=0,dim=(tip.x,tip.y,0.09*k),tip=tip,tr=0.28,pw=seg(T,0.1,0.8)); dust(20,1.0,0.6)
    cam(lerpv((0.16,-0.78,0.20),(0.10,-0.70,0.18),sm(T)),(0.10,0,0.12),45,3)

D2={105:n105,106:n106,107:n107,108:n108,109:n109,110:n110,111:n111,112:n112,113:n113}

{**D2,101:a1,102:a2,103:a3,104:a4,1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9,10:s10,11:s11,12:s12}[SCN]()
try:
    ng=bpy.data.node_groups.new("comp",'CompositorNodeTree'); S.compositing_node_group=ng
    ng.interface.new_socket("Image",in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=ng.nodes.new("CompositorNodeRLayers"); gl=ng.nodes.new("CompositorNodeGlare"); go=ng.nodes.new("NodeGroupOutput")
    gl.inputs["Type"].default_value='Fog Glow'; gl.inputs["Quality"].default_value='High'
    gl.inputs["Threshold"].default_value=1.0; gl.inputs["Strength"].default_value=0.55; gl.inputs["Size"].default_value=0.55; gl.inputs["Smoothness"].default_value=1.0
    ng.links.new(rl.outputs["Image"],gl.inputs["Image"]); ng.links.new(gl.outputs["Image"],go.inputs[0])
except Exception as ex: print("COMP FAIL",ex)
S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
