# alcohol / sensors video - one still per scene (SCN 1..10). Blender bpy, runs on GitHub Actions only.
import bpy, math, sys, random, os
from mathutils import Vector
SCN=int(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]); T=float(sys.argv[5]) if len(sys.argv)>5 else 0.5
random.seed(5)
DUR=float(sys.argv[6]) if len(sys.argv)>6 else 3.0
PULSE=0.6+0.4*math.sin(T*DUR*6.2832*2.5)*math.sin(T*DUR*6.2832*0.9+1.0)+0.15*math.sin(T*DUR*6.2832*7.0)
GK=1.0; EK=1.0; PG=1.0
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
# ---- load the zipper-video scientist builder (same method as zip/zscene.py)
HERE=os.path.dirname(os.path.abspath(__file__))
_av=open(os.path.join(HERE,"..","blender","avatar.py")).read()
_av=_av[:_av.index("def area(n,loc")]
_av=_av.replace("bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene","S=bpy.context.scene")
_av=_av.replace("ANG=float(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]);","ANG=0.0; OUT=''; RES=1; SMP=1;")
AV={"__name__":"avatar_ns"}
exec(compile(_av,"avatar_lib","exec"),AV)
AV["HAIR_TONES"]=[(0.010,0.010,0.013)]*5
for _m in (AV["hrd"],AV["hair"]):
    _b=_m.node_tree.nodes["Principled BSDF"]; _b.inputs["Base Color"].default_value=(0.008,0.008,0.011,1); _b.inputs["Roughness"].default_value=0.32
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o,do_unlink=True)
S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.render.image_settings.file_format='PNG'
S.view_settings.view_transform='Standard'; S.view_settings.exposure=0.0
S.cycles.sample_clamp_indirect=2.5; S.cycles.sample_clamp_direct=12; S.cycles.max_bounces=6; S.cycles.transmission_bounces=6; S.cycles.glossy_bounces=4; S.cycles.diffuse_bounces=3
try: S.view_settings.look='AgX - Medium High Contrast'
except Exception: pass

# ---------- v4: matched to reference video (sky-blue bg, realistic finger, wet macro flesh, glass sensors)
def P(n):
    x=bpy.data.materials.new(n); x.use_nodes=True; return x,x.node_tree.nodes,x.node_tree.links,x.node_tree.nodes["Principled BSDF"]
def setb(b,**k):
    for a,v in k.items(): b.inputs[a].default_value=v
def coords(nd,lk):
    tc=nd.new("ShaderNodeTexCoord"); return tc.outputs["Object"]
def bumpnode(nd,lk,b,h,st,dist):
    bp=nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=st; bp.inputs["Distance"].default_value=dist
    lk.new(h,bp.inputs["Height"]); lk.new(bp.outputs["Normal"],b.inputs["Normal"])
def skin_mat():
    m,nd,lk,b=P("skin"); setb(b,**{"Base Color":(0.30,0.13,0.075,1),"Roughness":0.42,"Subsurface Weight":0.6,"Subsurface Scale":0.02,"Coat Weight":0.15,"Coat Roughness":0.3})
    b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2)
    v=coords(nd,lk)
    w=nd.new("ShaderNodeTexWave"); w.wave_type='RINGS'; w.inputs["Scale"].default_value=60; w.inputs["Distortion"].default_value=3; w.inputs["Detail"].default_value=2; lk.new(v,w.inputs["Vector"])
    n=nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=400; n.inputs["Detail"].default_value=6; lk.new(v,n.inputs["Vector"])
    mx=nd.new("ShaderNodeMath"); mx.operation='ADD'; lk.new(w.outputs["Fac"],mx.inputs[0]); lk.new(n.outputs["Fac"],mx.inputs[1])
    n2=nd.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=6; lk.new(v,n2.inputs["Vector"])
    cr=nd.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.24,0.10,0.06,1); cr.color_ramp.elements[1].color=(0.36,0.17,0.10,1)
    lk.new(n2.outputs["Fac"],cr.inputs["Fac"]); lk.new(cr.outputs["Color"],b.inputs["Base Color"])
    bumpnode(nd,lk,b,mx.outputs[0],0.35,0.002); return m
def attr(nd,name):
    n=nd.new("ShaderNodeAttribute"); n.attribute_name=name; n.attribute_type='GEOMETRY'; return n.outputs["Fac"]
