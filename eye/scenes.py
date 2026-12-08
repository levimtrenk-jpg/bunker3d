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
W.node_tree.nodes["Background"].inputs[0].default_value=(0.005,0.10,0.12,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.8
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,6,0),rotation=(math.pi/2,0,0)); bk=bpy.context.object
put(bk,mat("bk",(0.01,0.25,0.28),0.7,noise=0.05,nscale=20))
skin=mat("skin",(0.55,0.27,0.15),0.5,noise=0.03,nscale=90)
tiss=mat("tiss",(0.72,0.17,0.22),0.6,noise=0.05,nscale=60)
fat=mat("fat",(0.9,0.55,0.12),0.45,noise=0.05,nscale=80)
scl=mat("scl",(0.85,0.68,0.5),0.35,coat=0.3)
inner=mat("inner",(0.28,0.5,0.8),0.5,emit=(0.1,0.25,0.7),es=0.05)
retM=mat("ret",(0.75,0.2,0.28),0.45)
iris=mat("iris",(0.2,0.4,0.85),0.3,coat=0.8)
lensM=mat("lensm",(0.97,0.93,0.85),0.2,coat=1.0)
nerve=mat("nerve",(0.95,0.6,0.05),0.35,coat=0.4,emit=(1,0.5,0.05),es=0.4)
nail=mat("nail",(0.98,0.8,0.74),0.2,coat=0.8)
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
def rings_tex():
    N=1024; y,x=np.mgrid[0:N,0:N]; r=np.hypot(x-N/2,y-N*0.62)/N; a=np.zeros((N,N,4),np.uint8)
    pal=[(255,235,140),(255,150,40),(255,50,80),(150,60,255),(40,150,255),(40,220,120),(255,210,40)]
    k=(r*9).astype(int)%len(pal)
    for i,c in enumerate(pal):
        m=k==i; a[m,0:3]=c
    mask=np.hypot(x-N/2,y-N/2)<N/2-6; a[...,3]=np.where(mask,235,0); return tex_img("rings",a)
def checker_tex():
    N=1024; a=np.zeros((N,N,4),np.uint8); d=ImageDraw.Draw(Image.new('RGBA',(N,N)))
    im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im); cs=[(255,60,110),(40,170,255),(60,230,120),(255,200,30)]
    n=7; s=N//n
    for i in range(n):
        for j in range(n):
            if (i+j)%2==0: d.rounded_rectangle([i*s+8,j*s+8,(i+1)*s-8,(j+1)*s-8],24,fill=cs[(i*2+j)%4]+(240,))
    return tex_img("checker",np.array(im))
def spiral_tex():
    N=1024; y,x=np.mgrid[0:N,0:N]; dx=x-N/2; dy=y-N/2; r=np.hypot(dx,dy); th=np.arctan2(dy,dx)
    v=np.sin(th*2+r/N*28); pal=np.array([(255,60,140),(40,160,255),(255,200,30)])
    k=((v*0.5+0.5)*3).astype(int)%3; a=np.zeros((N,N,4),np.uint8); a[...,:3]=pal[k]; a[...,3]=np.where(r<N/2-6,235,0); return tex_img("spiral",a)

# ---------- scene pieces ----------
def build_eye(press=0.0,rubx=0.0,lids=False,flat=0.0):
    halfshell(1.0,scl,0.05)
    halfshell(0.94,inner,0.01)
    sh=halfshell(0.93,retM,0.02,zmax=-0.58)
    sph((0,0.3,0.82),(0.4,0.12,0.07),lensM); 
    for sx in (-1,1): sph((sx*0.6,0.25,0.74),(0.28,0.1,0.1),iris)
    # skin slab with dent
    n=140; me=bpy.data.meshes.new("skin"); bm_=bmesh.new()
    xs=np.linspace(-3.2,3.2,n); ys=np.linspace(-0.05,1.25,14)
    V=[[bm_.verts.new((x,y,1.28+0.04*math.sin(x*3)-0.55*press*math.exp(-((x-rubx)/0.55)**2)+0.05*np.cos(x*1.2))) for y in ys] for x in xs]
    for i in range(n-1):
        for j in range(13): bm_.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
    bm_.to_mesh(me); o=bpy.data.objects.new("skin",me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    sd=o.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.5; sd.offset=-1; sd2=o.modifiers.new("ss","SUBSURF"); sd2.levels=1
    put(o,skin)
    # lashes
    rr=random.Random(4)
    for k in range(30):
        x=-1.0+k*0.07; z=1.28+0.04*math.sin(x*3)-0.55*press*math.exp(-((x-rubx)/0.55)**2)+0.05*math.cos(x*1.2)
        tube([(x,-0.05,z),(x-0.02,-0.05,z+0.08),(x-0.06,-0.05,z+0.13)],0.008,black)
    # tissue and fat blobs below / sides
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1.3,-2.2)); p=bpy.context.object; p.scale=(7,1,5); p.rotation_euler=(math.pi/2,0,0); put(p,tiss)
    for k in range(160):
        x=rr.uniform(-3.2,3.2); z=rr.uniform(-4.4,0.9)
        if math.hypot(x,z)<1.35 or abs(x)<0.3 and z<0: continue
        sph((x,1.0,z),(0.17,0.05,0.12),fat,12)
    # muscles
    for sx in (-1,1): tube([(sx*1.05,0.55,0.5),(sx*1.3,0.55,-0.4),(sx*1.0,0.55,-1.2)],0.09,mat("mus",(0.65,0.12,0.18),0.5)); 
    sph((0,0.25,-0.96),(0.19,0.25,0.12),scl,24)
    tube([(0,0.35,-0.97),(0,0.35,-1.6),(0.05,0.4,-3.2)],0.11,nerve)
