exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rice','lib.py')).read()) if False else None
import bpy, bmesh, math, os, random
from mathutils import Vector
import numpy as np
from PIL import Image, ImageDraw
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
D=os.path.dirname(os.path.abspath(__file__))
T=CT
# ---- world: deep turquoise studio
W.node_tree.nodes["Background"].inputs[0].default_value=(0.005,0.10,0.12,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.6
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,6,0),rotation=(math.pi/2,0,0)); bk=bpy.context.object
put(bk,mat("bk",(0.01,0.25,0.28),0.7,noise=0.05,nscale=20))
skin=mat("skin",(0.55,0.27,0.15),0.5,noise=0.03,nscale=90)
tiss=mat("tiss",(0.72,0.17,0.22),0.6,noise=0.05,nscale=60)
fat=mat("fat",(0.9,0.55,0.12),0.45,noise=0.05,nscale=80)
scl=mat("scl",(0.95,0.9,0.82),0.3,coat=0.4)
inner=mat("inner",(0.28,0.5,0.8),0.5,emit=(0.1,0.25,0.7),es=0.05)
retM=mat("ret",(0.75,0.2,0.28),0.45)
iris=mat("iris",(0.2,0.4,0.85),0.3,coat=0.8)
lensM=mat("lensm",(0.97,0.93,0.85),0.2,coat=1.0)
nerve=mat("nerve",(0.95,0.6,0.05),0.35,coat=0.4,emit=(1,0.5,0.05),es=0.4)
nail=mat("nail",(0.85,0.55,0.45),0.2,coat=0.8)
white=mat("white",(1,1,1),0.2); black=mat("black",(0.01,0.01,0.01),0.1,coat=1.0)
cols={'r':(0.85,0.03,0.05),'g':(0.08,0.6,0.08),'b':(0.04,0.12,0.85)}
cellM={k:mat("c"+k,v,0.3,coat=0.7,noise=0.01,nscale=300) for k,v in cols.items()}
spark=mat("spark",(1,0.9,0.4),0.3,emit=(1,0.85,0.3),es=6)

def sph(loc,sc,m,seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object
    o.scale=sc
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def halfshell(r,m,thick,zmax=None,zmin=None):
    me=bpy.data.meshes.new("sh"); bm_=bmesh.new(); bmesh.ops.create_uvsphere(bm_,u_segments=96,v_segments=64,radius=r)
    bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)
    if zmax is not None or zmin is not None:
        dv=[v for v in bm_.verts if (zmax is not None and v.co.z>zmax) or (zmin is not None and v.co.z<zmin)]
        bmesh.ops.delete(bm_,geom=dv,context='VERTS')
    bm_.to_mesh(me); o=bpy.data.objects.new("sh",me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    s=o.modifiers.new("s","SOLIDIFY"); s.thickness=thick; s.offset=-1
    return put(o,m)
def tube(pts,rad,m):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=6
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def tex_img(name,arr):
    im=Image.fromarray(arr,'RGBA'); p=f"/tmp/{name}.png"; im.save(p); return p
def screen_mat(path,es=1.4):
    m=bpy.data.materials.new("scr"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(path); t.extension='CLIP'
    em=nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value=es
    tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); o=nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(t.outputs["Color"],em.inputs[0]); nt.links.new(t.outputs["Alpha"],mx.inputs[0])
    nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); return m
def disc(path,loc,sz,es=1.4):
    bpy.ops.mesh.primitive_plane_add(size=sz,location=loc,rotation=(math.pi/2,0,0)); o=bpy.context.object
    o.data.materials.append(screen_mat(path,es)); return o


# ---------- procedural textures ----------
def light_tex():
    N=1024; im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im)
    def circ(cx,cy,r,col,a):
        l=Image.new('RGBA',(N,N),(0,0,0,0)); ImageDraw.Draw(l).ellipse([cx-r,cy-r,cx+r,cy+r],fill=col+(a,)); im.alpha_composite(l)
    circ(560,520,470,(150,170,245),255)
    circ(250,640,300,(255,110,150),235); circ(470,640,330,(90,235,150),225); circ(740,590,400,(70,130,255),225)
    circ(300,720,150,(160,250,190),230); circ(800,520,130,(255,238,170),255); circ(560,700,200,(130,215,255),150)
    g=np.array(im); y=np.arange(N)[:,None]; fade=np.clip((y-150)/350,0,1); 
    navy=np.array([35,30,110],np.float32); g[...,:3]=(navy*(1-fade[...,None])*0.8+g[...,:3]*(0.2+0.8*fade[...,None])*1.0).clip(0,255).astype(np.uint8) if False else (g[...,:3]*fade[...,None]+navy*(1-fade[...,None])*0.9+g[...,:3]*(1-fade[...,None])*0.1).clip(0,255).astype(np.uint8)
    yy,xx=np.mgrid[0:N,0:N]; g[...,3]=np.where(np.hypot(xx-N/2,yy-N/2)<N/2-4,255,0).astype(np.uint8)
    return tex_img("light",g)