def finger_skin(glow=False):
    m,nd,lk,b=P("fskin"); setb(b,**{"Roughness":0.42,"Subsurface Weight":0.6,"Subsurface Scale":0.02,"Coat Weight":0.10,"Coat Roughness":0.3})
    b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2)
    v=coords(nd,lk); W=attr(nd,"wd"); B=attr(nd,"bl")
    w=nd.new("ShaderNodeTexWave"); w.wave_type='RINGS'; w.inputs["Scale"].default_value=70; w.inputs["Distortion"].default_value=4; w.inputs["Detail"].default_value=2; lk.new(v,w.inputs["Vector"])
    n=nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=500; n.inputs["Detail"].default_value=6; lk.new(v,n.inputs["Vector"])
    mx=nd.new("ShaderNodeMath"); mx.operation='ADD'; lk.new(w.outputs["Fac"],mx.inputs[0]); lk.new(n.outputs["Fac"],mx.inputs[1])
    wr=nd.new("ShaderNodeTexWave"); wr.wave_type='BANDS'; wr.bands_direction='Y'; wr.inputs["Scale"].default_value=90; wr.inputs["Distortion"].default_value=6; lk.new(v,wr.inputs["Vector"])   # joint creases
    n2=nd.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=5; lk.new(v,n2.inputs["Vector"])
    cr=nd.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.22,0.09,0.055,1); cr.color_ramp.elements[1].color=(0.38,0.18,0.10,1); lk.new(n2.outputs["Fac"],cr.inputs["Fac"])
    m1=nd.new("ShaderNodeMix"); m1.data_type='RGBA'; m1.inputs["B"].default_value=(0.70,0.11,0.08,1); lk.new(B,m1.inputs["Factor"]); lk.new(cr.outputs["Color"],m1.inputs["A"])
    cl=nd.new("ShaderNodeMath"); cl.operation='MULTIPLY'; cl.use_clamp=True; cl.inputs[1].default_value=2.5; lk.new(W,cl.inputs[0])
    m2=nd.new("ShaderNodeMix"); m2.data_type='RGBA'; m2.inputs["B"].default_value=(0.32,0.005,0.012,1); lk.new(cl.outputs[0],m2.inputs["Factor"]); lk.new(m1.outputs["Result"],m2.inputs["A"])
    lk.new(m2.outputs["Result"],b.inputs["Base Color"]); lk.new(cl.outputs[0],b.inputs["Coat Weight"])
    if glow:
        e=nd.new("ShaderNodeMath"); e.operation='MULTIPLY'; e.inputs[1].default_value=3.0*EK; lk.new(cl.outputs[0],e.inputs[0])
        nz=nd.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=38; nz.inputs["Detail"].default_value=9; nz.inputs["Distortion"].default_value=1.2; lk.new(v,nz.inputs["Vector"])
        rp=nd.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position=0.40; rp.color_ramp.elements[1].position=0.62; lk.new(nz.outputs["Fac"],rp.inputs["Fac"])
        bm_=nd.new("ShaderNodeMath"); bm_.operation='MULTIPLY'; lk.new(B,bm_.inputs[0]); lk.new(rp.outputs["Color"],bm_.inputs[1])
        pm=nd.new("ShaderNodeMath"); pm.operation='MULTIPLY'; pm.inputs[1].default_value=PULSE*2.2*GK; lk.new(bm_.outputs[0],pm.inputs[0])
        ad=nd.new("ShaderNodeMath"); ad.operation='ADD'; lk.new(e.outputs[0],ad.inputs[0]); lk.new(pm.outputs[0],ad.inputs[1])
        lk.new(ad.outputs[0],b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value=(1,0.06,0.015,1)
    inv=nd.new("ShaderNodeMath"); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.0; lk.new(cl.outputs[0],inv.inputs[1])
    h1=nd.new("ShaderNodeMath"); h1.operation='ADD'; lk.new(mx.outputs[0],h1.inputs[0]); lk.new(wr.outputs["Fac"],h1.inputs[1]); h1.inputs[1].default_value=0.0
    h2=nd.new("ShaderNodeMath"); h2.operation='MULTIPLY'; lk.new(h1.outputs[0],h2.inputs[0]); lk.new(inv.outputs[0],h2.inputs[1])
    bumpnode(nd,lk,b,h2.outputs[0],0.55,0.0025); return m
def nail_mat():
    m,nd,lk,b=P("nailm"); setb(b,**{"Roughness":0.22,"Coat Weight":0.35,"Coat Roughness":0.08,"Subsurface Weight":0.25})
    U=attr(nd,"nu"); V=attr(nd,"nv")
    u2=nd.new("ShaderNodeMath"); u2.operation='POWER'; u2.inputs[1].default_value=2.0; lk.new(U,u2.inputs[0])
    ou=nd.new("ShaderNodeMath"); ou.operation='SUBTRACT'; ou.inputs[0].default_value=1.0; ou.use_clamp=True; lk.new(u2.outputs[0],ou.inputs[1])
    vv=nd.new("ShaderNodeMath"); vv.operation='MULTIPLY'; vv.inputs[1].default_value=-3.0; lk.new(V,vv.inputs[0])
    vs=nd.new("ShaderNodeMath"); vs.operation='SUBTRACT'; vs.inputs[1].default_value=1.2; vs.use_clamp=True; lk.new(vv.outputs[0],vs.inputs[0])
    lu=nd.new("ShaderNodeMath"); lu.operation='MULTIPLY'; lu.use_clamp=True; lk.new(vs.outputs[0],lu.inputs[0]); lk.new(ou.outputs[0],lu.inputs[1])
    mm=nd.new("ShaderNodeMix"); mm.data_type='RGBA'; mm.inputs["A"].default_value=(0.52,0.24,0.19,1); mm.inputs["B"].default_value=(0.86,0.66,0.60,1); lk.new(lu.outputs[0],mm.inputs["Factor"]); lk.new(mm.outputs["Result"],b.inputs["Base Color"])
    wv=nd.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='X'; wv.inputs["Scale"].default_value=260; wv.inputs["Distortion"].default_value=2.5; lk.new(coords(nd,lk),wv.inputs["Vector"])
    bumpnode(nd,lk,b,wv.outputs["Fac"],0.35,0.0008)
    return m
def flesh_mat(hot=0.0):
    m,nd,lk,b=P("flesh%d"%int(hot*10)); setb(b,**{"Roughness":0.2,"Subsurface Weight":0.4,"Coat Weight":0.45,"Coat Roughness":0.08})
    v=coords(nd,lk)
    mp=nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.5,1.5,7); lk.new(v,mp.inputs["Vector"])
    n=nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=9; n.inputs["Detail"].default_value=14; n.inputs["Distortion"].default_value=1.5; lk.new(mp.outputs[0],n.inputs["Vector"])
    cr=nd.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements
    base=(0.34,0.008,0.014) if hot<0.5 else (0.50,0.07,0.005); hi=(0.78,0.17,0.09) if hot<0.5 else (0.95,0.34,0.04)
    e[0].position=0.42; e[0].color=(*base,1); e[1].position=0.60; e[1].color=(*hi,1)
    lk.new(n.outputs["Fac"],cr.inputs["Fac"]); lk.new(cr.outputs["Color"],b.inputs["Base Color"])
    bumpnode(nd,lk,b,n.outputs["Fac"],0.6,0.01); return m
def glass_mat(n,col,em=0.0):
    m,nd,lk,b=P(n); setb(b,**{"Base Color":(*col,1),"Roughness":0.04,"Transmission Weight":1.0,"IOR":1.25,"Coat Weight":1.0})
    if em: setb(b,**{"Emission Color":(*col,1),"Emission Strength":em})
    return m
def solid(n,col,r=0.3,em=0.0,emc=None,coat=0.5):
    m,nd,lk,b=P(n); setb(b,**{"Base Color":(*col,1),"Roughness":r,"Coat Weight":coat})
    if em: setb(b,**{"Emission Color":(*(emc or col),1),"Emission Strength":em})
    return m
M=dict(skin=skin_mat(), flesh=flesh_mat(0), fleshhot=flesh_mat(1),
 shell=glass_mat("shell",(0.38,0.66,0.74)), core=solid("core",(0.74,0.80,0.84),0.22,coat=0.9),
 shellhot=glass_mat("shellhot",(1.0,0.62,0.28),em=0.35), corehot=solid("corehot",(1,0.93,0.80),0.2,em=1.4,emc=(1,0.88,0.65)),
 gel=glass_mat("gel",(0.85,0.95,1.0)), gelblue=glass_mat("gelblue",(0.35,0.85,0.85),em=0.3),
 nail=solid("nail",(0.42,0.20,0.15),0.3,coat=0.25), cut=solid("cut",(0.45,0.02,0.02),0.3,coat=1.0),
 cutglow=solid("cutglow",(1,0.35,0.05),0.2,em=12,emc=(1,0.35,0.05)),
 bottle=solid("bottle",(0.95,0.95,0.93),0.35,coat=0.6), steel=solid("steel",(0.7,0.72,0.75),0.2,coat=0.3),
 flame=solid("flame",(1,0.18,0.01),0.3,em=1.6,emc=(1,0.14,0.01),coat=0), flamec=solid("flamec",(1,0.55,0.05),0.3,em=3,emc=(1,0.5,0.04),coat=0), flameb=solid("flameb",(0.2,0.4,1),0.3,em=3,emc=(0.2,0.4,1),coat=0),
 chili=solid("chili",(0.75,0.04,0.03),0.18,coat=1.0), leaf=solid("leaf",(0.10,0.40,0.14),0.4),
 dish=solid("dish",(0.8,0.9,1.0),0.05,coat=0.0), cell=solid("cell",(0.95,0.70,0.45),0.35,coat=0.6), cellw=solid("cellw",(0.95,0.78,0.55),0.3,coat=0.8), nucl=solid("nucl",(0.45,0.15,0.25),0.3,coat=0.5),
 line=solid("line",(1,0.6,0.15),0.3,em=4,emc=(1,0.5,0.1),coat=0), alarm=solid("alarm",(1,0.08,0.05),0.3,em=7,emc=(1,0.08,0.05)),
 haze=solid("haze",(1,0.12,0.03),0.5,em=1.6,emc=(1,0.10,0.02),coat=0), blood=solid("blood",(0.30,0.005,0.008),0.06,coat=1.0), merc=solid("merc",(0.9,0.1,0.05),0.2,em=3,emc=(1,0.1,0.05)), tick=solid("tick",(0.1,0.1,0.12),0.4))