def finger(zc,x):
    o=sph((x,0.5,zc+0.55),(0.28,0.3,0.7),skin,24); o.rotation_euler=(0,math.radians(8),0)
    sph((x+0.0,0.2,zc+0.22),(0.17,0.04,0.2),nail,16)
    sph((x,0.5,zc+1.2),(0.28,0.3,0.6),skin,16)
def cell(kind,x,z,face,sq=0.0):
    K=1.7
    prof=[(0,0),(0.1,0.01),(0.135,0.07),(0.12,0.15),(0.08,0.24),(0.035,0.3),(0.0,0.32)]
    prof=[(r*K*(1+sq),h*K*(1-0.5*sq)) for r,h in prof]
    lathe("c",prof,cellM[kind],loc=(x,0.12,z),seg=40)
    yf=0.12-0.092*K
    for sx in (-1,1):
        ex=x+sx*0.05*K; ez=z+0.155*K*(1-0.5*sq)
        sph((ex,yf,ez),(0.04*K,0.025*K,0.045*K),white,16)
        if face=='brace': sph((ex,yf-0.02,ez),(0.045*K,0.01,0.012*K),black,12)
        else:
            sph((ex+0.003*sx*K,yf-0.02,ez+0.008*K),(0.018*K,0.008,0.02*K),black,12)
            if face=='calm': sph((ex,yf-0.018,ez+0.02*K),(0.044*K,0.012,0.022*K),cellM[kind],12)
    mz=ez-0.075*K
    if face in('awe','shout'): sph((x,yf,mz),((0.05 if face=='shout' else 0.03)*K,0.012,(0.07 if face=='shout' else 0.025)*K),black,12)
    elif face=='brace': sph((x,yf,mz),(0.05*K,0.012,0.014*K),white,12)
    else: sph((x,yf,mz),(0.03*K,0.01,0.007*K),black,12)
def stars(n,seed,zone):
    r=random.Random(seed)
    for k in range(n):
        x=r.uniform(*zone[0]); z=r.uniform(*zone[1]); s=r.uniform(0.012,0.03)
        a=sph((x,0.7,z),(s,s*0.4,s*0.4),spark,8); b=sph((x,0.7,z),(s*0.4,s*0.4,s),spark,8)
def nerve_sparks(t):
    for k in range(5):
        z=-1.1-((t*1.4+k*0.45)%2.2); sph((0.0,0.27,z),(0.05,0.03,0.05),spark,10)
def lights():
    light('AREA',(-2.5,-4,3.5),900,(1,0.95,0.9),3.0,rot=(math.radians(60),0,math.radians(-35)))
    light('AREA',(3,-4,-0.5),300,(0.8,0.95,1),3.0,rot=(math.radians(85),0,math.radians(35)))
    light('AREA',(0,-5,0.5),260,(1,1,1),4.0,rot=(math.pi/2,0,0))
    light('AREA',(0,1.8,0.3),120,(1,1,1),2.0,rot=(-math.pi/2,0,0))

shake=math.sin(T*40)*0.05
if SCN==1:   # rubbing + brace
    build_eye(press=0.9,rubx=0.25*math.sin(T*18)); finger(0.63+0.17,0.25*math.sin(T*18))
    for k,x in zip('rgb',(-0.3,0,0.3)): cell(k,x,-0.86+0.0,'brace',0.1)
    CL=Vector((0.0-0.1*T,-4.2+0.3*T,1.1)); camera(CL,Vector((0,0,0.1)),lens=34,fstop=3.2)