def checker_tex():
    N=1024; im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im); cs=[(255,90,130),(60,170,255),(80,225,130),(255,205,50)]
    n=6; s=N//n
    for i in range(n):
        for j in range(n):
            if (i+j)%2==0: d.rounded_rectangle([i*s+10,j*s+10,(i+1)*s-10,(j+1)*s-10],34,fill=cs[(i*2+j)%4]+(245,))
    return tex_img("checker",np.array(im))
def spiral_tex():
    N=1024; y,x=np.mgrid[0:N,0:N]; dx=x-N/2; dy=y-N/2; r=np.hypot(dx,dy); th=np.arctan2(dy,dx)
    v=np.sin(th*2+r/N*30); pal=np.array([(255,100,170),(110,190,255),(255,225,120)])
    k=((v*0.5+0.5)*3).astype(int)%3; a=np.zeros((N,N,4),np.uint8); a[...,:3]=pal[k]; a[...,3]=np.where(r<N/2-4,235,0)
    cen=r<70; a[cen,:3]=255
    return tex_img("spiral",a)

def tubeN(pts,rad,m,order=4):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=8
    sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    sp.order_u=min(order,len(pts)); sp.use_endpoint_u=True
    o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def star(p,s,m=None):
    m=m or spark
    for rot in (0,math.pi/4):
        for ax in (0,1):
            o=sph(p,(s*(1 if ax==0 else 0.14),0.01,s*(0.14 if ax==0 else 1)),m,8); o.rotation_euler=(0,rot,0)