def _alpha(m,a):
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=a
    try: m.surface_render_method='BLENDED'
    except Exception: pass
_alpha(M["dish"],0.18); _alpha(M["cellw"],0.55)
def link(o): S.collection.objects.link(o); return o
def smooth(o,lv=2):
    bpy.ops.object.shade_smooth(); s=o.modifiers.new("s","SUBSURF"); s.levels=lv; s.render_levels=lv
def sph(n,c,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=64,ring_count=32); o=bpy.context.object; o.name=n; o.scale=sc
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def cyl(n,p0,p1,r,m,v=64):
    p0=Vector(p0); p1=Vector(p1); d=p1-p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d.length,location=(p0+p1)/2)
    o=bpy.context.object; o.name=n; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def cam(loc,tgt,lens=50,fstop=2.8,drift=True,roll=0.0):
    c=bpy.data.cameras.new("cam"); c.lens=lens; c.sensor_width=36; c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    L_=Vector(loc); G_=Vector(tgt)
    if drift: L_=L_+(G_-L_)*(0.22*(0.5-T)); L_.x+=0.06*(T-0.5)
    loc=tuple(L_)
    o=bpy.data.objects.new("cam",c); link(o); o.location=loc
    d=Vector(tgt)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); o.rotation_euler.rotate_axis('Z',math.radians(roll)); c.dof.focus_distance=d.length; S.camera=o
def area(n,loc,tgt,e,size,col):
    l=bpy.data.lights.new(n,"AREA"); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new(n,l); link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def lights(t=(0,0,0),k=1.0):
    area("key",(t[0]+2.0,t[1]-1.0,t[2]+1.1),t,260*k,3.0,(1,0.93,0.85))
    area("fill",(t[0]-2.0,t[1]-1.0,t[2]+0.3),t,25*k,3,(0.7,0.85,1.0))
    area("rim",(t[0],t[1]+2.0,t[2]+1.5),t,150*k,1.5,(0.8,0.9,1.0))
def world():
    S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True
    bg=S.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value=(0.054,0.44,0.77,1); bg.inputs["Strength"].default_value=1.0

# ---------- props
def finger(tip=(0,0,0),length=1.6,r=0.17,glow=False,gel=False,cut=True):
    import bmesh
    t=Vector(tip); NR=540
    rings=[]   # (y, rho)
    for i in range(40): y=-length+(length-3*r)*i/40; rings.append((y,r))
    for i in range(220): y=-3*r+2*r*i/220; rings.append((y,r))
    for i in range(91): ph=(math.pi/2)*i/90; rings.append((-r+r*math.sin(ph), max(r*math.cos(ph),1e-5)))
    th_c=math.radians(138); yc=-0.45*r; al=0.5
    bm=bmesh.new(); lw=bm.verts.layers.float.new("wd"); lb=bm.verts.layers.float.new("bl")
    nb=bmesh.new(); lu_=nb.verts.layers.float.new("nu"); lv_=nb.verts.layers.float.new("nv")
    sm_=lambda x: max(0.0,min(1.0,x))
    V=[]; NV={}
    for i,(y,rho) in enumerate(rings):
        row=[]
        knuck=1.0+0.045*math.exp(-((y+2.35*r)/(0.35*r))**2)+0.012*math.sin(y*9)  # distal joint bulge + soft taper
        for j in range(NR):
            th=2*math.pi*j/NR; c=math.cos(th); sn=math.sin(th); zf=0.88 if sn>0 else 0.78
            m=knuck; wv=0.0; bl_=0.0
            x0=rho*c; u=x0/(0.62*r); v=(y+1.05*r)/(0.88*r); e=u*u+v*v
            if sn>0.15:
                band=sm_(1-abs(e-1.15)/0.45)
                m+=0.05*band*(1.7 if v<-0.45 else 1.0)
                if e<1.0: m-=0.012
            if cut:
                d=th-th_c; d=(d+math.pi)%(2*math.pi)-math.pi
                dy=(y-yc)/(0.50*r); da=d/0.055
                a1=dy*math.cos(al)+da*math.sin(al); a2=-dy*math.sin(al)+da*math.cos(al)
                q2=a1*a1+a2*a2
                q2+=0.10*math.sin(7*a1+1.0)*math.sin(5*a2+2.0)*min(1.0,q2)
                if q2<1.0: m-=0.10*(1-q2)**0.5
                elif q2<3.0: m+=0.035*sm_(1-(q2-1)/2.0)
                wv=sm_((1-q2)*4); bl_=sm_(1-q2/7.0)**1.3
            X=rho*m*c; Z=rho*m*sn*zf
            vt=bm.verts.new((t.x+X,t.y+y,t.z+Z)); vt[lw]=wv; vt[lb]=bl_; row.append(vt)
            if sn>0.2 and e<=1.0 and rho>0.2*r:
                k=1.0+0.02/ max(1e-6,1.0)*1.0
                nv=nb.verts.new((t.x+rho*(knuck+0.009)*c,t.y+y,t.z+rho*(knuck+0.009)*sn*zf)); nv[lu_]=u; nv[lv_]=v; NV[(i,j)]=nv
        V.append(row)
    for i in range(len(rings)-1):
        for j in range(NR):
            bm.faces.new((V[i][j],V[i][(j+1)%NR],V[i+1][(j+1)%NR],V[i+1][j]))
            ks=[(i,j),(i,(j+1)%NR),(i+1,(j+1)%NR),(i+1,j)]
            if all(k in NV for k in ks): nb.faces.new([NV[k] for k in ks])
    for f in bm.faces: f.smooth=True
    for f in nb.faces: f.smooth=True
    me=bpy.data.meshes.new("finger"); bm.to_mesh(me); bm.free(); fo=bpy.data.objects.new("finger",me); link(fo); me.materials.append(finger_skin(glow))
    mn=bpy.data.meshes.new("nail"); nb.to_mesh(mn); nb.free(); no=bpy.data.objects.new("nail",mn); link(no); mn.materials.append(nail_mat())
    cc=(t.x+r*math.cos(th_c),t.y+yc,t.z+0.88*r*math.sin(th_c))
    bl_m=M["blood"]
    def flat(n,th_,y_,rad,a,b,c):   # flattened blob lying on the surface, aligned to its normal
        o=sph(n,(t.x+r*rad*math.cos(th_),t.y+y_,t.z+0.88*r*rad*math.sin(th_)),r,bl_m,(a,b,c)); o.rotation_euler=(0,math.pi/2-th_,0); return o
    for k in range(0 if SCN in (11,13) else 40):   # wide wet blood streak running down from the cut
        u=k/39.0; thk=th_c+math.radians(8+46*u); yk=yc-r*(0.05+0.7*u)
        flat("trk",thk,yk,0.965,0.030*(1-0.5*u),0.040*(1-0.4*u),0.03)
    thk=th_c+math.radians(56)
    if SCN not in (11,13): flat("bdrop",thk,yc-0.80*r,0.97,0.035,0.045,0.04)
    for k in range(0):   # blood filling the cut floor (flat, glossy, follows the cut axis)
        flat("pool",th_c+random.uniform(-0.03,0.03),yc+r*(-0.55+0.37*k),0.835,0.11,0.30,0.02)
    if gel:   # translucent gel patch hugging the skin around the cut, bubbles sit on it (like the reference)
        def surf(dth,y_,lift):
            th_=th_c+dth; yy=min(y_,-0.02*r)
            rh=r if yy<=-r else r*math.sqrt(max(1e-4,1-((yy+r)/r)**2))
            rad=1.0+lift
            return (t.x+rh*rad*math.cos(th_),t.y+yy,t.z+0.88*rh*rad*math.sin(th_))
        gb=bmesh.new(); NU,NV=40,60; G=[]
        for a in range(NU+1):
            u=-1+2*a/NU; row=[]
            for b_ in range(NV+1):
                v=-1+2*b_/NV; e_=u*u+v*v; sc_=1.0/math.sqrt(e_) if e_>1.0 else 1.0
                uu=u*sc_*PG*0.80; vv=v*sc_*PG*0.80; q=min(1.0,uu*uu+vv*vv)/max(1e-6,(0.80*PG)**2) if PG>0.01 else 1.0
                lift=0.006+0.050*(1-min(1.0,q))**0.7
                row.append(gb.verts.new(surf(uu*0.34,yc+vv*0.62*r,lift)))
            G.append(row)
        for a in range(NU):
            for b_ in range(NV):
                gb.faces.new((G[a][b_],G[a+1][b_],G[a+1][b_+1],G[a][b_+1]))
        for f_ in gb.faces: f_.smooth=True
        me_=bpy.data.meshes.new("gelpatch"); gb.to_mesh(me_); gb.free(); go=bpy.data.objects.new("gelpatch",me_); link(go); me_.materials.append(M["gel"])
        rnd=random.Random(3)
        for k in range(46):
            ang=rnd.uniform(0,6.283); rr=math.sqrt(rnd.random())*0.85
            u=math.cos(ang)*rr*PG*0.80; v=math.sin(ang)*rr*PG*0.80; q=min(1.0,(u*u+v*v)/max(1e-6,(0.80*PG)**2)) if PG>0.01 else 1.0
            rb=r*rnd.choice([0.010,0.013,0.017,0.024,0.032])*(0.4+0.6*PG)
            if PG>0.02: sph("gb",surf(u*0.34,yc+v*0.62*r,0.006+0.050*(1-q)**0.7+0.008),rb,M["gel"],(1,1,0.75))
    return fo