elif SCN==2: # fire, colors
    build_eye(press=0.0); finger(1.4+0.4,0.5)
    disc(rings_tex(),(0,0.62,0.1),2.0,2.0); stars(26,3,((-0.8,0.8),(-0.4,0.7)))
    for k,x,f in zip('rgb',(-0.3,0,0.3),('awe','awe','awe')): cell(k,x*1.15,-math.sqrt(0.93**2-(x*1.15)**2-0.12**2)+0.01,f)
    nerve_sparks(T)
    camera(Vector((0.3-0.3*T,-4.0,0.5)),Vector((0,0,-0.1)),lens=36,fstop=3.0)
elif SCN==3: # macro cells squashed
    build_eye(press=0.8,rubx=0.1); 
    for k,x in zip('rgb',(-0.3,0,0.3)): cell(k,x*1.15,-math.sqrt(0.93**2-(x*1.15)**2-0.12**2)+0.01,'brace',0.28)
    for sx in (-0.55,0.55): sph((sx,0.15,-0.9),(0.1,0.1,0.02),retM,12)
    camera(Vector((0.4-0.4*T,-2.4,-0.95)),Vector((0,0.1,-0.72)),lens=55,fstop=2.4)
elif SCN==4: # LIGHT!
    build_eye(); disc(rings_tex(),(0,0.62,0.1),2.2,2.6); stars(18,5,((-0.8,0.8),(-0.4,0.7))); nerve_sparks(T)
    for k,x in zip('rgb',(-0.3,0,0.3)): cell(k,x*1.15,-math.sqrt(0.93**2-(x*1.15)**2-0.12**2)+0.01,'shout')
    # brain at bottom
    br=sph((0,0.6,-3.5),(1.3,0.5,0.9),mat("brain",(0.75,0.25,0.35),0.5,noise=0.4,nscale=14,emit=(0.8,0.2,0.3),es=0.1),32)
    camera(Vector((0.0,-3.6,-1.2+0.2*T)),Vector((0,0.2,-1.9)),lens=34,fstop=3.0)
elif SCN==5: # eyes shut
    build_eye(press=0.4); disc(rings_tex(),(0,0.62,0.1),2.0,2.0); stars(30,7,((-0.8,0.8),(-0.4,0.7)))
    for k,x in zip('rgb',(-0.3,0,0.3)): cell(k,x*1.15,-math.sqrt(0.93**2-(x*1.15)**2-0.12**2)+0.01,'awe')
    camera(Vector((0.4*math.sin(T*2),-4.0,0.6)),Vector((0,0,0.0)),lens=36,fstop=3.0)
elif SCN==6: # checkerboard + spiral
    build_eye(); lst=[checker_tex(),spiral_tex()]
    disc(lst[0],(-0.25,0.62,0.15),1.0,1.5); disc(lst[1],(0.4,0.6,-0.1),0.9,1.5); stars(18,9,((-0.8,0.8),(-0.4,0.7)))
    for k,x in zip('rgb',(-0.3,0,0.3)): cell(k,x*1.15,-math.sqrt(0.93**2-(x*1.15)**2-0.12**2)+0.01,'awe')
    camera(Vector((-0.3+0.5*T,-3.2,0.2)),Vector((0,0,0.1)),lens=36,fstop=3.0)
elif SCN==7: # conclusion: stop sign over finger
    build_eye(press=0.15,rubx=0.0); finger(2.0,0.0)
    for k,x in zip('rgb',(-0.3,0,0.3)): cell(k,x*1.15,-math.sqrt(0.93**2-(x*1.15)**2-0.12**2)+0.01,'calm')
    red=mat("red",(0.9,0.05,0.05),0.3,emit=(1,0.1,0.1),es=1.2)
    bpy.ops.mesh.primitive_torus_add(location=(0,-0.3,2.5),rotation=(math.pi/2,0,0),major_radius=0.85,minor_radius=0.11); put(bpy.context.object,red)
    box("bar",(0,-0.3,2.5),(1.5,0.2,0.2),red,0.03,rot=(0,math.radians(45),0))
    camera(Vector((0.0,-4.4+0.4*T,1.2)),Vector((0,0,1.0)),lens=34,fstop=3.2)
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=-1.1
lights()
bpy.ops.render.render(write_still=True)