def pm(name,col,rough=0.5,sss=0.0,sss_rad=(1.0,0.4,0.25),coat=0.0,trans=0.0,ior=1.45,emit=None,es=0.0,bumps=(),spec=0.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Transmission Weight"].default_value=trans; b.inputs["IOR"].default_value=ior
    try:
        b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=sss_rad; b.inputs["Subsurface Scale"].default_value=0.05
    except Exception: pass
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    tc=nt.nodes.new("ShaderNodeTexCoord"); last=None
    for (kind,scale,strength,extra) in bumps:
        if kind=='noise':
            t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=scale; t.inputs["Detail"].default_value=12
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Fac"]
        elif kind=='voro':
            t=nt.nodes.new("ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value=scale
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Distance"]
        else:
            t=nt.nodes.new("ShaderNodeTexWave"); t.wave_type='BANDS'; t.bands_direction=extra or 'X'; t.inputs["Scale"].default_value=scale; t.inputs["Distortion"].default_value=5; t.inputs["Detail"].default_value=2
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Fac"]
        bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=strength; bm.inputs["Distance"].default_value=0.02
        nt.links.new(out,bm.inputs["Height"])
        if last is not None: nt.links.new(last,bm.inputs["Normal"])
        last=bm.outputs["Normal"]
    if last is not None: nt.links.new(last,b.inputs["Normal"])
    return m

# ---------- materials (eye world) ----------
sky=mat("sky",(0.5,0.74,0.95),0.9,emit=(0.45,0.7,0.95),es=0.6)
cloud=mat("cloud",(0.8,0.9,1.0),0.8)
pinkB=pm("pinkB",(0.92,0.46,0.5),0.55,sss=0.3,bumps=(("noise",30,0.25,None),("voro",90,0.15,None)))
fatM=pm("fatM",(0.85,0.6,0.15),0.35,sss=0.7,coat=0.3,bumps=(("noise",60,0.3,None),)); fatO=mat("fatO",(0.5,0.34,0.1),0.6)
lidO=pm("lidO",(0.55,0.28,0.17),0.5,sss=0.4,bumps=(("noise",300,0.4,None),("voro",200,0.2,None))); lidI=pm("lidI",(0.6,0.15,0.17),0.4,sss=0.3,coat=0.3)
musM=pm("musM",(0.5,0.08,0.1),0.4,sss=0.3,coat=0.3,bumps=(("wave",60,0.6,"Z"),("noise",40,0.2,None))); outl=mat("outl",(0.25,0.08,0.1),0.7)
sclM=pm("sclM",(0.8,0.74,0.65),0.3,sss=0.25,coat=0.5,bumps=(("noise",120,0.1,None),))
inM=pm("inM",(0.72,0.86,0.95),0.35,sss=0.3,coat=0.25,emit=(0.55,0.75,0.92),es=0.45,bumps=(("noise",50,0.25,None),("voro",120,0.12,None)))
retS=mat("retS",(1.0,0.45,0.35),0.4,coat=0.4)
irisM=pm("irisM",(0.12,0.28,0.6),0.25,coat=0.9,bumps=(("wave",80,0.5,"Z"),("noise",30,0.3,None)))
lensC=pm("lensC",(0.95,0.9,0.7),0.05,coat=1.0,trans=0.9,ior=1.42)
nerveM=pm("nerveM",(0.85,0.6,0.12),0.35,sss=0.5,coat=0.5,bumps=(("wave",50,0.5,"Z"),("noise",40,0.2,None)),emit=(0.9,0.5,0.05),es=0.1)
fingM=pm("fingM",(0.62,0.34,0.22),0.45,sss=0.5,coat=0.05,bumps=(("wave",140,0.6,"X"),("noise",600,0.5,None),("voro",250,0.25,None)))
nailM=pm("nailM",(0.82,0.5,0.45),0.2,sss=0.2,coat=0.8,bumps=(("wave",90,0.35,"Z"),))
cols={'r':(0.9,0.06,0.07),'g':(0.1,0.65,0.12),'b':(0.06,0.25,0.92)}
cellM={k:pm("c"+k,v,0.3,sss=0.5,coat=0.9,bumps=(("noise",200,0.08,None),)) for k,v in cols.items()}
spark=mat("spark",(1,0.95,0.6),0.3,emit=(1,0.9,0.4),es=8)


EYEROOT=bpy.data.objects.new('eyeroot',None); bpy.context.collection.objects.link(EYEROOT)
def build_world(press=0.0,rubx=0.0,itch=False,closed=0.0):
    # back planes
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1.4,-1.5)); p=bpy.context.object; p.scale=(14,8,1); p.rotation_euler=(math.pi/2,0,0); put(p,pinkB)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1.38,4.5)); p=bpy.context.object; p.scale=(14,5,1); p.rotation_euler=(math.pi/2,0,0); put(p,sky)
    rr=random.Random(2)
    for (x,z,sx,sz) in ((-2.0,2.5,0.7,0.14),(2.1,3.1,0.8,0.16),(0.9,3.7,0.5,0.1)): sph((x,1.34,z),(sx,0.03,sz),cloud,16)
    # orbital fat: irregular lobules separated by thin septa
    rr=random.Random(2)
    fatM=[pm("lob%d"%i,c,0.35,sss=1.0,coat=0.6,bumps=(("noise",45,0.35,None),("voro",16,0.2,None))) for i,c in enumerate(((1.0,0.86,0.45),(0.98,0.8,0.36),(1.0,0.9,0.55)))]
    def lobule(x,z):
        for k in range(rr.randint(4,6)):
            ox,oz=rr.uniform(-0.26,0.26),rr.uniform(-0.2,0.2); r_=rr.uniform(0.09,0.17)
            o=sph((x+ox,1.05,z+oz),(r_*rr.uniform(0.9,1.3),0.12,r_*rr.uniform(0.8,1.1)),rr.choice(fatM),18)
            o.rotation_euler=(0,rr.uniform(0,3),0)
    MP=[]
    for sx_ in (-1,1):
        for a_ in range(62,-80,-10): MP.append((sx_*1.3*math.cos(math.radians(a_)),1.3*math.sin(math.radians(a_))))
        for k_ in range(10): MP.append((sx_*(0.9-0.06*k_*1.0),-1.4-0.12*k_*6))
    row=0
    zz_=-0.2
    while zz_>-6.2:
        xx_=-3.6+(0.28 if row%2 else 0.0)
        while xx_<3.7:
            x,z=xx_+rr.uniform(-0.04,0.04),zz_+rr.uniform(-0.04,0.04)
            ok=math.hypot(x,z)>1.7 and not (abs(x+0.25*math.sin(z))<0.55 and z<-0.9) and not (z>-0.1 and abs(x)<2.0)
            if ok and all(math.hypot(x-p[0],z-p[1])>0.38 for p in MP): lobule(x,z)
            xx_+=0.72
        zz_-=0.5; row+=1
    # muscles around the ball
    musP=pm("musP",(0.9,0.42,0.42),0.35,sss=0.8,coat=0.4,bumps=(("noise",80,0.3,None),))
    musD=pm("musD",(0.72,0.2,0.24),0.4,sss=0.6,coat=0.3)
    musB=mat("musB",(0.5,0.14,0.16),0.6)
    tend=pm("tend",(0.98,0.94,0.88),0.3,sss=0.3,coat=0.6,bumps=(("noise",90,0.15,None),))
    angs=(12,2,-10,-24,-40,-58,-74)
    for sx in (-1,1):
        endp=(sx*0.62 if sx<0 else -0.12, 0.2 if sx<0 else 0.6, -1.55)
        def path(off,rb=1.17):
            P=[(sx*(rb+off)*math.cos(math.radians(a_)),-0.05,(rb+off)*math.sin(math.radians(a_))) for a_ in angs]
            P.append((endp[0]+off*0.5,endp[1],endp[2]-abs(off)*0.2)); return P
        tubeN(path(0.0),0.09,musB)
        for fi in range(9):
            off=(fi-4)*0.036
            tubeN([(p[0],p[1]-0.045,p[2]) for p in path(off)],0.03,musP if fi%2==0 else musD)
        # tendon: white strands fanning onto the globe
        for fi in range(7):
            off=(fi-3)*0.05; fan=(fi-3)*6
            Q=[(sx*(1.04+0.0*abs(off))*math.cos(math.radians(a_+fan)),-0.06,(1.04)*math.sin(math.radians(a_+fan))) for a_ in (38,30,22,14,10)]
            Q=[(sx*(1.16)*math.cos(math.radians(12)),-0.08,1.16*math.sin(math.radians(12)))]+[(sx*1.045*math.cos(math.radians(a_+fan)),-0.06,1.045*math.sin(math.radians(a_+fan))) for a_ in (32,44,56)]
            o=tubeN(Q,0.02,tend); 
            try: o.parent=EYEROOT
            except Exception: pass
    _b0=set(bpy.data.objects.keys())
    # ball: back shell + rim
    halfshell(1.0,sclM,0.06); halfshell(0.94,pm("chor",(0.6,0.32,0.3),0.4,coat=0.4),0.02); halfshell(0.92,inM,0.012)
    bpy.ops.mesh.primitive_torus_add(location=(0,0,0),rotation=(math.pi/2,0,0),major_radius=0.97,minor_radius=0.045,major_segments=96); put(bpy.context.object,sclM)
    rv2=random.Random(5)
    for k in range(16):
        ph=math.radians(rv2.uniform(-80,80)); pts=[]
        for i in range(9):
            a_=0.1+i*0.2+rv2.uniform(-0.02,0.02); ph2=ph+0.25*math.sin(i*1.3+k)*0.2+ph*i*0.04
            pts.append((0.915*math.sin(a_)*math.sin(ph2),0.915*math.sin(a_)*math.cos(ph2)*0.98,-0.915*math.cos(a_)))
        tubeN(pts,0.006,mat("vess",(0.55,0.03,0.05),0.4,coat=0.6),order=4)
    # cornea dome, iris, lens
    cg=halfshell(0.6,pm("glass",(0.95,0.97,1.0),0.02,coat=1.0,trans=1.0,ior=1.376),0.02,zmin=0.25); cg.location=(0,0,0.58)
    tubeN([(-0.62*0.98,0.0,0.8),(-0.35,0.0,1.03),(0,0.0,1.1),(0.35,0.0,1.03),(0.62*0.98,0.0,0.8)],0.012,sclM)
    for sx in (-1,1):
        o=sph((sx*0.5,0.0,0.74),(0.3,0.08,0.085),irisM,24); o.rotation_euler=(0,sx*math.radians(-12),0)
    sph((0,-0.02,0.76),(0.36,0.09,0.09),lensC,32)
    # optic nerve (golden, curving)
    NP=[(0.0,0.35,-0.95),(-0.02,0.35,-1.4),(-0.3,0.35,-2.0),(-0.6,0.35,-2.7),(-0.55,0.35,-3.6)]
    if SCN==4: NP=NP+[(-0.45,0.35,-4.2)]
    sheath=pm("sheath",(0.95,0.9,0.8),0.3,sss=0.1,coat=0.3,trans=0.92,ior=1.15,bumps=(("noise",80,0.2,None),))
    tubeN(NP,0.24,sheath)
    rf=random.Random(21)
    for k in range(30):
        ang=rf.uniform(0,6.283); rr_=rf.uniform(0.0,0.17); ox=rr_*math.cos(ang); oy=rr_*math.sin(ang)
        tubeN([(p[0]+ox,p[1]+oy,p[2]) for p in NP],0.017,pm("fib",(0.95,0.8,0.35),0.35,sss=0.4,emit=(0.9,0.6,0.1),es=0.15),order=4)
    # nerve fibre layer: pale fibres fanning from the disc over the retina
    for k in range(26):
        ph=math.radians(rf.uniform(-85,85)); pts=[]
        for i in range(8):
            a_=0.03+i*0.19; pts.append((0.918*math.sin(a_)*math.sin(ph*(0.6+0.15*i)),0.918*math.sin(a_)*math.cos(ph*(0.6+0.15*i)),-0.918*math.cos(a_)))
        tubeN(pts,0.004,mat("nfl",(1.0,0.85,0.5),0.4,emit=(1,0.8,0.4),es=0.2),order=4)
    if SCN==4:
        tubeN([(0.75,0.35,-3.1),(0.5,0.35,-3.7),(-0.45,0.35,-4.2)],0.2,sheath)
        tubeN([(-0.45,0.35,-4.2),(-0.9,0.4,-4.7),(-1.3,0.5,-5.2)],0.18,sheath); tubeN([(-0.45,0.35,-4.2),(0.2,0.4,-4.8),(0.5,0.5,-5.3)],0.18,sheath)
    # macula + vitreous strands + ciliary body + zonules
    mac=sph((0,0.905,0.0),(0.11,0.015,0.11),mat("mac",(0.9,0.6,0.15),0.4,coat=0.5),24); sph((0,0.895,0.0),(0.025,0.01,0.025),mat("fov",(0.5,0.2,0.05),0.5),12)
    for sx in (-1,1):
        sph((sx*0.74,0.08,0.58),(0.12,0.07,0.16),pm("cil",(0.25,0.1,0.06),0.4,coat=0.4,bumps=(("noise",90,0.3,None),)),20)
        for q in range(6): tubeN([(sx*0.7,0.05,0.5+q*0.03),(sx*0.5,0.02,0.7-q*0.01),(sx*0.3,0.0,0.74)],0.0035,mat("zon",(0.95,0.95,0.9),0.3),order=3)
    for k in range(10):
        p0=(rf.uniform(-0.5,0.5),rf.uniform(0.2,0.7),rf.uniform(-0.3,0.4))
        tubeN([p0,(p0[0]+rf.uniform(-.15,.15),p0[1]+0.05,p0[2]+rf.uniform(-0.3,0.3)),(p0[0]+rf.uniform(-.3,.3),p0[1]+0.1,p0[2]+rf.uniform(-.5,.5))],0.003,mat("vit",(0.9,0.95,1),0.2,trans=0.8),order=3)
    # retina strips along the inner sides with serrated inner edge
    retS=pm("retS",(0.95,0.5,0.45),0.5,sss=0.5,coat=0.2,bumps=(("noise",120,0.15,None),))
    for sx in (-1,1):
        AP=[(sx*0.9*math.cos(math.radians(a_)),0.06,0.9*math.sin(math.radians(a_))) for a_ in range(-78,28,8)]
        tubeN(AP,0.05,retS)
        for a_ in range(-76,26,4):
            ar=math.radians(a_); sph((sx*0.855*math.cos(ar),0.03,0.855*math.sin(ar)),(0.03,0.04,0.03),retS,10)
    _new=[bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in _b0]
    for o in _new: o.parent=EYEROOT
    # lid-end tear points
    for sx in (-1,1):
        bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=0.07,radius2=0.0,depth=0.2,location=(sx*1.5,-0.05,1.02),rotation=(math.pi,0,0)); put(bpy.context.object,tiss)
    # eyelid layers + lashes
    def lidz(x): return 1.22+0.05*math.sin(x*2.6)-(0.25*press)*math.exp(-((x-rubx)/0.5)**2)-0.36*closed*math.exp(-(x/1.5)**2)
    for (yy,mm,rd) in ((-0.03,lidO,0.06),(0.04,lidI,0.07)):
        pts=[(x,yy,lidz(x)-(0.0 if yy<0 else 0.07)) for x in np.linspace(-3.4,3.4,60)]
        tubeN(pts,rd,mm,order=4)
    tubeN([(x,-0.09,lidz(x)-0.2) for x in np.linspace(-2.6,2.6,40)],0.012,outl,order=4)
    rl=random.Random(7)
    for sg in (-1,1):
        for k in range(14):
            x=sg*(0.9+k*0.06+rl.uniform(-0.015,0.015)); z=lidz(x); L=rl.uniform(0.2,0.34)*(0.85+0.02*k)
            ln=sg*(0.2+0.03*k)*L*2.0
            tubeN([(x,-0.09,z),(x+ln*0.3,-0.09-0.01,z+0.6*L),(x+ln,-0.1,z+0.9*L)],0.0048,mat("lash",(0.03,0.02,0.015),0.4),order=3)
    # cornea glints so it reads as a wet eye
    gl=mat("glint",(1,1,1),0.1,emit=(1,1,1),es=3.0)
    g1=sph((-0.27,-0.05,1.0),(0.13,0.012,0.04),gl,16); g1.rotation_euler=(0,math.radians(-25),0)
    sph((0.3,-0.05,0.93),(0.035,0.01,0.035),gl,12)
    return lidz