def gel_drop(c,r=0.08):
    sph("drop",c,r,M["gel"],(1,1,1.25))
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r*0.55,radius2=r*0.10,depth=r*1.5,location=(c[0],c[1],c[2]+r*1.55)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(M["gel"])
    for i in range(12): sph("bub",(c[0]+random.uniform(-0.55,0.55)*r,c[1]+random.uniform(-0.4,0.4)*r,c[2]+random.uniform(-0.8,0.7)*r),random.uniform(0.004,0.011),M["gel"],(1,1,random.uniform(1,2.2)))
    cyl("strand",(c[0],c[1],c[2]+r*2.2),(c[0],c[1],c[2]+r*3.0),r*0.12,M["gel"])
def bottle_nozzle(x,y,z):
    cyl("bneck",(x,y,z),(x,y,z+0.25),0.12,M["bottle"]); bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=0.12,radius2=0.03,depth=0.18,location=(x,y,z-0.09),rotation=(math.pi,0,0))
    o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(M["bottle"]); cyl("tip",(x,y,z-0.18),(x,y,z-0.24),0.025,M["steel"])
def flesh_field(hot=False,size=4.0):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,0)); o=bpy.context.object; o.name="flesh"
    o.rotation_euler=(math.radians(90),0,0)
    sd=o.modifiers.new("s","SUBSURF"); sd.subdivision_type='SIMPLE'; sd.levels=5; sd.render_levels=5
    tx=bpy.data.textures.new("ft","CLOUDS"); tx.noise_scale=0.55; tx.noise_depth=3
    dp=o.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=0.8; dp.mid_level=0.5
    tx2=bpy.data.textures.new("ft2","STUCCI"); tx2.noise_scale=0.25
    dp2=o.modifiers.new("d2","DISPLACE"); dp2.texture=tx2; dp2.strength=0.06
    bpy.ops.object.shade_smooth(); o.data.materials.append(M["fleshhot"] if hot else M["flesh"]); return o
def sensor(c,r,hot=False):
    sph("shell",c,r,M["shellhot"] if hot else M["shell"])
    sph("core",(c[0],c[1]-r*0.15,c[2]),r*0.45,M["corehot"] if hot else M["core"])
def gel_smear(pts):
    for (x,y,z,s) in pts: sph("smear",(x,y,z),s,M["gelblue"],(1.6,0.4,1.0))
def thermo(x,y,z,t,s=1.0):
    cyl("tube",(x,y,z),(x,y,z+0.8*s),0.035*s,M["gel"]); sph("bulb",(x,y,z),0.06*s,M["merc"])
    cyl("merc",(x,y,z),(x,y,z+max(0.05,(t-30)/16*0.7)*s),0.016*s,M["merc"])
    for k in range(8): cyl("tick",(x+0.04*s,y-0.02*s,z+0.08*s+k*0.085*s),(x+0.07*s,y-0.02*s,z+0.08*s+k*0.085*s),0.004*s,M["tick"])