exec(open(os.path.join(D,'finger_lib.py')).read())
FSK=skin_mat("fsk",(0.56,0.33,0.22),scale=1000,st=1.1,sss=0.3,rough=0.5,lines=0.12)
FK=41.0
def finger(x,z,tilt=-18):
    r=math.radians(tilt); c=Vector((math.sin(-r),0,math.cos(r)))
    emp=bpy.data.objects.new("fe",None); bpy.context.collection.objects.link(emp)
    L=0.095
    objs=finger_obj("fg",(0,0,0),(0,0,0),0,0) if False else None
    p1=Vector((0,0,0)); p0=c*L
    os_=finger_obj("fg",tuple(p0),tuple(p1),0.0092,0.0080,up=(0,-1,0),nail=True,curl=0.0,crease=1.3,mt=FSK)
    for o in os_: o.parent=emp
    emp.scale=(FK,FK,FK); emp.location=(x,-0.1,z)
def cell(kind,x,z,face,tilt=0.0,sq=0.0,gaze=(0.0,0.0),blink=0.0,mouth=0.0):
    K=1.3
    emp=bpy.data.objects.new("e",None); bpy.context.collection.objects.link(emp)
    prof=[(0,0),(0.15,0.02),(0.2,0.12),(0.19,0.25),(0.13,0.38),(0.05,0.47),(0,0.5)]
    prof=[(r*(1+sq*0.6),h*(1-sq*0.45)) for r,h in prof]
    objs=[lathe("c",prof,cellM[kind],loc=(0,0,0),seg=48)]
    ez=0.27*(1-sq*0.45)
    for sx in (-1,1):
        ex=sx*0.085
        objs.append(sph((ex,-0.15,ez+0.01),(0.09,0.05,0.105),white,20))
        if face in('brace',):
            for dz,ang in ((0.024,-32),(-0.024,32)):
                o=sph((ex-sx*0.012,-0.19,ez+dz),(0.036,0.01,0.01),black,8); o.rotation_euler=(0,sx*math.radians(ang),0); objs.append(o)
        else:
            gx=0.03*gaze[0]+(0.015*sx if face!='tired' else 0)*(0 if gaze!=(0.0,0.0) else 1); gz=0.02+0.04*gaze[1]
            objs.append(sph((ex+gx,-0.2,ez+gz),(0.04,0.012,0.05),black,12))
            objs.append(sph((ex+gx+0.01,-0.2,ez+gz+0.015),(0.01,0.006,0.012),white,8))
            lid=max({'tired':0.05,'calm':0.02,'awe':0.0,'shout':0.0}.get(face,0.0),0.11*blink)
            if lid>0: objs.append(sph((ex,-0.19,ez+0.07-lid*0.9),(0.082,0.025,0.05),cellM[kind],14))
    for sx in (-1,1):
        ex=sx*0.085; d={'brace':(-0.03,0.02),'shout':(0.03,0.04),'awe':(0.025,0.045),'calm':(0.0,0.0),'tired':(-0.01,0.0)}.get(face,(0,0))
        a,b=(d[0],d[1]) if sx<0 else (d[1],d[0])
        objs.append(tubeN([(ex-0.065,-0.18,ez+0.105+a),(ex,-0.19,ez+0.115+(a+b)/2),(ex+0.065,-0.18,ez+0.105+b)],0.008,black,order=3))
    mz=ez-0.12
    if face=='shout':
        objs.append(sph((0,-0.17,mz-0.01),(0.075,0.02,0.09),black,16)); objs.append(sph((0,-0.185,mz-0.05),(0.04,0.012,0.03),mat("tg",(0.9,0.3,0.4),0.5),10))
    elif face=='brace':
        objs.append(sph((0,-0.17,mz),(0.085,0.015,0.03),white,12)); objs.append(sph((0,-0.18,mz),(0.085,0.008,0.004),black,8))
    elif face=='awe':
        objs.append(sph((0,-0.17,mz),(0.03,0.012,0.03),black,10))
    elif mouth>0.05:
        objs.append(sph((0,-0.17,mz-0.01),(0.03+0.03*mouth,0.02,0.015+0.05*mouth),black,16)); objs.append(sph((0,-0.185,mz-0.03*mouth-0.012),(0.02+0.015*mouth,0.01,0.012*mouth+0.004),mat("tg",(0.9,0.3,0.4),0.5),10))
    else:
        objs.append(tubeN([(-0.045,-0.165,mz+0.015),(0,-0.175,mz-0.015),(0.045,-0.165,mz+0.015)],0.008,black,order=3))
    objs.append(sph((-0.085,-0.15,0.3*(1-sq*0.45)),(0.018,0.006,0.06),white,10))
    for o in objs: o.parent=emp
    emp.scale=(K,K,K); emp.location=(x,0.0,z); emp.rotation_euler=(0,math.radians(tilt),0); emp.parent=EYEROOT
def nerve_sparks(t):
    for k in range(5):
        u=(t*0.9+k*0.2)%1.0; z=-1.1-u*2.2; star((-0.02-0.3*u,0.1,z),0.06)
def lights():
    light('AREA',(-3.0,-5,2.2),300,(1,0.92,0.82),2.2,rot=(math.radians(60),0,math.radians(-32)))
    light('AREA',(3.5,-4,-1.0),110,(0.7,0.85,1.0),3.0,rot=(math.radians(80),0,math.radians(35)))
    light('AREA',(0,-6,-1.5),60,(1,0.9,0.8),5.0,rot=(math.radians(100),0,0))
CELLX=(-0.36,0.0,0.36)
def cells(faces,sq=0.0,gazes=None,blinks=(0,0,0),mouths=(0,0,0)):
    tilts=(-18,0,18); gazes=gazes or ((0,0),)*3
    for k,x,f,t,g,bl,mo in zip('rgb',CELLX,faces,tilts,gazes,blinks,mouths):
        zz=-math.sqrt(0.9**2-x**2)+0.03; cell(k,x,zz,f,t,sq,g,bl,mo)
def lightdisc(sz=1.15,es=0.9): disc(light_tex(),(0,0.5,0.0),sz,es)

shake=0
if SCN==1:   # rubbing + brace
    lz=build_world(press=1.0,rubx=0.3*math.sin(T*16)); fx=0.3*math.sin(T*16)
    finger(fx,lz(fx)-0.02,-18); cells(('brace','brace','brace'),0.1)
    camera(Vector((-0.15*T,-5.2+0.7*T,0.6)),Vector((0,0,0.6)),lens=40,fstop=4.0)