def scientist(x,y,sc=1.0,arm_up=True):
    coat=AV["cmat"]("coat",(0.93,0.93,0.95),"n",0.7,220,0.4); pn=AV["cmat"]("pn",(0.16,0.18,0.28),"n",0.85,900,0.4)
    hb=AV["hair"].node_tree.nodes["Principled BSDF"]; hb.inputs["Base Color"].default_value=(0.012,0.012,0.015,1); hb.inputs["Roughness"].default_value=0.35
    fig=AV["person"]("sc_",x,y,sc,coat,pn,AV["hair"],AV["skin"],glasses=True,coat=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(("cyc","Circle")): bpy.data.objects.remove(o,do_unlink=True)
    for mt in bpy.data.materials:
        if mt.use_nodes and any(k in mt.name.lower() for k in ("hair","hrd","hr","cap")) and "chr" not in mt.name.lower():
            for nn in mt.node_tree.nodes:
                if nn.bl_idname=="ShaderNodeBsdfPrincipled": nn.inputs["Base Color"].default_value=(0.008,0.008,0.011,1)
                if nn.bl_idname=="ShaderNodeValToRGB":
                    for el in nn.color_ramp.elements: el.color=(0.01,0.01,0.014,1)
    print("MATS",[mt.name for mt in bpy.data.materials])
    if arm_up: fig["arm"][1].rotation_euler=(math.radians(-float(arm_up)),0,math.radians(14))
    return fig
def hand_tip():
    bpy.context.view_layer.update()
    c=[o for o in bpy.data.objects if o.name.startswith(("sc_ftip1","sc_fing1"))] or [o for o in bpy.data.objects if o.name.startswith("sc_palm1")]
    return max((o.matrix_world.translation for o in c),key=lambda v:v.z)
def chili(base,L=0.30,tilt=0.35):
    b=Vector(base); cu=bpy.data.curves.new("chili","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.03; cu.bevel_resolution=8
    sp=cu.splines.new('POLY'); sp.points.add(24)
    for i,p_ in enumerate(sp.points):
        u=i/24; p_.co=(b.x+math.sin(u*2.2)*L*tilt, b.y, b.z+u*L, 1); p_.radius=(0.55+0.9*math.sin(min(1,u*1.6)*math.pi/1.6)) if u<0.9 else 0.15
    o=bpy.data.objects.new("chili",cu); link(o); cu.materials.append(M["chili"])
    sph("calyx",(b.x,b.y,b.z-0.002),0.026,M["leaf"],(1,1,0.5)); cyl("cstem",(b.x,b.y,b.z),(b.x-0.012,b.y,b.z-0.06),0.007,M["leaf"])
def flame(x,y,z0,h=0.5):
    tx=bpy.data.textures.new("fl_t","CLOUDS"); tx.noise_scale=0.35
    def blob(n,c,sc,m,st):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=48,location=c); o=bpy.context.object; o.name=n; o.scale=sc; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
        sd=o.modifiers.new("s","SUBSURF"); sd.levels=2; dp=o.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=st; dp.mid_level=0.5
        return o
    blob("fl_out",(x,y,z0+0.22),(0.11,0.09,0.30),M["flame"],0.5)
    blob("fl_mid",(x,y,z0+0.15),(0.08,0.065,0.20),M["flamec"],0.3)
    sph("flb",(x,y,z0+0.03),0.065,M["flameb"],(1.3,1,0.6))
    for dx,dz,rr in [(-0.16,0.42,0.012),(0.15,0.50,0.009),(0.05,0.62,0.007)]: sph("spark",(x+dx,y,z0+dz),rr,M["flamec"])

# ---------- scenes (shot list copied from the reference video; Blender sensor-fit is on the long side, so width = 20/lens * distance)
SENS=[(0.08,0.45,0.13),(-0.2,0.05,0.12),(0.2,-0.2,0.14),(-0.12,-0.5,0.10),(0.25,0.62,0.09)]
def s1():   # gel drop hanging over the cut fingertip, extreme close-up
    world(); finger(); gel_drop((-0.03-0.09*T*T,-0.08-0.01*T,0.40-0.30*T*T),0.045); bottle_nozzle(-0.03,-0.08,0.66)
    lights((0,0,0.2)); cam((-0.50,-0.58,0.72),(-0.045,-0.09,0.10),lens=50,fstop=2.4)
def s2():   # scientist wincing, holding up the glowing fingertip
    world(); scientist(0,0,1.0,arm_up=125); t=hand_tip(); sph("tipglow",(t.x,t.y-0.01,t.z+0.008),0.008,M["cutglow"]); sph("halo",(t.x,t.y-0.01,t.z+0.008),0.020,M["flame"])
    lights((0.1,0,1.2)); cam((0.15,-1.6,1.3),(0.12,0,1.25),lens=50,fstop=2.8)
def s3():   # burning sensation: the area around the cut flares up red and flickers (no fire, no blobs)
    world(); finger(glow=True)
    lights((0,0,0.2),0.9); cam((-0.46,-0.52,0.62),(0.06,-0.06,0.08),lens=58,fstop=2.2)
def s4():   # macro inside the cut: wet red flesh, glass sensors
    world(); flesh_field(); random.seed(2)
    for (x,z,r) in SENS: sensor((x,-0.28,z),r)
    lights((0,-0.3,0),1.0); cam((0.0,-1.8,0.0),(0.0,-0.28,-0.05),lens=40,fstop=2.0)
def s5():   # gel (turquoise) creeping between the sensors
    world(); flesh_field()
    for (x,z,r) in SENS: sensor((x,-0.28,z),r)
    gel_smear([(-0.25,-0.22,0.4,0.12),(-0.3,-0.22,0.0,0.10),(0.0,-0.24,0.15,0.08),(-0.2,-0.22,-0.35,0.10)])
    lights((0,-0.3,0),1.0); cam((-0.1,-1.7,0.2),(0.0,-0.25,0.0),lens=40,fstop=2.0)
def s6():   # scientist holding a chili pepper, lit sensor beside him
    world(); scientist(0.0,0,1.0,arm_up=100)
    t=hand_tip(); chili((t.x,t.y-0.02,t.z-0.04),0.30,0.3)
    sensor((0.44,-0.2,0.80),0.10,hot=True)
    lights((0,0,1.2)); cam((0.2,-2.4,1.05),(0.2,0,1.05),lens=50,fstop=2.8)
def s7():   # lab dish with ONE cell, thermometer 42 -> 34
    world(); d=cyl("dish",(0,0,-0.03),(0,0,0.02),0.55,M["dish"],96); bpy.ops.mesh.primitive_torus_add(major_radius=0.55,minor_radius=0.02,location=(0,0,0.03)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(M["dish"]); sph("cell",(0,0,0.07),0.17,M["cellw"],(1,1,0.55)); sph("nucleus",(0.03,-0.02,0.09),0.065,M["nucl"],(1,1,0.8))
    for _i in range(7): sph("org",(random.uniform(-0.1,0.1),random.uniform(-0.08,0.08),0.08),0.012,M["nucl"]); sph("adrop",(0,0,0.55),0.06,M["gel"],(1,1,1.2))
    thermo(0.52,0.1,0.0,34,0.9)
    lights((0,0,0.1),0.9); cam((0.0,-2.4,1.3),(0,0,0.15),lens=40,fstop=3.2)
def s8():   # 37 degrees is enough: sensors glow orange-white, flesh turns orange
    world(); flesh_field(hot=True)
    for (x,z,r) in SENS: sensor((x,-0.30,z),r,hot=True)
    lights((0,-0.3,0),0.7); cam((0.0,-1.8,0.0),(0.0,-0.28,-0.05),lens=40,fstop=2.0)
def s9():   # glowing nerve signal racing up + alarm
    world(); flesh_field(hot=True)
    pts=[(-0.25,-0.35,-0.55),(-0.1,-0.4,-0.15),(0.05,-0.35,0.2),(0.2,-0.4,0.55)]
    def bez(t_):
        return tuple(sum(c*w for c,w in zip(cs,((1-t_)**3,3*t_*(1-t_)**2,3*t_*t_*(1-t_),t_**3))) for cs in zip(*pts))
    cu=bpy.data.curves.new("nerve","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.012; cu.bevel_resolution=6
    sp=cu.splines.new('POLY'); sp.points.add(39)
    for i,p_ in enumerate(sp.points):
        x_,y_,z_=bez(i/39); p_.co=(x_,y_,z_,1); p_.radius=0.5+i/39*1.2
    link(bpy.data.objects.new("nerve",cu)); cu.materials.append(M["line"])
    for k in (4,10,16,22,28,34): x_,y_,z_=bez(k/39); sph("bead",(x_,y_-0.01,z_),0.022+0.0006*k,M["line"])
    sph("alarm",(0.22,-0.45,0.50),0.07,M["alarm"]); sensor((-0.15,-0.32,-0.5),0.09,hot=True)
    lights((0,-0.3,0),0.6); cam((0.0,-1.7,0.0),(0.0,-0.3,0.0),lens=40,fstop=2.8)
def s10():  # back to the finger: gel on top, cut glowing orange underneath
    world(); finger(glow=True,gel=True)
    lights((0,0,0.2),0.9); cam((-0.46,-0.52,0.62),(0.07,-0.06,0.08),lens=58,fstop=2.0)

world_done=None
def s11():  # dive-in 1: macro of the gel film with bubbles over the slit, reddened skin
    world(); finger(glow=True,gel=True)
    for i in range(26): sph("gbub",(-0.126+random.uniform(-0.05,0.05),-0.077+random.uniform(-0.10,0.10),0.115+random.uniform(0,0.02)),random.uniform(0.002,0.008),M["gel"])
    lights((0,0,0.2),0.9); cam((-0.40,-0.26,0.26),(-0.13,-0.08,0.11),lens=70,fstop=7.0)
def canyon_mat():
    m,nd,lk,b=P("canyon"); setb(b,**{"Roughness":0.18,"Coat Weight":0.9,"Coat Roughness":0.05,"Subsurface Weight":0.5})
    b.inputs["Subsurface Radius"].default_value=(1.0,0.3,0.15)
    g=nd.new("ShaderNodeNewGeometry"); sp=nd.new("ShaderNodeSeparateXYZ"); lk.new(g.outputs["Position"],sp.inputs[0])
    ab=nd.new("ShaderNodeMath"); ab.operation='ABSOLUTE'; lk.new(sp.outputs["X"],ab.inputs[0])
    sc=nd.new("ShaderNodeMath"); sc.operation='MULTIPLY'; sc.inputs[1].default_value=1.6; lk.new(ab.outputs[0],sc.inputs[0])
    mp=nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(14,1.2,14); lk.new(g.outputs["Position"],mp.inputs["Vector"])
    n=nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=6; n.inputs["Detail"].default_value=12; n.inputs["Distortion"].default_value=0.6; lk.new(mp.outputs[0],n.inputs["Vector"])
    ad=nd.new("ShaderNodeMath"); ad.operation='ADD'; lk.new(sc.outputs[0],ad.inputs[0]); lk.new(n.outputs["Fac"],ad.inputs[1]); ad.inputs[1].default_value=0.0
    mx=nd.new("ShaderNodeMath"); mx.operation='MULTIPLY'; mx.inputs[1].default_value=0.35; lk.new(n.outputs["Fac"],mx.inputs[0])
    sm=nd.new("ShaderNodeMath"); sm.operation='ADD'; lk.new(sc.outputs[0],sm.inputs[0]); lk.new(mx.outputs[0],sm.inputs[1])
    cr=nd.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements
    e[0].position=0.05; e[0].color=(0.38,0.01,0.02,1); e[1].position=0.80; e[1].color=(1.0,0.50,0.36,1)
    e2=cr.color_ramp.elements.new(0.38); e2.color=(0.78,0.10,0.08,1)
    lk.new(sm.outputs[0],cr.inputs["Fac"]); lk.new(cr.outputs["Color"],b.inputs["Base Color"])
    vr=nd.new("ShaderNodeTexVoronoi"); vr.inputs["Scale"].default_value=140; lk.new(g.outputs["Position"],vr.inputs["Vector"])
    bumpnode(nd,lk,b,vr.outputs["Distance"],0.25,0.002)
    return m
def s12():  # dive-in 2: inside the slit - two smooth walls, peach at the lips going deep red, wet, with gel sheets and bubbles
    world(); cm=canyon_mat()
    for sd in (-1,1):
        bpy.ops.mesh.primitive_plane_add(size=3.0,location=(sd*0.55,0.8,0)); o=bpy.context.object; o.rotation_euler=(math.radians(90),0,math.radians(-sd*20))
        m_=o.modifiers.new("sub","SUBSURF"); m_.subdivision_type='SIMPLE'; m_.levels=6; m_.render_levels=6
        tx=bpy.data.textures.new("cw%d"%sd,"CLOUDS"); tx.noise_scale=0.6; tx.noise_depth=4
        dp=o.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=0.12; dp.mid_level=0.5
        bpy.ops.object.shade_smooth(); o.data.materials.append(cm)
    rnd=random.Random(8)
    for k in range(3):
        o=sph("sheet",(rnd.uniform(-0.15,0.15),-0.1+0.25*k,rnd.uniform(-0.2,0.2)),0.3,M["gel"],(0.55,0.02,0.45)); o.rotation_euler=(0.2*k,0,0.4*k)
    for k in range(40): sph("bb",(rnd.uniform(-0.4,0.4),rnd.uniform(-0.3,0.9),rnd.uniform(-0.45,0.45)),rnd.uniform(0.004,0.02),M["gel"])
    lights((0,-0.3,0.15),0.7); cam((0.0,-1.0,0.12+0.1*(0.5-T)),(0.0,0.5,0.0),lens=40,fstop=3.2)
def s13():  # drop landed: gel patch + red flush; camera swings round and dives into the cut
    world(); finger(glow=True,gel=True)
    e=T*T*(3-2*T)
    P0=Vector((-0.58,-0.58,0.72)); P1=Vector((-0.31,-0.19,0.23)); G0=Vector((-0.12,-0.09,0.10)); G1=Vector((-0.13,-0.078,0.115))
    ang=math.radians(-35*(1-e)); R=(P0-G0); Rr=Vector((R.x*math.cos(ang)-R.y*math.sin(ang),R.x*math.sin(ang)+R.y*math.cos(ang),R.z))
    P=(G0+Rr)*(1-e)+P1*e; G=G0*(1-e)+G1*e
    lights((0,0,0.2),0.9); cam(tuple(P),tuple(G),lens=50+12*e,fstop=4.0,drift=False,roll=18*e)

# ================= MOTION SCENES (SCN 21..30): T = 0..1 over 3 seconds, real object motion =================
def ease(x): return x*x*(3-2*x)
def seg(a,b): return max(0.0,min(1.0,(T-a)/(b-a)))
M["txt"]=solid("txt",(1,1,1),0.4,em=2.0,coat=0)
M["flash"]=solid("flash",(1,0.05,0.01),0.3,em=5,emc=(1,0.06,0.01),coat=0)
M["nerve"]=solid("nerve",(0.95,0.88,0.65),0.25,coat=0.9)
M["kettle"]=solid("kettle",(0.85,0.08,0.05),0.18,coat=1.0)
def label(txt,loc,size=0.12):
    bpy.ops.object.text_add(location=loc,rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.body=txt; o.data.size=size; o.data.extrude=0.004; o.data.align_x='CENTER'; o.data.materials.append(M["txt"]); return o
def kettle(kx,y,z,sc=1.0):
    sph("kbody",(kx,y,z),0.30*sc,M["kettle"],(1,0.9,0.95)); sph("klid",(kx,y,z+0.27*sc),0.12*sc,M["kettle"],(1,0.9,0.4)); sph("kknob",(kx,y,z+0.36*sc),0.035*sc,M["steel"])
    cyl("kspout",(kx-0.22*sc,y,z+0.02*sc),(kx-0.46*sc,y,z+0.20*sc),0.05*sc,M["kettle"])
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17*sc,minor_radius=0.02*sc,location=(kx+0.30*sc,y,z+0.07*sc),rotation=(math.pi/2,0,0)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(M["tick"])
    return (kx-0.46*sc,z+0.20*sc)
def steam(tx,y,tz,n=14,rate=6.0):
    for k in range(n):
        a=(T*rate+k/n)%1.0; sph("st",(tx-0.06*a+0.02*math.sin(k*5+a*6),y-0.02,tz+1.0*a),0.018+0.07*a,M["gel"])
def gauge(x,y,z,t,sc,txt=True):
    thermo(x,y,z,t,sc)
    if txt: label("%d°C"%round(t),(x,y-0.05,z+0.85*sc+0.08*sc),0.11*sc)
def n1():
    global GK,EK
    GK=3.0*ease(seg(0.5,0.75)); EK=0.05+0.95*seg(0.5,0.7)
    world(); finger(glow=True,gel=(T>0.5)); bottle_nozzle(-0.03,-0.08,0.66)
    if T<0.5:
        u=T/0.5; gel_drop((-0.03-0.09*u*u,-0.08-0.01*u,0.40-0.30*u*u),0.045)
    else:
        fl=math.sin(math.pi*seg(0.5,0.8))
        if fl>0.02: sph("flash",(-0.125,-0.10,0.115),0.012+0.03*fl,M["flash"],(1,1,0.5)); sph("flash2",(-0.125,-0.10,0.115),0.02+0.06*fl,M["haze"],(1,1,0.4))
    lights((0,0,0.2),0.9); cam((-0.50+0.10*T,-0.58,0.62),(-0.08,-0.09,0.10),lens=50,fstop=2.4,drift=False)
def n2():
    world(); fig=scientist(0,0,1.0,arm_up=90+35*ease(seg(0,0.4))); t=hand_tip(); g=ease(seg(0.1,0.9))
    sph("tipglow",(t.x,t.y-0.01,t.z+0.008),0.004+0.012*g,M["cutglow"]); sph("halo",(t.x,t.y-0.01,t.z+0.008),0.010+0.045*g,M["flame"])
    lights((0.1,0,1.2)); cam((0.15,-1.9+0.5*ease(T),1.3),(0.12,0,1.25),lens=50,fstop=2.8,drift=False)
def n3():
    global GK,EK
    g=ease(seg(0,0.35))*(1-ease(seg(0.5,0.67))); GK=3.2*g; EK=0.05+0.9*g
    world(); finger(glow=True)
    lights((0,0,0.2),0.9); cam((-0.46+0.2*T,-0.52,0.62),(0.06,-0.06,0.08),lens=58,fstop=2.2,drift=False)
def n4():
    world(); flesh_field(); kx=1.5-1.65*ease(seg(0.05,0.6)); tip=kettle(kx,-0.55,-0.62,0.7)
    if kx<1.3: steam(tip[0],-0.55,tip[1],16,5.0)
    for i,(x,z,r) in enumerate(SENS): sensor((x,-0.28,z),r,hot=(tip[0]<x+0.25 and T>0.25))
    gauge(-0.20,-0.55,-0.20,30+12*ease(seg(0.15,0.85)),0.5)
    lights((0,-0.3,0),1.0); cam((0.0,-3.0+1.2*ease(T),0.3-0.3*ease(T)),(0.0,-0.28,-0.05),lens=40,fstop=2.0,drift=False)
def n5():
    world(); flesh_field()
    tg=[(-0.20,0.05,1),(-0.12,-0.50,3),(0.08,0.45,0)]; touched={}
    for i,(tx,tz,si) in enumerate(tg):
        a=0.08+0.2*i; u=ease(seg(a,a+0.45)); x=-1.3+(tx-0.13+1.3)*u; z=0.3*(1-u)+tz*u-0.05
        for k in range(5): sph("dr",(x-0.07*k,-0.31,z+0.01*k),0.05*(1-0.13*k),M["gelblue"],(1.5,0.5,1.0))
        if u>0.97: touched[si]=i
    for i,(x,z,r) in enumerate(SENS): sensor((x,-0.28,z),r,hot=(i in touched and int(T*22+i)%2==0))
    lights((0,-0.3,0),1.0); cam((-0.1,-1.7+0.2*T,0.2),(0.0,-0.25,0.0),lens=40,fstop=2.0,drift=False)
def n6():
    world(); fig=scientist(0.35,0,1.0,arm_up=60+40*ease(seg(0,0.35))); t=hand_tip(); chili((t.x,t.y-0.02,t.z-0.04),0.30,0.3)
    on=T>0.38; sensor((1.15,-0.2,0.85),0.10,hot=on)
    if on:
        env=ease(seg(0.38,0.5))*(0.88+0.12*math.sin(T*90)); sph("halo",(1.15,-0.12,0.85),0.05+0.10*env,M["haze"]); sph("halo2",(1.15,-0.16,0.85),0.03+0.05*env,M["flash"])
    px=-2.0+1.65*ease(seg(0.2,0.65)); coat=AV["cmat"]("coat2",(0.9,0.85,0.7),"n",0.7,220,0.4); pn=AV["cmat"]("pn2",(0.18,0.2,0.3),"n",0.85,900,0.4)
    pt=AV["person"]("pt_",px,0,1.0,coat,pn,AV["hair"],AV["skin"],glasses=False,coat=True)
    h=ease(seg(0.55,0.75)); sh=math.sin(T*55)*math.radians(5)*h
    fig["arm"][-1].rotation_euler=(-math.radians(60)*h+sh,math.radians(25)*h,0)
    pt["arm"][1].rotation_euler=(-math.radians(60)*h-sh,-math.radians(25)*h,0)
    lights((0.1,0,1.2)); cam((0.40,-3.6,1.1),(0.40,0,1.1),lens=35,fstop=3.0,drift=False)
def n7():
    world(); d=cyl("dish",(0,0,-0.03),(0,0,0.02),0.55,M["dish"],96); bpy.ops.mesh.primitive_torus_add(major_radius=0.55,minor_radius=0.02,location=(0,0,0.03)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(M["dish"])
    w=1.0+0.18*math.sin(seg(0.3,0.7)*math.pi*3)*(1-seg(0.3,0.9)) if T>0.3 else 1.0
    sph("cell",(0,0,0.07),0.17,M["cellw"],(w,w,0.55*w)); sph("nucleus",(0.03,-0.02,0.09),0.065,M["nucl"],(1,1,0.8))
    for _i in range(7): sph("org",(random.uniform(-0.1,0.1),random.uniform(-0.08,0.08),0.08),0.012,M["nucl"])
    if T<0.3:
        u=T/0.3; sph("adrop",(0,0,0.95-0.82*u*u),0.06,M["gel"],(1,1,1.2))
    t=42-8*ease(seg(0.3,1.0)); gauge(0.52,0.1,0.0,t,0.9)
    lights((0,0,0.1),0.9); cam((0.0,-2.4,1.3-0.25*T),(0.1,0,0.15),lens=40,fstop=3.2,drift=False)
def n8():
    world(); flesh_field(hot=True)
    for i,(x,z,r) in enumerate(SENS): sensor((x,-0.30,z),r,hot=(T>0.5+0.09*i))
    t=30+7*ease(seg(0.05,0.55)); x0,y0,z0,sc=-0.20,-0.55,-0.66,0.5
    gauge(x0,y0,z0,t,sc); h34=4/16*0.7*sc
    cyl("redline",(x0-0.09*sc,y0-0.02,z0+h34),(x0+0.09*sc,y0-0.02,z0+h34),0.008,M["alarm"],16)
    lights((0,-0.3,0),0.7); cam((0.0,-1.8+0.2*T,0.0),(0.0,-0.28,-0.05),lens=40,fstop=2.0,drift=False)
def n9():
    world(); flesh_field(hot=True)
    pts=[(-0.25,-0.35,-0.55),(-0.1,-0.4,-0.15),(0.05,-0.35,0.2),(0.2,-0.4,0.55)]
    def bez(t_): return tuple(sum(c*w for c,w in zip(cs,((1-t_)**3,3*t_*(1-t_)**2,3*t_*t_*(1-t_),t_**3))) for cs in zip(*pts))
    cu=bpy.data.curves.new("nerve","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.022; cu.bevel_resolution=8
    sp=cu.splines.new('POLY'); sp.points.add(39)
    for i,p_ in enumerate(sp.points):
        x_,y_,z_=bez(i/39); p_.co=(x_,y_,z_,1); p_.radius=0.5+i/39*1.0
    link(bpy.data.objects.new("nerve",cu)); cu.materials.append(M["nerve"])
    u=ease(seg(0.0,0.83))
    for k in range(7):
        uu=max(0.0,u-0.035*k); x_,y_,z_=bez(uu); sph("pulse",(x_,y_-0.012,z_),max(0.012,0.06-0.007*k),M["line"])
    sensor((-0.28,-0.32,-0.62),0.09,hot=True)
    on=(u>0.93 and int(T*16)%2==0)
    sph("alarm",(0.22,-0.45,0.50),0.07 if on else 0.05,M["alarm"] if on else M["cut"])
    lights((0,-0.3,0),0.6); cam((0.0,-1.7+0.15*T,0.0),(0.0,-0.3,0.0+0.05*T),lens=40,fstop=2.8,drift=False)
def n10():
    global GK,EK
    GK=1.0; EK=0.5
    world(); finger(glow=True,gel=True); bottle_nozzle(-0.106,-0.077,0.66); gel_drop((-0.106,-0.077,0.40),0.045)
    def lerp(a,b,u): return tuple(x+(y-x)*u for x,y in zip(a,b))
    A=((-0.25,-0.15,0.16),(-0.108,-0.072,0.092),62); B=((-2.3,-1.4,1.1),(0.0,-0.6,0.1),40); C=((-0.50,-0.56,0.60),(-0.07,-0.08,0.09),50)
    if T<0.5: u=ease(T/0.5); a,b=A,B
    else: u=ease((T-0.5)/0.5); a,b=B,C
    lights((0,0,0.2),0.9); cam(lerp(a[0],b[0],u),lerp(a[1],b[1],u),lens=a[2]+(b[2]-a[2])*u,fstop=3.0,drift=False)

# ================= REFERENCE-STYLE 10s SAMPLE (SCN 51..54): smooth continuous camera, T=0..1 over DUR seconds =================
def lin(a,b,u): return tuple(x+(y-x)*u for x,y in zip(a,b))
def sm(u): return 0.5*u+0.5*u*u*(3-2*u)   # mostly constant speed, gentle ease
def m1():
    global GK,EK,PG
    ts=T*DUR; land=2.9
    PG=ease(max(0.0,min(1.0,(ts-land)/0.55))) if ts>land else 0.0
    GK=3.0*ease(max(0.0,min(1.0,(ts-land-0.1)/0.5))); EK=0.05+0.95*max(0.0,min(1.0,(ts-land-0.1)/0.5))
    world(); finger(glow=True,gel=(ts>land)); NX,NY=-0.106,-0.077
    bottle_nozzle(NX,NY,0.66)
    if ts<land:
        if ts<0.8:
            g=ts/0.8; sph("dropgrow",(NX,NY,0.405-0.03*g),0.006+0.040*g,M["gel"],(1,1,1.0+0.25*g)); cyl("neck",(NX,NY,0.42),(NX,NY,0.405+0.02),0.012*(1-g)+0.004,M["gel"],24)
        else:
            u=(ts-0.8)/(land-0.8); z=0.375-(0.375-0.098)*u*u; st=1.0+0.35*u; gel_drop((NX,NY,z),0.043)
    else:
        fl=math.sin(math.pi*max(0.0,min(1.0,(ts-land)/0.7)))
        if fl>0.02: sph("flash",(NX,NY-0.005,0.094),0.015+0.05*fl,M["flash"],(1,1,0.5)); sph("flash2",(NX,NY-0.005,0.094),0.03+0.09*fl,M["haze"],(1,1,0.4))
    lights((0,0,0.2),0.9); u=sm(T); cam(lin((-0.50,-0.56,0.60),(-0.40,-0.42,0.42),u),lin((-0.07,-0.08,0.09),(-0.106,-0.077,0.09),u),lens=50+10*u,fstop=2.6,drift=False)
def m2():
    global GK,EK
    GK=2.6; EK=0.9; world(); finger(glow=True,gel=True); lights((0,0,0.2),0.9)
    e=sm(T); P0=Vector((-0.40,-0.42,0.42)); P1=Vector((-0.25,-0.15,0.16)); G0=Vector((-0.106,-0.077,0.09)); G1=Vector((-0.108,-0.072,0.092))
    ang=math.radians(-28*e); R=(P0-G0); Rr=Vector((R.x*math.cos(ang)-R.y*math.sin(ang),R.x*math.sin(ang)+R.y*math.cos(ang),R.z)); P=(G0+Rr)*(1-e)+P1*e; G=G0*(1-e)+G1*e
    cam(tuple(P),tuple(G),lens=60+14*e,fstop=4.0,drift=False,roll=14*e)
def m3():
    world()
    for sd in (-1,1):
        bpy.ops.mesh.primitive_plane_add(size=4.0,location=(sd*0.50,0.8,0)); o=bpy.context.object; o.rotation_euler=(math.radians(90),0,math.radians(-sd*14))
        mm=o.modifiers.new("sub","SUBSURF"); mm.subdivision_type='SIMPLE'; mm.levels=5; mm.render_levels=5
        tx=bpy.data.textures.new("cw%d"%sd,"CLOUDS"); tx.noise_scale=0.55; tx.noise_depth=3
        dp=o.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=0.6; dp.mid_level=0.5
        tx2=bpy.data.textures.new("cs%d"%sd,"STUCCI"); tx2.noise_scale=0.25
        dp2=o.modifiers.new("d2","DISPLACE"); dp2.texture=tx2; dp2.strength=0.06
        bpy.ops.object.shade_smooth(); o.data.materials.append(M["flesh"])
    rnd=random.Random(8)
    for k in range(3): o=sph("sheet",(rnd.uniform(-0.15,0.15),-0.1+0.3*k,rnd.uniform(-0.2,0.2)),0.3,M["gel"],(0.55,0.02,0.45)); o.rotation_euler=(0.2*k,0,0.4*k)
    for k in range(40): sph("bb",(rnd.uniform(-0.4,0.4),rnd.uniform(-0.3,1.2),rnd.uniform(-0.45,0.45)),rnd.uniform(0.004,0.02),M["gel"])
    lights((0,-0.2,0.1),1.1); u=sm(T); cam((0.0,-0.9+1.0*u,0.10-0.05*u),(0.0,0.7+1.0*u,0.0),lens=40,fstop=3.2,drift=False)
def m4():
    world(); flesh_field(); ts=T*DUR
    for i,(x,z,r) in enumerate(SENS): sensor((x,-0.28,z),r,hot=(i==0 and T>0.82))
    rg=random.Random(4)
    for k in range(16):
        u=max(0.0,min(1.0,T*1.4-0.03*k)); sph("gg",(-0.60+0.45*u+0.035*k+rg.uniform(-0.03,0.03),-0.25,0.58-0.55*u-0.045*k+rg.uniform(-0.03,0.03)),rg.uniform(0.035,0.075),M["gelblue"],(1.5,0.5,1.2))
    lights((0,-0.3,0),1.0); u=sm(T); cam((0.0,-2.2+0.85*u,0.15-0.1*u),(0.0,-0.28,0.0),lens=40,fstop=2.0,drift=False)
{51:m1,52:m2,53:m3,54:m4,1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9,10:s10,11:s11,12:s12,13:s13,21:n1,22:n2,23:n3,24:n4,25:n5,26:n6,27:n7,28:n8,29:n9,30:n10}[SCN]()
S.render.filepath=OUT
bpy.ops.render.render(write_still=True)
print("ok",SCN,OUT)