elif SCN==2: # fire
    lz=build_world(press=0.5,rubx=0.1); finger(0.55,lz(0.1)+0.3,-18); lightdisc(); 
    for p in ((-0.55,0.4),(0.1,0.7),(0.6,0.55),(-0.2,-0.05),(0.45,0.2)): star((p[0],0.0,p[1]),0.06)
    cells(('awe','calm','awe')); nerve_sparks(T)
    camera(Vector((0.1-0.2*T,-5.0+0.6*T,0.2)),Vector((0,0,0.2)),lens=40,fstop=4.0)
elif SCN==3: # macro cells squashed
    lz=build_world(press=1.0,rubx=0.0); finger(0.2,lz(0)-0.02,-18); cells(('brace','brace','brace'),0.3)
    camera(Vector((0.3-0.3*T,-2.4,-0.4)),Vector((0,0,-0.5)),lens=40,fstop=3.0)
elif SCN==4: # LIGHT!
    lz=build_world(); lightdisc(1.78,1.8)
    for p in ((-0.55,0.4),(0.1,0.7),(0.6,0.55)): star((p[0],0.0,p[1]),0.07)
    cells(('shout','shout','shout')); nerve_sparks(T)
    br=sph((-0.2,0.75,-6.0),(2.0,0.9,1.5),pm("brain",(0.72,0.45,0.45),0.35,sss=0.4,coat=0.6,bumps=(("noise",14,0.5,None),("voro",30,0.2,None))),64)
    tx=bpy.data.textures.new("gy","CLOUDS"); tx.noise_scale=0.22; tx.noise_depth=3
    md=br.modifiers.new("d","DISPLACE"); md.texture=tx; md.strength=0.45; md.mid_level=0.5
    sb=br.modifiers.new("s","SUBSURF"); sb.levels=1; sb.render_levels=1
    camera(Vector((0.1*T,-5.6,-1.9-0.5*T)),Vector((-0.1,0,-2.3-0.6*T)),lens=40,fstop=4.0)
elif SCN==5: # eyes shut
    lz=build_world(press=0.0,closed=1.0); lightdisc(); cells(('calm','tired','calm'))
    for p in ((-0.55,0.4),(0.1,0.7),(0.6,0.55),(-0.2,-0.05)): star((p[0],0.0,p[1]),0.06)
    camera(Vector((0.15*math.sin(T*2),-4.5,0.4)),Vector((0,0,0.4)),lens=40,fstop=4.0)
elif SCN==6: # checkerboard + spiral
    lz=build_world(); disc(checker_tex(),(-0.32,0.5,0.28),0.85,1.6); disc(spiral_tex(),(0.32,0.45,-0.05),0.85,1.5)
    for p in ((-0.55,0.4),(0.6,0.55),(0.1,0.7)): star((p[0],0.0,p[1]),0.06)
    cells(('awe','awe','calm')); nerve_sparks(T)
    camera(Vector((-0.15+0.3*T,-4.4,0.3)),Vector((0,0,0.3)),lens=40,fstop=4.0)
elif SCN==7: # conclusion
    lz=build_world(press=0.0); cells(('calm','calm','calm'))
    finger(0.25,1.45,-18)
    red=mat("red",(0.9,0.04,0.04),0.3,emit=(1,0.08,0.08),es=1.3)
    bpy.ops.mesh.primitive_torus_add(location=(0.25,-0.8,2.0),rotation=(math.pi/2,0,0),major_radius=1.0,minor_radius=0.12); put(bpy.context.object,red)
    box("bar",(0.25,-0.8,2.0),(1.8,0.24,0.24),red,0.03,rot=(0,math.radians(45),0))
    camera(Vector((0.0,-6.4+0.3*T,1.0)),Vector((0.15,0,1.0)),lens=40,fstop=4.0)
elif SCN==9:  # story timeline (seconds, TS env)
    t=float(os.environ.get("TS","0"))
    def sm(a,b,x): 
        u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
    rub=0.0 if t<0.64 else (0.12+0.2*sm(1.4,3.4,t))*math.sin((t-0.64)*(9+4*sm(1.4,4.9,t)))
    pr=0.35+0.2*sm(0.5,1.4,t)+0.45*sm(1.4,4.2,t)-0.35*sm(4.96,5.6,t)
    squash=0.12*sm(3.0,4.9,t)*(1+0.2*math.sin(t*30))*(1-sm(4.96,5.1,t))+0.05*math.exp(-(max(0,t-4.96))*5)*math.sin((t-4.96)*22)*(t>4.96)
    EYEROOT.scale=(1+0.5*squash,1,1-squash); EYEROOT.location=(0.15*rub,0,-0.2*pr); EYEROOT.rotation_euler=(0,0.03*rub,0)
    lz=build_world(press=pr,rubx=rub); finger(rub,lz(rub)-0.02,-18)
    glow=sm(4.96,6.2,t)
    if glow>0.02: lightdisc(1.15,0.9*glow)
    for p in ((-0.55,0.4),(0.1,0.7),(0.6,0.55),(-0.2,-0.05),(0.45,0.2)):
        if glow>0.3: star((p[0],0.0,p[1]),0.06*glow*(0.8+0.2*math.sin(t*9+p[0]*5)))
    if t>4.96: nerve_sparks(t-4.96)
    if t<1.4: fc=('calm','calm','calm')
    elif t<4.96: fc=('brace','brace','brace')
    elif t<6.0: fc=('shout','shout','shout')
    elif t<6.2: fc=('awe','awe','awe')
    elif t<8.0: fc=('calm','calm','calm')
    else: fc=('calm','tired','calm')
    gz=[]; mo=[]
    for i in range(3):
        if 1.4<=t<4.96: gz.append((0,0))
        else:
            g=(max(-1,min(1,(rub-CELLX[i])*2.5)),0.95)
            ph=(t*0.9+i*0.37)%1.6
            if ph>1.25: g=(1.0 if i%2==0 else -1.0,0.4)
            gz.append(g)
        # talking mouths: open/close pulses at different times per cell
        m=0.0
        if t<1.4 and (i==0 and 0.1<t<1.2 or i==2 and 0.7<t<1.3): m=0.5+0.5*math.sin(t*22+i)
        if 4.96<=t<6.0: m=0.7+0.3*math.sin(t*20+i)
        if 6.0<=t<8.0 and i!=1: m=0.35+0.35*math.sin(t*14+i*2)
        if t>=8.0 and i==1: m=0.5+0.5*math.sin(t*16)
        mo.append(max(0.0,m))
    bl=[]
    for i in range(3):
        ph=(t+i*0.7)%2.4; bl.append(1.0 if ph<0.13 else 0.0)
    cells(fc,0.1+squash*1.5,gz,bl,mo)
    u=t/10.0
    camera(Vector((-0.15*u,-6.0+0.9*u,0.55)),Vector((0,0,0.55)),lens=40,fstop=4.0)
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=-0.35
lights()
bpy.ops.render.render(write_still=True)
