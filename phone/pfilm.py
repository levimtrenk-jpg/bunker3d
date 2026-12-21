# Phone charging overnight: "your phone isn't really charging all night" (line A). SCN = line 1..8, CT = 0..1.
# A small bedroom on our giant table at night; a giant cut-away battery; a packed train carriage; the morning.
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Euler, noise
here=os.path.dirname(os.path.abspath(__file__))
_m=open(os.path.join(here,'..','monster','mfilm.py')).read()
_m=_m.replace("here=os.path.dirname(os.path.abspath(__file__))","here=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','monster')")
_pre=_m[:_m.index("# ============================ materials")]
_pre=_pre.replace("xo,yo=xi*(1+0.08*ext),yi+RY*0.90*ext","xo,yo=xi*(1+0.05*ext),yi+RY*0.64*ext")          # Levi 20.12: brim was too long and flat
_pre=_pre.replace("z=0.004*L-v*ext*0.13*L-0.08*L*(u*u)*v*ext","z=0.004*L-v*ext*0.17*L-0.16*L*(u*u)*v*ext")
exec(_pre)
here=os.path.dirname(os.path.abspath(__file__))
GLOSS_OK=GLOSS_OK+("earbud","ring","glow","wave","screen","win","sigp","eyeb")
SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)

GLOSS_OK=GLOSS_OK+("glass","chrome","lamp","sea","paint","brass","gold","stamp")
def rig_of(PE):
    for o in PE.children_recursive:
        if o.type=='ARMATURE': return o
def head_frame(rig):
    bpy.context.view_layer.update(); pb=rig.pose.bones['head']; mw=rig.matrix_world
    h=mw@pb.head; t=mw@pb.tail; up=(t-h).normalized(); L=(t-h).length
    lft=(mw@rig.pose.bones['upperarm_l'].head)-(mw@rig.pose.bones['upperarm_r'].head)
    fw=lft.cross(up).normalized(); fw=(fw-up*fw.dot(up)).normalized(); sd=up.cross(fw).normalized()   # sd = his left
    return h,up,fw,sd,L
def arm_to(rig,side,elbow_l,hand_l,tag):
    """aim an arm straight at rig-local points (metres of this character): empties parented to the rig, full influence"""
    for bn,p in (("upperarm_"+side,elbow_l),("lowerarm_"+side,hand_l)):
        e_=bpy.data.objects.new("%s_%s_%s"%(tag,bn,rig.name),None); link(e_); e_.parent=rig; e_.location=Vector(p)
        con=rig.pose.bones[bn].constraints.new('DAMPED_TRACK'); con.target=e_; con.track_axis='TRACK_Y'
    bpy.context.view_layer.update()
def stage_on():
    exec(open(os.path.join(here,"..","common","stage.py")).read(),globals())
    _l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
    build_stage(W,S,mat,put,light)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.35'))
def cylc(c,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=h,location=tuple(c)); put(bpy.context.object,m); return bpy.context.object
FTOP=-18.0   # floor level of our set (table top is z=0)



SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)
U=5.0           # 1 m = 5 units (people at 5x on the table)
GLOSS_OK=GLOSS_OK+("phone","screen","glass","chrome","lens","alu","lith","glow","moon","clock","bell","foil","pole","plug","cable","sky","knob","win")
NIGHT=SC in (1,5,6,7)
if NIGHT: os.environ.setdefault('STG','0.08')
def lerp(a,b,t): return a+(b-a)*t
def obox(name,c,size,m,bw=0.0,rot=(0,0,0)):
    """box that rotates about its own centre (box() bakes the position into the mesh)"""
    o=box(name,(0,0,0),size,m,bw); o.location=tuple(c); o.rotation_euler=rot; return o
def crv(P,n=6):
    """Catmull-Rom through the control points, so cables and haze bend smoothly"""
    P=[Vector(p) for p in P]; Q=[P[0]]+P+[P[-1]]; out=[]
    for i in range(1,len(Q)-2):
        p0,p1,p2,p3=Q[i-1],Q[i],Q[i+1],Q[i+2]
        for k in range(n):
            t=k/n; t2=t*t; t3=t2*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-1]); return out
def woodmat(name,cols,s=5.0,sx=0.12,rough=0.5,bump=0.12):
    """wood with real grain: noise stretched along x"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping")
    mp.inputs["Scale"].default_value=(s*sx,s,s); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=12.0,Roughness=0.62); L(nt,mp.outputs["Vector"],n.inputs["Vector"])
    cr=ramp(nt,cols); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=0.0
    bm=N(nt,"ShaderNodeBump",Strength=bump,Distance=0.01); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
# ---------------- materials ----------------
WOOD=woodmat("woodfurn",[(0.25,(0.20,0.11,0.05)),(0.55,(0.36,0.21,0.10)),(0.8,(0.46,0.29,0.15))],rough=0.78,bump=0.25)
FLOORW=woodmat("floorboards",[(0.25,(0.17,0.10,0.05)),(0.55,(0.30,0.19,0.10)),(0.8,(0.40,0.27,0.15))],s=3.0,sx=0.08,rough=0.8,bump=0.3)
WALL=nmat("bedroomwall",[(0.3,(0.50,0.55,0.60)),(0.8,(0.56,0.61,0.66))],scale=4.0,rough=0.92,bump=0.08,bscale=300.0)
RUG=nmat("rugwool",[(0.3,(0.20,0.24,0.32)),(0.8,(0.30,0.34,0.44))],scale=40.0,rough=0.95,bump=0.9,bscale=900.0)
SHEET=nmat("sheetcotton",[(0.3,(0.70,0.73,0.78)),(0.8,(0.82,0.84,0.88))],scale=30.0,rough=0.9,bump=0.35,bscale=600.0)
BLANKET=nmat("blanketknit",[(0.3,(0.16,0.28,0.42)),(0.8,(0.24,0.38,0.54))],scale=60.0,rough=0.95,bump=0.8,bscale=900.0)
PILLOWM=nmat("pillowcotton",[(0.3,(0.80,0.82,0.85)),(0.8,(0.90,0.91,0.93))],scale=30.0,rough=0.9,bump=0.3,bscale=600.0)
ALU=simple("phonealu",(0.14,0.14,0.15),0.55,0.35,bscale=1400.0,metal=0.7)
GLASSB=simple("phoneglass",(0.005,0.006,0.008),0.04,0.0,coat=1.0)
CABLE=nmat("cablewhite",[(0.3,(0.80,0.80,0.78)),(0.8,(0.88,0.88,0.86))],scale=80.0,rough=0.45,bump=0.1)
PLASTW=simple("plugwhite",(0.86,0.86,0.84),0.45,0.1)
WHT=simple("screenwhite",(1,1,1),0.3,0.0,emit=(0.95,0.97,1.0),es=1.6)
GRN=simple("screengreen",(0.2,1,0.3),0.3,0.0,emit=(0.25,1.0,0.35),es=1.8)
YELB=simple("screenbolt",(1,0.85,0.2),0.3,0.0,emit=(1.0,0.82,0.15),es=2.0)
CATH=nmat("cathode",[(0.3,(0.10,0.13,0.20)),(0.8,(0.20,0.25,0.36))],scale=14.0,detail=12.0,rough=0.85,bump=1.0,bscale=260.0)
GRAPH_S=0.0
SEPM=nmat("separator",[(0.3,(0.80,0.82,0.84)),(0.8,(0.92,0.93,0.94))],scale=50.0,rough=0.7,bump=0.4)
FOIL=simple("foilcopper",(0.70,0.38,0.20),0.5,0.4,bscale=600.0,metal=0.9); FOILA=simple("foilalu",(0.70,0.71,0.73),0.5,0.4,bscale=600.0,metal=0.9)
LITH=simple("lithion",(1.0,0.70,0.28),0.35,0.0,emit=(1.0,0.60,0.14),es=5.0)
LITHG=simple("lithgrey",(0.30,0.29,0.28),0.6,0.1)
POUCH=nmat("pouchalu",[(0.3,(0.48,0.49,0.52)),(0.8,(0.60,0.61,0.64))],scale=8.0,rough=0.6,bump=0.9,bscale=120.0,dist=0.05)
TRAINW=nmat("trainwall",[(0.3,(0.72,0.73,0.74)),(0.8,(0.80,0.81,0.82))],scale=40.0,rough=0.82,bump=0.2,bscale=500.0)
TRAINF=nmat("trainfloor",[(0.3,(0.18,0.19,0.21)),(0.8,(0.26,0.27,0.29))],scale=30.0,rough=0.8,bump=0.6)
SEATB=nmat("trainseat",[(0.25,(0.30,0.03,0.04)),(0.5,(0.12,0.12,0.13)),(0.8,(0.55,0.06,0.07))],scale=55.0,rough=0.95,bump=1.0)
POLEY=simple("trainpole",(0.62,0.62,0.64),0.42,0.4,bscale=1200.0,metal=0.85)
def txt(body,c,size,m,rot=(0,0,0),he=False):
    o=text3d(body[::-1] if he else body,Vector(c),size,m,rot=rot,font="rubik-he.ttf" if he else "rubik-la.ttf",ext=0.0)
    o.data.bevel_depth=0.0; o.data.extrude=0.0; return o
# ---------------- the phone ----------------
PH_W,PH_H,PH_D=0.075*U,0.155*U,0.008*U
def phone_at(c,rot,pct=62,clock="23:40",charging=True,bright=1.0,paused=False,M=None):
    """a modern phone lying screen up: aluminium frame, black glass, camera bump, lock screen with time and battery.
       rot = rotation about z (or a full world matrix M). Returns (root, screen centre, port point, port direction)."""
    root=bpy.data.objects.new("phoneroot",None); link(root); root.location=c; root.rotation_euler=(0,0,rot)
    if M is not None: root.matrix_world=M
    objs=[]
    objs.append(box("phonebody",(0,0,PH_D/2),(PH_W,PH_H,PH_D),ALU,0.012*U))
    objs.append(box("phonefront",(0,0,PH_D+0.0004*U),(PH_W*0.985,PH_H*0.99,0.0008*U),GLASSB,0.010*U))
    sm_=nmat("screenwall%d"%int(bright*10),[(0.2,(0.02,0.02,0.06)),(0.8,(0.05,0.06,0.16))],scale=1.2,rough=0.2,bump=0.0,emit=(0.10,0.14,0.40),es=0.55*bright)
    objs.append(box("phonescreen",(0,0,PH_D+0.0009*U),(PH_W*0.93,PH_H*0.955,0.0003*U),sm_,0.008*U))
    zt=PH_D+0.00125*U
    if bright>0.05:
        objs.append(txt(clock,(0,PH_H*0.26,zt),0.026*U,WHT))
        col=GRN if pct>=80 else WHT
        objs.append(txt("%d%%"%pct,(0.004*U,-PH_H*0.05,zt),0.014*U,col))
        bw=0.034*U; bh=0.007*U; by_=-PH_H*0.13
        for (dx,dy,sx,sy) in ((0,bh/2,bw,0.0007*U),(0,-bh/2,bw,0.0007*U),(-bw/2,0,0.0007*U,bh),(bw/2,0,0.0007*U,bh),(bw/2+0.0015*U,0,0.0012*U,bh*0.45)):
            objs.append(box("batframe",(dx,by_+dy,zt),(sx,sy,0.0002*U),WHT,0.0))
        f=bw*pct/100*0.9
        objs.append(box("batfill",(-bw/2+0.0012*U+f/2,by_,zt),(f,bh*0.70,0.0002*U),col,0.0))
        if charging:
            bolt=[(0.0022,0.0065),(-0.003,-0.0004),(0.0006,-0.0004),(-0.0022,-0.0065)]
            objs.append(sweep([Vector((-0.019*U+x*U,-PH_H*0.05+y*U,zt)) for x,y in bolt],0.0008*U,0,6,False,"bolt",(YELB,None)))
        if paused:
            for dx in (-0.0017,0.0017): objs.append(box("pausebar",(-0.020*U+dx*U,-PH_H*0.05,zt),(0.0012*U,0.006*U,0.0002*U),GRN,0.0))
    objs.append(box("cambump",(-PH_W*0.25,PH_H*0.36,-0.001*U),(0.030*U,0.030*U,0.002*U),ALU,0.006*U))
    for yy in (0.10,0.03): objs.append(box("sidebtn",(PH_W/2+0.0005*U,PH_H*yy,PH_D/2),(0.001*U,0.012*U,0.003*U),ALU,0.0005*U))
    objs.append(box("port",(0,-PH_H/2-0.0002*U,PH_D/2),(0.009*U,0.001*U,0.0025*U),simple("portblack",(0.01,0.01,0.01),0.5,0.0),0.0008*U))
    for o in objs: o.parent=root
    bpy.context.view_layer.update(); mw=root.matrix_world
    return root,mw@Vector((0,0,PH_D)),mw@Vector((0,-PH_H/2,PH_D/2)),(mw.to_3x3()@Vector((0,-1,0))).normalized()
def cable(P,glow=0.0):
    """USB-C plug at P[0] (pointing along P[0]->P[1]), a smooth cable through the control points, wall charger at the end"""
    P=[Vector(p) for p in P]; d=(P[1]-P[0]).normalized()
    o=obox("usbplug",P[0]+d*0.011*U,(0.009*U,0.022*U,0.0055*U),PLASTW,0.002*U,(0,0,math.atan2(d.y,d.x)-math.pi/2))
    pts=crv([P[0]+d*0.022*U]+P[1:],8)
    sweep(pts,0.0022*U,0,10,False,"cable",(CABLE,None))
    if glow>0:
        G=simple("cableglow",(0.5,0.8,1.0),0.3,0.0,emit=(0.35,0.75,1.0),es=8.0*glow)
        n=len(pts)
        for k in range(5):     # pulses of light running from the charger to the phone
            u=((T*1.6+k/5)%1.0); i=min(n-2,int((1-u)*(n-1))); f=(1-u)*(n-1)-i
            s_=sph(pts[i].lerp(pts[i+1],f),0.0034*U,G,(1,1,1),10); bpy.context.object.visible_shadow=False
    return pts
def wall_charger(c):
    c=Vector(c); WP=simple("socketwhite",(0.88,0.88,0.86),0.5,0.1)
    box("socketplate",tuple(c),(0.40,0.05,0.40),WP,0.04)
    box("charger",tuple(c+Vector((0,-0.12,0))),(0.24,0.20,0.26),PLASTW,0.05)
    return c+Vector((0,-0.12,-0.13))

# ---------------- detail kit (round 2: Levi wanted far more detail) ----------------
def glass_mat(name,tint=(0.80,0.86,0.90),refl=0.55,rough=0.02):
    m,nt,b_=NM(name); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*tint,1)
    gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=rough
    tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.0; nz.inputs['Detail'].default_value=6.0
    nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
    rr=nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=0.0; rr.inputs['To Max'].default_value=0.12
    nt.links.new(nz.outputs['Fac'],rr.inputs['Value']); nt.links.new(rr.outputs['Result'],gl.inputs['Roughness'])      # faint smudges
    fr=nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value=1.5
    mf=nt.nodes.new('ShaderNodeMath'); mf.operation='MULTIPLY_ADD'; mf.inputs[1].default_value=refl; mf.inputs[2].default_value=0.04; nt.links.new(fr.outputs[0],mf.inputs[0])
    mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mf.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gl.outputs[0],mx.inputs[2])
    nt.links.new(mx.outputs[0],out.inputs['Surface']); return m
WGLASS=glass_mat("windowglass")
def moon_mat(es=5.0):
    """a real-looking full moon: bright highlands, darker maria, crater speckle"""
    m,nt,b=NM("moonsurf"); tc=N(nt,"ShaderNodeTexCoord")
    n1=N(nt,"ShaderNodeTexNoise",Scale=2.2,Detail=4.0,Roughness=0.55); L(nt,tc.outputs["Object"],n1.inputs["Vector"])
    vo=N(nt,"ShaderNodeTexVoronoi",Scale=14.0); L(nt,tc.outputs["Object"],vo.inputs["Vector"])
    maria=ramp(nt,[(0.46,(0.98,0.97,0.93)),(0.60,(0.55,0.56,0.58))]); L(nt,n1.outputs["Fac"],maria.inputs["Fac"])
    cr=ramp(nt,[(0.0,(0.62,0.62,0.64)),(0.12,(1,1,1))]); L(nt,vo.outputs["Distance"],cr.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=0.6
    L(nt,maria.outputs["Color"],mx.inputs[6]); L(nt,cr.outputs["Color"],mx.inputs[7])
    L(nt,mx.outputs[2],b.inputs["Base Color"]); L(nt,mx.outputs[2],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=es
    b.inputs["Roughness"].default_value=0.9; return m
def halo(c,r,col,es,name="halo",alpha=0.5):
    """soft glow disc facing -y (the room): radial falloff, see-through"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); gr=N(nt,"ShaderNodeTexGradient"); gr.gradient_type='SPHERICAL'
    L(nt,tc.outputs["Object"],gr.inputs["Vector"]); rr=ramp(nt,[(0.0,(0,0,0)),(1.0,(1,1,1))]); L(nt,gr.outputs["Fac"],rr.inputs["Fac"])
    out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=es
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader')
    pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.2; nt.links.new(rr.outputs[0],pw.inputs[0])
    sc_=nt.nodes.new('ShaderNodeMath'); sc_.operation='MULTIPLY'; sc_.inputs[1].default_value=alpha; nt.links.new(pw.outputs[0],sc_.inputs[0])
    nt.links.new(sc_.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs['Surface'])
    bpy.ops.mesh.primitive_circle_add(vertices=48,radius=r,fill_type='NGON',location=tuple(c),rotation=(math.pi/2,0,0)); o=bpy.context.object; put(o,m)
    o.visible_shadow=False; return o
def quads_mesh(name,quads,m):
    """many flat rectangles in one mesh: quads = list of (centre, sx, sz) facing -y"""
    bm=bmesh.new()
    for c,sx,sz in quads:
        v=[bm.verts.new((c.x+dx*sx/2,c.y,c.z+dz*sz/2)) for dx,dz in ((-1,-1),(1,-1),(1,1),(-1,1))]; bm.faces.new(v)
    o=from_bm(bm,name,[m]); return o
def apartment_block(c,w,floors,rng,morning=0.0,fh=0.30,cols=None):
    """an Israeli apartment block seen from afar: stone facade, slab bands, window grid (some lit, some with curtains), balconies, roof heaters, antennas"""
    h=floors*fh+0.25; cols=cols or max(3,int(w/0.32))
    STONE=nmat("stonefac%d"%rng.randrange(4),[(0.3,(0.20,0.19,0.17)),(0.8,(0.30,0.28,0.25))],scale=6.0,rough=0.9,bump=0.4)
    box("blk",(c.x,c.y,c.z+h/2),(w,1.2,h),STONE,0.02)
    lit,cool,dark,cur=[],[],[],[]
    for f in range(floors):
        z=c.z+0.22+f*fh
        box("slab",(c.x,c.y-0.61,z-0.06),(w+0.02,0.03,0.025),simple("slabdark",(0.10,0.10,0.10),0.8,0.0),0.0)
        for k in range(cols):
            x=c.x-w/2+(k+0.5)*w/cols; q=(Vector((x,c.y-0.605,z+0.08)),w/cols*0.55,fh*0.5); r_=rng.random()
            if r_<0.22*(1-morning): lit.append(q)
            elif r_<0.30*(1-morning): cool.append(q)
            elif r_<0.38: cur.append(q)
            else: dark.append(q)
        if f%2==1 and rng.random()<0.6:
            k=rng.randrange(cols); x=c.x-w/2+(k+0.5)*w/cols
            box("balc",(x,c.y-0.68,z-0.02),(w/cols*0.9,0.14,0.012),STONE,0.0)
            box("rail",(x,c.y-0.75,z+0.03),(w/cols*0.9,0.006,0.08),simple("railm",(0.15,0.15,0.16),0.5,0.0,metal=0.6),0.0)
    if lit: quads_mesh("winlit",lit,simple("winwarm",(1,0.8,0.5),0.4,0.0,emit=(1.0,0.72,0.38),es=3.0))
    if cool: quads_mesh("wincool",cool,simple("wincool",(0.7,0.8,1),0.4,0.0,emit=(0.55,0.68,1.0),es=2.2))
    if cur: quads_mesh("wincur",cur,simple("wincurt",(0.9,0.6,0.4),0.6,0.0,emit=(0.9,0.45,0.25),es=0.9))
    if dark: quads_mesh("windark",dark,simple("windark",(0.02,0.025,0.035),0.08,0.0,coat=1.0))
    top=c.z+h
    box("parapet",(c.x,c.y-0.55,top+0.03),(w+0.02,0.06,0.06),STONE,0.01)
    return top
def city(morning=0.0):
    rng=random.Random(11); base=WALLY+3.0
    for row,(yy,zz,nb) in enumerate(((base+3.5,WC.z-4.2,9),(base+1.6,WC.z-4.6,7))):
        x=WC.x-6.5
        for k in range(nb):
            w=rng.uniform(0.9,1.6); fl=rng.randint(8,18) if row==0 else rng.randint(5,11)
            top=apartment_block(Vector((x+w/2,yy+rng.uniform(-0.3,0.3),zz)),w,fl,rng,morning)
            x+=w+rng.uniform(0.08,0.4)
    if morning<0.5:
        STAR=simple("star",(1,1,1),0.4,0.0,emit=(0.9,0.93,1.0),es=6.0)
        for k in range(25): sph(Vector((WC.x+rng.uniform(-6,6),WALLY+5.9,WC.z+rng.uniform(1.5,5.5))),0.008+0.006*rng.random(),STAR,(1,1,1),6)
# ---------------- the bedroom on the table ----------------
BED=Vector((0,2.0,0)); WALLY=12.9; WC=Vector((5.2,WALLY,6.6))
def bedroom(teen="sleep",pillow=True,moon=0.0,morning=0.0):
    rw,rh=26.0,24.0
    box("roomfloor",(0,4,0.05),(rw,18,0.1),FLOORW,0.02)
    box("rug",(-1.0,4.0,0.12),(8.0,6.5,0.05),RUG,0.2)
    hx0,hx1,hz0,hz1=WC.x-2.6,WC.x+2.6,WC.z-2.6,WC.z+2.6
    for (x0,x1,z0,z1) in ((-rw/2,hx0,0,rh),(hx1,rw/2,0,rh),(hx0,hx1,0,hz0),(hx0,hx1,hz1,rh)):
        box("backwall",((x0+x1)/2,WALLY+0.15,(z0+z1)/2),(x1-x0,0.3,z1-z0),WALL,0.0)
    box("sidewall",(rw/2,4,rh/2),(0.3,18,rh),WALL,0.02)
    box("leftwall",(-rw/2,4,rh/2),(0.3,18,rh),WALL,0.02)
    room_props(morning)
    box("skirting",(0,WALLY-0.04,0.35),(rw,0.12,0.6),simple("skirtwhite",(0.82,0.82,0.80),0.5,0.2),0.02)
    # outside the window: sky, a few far buildings with lit windows, the moon
    skyc=lerp(Vector((0.012,0.025,0.075)),Vector((1.0,0.72,0.45)),morning)
    sky=simple("nightsky",(0,0,0),0.5,0.0,emit=tuple(skyc),es=1.0+1.2*morning)
    box("skyplane",(WC.x,WALLY+6.0,WC.z),(14.0,0.05,12.0),sky,0.0)
    city(morning)
    if morning<0.5:
        mx=lerp(WC.x-1.9,WC.x+1.9,moon); mz=WC.z+0.2+0.8*math.sin(math.pi*moon); mp=Vector((mx,WALLY+5.0,mz))
        sph(mp,0.42,moon_mat(4.0),(1,0.15,1),48); bpy.context.object.rotation_euler=(0,0.4,0)
        halo(mp+Vector((0,0.3,0)),1.6,(0.75,0.82,1.0),1.0,"moonhalo",0.55)
    FR=simple("winframe",(0.85,0.85,0.83),0.45,0.2)
    for (dx,dz,sx,sz) in ((0,2.55,5.4,0.25),(0,-2.55,5.4,0.25),(-2.55,0,0.25,5.4),(2.55,0,0.25,5.4)):
        box("wframe",tuple(WC+Vector((dx,0.05,dz))),(sx,0.34,sz),FR,0.03)
    for sx_ in (-1,1):                         # two sliding sashes, one a little in front of the other
        cx=WC.x+sx_*1.22; yy=WALLY+(0.02 if sx_<0 else 0.12)
        for (dx,dz,ax,az) in ((0,2.33,2.45,0.16),(0,-2.33,2.45,0.16),(-1.15,0,0.16,4.8),(1.15,0,0.16,4.8)):
            box("sash",(cx+dx,yy,WC.z+dz),(ax,0.08,az),FR,0.02)
        box("pane",(cx,yy,WC.z),(2.2,0.01,4.55),WGLASS,0.0)
    box("handle",(WC.x+0.05,WALLY-0.1,WC.z),(0.06,0.06,0.42),simple("handlealu",(0.7,0.7,0.72),0.3,0.0,metal=1.0),0.02)
    box("shutterbox",(WC.x,WALLY-0.12,WC.z+2.95),(5.6,0.5,0.45),FR,0.06)
    box("wsill",tuple(WC+Vector((0,-0.25,-2.72))),(5.8,0.6,0.16),FR,0.04)
    CUR=nmat("curtainfab",[(0.3,(0.22,0.16,0.24)),(0.8,(0.32,0.22,0.32))],scale=20.0,rough=0.95,bump=0.8)
    for sx in (-1,1):
        bm=bmesh.new(); nx,nz=24,20; G=[]
        for i in range(nx+1):
            row=[]
            for j in range(nz+1):
                u=i/nx; v=j/nz
                row.append(bm.verts.new((WC.x+sx*(2.75+1.3*u),WALLY-0.35+0.18*math.sin(u*math.pi*7),0.3+v*(rh-0.6))))
            G.append(row)
        for i in range(nx):
            for j in range(nz): bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
        o=from_bm(bm,"curtain",[CUR]); o.modifiers.new("s","SOLIDIFY").thickness=0.05
    box("curtainrod",(WC.x,WALLY-0.35,rh-0.3),(9.0,0.1,0.1),simple("rodchrome",(0.7,0.7,0.72),0.3,0.0,metal=1.0),0.04)
    # bed: frame, mattress, sheet, pillow
    bx,by=BED.x,BED.y; L_,W_=10.5,5.0; z_m=2.4
    box("bedframe",(bx,by+L_/2,0.75),(W_+0.4,L_+0.4,1.0),WOOD,0.12)
    box("headboard",(bx,WALLY-0.22,2.7),(W_+0.6,0.4,4.0),WOOD,0.18)
    for sx in (-1,1):
        for sy in (0,1): box("bedleg",(bx+sx*(W_/2),by+sy*L_,0.2),(0.4,0.4,0.4),WOOD,0.05)
    box("mattress",(bx,by+L_/2,1.8),(W_,L_,1.2),SHEET,0.3)
    pz=z_m+0.32
    if pillow: pillow_at(Vector((bx,by+L_-1.25,pz)))
    ns=Vector((bx+W_/2+2.0,WALLY-1.3,0))
    box("nightstand",tuple(ns+Vector((0,0,1.4))),(2.4,2.2,2.8),WOOD,0.08)
    box("drawerfront",tuple(ns+Vector((0,-1.11,1.95))),(2.2,0.04,0.9),WOOD,0.04)
    box("drawerline",tuple(ns+Vector((0,-1.12,1.45))),(2.2,0.02,0.03),simple("drawerdark",(0.06,0.04,0.02),0.7,0.2),0.0)
    sph(ns+Vector((0,-1.17,1.95)),0.1,simple("knobbrass",(0.75,0.55,0.25),0.3,0.1,metal=1.0),(1,0.6,1),12)
    top=ns+Vector((0,0,2.81))
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.16,depth=0.5,location=tuple(top+Vector((0.75,-0.55,0.25)))); put(bpy.context.object,WGLASS)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.145,depth=0.3,location=tuple(top+Vector((0.75,-0.55,0.16)))); put(bpy.context.object,glass_mat("water",(0.75,0.85,0.92),0.4))
    sock=wall_charger(Vector((ns.x+1.75,WALLY-0.03,1.0)))
    return dict(top=top,ns=ns,bed=BED,zm=z_m,pz=pz,L=L_,W=W_,sock=sock)

def room_props(morning=0.0):
    """the room is lived in: poster, shelf with books and a plant, light switch, backpack, slippers, a glass of water, a book"""
    rng=random.Random(7)
    box("posterframe",(-5.2,WALLY-0.04,8.2),(3.0,0.08,4.0),simple("frameblk",(0.03,0.03,0.03),0.5,0.1),0.04)
    PO=nmat("posterart",[(0.2,(0.05,0.10,0.25)),(0.5,(0.60,0.25,0.12)),(0.8,(0.95,0.75,0.35))],scale=1.6,detail=3.0,rough=0.6,bump=0.0)
    box("poster",(-5.2,WALLY-0.09,8.2),(2.7,0.01,3.7),PO,0.0)
    box("shelf",(-5.2,WALLY-0.45,5.4),(3.6,0.9,0.12),WOOD,0.03)
    x=-6.8
    for k in range(9):
        th=rng.uniform(0.14,0.26); hh=rng.uniform(0.75,1.05)
        col=rng.choice(((0.45,0.10,0.08),(0.10,0.22,0.40),(0.85,0.70,0.30),(0.15,0.35,0.20),(0.80,0.78,0.72)))
        o=obox("book",(x+th/2+(0.12 if k==8 else 0),WALLY-0.45,5.46+hh/2),(th,0.62,hh),simple("bookc%d"%k,col,0.7,0.2),0.02,(0,0.25 if k==8 else 0,0))
        x+=th+0.01
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.22,depth=0.36,location=(-4.1,WALLY-0.45,5.64)); put(bpy.context.object,simple("potclay",(0.55,0.28,0.16),0.8,0.4))
    LEAF=simple("leafgreen",(0.08,0.25,0.07),0.6,0.2)
    for k in range(9):
        a=k*0.7; sph(Vector((-4.1+0.22*math.cos(a),WALLY-0.45+0.2*math.sin(a),6.0+0.08*k)),0.16,LEAF,(1,0.35,0.12),10); bpy.context.object.rotation_euler=(0.4*math.sin(a),0.5,a)
    box("switch",(-3.0,WALLY-0.03,6.2),(0.32,0.05,0.48),simple("switchw",(0.85,0.85,0.83),0.5,0.1),0.04)
    SL=nmat("slipper",[(0.3,(0.35,0.36,0.40)),(0.8,(0.45,0.46,0.50))],scale=60.0,rough=0.95,bump=0.8)
    for k,(x,y,rz) in enumerate(((3.0,3.0,0.3),(3.6,2.6,-0.2))):
        o=obox("slipper",(x,y,0.2),(0.6,1.4,0.22),SL,0.1,(0,0,rz)); o.modifiers.new("ss","SUBSURF").levels=2
def pillow_at(c,sx=3.3,sy=1.7,sz=0.62,rz=0.0):
    o=obox("pillow",c,(sx*1.32,sy*1.32,sz*1.25),PILLOWM,0.0,(0,0,rz))
    ss=o.modifiers.new("ss","SUBSURF"); ss.levels=3; ss.render_levels=3
    d=o.modifiers.new("d","DISPLACE"); tx=bpy.data.textures.new("pilt",'CLOUDS'); tx.noise_scale=0.6; d.texture=tx; d.strength=0.06
    return o
def nightstand_cable(R,port,pdir):
    """port -> out of the phone's bottom -> curls right -> over the back edge -> down to the wall charger"""
    t=R['top']; z=t.z+0.011; ns=R['ns']
    P=[port,port+pdir*0.35+Vector((0,0,0.012)),port+pdir*0.45+Vector((0.45,0,0)),Vector((ns.x+0.85,ns.y+0.2,z)),Vector((ns.x+0.95,ns.y+1.0,z)),
       Vector((ns.x+1.0,ns.y+1.17,t.z-0.1)),Vector((ns.x+1.2,ns.y+1.25,1.6)),R['sock']+Vector((0,0,-0.25)),R['sock']]
    for p in P[1:5]: p.z=z
    return P
def alarm_clock(c,shake=0.0):
    c=Vector(c); j=Vector((0.02*math.sin(T*260),0,0.01*abs(math.sin(T*300))))*shake; r=0.3
    RED=nmat("clockred",[(0.3,(0.45,0.05,0.04)),(0.8,(0.55,0.08,0.06))],scale=40.0,rough=0.62,bump=0.25,bscale=700.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=0.22,location=tuple(c+j+Vector((0,0,r+0.08))),rotation=(math.pi/2,0,0)); o=bpy.context.object; put(o,RED); bevel(o,0.04,3)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r*0.86,depth=0.02,location=tuple(c+j+Vector((0,-0.115,r+0.08))),rotation=(math.pi/2,0,0)); put(bpy.context.object,simple("clockface",(0.93,0.92,0.88),0.35,0.0))
    INK=simple("tickink",(0.04,0.04,0.04),0.5,0.0); cc=c+j+Vector((0,-0.13,r+0.08))
    for a in range(12):
        t_=a*math.pi/6; box("tick",tuple(cc+Vector((0.21*math.cos(t_),0,0.21*math.sin(t_)))),(0.02,0.01,0.02),INK,0.0)
    for ang,ln in ((math.radians(90-6.5*30),0.13),(math.radians(90-30*6),0.19)):   # about 6:30
        obox("hand",cc+Vector((math.cos(ang)*ln/2,-0.005,math.sin(ang)*ln/2)),(ln,0.008,0.018),INK,0.0,(0,-ang,0))
    BEL=simple("bellchrome",(0.70,0.70,0.72),0.45,0.3,bscale=900.0,metal=0.9)
    for sx in (-1,1):
        sph(c+j+Vector((sx*0.2,0.0,2*r+0.12+0.03*shake*math.sin(T*400*sx))),0.12,BEL,(1,1,0.65),20)
        sweep([c+j+Vector((sx*0.18,0,0.12)),c+j+Vector((sx*0.26,0,0.0))],0.025,0,8,False,"clockleg",(BEL,None))
def teen_sleep(R):
    feet=Vector((R['bed'].x,R['bed'].y+2.7,R['zm']+0.30))
    PE=human("boy",tuple(feet),yaw=0,s=U,frame=20,suffix="sleep",tilt=(-math.pi/2+0.06,0,0)); rig=rig_of(PE)
    bpy.context.view_layer.update(); h,up,fw,sd,Lh=head_frame(rig)
    bm=bmesh.new(); nx,ny=24,30; G=[]
    x0,x1=R['bed'].x-R['W']/2-0.25,R['bed'].x+R['W']/2+0.25; y0,y1=R['bed'].y-0.1,h.y-1.9
    for i in range(nx+1):
        row=[]
        for j in range(ny+1):
            x=x0+(x1-x0)*i/nx; y=y0+(y1-y0)*j/ny
            body=0.85*math.exp(-((x-R['bed'].x)/1.35)**2)*(0.55+0.45*min(1,(y-y0)/(y1-y0)*1.4))
            edge=max(abs(x-R['bed'].x)-R['W']/2,0)
            z=R['zm']+0.45+body-2.4*edge*edge+0.08*noise.noise(Vector((x*0.6,y*0.6,0)))
            row.append(bm.verts.new((x,y,z)))
        G.append(row)
    for i in range(nx):
        for j in range(ny): bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
    o=from_bm(bm,"blanket",[BLANKET]); o.modifiers.new("s","SOLIDIFY").thickness=0.18; o.modifiers.new("ss","SUBSURF").levels=1
    return PE,rig,h
def lamp_night(R,k=1.0,morning=0.0):
    aim(light('AREA',(WC.x-1.0,WALLY+3.0,WC.z+2.0),2600*k*(1-morning),(0.55,0.66,1.0),3.5),(1.5,6.0,1.0))     # moonlight through the window
    aim(light("AREA",(-10,-8,13),120*k,(0.45,0.52,0.80),12),(1,7,2))                                        # dim blue room fill
    if morning>0:
        aim(light('AREA',(WC.x-1.0,WALLY+3.0,WC.z+2.5),14000*morning,(1.0,0.78,0.52),4.0),(0.5,6.0,1.0))
        aim(light('AREA',(-10,-8,13),2200*morning,(0.85,0.85,0.95),12),(1,7,2))
def screen_glow(p,k=1.0,col=(0.55,0.68,1.0)):
    l=light('POINT',tuple(p+Vector((0,0,0.25))),9.0*k,col,0.12); return l
# ---------------- the battery, cut open (standing up: cathode below, anode above) ----------------
SEPZ=7.6; SHEETS=12
def gaps_z(sw=0.0):
    sp=0.56*(1+0.08*sw); return [SEPZ+0.45+k*sp for k in range(SHEETS)],sp
def battery_model(q,stress=0.0,grey=0.0,seed=1,jitter=0.0,sw=0.0):
    _before=set(bpy.data.objects)
    zs,sp=gaps_z(sw); top=zs[-1]+0.4
    box("pouchback",(0,1.75,(0.3+top)/2+0.2),(9.6,0.2,top+0.5),POUCH,0.1)
    for sx in (-1,1): box("pouchside",(sx*4.75,0,(0.3+top)/2+0.2),(0.2,3.6,top+0.5),POUCH,0.08)
    box("pouchbottom",(0,0,0.3),(9.6,3.6,0.25),POUCH,0.08)
    box("foilal",(0,0,0.55),(9.2,3.3,0.12),FOILA,0.02)
    box("cathode",(0,0,(0.62+SEPZ-0.12)/2),(9.2,3.3,SEPZ-0.12-0.62),CATH,0.04)
    box("separator",(0,0,SEPZ),(9.3,3.4,0.16),SEPM,0.02)
    GR=nmat("graphite",[(0.3,(0.04,0.04,0.045)),(0.8,(0.12,0.12,0.13))],scale=10.0,detail=12.0,rough=0.45,bump=0.8,bscale=260.0,
            emit=(0.9,0.10,0.03),es=0.18*stress)
    for k,z in enumerate(zs):
        o=obox("graphsheet",(0,0,z+sp/2-0.04),(9.2,3.3,0.30),GR,0.05,(0,0.018*sw*(1 if k%2 else -1)*(1+0.5*math.sin(k*2.1)) if sw>0 else 0,0))
    box("foilcu",(0,0,top),(9.2,3.3,0.12),FOIL,0.02)
    box("tabcu",(2.5,0,top+0.7),(1.0,0.4,1.4),FOIL,0.04); box("tabal",(-2.5,0,top+0.7),(1.0,0.4,1.4),FOILA,0.04)
    INKB=simple("tabink",(0.05,0.05,0.05),0.6,0.0)
    txt("-",(2.5,-0.21,top+0.85),0.9,INKB,rot=(math.pi/2,0,0)); txt("+",(-2.5,-0.21,top+0.85),0.9,INKB,rot=(math.pi/2,0,0))
    for sx in (-1,1): box("sealside",(sx*4.86,-1.78,(0.4+top)/2),(0.10,0.05,top-0.3),POUCH,0.02)
    r=random.Random(seed); n=230
    for i in range(n):
        cp=Vector((r.uniform(-4.2,4.2),r.uniform(-1.62,-1.30),r.uniform(1.0,SEPZ-0.5)))
        ap=Vector((r.uniform(-4.2,4.2),r.uniform(-1.62,-1.30),r.choice(zs)))
        t0=(i/n)*0.82; u=sm((q-t0)/0.18)
        p=cp.lerp(ap,u)+Vector((0.4*math.sin(math.pi*u)*(1 if i%2 else -1),0,0))
        if jitter>0 and u>0.99: p+=Vector((math.sin(T*90+i*1.7),0,math.cos(T*80+i))) *0.045*jitter
        m=LITHG if (grey>0 and u>0.99 and r.random()<0.16*grey) else LITH
        sph(p,0.15,m,(1,1,1),12)
    # the phone around it: aluminium frame, back glass, logic board with chips, camera module, flex cable, USB-C port
    PCB=nmat("pcbboard",[(0.3,(0.02,0.07,0.04)),(0.8,(0.04,0.12,0.07))],scale=30.0,rough=0.7,bump=0.3)
    CHIP=nmat("chipblack",[(0.3,(0.03,0.03,0.035)),(0.8,(0.07,0.07,0.08))],scale=60.0,rough=0.75,bump=0.2)
    SHLD=simple("shieldtin",(0.62,0.63,0.66),0.55,0.5,bscale=900.0,metal=0.85)
    BACKG=nmat("backglass",[(0.3,(0.05,0.05,0.06)),(0.8,(0.09,0.09,0.10))],scale=20.0,rough=0.55,bump=0.1)
    for sx in (-1,1): box("frail",(sx*5.4,0.05,(top+7.6)/2-0.6),(0.6,3.9,top+8.4),ALU,0.25)
    box("frailb",(0,0.05,-0.75),(11.4,3.9,0.9),ALU,0.3); box("frailt",(0,0.05,top+7.4),(11.4,3.9,0.9),ALU,0.3)
    box("backglass",(0,2.05,(top+7.0)/2-0.3),(11.0,0.12,top+7.8),BACKG,0.2)
    box("pcb",(0,1.0,top+4.3),(9.8,0.16,4.4),PCB,0.08)
    rng=random.Random(4)
    box("soc",(1.2,0.82,top+4.6),(2.2,0.25,2.2),CHIP,0.06)
    box("shield1",(-2.6,0.8,top+3.4),(2.6,0.3,1.6),SHLD,0.05); box("shield2",(3.6,0.8,top+3.2),(1.6,0.3,1.4),SHLD,0.05)
    for k in range(26):
        box("smd",(rng.uniform(-4.4,4.4),0.86,top+rng.uniform(2.4,6.2)),(rng.choice((0.12,0.2,0.3)),0.1,rng.choice((0.08,0.12,0.2))),rng.choice((CHIP,SHLD,simple("capbrown",(0.45,0.30,0.18),0.7,0.1))),0.01)
    for (cx,cz,r) in ((-3.3,top+5.6,0.62),(-3.3,top+4.1,0.5)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=0.5,location=(cx,0.6,cz),rotation=(math.pi/2,0,0)); put(bpy.context.object,CHIP)
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r*0.62,depth=0.52,location=(cx,0.58,cz),rotation=(math.pi/2,0,0)); put(bpy.context.object,simple("lensglass",(0.02,0.03,0.05),0.1,0.0,coat=1.0))
    box("flex",(0,0.7,top+1.9),(2.2,0.06,1.6),simple("flexamber",(0.55,0.30,0.08),0.6,0.2),0.02)
    box("usbc",(0,0.3,-0.75),(1.4,0.5,0.95),simple("portdark",(0.03,0.03,0.03),0.6,0.0),0.15)
    E=bpy.data.objects.new("battroot",None); link(E); E.rotation_euler=(-math.pi/2,0,0); E.location=(0,0,2.1)
    for o in bpy.data.objects:
        if o not in _before and o is not E and o.parent is None and o.type!='LIGHT': o.parent=E
    bpy.context.view_layer.update()


# ---------------- a real phone battery (round 3, per Levi: it must look like a battery) ----------------
def bands_mat(name,c1,c2,scale,direction='Z',rough=0.7,bump=0.4,emit=None,es=0.0):
    """fine layered texture (graphite sheets): wave bands"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); wv=N(nt,"ShaderNodeTexWave",Scale=scale,Distortion=4.0,Detail=6.0)
    wv.bands_direction=direction; L(nt,tc.outputs["Object"],wv.inputs["Vector"])
    cr=ramp(nt,[(0.2,c1),(0.8,c2)]); L(nt,wv.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough
    bm=N(nt,"ShaderNodeBump",Strength=bump,Distance=0.02); L(nt,wv.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    return m
def phone_open(shift=-13.0):
    _b=set(bpy.data.objects)
    """an opened phone lying on the table, back removed: the silver battery pouch with its label, tabs, protection board, logic board, cameras"""
    PCB=nmat("pcbboard",[(0.3,(0.02,0.07,0.04)),(0.8,(0.04,0.12,0.07))],scale=30.0,rough=0.7,bump=0.3)
    CHIP=nmat("chipblack",[(0.3,(0.03,0.03,0.035)),(0.8,(0.07,0.07,0.08))],scale=60.0,rough=0.75,bump=0.2)
    SHLD=simple("shieldtin",(0.62,0.63,0.66),0.55,0.5,bscale=900.0,metal=0.85)
    INSIDE=nmat("chassisin",[(0.3,(0.16,0.16,0.17)),(0.8,(0.24,0.24,0.25))],scale=20.0,rough=0.7,bump=0.3)
    box("chassis",(0,11.5,0.35),(11.6,24.0,0.7),INSIDE,0.6)
    for sx in (-1,1): box("frail",(sx*5.55,11.5,1.0),(0.5,24.0,2.0),ALU,0.22)
    for sy in (-1,1): box("frailt",(0,11.5+sy*11.75,1.0),(11.6,0.5,2.0),ALU,0.22)
    PO=nmat("batpouch",[(0.3,(0.58,0.59,0.62)),(0.8,(0.70,0.71,0.74))],scale=5.0,rough=0.55,bump=1.2,bscale=90.0,dist=0.04)
    box("pouch",(0,7.6,1.15),(9.8,14.6,0.95),PO,0.35)
    box("pouchseal",(0,15.05,1.0),(9.8,0.6,0.25),PO,0.1)
    LAB=nmat("batlabel",[(0.3,(0.03,0.03,0.035)),(0.8,(0.06,0.06,0.07))],scale=40.0,rough=0.65,bump=0.1)
    box("label",(0,7.0,1.64),(8.6,10.4,0.02),LAB,0.15)
    WI=simple("labelink",(0.85,0.85,0.85),0.7,0.0)
    for k,(t_,sz) in enumerate((("Li-ion Polymer Battery",0.55),("3.87V  4500mAh  17.4Wh",0.42),("Rechargeable",0.36))):
        txt(t_,(0,9.6-k*0.9,1.66),sz,WI)
    for k in range(3): box("labline",(0,6.6-k*0.5,1.66),(7.0,0.06,0.005),WI,0.0)
    for k,t_ in enumerate(("Do not puncture or heat","Do not disassemble")): txt(t_,(0,4.6-k*0.6,1.66),0.3,WI)
    NI=simple("nickeltab",(0.72,0.72,0.74),0.45,0.4,metal=0.9)
    for sx in (-1.6,1.6): box("tab",(sx,15.6,1.05),(1.1,0.9,0.06),NI,0.02)
    box("protpcb",(0,16.3,1.15),(6.0,0.9,0.18),PCB,0.05)
    for k in range(6): box("protic",(-2.2+k*0.9,16.3,1.28),(0.5,0.4,0.1),CHIP,0.02)
    box("flexb",(2.6,17.2,1.2),(1.6,1.6,0.05),simple("flexamber",(0.55,0.30,0.08),0.6,0.2),0.02)
    box("pcb",(0,20.3,1.0),(10.2,5.6,0.16),PCB,0.08)
    rng=random.Random(4)
    box("soc",(1.4,20.0,1.2),(2.2,2.2,0.25),CHIP,0.06)
    box("shield1",(-2.3,19.2,1.22),(2.6,1.6,0.3),SHLD,0.05); box("shield2",(3.9,21.6,1.22),(1.6,1.4,0.3),SHLD,0.05)
    for k in range(30):
        box("smd",(rng.uniform(-4.6,4.6),rng.uniform(17.8,22.8),1.12),(rng.choice((0.12,0.2,0.3)),rng.choice((0.08,0.12,0.2)),0.1),rng.choice((CHIP,SHLD,simple("capbrown",(0.45,0.30,0.18),0.7,0.1))),0.01)
    for (cx,cy,r) in ((-3.4,22.0,0.66),(-3.4,20.4,0.54)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=0.7,location=(cx,cy,1.4)); put(bpy.context.object,CHIP)
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r*0.62,depth=0.72,location=(cx,cy,1.41)); put(bpy.context.object,simple("lensglass",(0.02,0.03,0.05),0.1,0.0,coat=1.0))
    box("speaker",(-2.5,-0.2,0.9),(3.0,0.6,0.8),CHIP,0.1); box("usbc",(1.6,-0.3,0.9),(1.4,0.5,0.6),simple("portdark",(0.03,0.03,0.03),0.6,0.0),0.15)
    box("backglass",(14.0,11.0,0.12),(11.0,23.5,0.22),nmat("backglass",[(0.3,(0.05,0.05,0.06)),(0.8,(0.09,0.09,0.10))],scale=20.0,rough=0.55,bump=0.1),0.6)
    E=bpy.data.objects.new("phoneopenroot",None); link(E); E.location=(0,shift,0)
    for o in bpy.data.objects:
        if o not in _b and o is not E and o.parent is None and o.type!='LIGHT': o.parent=E
    bpy.context.view_layer.update()
STK_X0,STK_X1,STK_H=-5.6,5.6,20.0
def battery_stack(q,stress=0.0,grey=0.0,jitter=0.0,seed=2):
    """a cut through the battery, much enlarged: thin aluminium and copper foils, cathode (grainy), white separator, graphite anode (fine layers);
       lithium ions (glowing beads) live in the cathode and cross the separator into the graphite while charging"""
    CA=nmat("cathode2",[(0.3,(0.10,0.12,0.17)),(0.8,(0.22,0.25,0.33))],scale=26.0,detail=14.0,rough=0.85,bump=1.2,bscale=300.0)
    AN=bands_mat("graphite2",(0.025,0.025,0.03),(0.10,0.10,0.11),3.2,'X',rough=0.5,bump=0.6,emit=(0.9,0.10,0.03),es=0.22*stress)
    SE=nmat("separator2",[(0.3,(0.80,0.81,0.82)),(0.8,(0.93,0.93,0.94))],scale=90.0,rough=0.8,bump=0.5)
    AL=simple("foilal2",(0.70,0.71,0.73),0.45,0.5,bscale=700.0,metal=0.9); CU=simple("foilcu2",(0.70,0.38,0.20),0.45,0.5,bscale=700.0,metal=0.9)
    pat=[('al',0.16),('c',1.15),('s',0.26),('a',1.25),('cu',0.16),('a',1.25),('s',0.26),('c',1.15)]
    layers=[]; x=STK_X0-0.4; i=0
    while x<STK_X1+0.4:
        k,w=pat[i%len(pat)]; layers.append((k,x,x+w)); x+=w; i+=1
    swell=1.0+0.10*stress
    for k,a,b in layers:
        cx=(a+b)/2; w=(b-a)*(swell if k=='a' else 1.0)
        m={'al':AL,'cu':CU,'c':CA,'a':AN,'s':SE}[k]
        box("layer_"+k,(cx,0,STK_H/2+0.3),(w,6.0,STK_H),m,0.01)
    box("stackbase",(0,0,0.15),(12.4,6.4,0.3),POUCH,0.05)
    rng=random.Random(seed)
    for li,(k,a,b) in enumerate(layers):
        if k!='c': continue
        # the anode across the separator next to this cathode
        if li+2<len(layers) and layers[li+1][0]=='s' and layers[li+2][0]=='a': an=layers[li+2]
        elif li-2>=0 and layers[li-1][0]=='s' and layers[li-2][0]=='a': an=layers[li-2]
        else: continue
        for n in range(46):
            z=rng.uniform(0.8,STK_H-0.4)
            cp=Vector((rng.uniform(a+0.18,b-0.18),-3.02,z)); ap=Vector((rng.uniform(an[1]+0.18,an[2]-0.18),-3.02,z+rng.uniform(-0.3,0.3)))
            t0=rng.uniform(0,0.82); u=sm((q-t0)/0.18)
            p=cp.lerp(ap,u)+Vector((0,0,0.25*math.sin(math.pi*u)))
            if jitter>0 and u>0.99: p+=Vector((math.sin(T*90+n*1.7),0,math.cos(T*80+n)))*0.04*jitter
            mm=LITHG if (grey>0 and u>0.99 and rng.random()<0.16*grey) else LITH
            sph(p,0.13,mm,(1,1,1),12)
def stack_lights(k=1.0):
    aim(light('AREA',(-12,-16,16),3800*k,(1.0,0.95,0.88),9),(0,-3,10)); aim(light('AREA',(12,-12,6),1300*k,(0.70,0.80,1.0),8),(0,-3,10))
    aim(light('AREA',(0,-10,26),900*k,(0.9,0.9,1.0),8),(0,-3,10))
def lab_lights(k=1.0):
    aim(light('AREA',(-10,-2,22),4200*k,(1.0,0.95,0.88),9),(0,8,1.5)); aim(light('AREA',(12,6,14),1100*k,(0.70,0.80,1.0),8),(0,8,1.5))
    aim(light('AREA',(0,24,12),1400*k,(0.8,0.85,1.0),8),(0,8,1.5))
def train_car(n_people,squeeze=0.0):
    box("tfloor",(0,2.5,0.15),(22,6.4,0.3),TRAINF,0.05)
    box("tback",(0,5.6,5.5),(22,0.3,10.8),TRAINW,0.1)
    box("troof",(0,2.5,10.8),(22,6.6,0.4),TRAINW,0.2)
    TUN=nmat("tunnelwall",[(0.3,(0.06,0.06,0.065)),(0.8,(0.12,0.12,0.13))],scale=4.0,rough=0.95,bump=0.8,bscale=150.0)
    box("tunnel",(0,9.0,14.0),(60,0.6,30),TUN,0.0)
    for k in range(-5,6): sph(Vector((k*5.0,8.6,12.5)),0.18,simple("tunlamp",(1,0.9,0.7),0.4,0.0,emit=(1.0,0.85,0.6),es=6.0),(1,0.3,0.6),10)
    box("cable_tray",(0,8.6,13.2),(60,0.3,0.25),simple("traydark",(0.15,0.15,0.16),0.6,0.0,metal=0.5),0.0)
    for sx in (-1,1): box("tend",(sx*11,2.5,5.5),(0.3,6.6,10.8),TRAINW,0.1)
    WN=simple("tunnelwin",(0.02,0.02,0.03),0.05,0.0,emit=(0.03,0.04,0.06),es=0.5)
    FR=simple("tframe",(0.30,0.32,0.35),0.4,0.0,metal=0.6)
    for k in (-3,-1,1,3):
        box("twin",(k*2.6,5.44,6.6),(2.0,0.05,2.2),WN,0.15); box("twfr",(k*2.6,5.42,6.6),(2.2,0.04,2.4),FR,0.15)
    for k in (-2,0,2): box("tdoor",(k*2.6,5.42,4.4),(1.9,0.05,7.6),simple("tdoorg",(0.55,0.57,0.60),0.4,0.0,metal=0.4),0.1); box("tdoorline",(k*2.6,5.40,4.4),(0.04,0.04,7.6),FR,0.0)
    for k in (-3,-1,1,3): box("tseat",(k*2.6,4.6,2.1),(2.2,1.3,0.45),SEATB,0.15); box("tseatb",(k*2.6,5.2,3.2),(2.2,0.3,1.9),SEATB,0.15)
    for k in (-8.6,8.6): sweep([Vector((k,1.6,0.3)),Vector((k,1.6,10.6))],0.09,0,12,False,"tpole",(POLEY,None))
    sweep([Vector((-10.5,2.6,9.4)),Vector((10.5,2.6,9.4))],0.07,0,10,False,"trail",(POLEY,None))
    STR=simple("tstrap",(0.92,0.92,0.90),0.5,0.0)
    for k in range(-8,9,2):
        sweep([Vector((k,2.6,9.4)),Vector((k,2.6,8.8))],0.03,0,6,False,"strap",(STR,None)); bpy.ops.mesh.primitive_torus_add(major_radius=0.18,minor_radius=0.04,location=(k,2.6,8.6),rotation=(math.pi/2,0,0)); put(bpy.context.object,STR)
    for k in range(-4,5): box("tlight",(k*2.4,2.5,10.58),(1.6,0.5,0.06),simple("tglow",(1,1,1),0.3,0.0,emit=(1.0,0.97,0.9),es=5.0),0.0)
    # detail: ads above the windows, a route map, LED display, yellow door edges, glass partitions, vents, grab rails, moving tunnel lights
    rng=random.Random(9)
    for k in (-3,-1,1,3):
        AD=nmat("adpanel%d"%k,[(0.2,rng.choice(((0.85,0.25,0.15),(0.15,0.35,0.70),(0.95,0.80,0.25),(0.20,0.60,0.35)))),(0.7,(0.95,0.95,0.92))],scale=2.5,detail=2.0,rough=0.6,bump=0.0)
        box("adframe",(k*2.6,5.40,8.75),(2.3,0.05,0.95),FR,0.04); box("ad",(k*2.6,5.37,8.75),(2.15,0.01,0.8),AD,0.0)
    box("routemap",(0,5.38,7.95),(5.4,0.02,0.32),simple("mapwhite",(0.92,0.92,0.90),0.6,0.0),0.02)
    sweep([Vector((-2.5,5.36,7.95)),Vector((2.5,5.36,7.95))],0.025,0,8,False,"routeline",(simple("routered",(0.8,0.1,0.08),0.5,0.0),None))
    for k in range(11): sph(Vector((-2.5+k*0.5,5.35,7.95)),0.05,simple("routedot",(0.95,0.95,0.95),0.5,0.0),(1,0.3,1),10)
    for k in (-2,2):
        box("ledbox",(k*2.6,5.35,9.75),(1.6,0.12,0.36),simple("ledblack",(0.02,0.02,0.02),0.4,0.0),0.03)
        o=txt("תחנה הבאה",(k*2.6,5.28,9.75),0.2,simple("ledorange",(1,0.5,0.1),0.4,0.0,emit=(1.0,0.45,0.05),es=4.0),rot=(math.pi/2,0,0),he=True)
    for k in (-2,0,2): box("doorline",(k*2.6,4.95,0.31),(2.0,0.6,0.01),simple("yellowline",(0.95,0.75,0.05),0.6,0.0),0.0)
    PG=glass_mat("partglass",(0.85,0.9,0.92),0.4)
    for k in (-3,-1,1,3):
        for sx in (-1,1):
            box("partition",(k*2.6+sx*1.2,4.6,3.2),(0.04,1.3,2.4),PG,0.0); sweep([Vector((k*2.6+sx*1.2,3.95,2.0)),Vector((k*2.6+sx*1.2,3.95,4.4))],0.05,0,8,False,"partpost",(POLEY,None))
    for y in (1.0,4.0): sweep([Vector((-10.5,y,9.9)),Vector((10.5,y,9.9))],0.05,0,8,False,"ceilrail",(simple("railsteel",(0.75,0.75,0.77),0.25,0.0,metal=1.0),None))
    for k in range(-4,5): box("vent",(k*2.4+1.2,2.5,10.58),(0.8,0.5,0.04),simple("ventgrey",(0.25,0.26,0.28),0.5,0.0),0.0)
    SR=simple("tunnelstreak",(1,0.9,0.7),0.4,0.0,emit=(1.0,0.85,0.6),es=6.0)
    for k in (-3,-1,1,3):
        for j in range(2):
            x=k*2.6-0.8+((T*3.0+j*0.5+k*0.13)%1.0)*1.6
            box("streak",(x,5.47,6.6+0.5*(j-0.5)),(0.25,0.01,0.03),SR,0.0)
    r=random.Random(5)
    spots=[Vector((x+(1.15 if row==1 else 0.0)+r.uniform(-0.15,0.15),y,0.3)) for row,y in enumerate((0.9,2.05,3.15)) for x in (-2.3,0.0,2.3)]
    order=[4,3,5,1,7,0,2,6,8]
    people=["man","woman","boy","girl"]; bvhs=[("82_08",30),("40_10",60),("82_08",90)]
    for k in range(min(n_people,len(spots))):
        p=spots[order[k]]; b_,a_=bvhs[k%3]
        human(people[k%4],tuple(p),yaw=r.uniform(-35,35)+(180 if k in (2,6) else 0),s=U*r.uniform(0.88,0.97),bvh=b_,a=a_,frame=10+k*7+int(T*20),suffix="t%d"%k)
def heat_haze(c,k=1.0,n=6):
    m=simple("hazeglow",(1.0,0.55,0.25),0.5,0.0,emit=(1.0,0.45,0.15),es=0.7*k); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.10*k
    for i in range(n):
        x=c.x+(i-(n-1)/2)*0.32; ph=T*7+i*1.3
        P=crv([Vector((x+0.07*math.sin(ph+z*2.6),c.y+0.05*math.cos(ph+z),c.z+z)) for z in [j*0.3 for j in range(7)]],4)
        o=sweep(P,0.006,0,6,False,"haze",(m,None)); o.visible_shadow=False
exec(open(os.path.join(here,'pro.py')).read())
_pre_stage=set(bpy.data.objects)
stage_on()
STAGE_OBJS=[o for o in bpy.data.objects if o not in _pre_stage]
def tmin(h0,m0,h1,m1,u):
    a=h0*60+m0; b=h1*60+m1+(24*60 if h1<h0 else 0); t=int(a+(b-a)*u)%(24*60); return "%02d:%02d"%(t//60,t%60)
def aim_local(rig,side,elbow_w,hand_w,frame,tag):
    inv=rig.matrix_world.inverted(); arm_to(rig,side,inv@elbow_w,inv@hand_w,tag)
if SC==1:      # night: the teen asleep, the phone charging on the nightstand; the camera drifts slowly in to the phone
    R=bedroom(); teen_sleep(R)
    pr,scr,port,pd=phone_at(R['top']+Vector((-0.15,-0.25,0)),rot=math.radians(-16),pct=62,clock=tmin(23,40,23,41,T))
    cable(nightstand_cable(R,port,pd),glow=1.0); screen_glow(scr)
    alarm_clock(R['top']+Vector((-0.75,0.55,0)))
    lamp_night(R)
    C=(Vector((10.5,0.5,7.0)).lerp(Vector((6.9,8.0,4.6)),e),Vector((1.8,10.6,3.0)).lerp(R['top']+Vector((-0.2,0,0.1)),e),30); FST=4.0
    if os.environ.get("OPEN")=="B":   # Instagram trial opening (Levi 21.12): a different first shot. Low on the nightstand, close on the
        # charging phone, sliding along the cable toward the lit screen; the sleeper is a soft shape behind it (shallow focus)
        ph=R['top']+Vector((-0.15,-0.25,0.06))
        C=(ph+Vector((-0.55,-1.55,1.0)).lerp(Vector((-0.35,-1.05,0.72)),e),ph+Vector((0.0,0.05,0.0)).lerp(Vector((0.02,0.04,0.0)),e),40); FST=2.2
elif SC==2:    # inside the phone: the opened phone, then the battery with a corner cut away (the layers), then much closer: the layers themselves
    if T<0.35:
        u=T/0.35; phone_open(); lab_lights()
        for l_ in [o for o in bpy.data.objects if o.type=='LIGHT' and o.name.startswith('Area')][-3:]: l_.location.y-=13
        C=(Vector((0.3,-3.6,33.0)).lerp(Vector((0.6,-9.0,23.0)),sm(u)),Vector((0.0,-2.4,1.0)).lerp(Vector((0.4,-4.2,1.0)),sm(u)),32); FST=9.0
    elif T<0.62:
        u=(T-0.35)/0.27
        MAT=pro_paint("benchmat",(0.10,0.10,0.11),rough=0.85,var=0.05,bscale=200.0,bump=0.08); box("mat",(4,-3,0.04),(120,120,0.08),MAT,0.0)
        cut_cell(Vector((0.4,-5.0,0.08))); lab_lights()
        for l_ in [o for o in bpy.data.objects if o.type=='LIGHT' and o.name.startswith('Area')][-3:]: l_.location.y-=13
        cc=Vector((0.4+9.4*0.12,-5.0+14.2*0.08,0.5))
        C=(cc+Vector((8.0,7.0,9.5)).lerp(Vector((3.4,3.0,2.8)),sm(u)),cc+Vector((-0.3,-0.3,-0.2)),40); FST=4.0
    else:
        u=(T-0.62)/0.38; battery_stack(0.0); stack_lights()
        C=(Vector((-8.0,-23.0,17.0)).lerp(Vector((-6.5,-20.5,15.5)),sm(u)),Vector((0,-3.0,10.0)),45); FST=7.0
elif SC==3:    # charging: the beads cross the separator into the graphite; then the same idea as people squeezing into one carriage
    if T<0.42:
        u=T/0.42; battery_stack(0.04+0.55*sm(u)); stack_lights()
        C=(Vector((5.5,-19.0,15.0)).lerp(Vector((4.5,-16.5,14.0)),sm(u)),Vector((0,-3.0,11.0)),45); FST=6.0
    else:
        u=(T-0.42)/0.58; train_car(6+int(4*sm(u*1.3)),squeeze=sm(u))
        C=(Vector((-22.5,-1.2,8.5)).lerp(Vector((-21.8,-1.0,8.4)),sm(u)),Vector((-6.0,0.6,6.2)),20); FST=6.0
elif SC==4:    # full to the end: the graphite swells and glows, beads squeezed and shaking, a few go grey (the battery tires a little faster)
    s_=sm(T/0.45); battery_stack(1.0,stress=s_,grey=sm((T-0.4)/0.45),jitter=1.0); stack_lights(0.9)
    C=(Vector((2.5,-13.5,14.5)).lerp(Vector((2.0,-12.0,14.0)),e),Vector((0.5,-3.0,12.0)),45); FST=4.5
elif SC==5:    # hot: the phone under his pillow, orange heat glows out from under it
    R=bedroom()
    pc=Vector((R['bed'].x+0.30,R['bed'].y+R['L']-1.15,R['zm']+0.03))
    pr,scr,port,pd=phone_at(pc,rot=math.radians(100),pct=88,clock="00:15",bright=0.6)
    PE,rig,h=teen_sleep(R,under=pc)
    cable([port,port+pd*0.35,Vector((R['W']/2+0.1,pc.y+0.3,R['zm']+0.05)),Vector((R['W']/2+0.35,pc.y+0.5,R['zm']-0.6)),Vector((R['W']/2+0.6,WALLY-0.6,0.4)),R['sock']+Vector((0,0,-0.3)),R['sock']])
    k=sm(T/0.55)
    for dx,dy in ((0.9,-0.2),(1.7,0.25),(1.2,0.6),(-0.4,-0.5)):
        l_=light('POINT',(pc.x+dx-0.9,pc.y+dy,R['zm']+0.10),(4+30*k),(1.0,0.36,0.08),0.2); l_.visible_glossy=False
    lamp_night(R)
    C=(Vector((6.2,5.2,5.6)).lerp(Vector((5.4,6.2,5.0)),e),Vector((0.4,10.9,2.8)),28); FST=3.6
elif SC==6:    # the phone is smart: it reaches 100, the bolt goes out and the light in the cable stops
    R=bedroom()
    pct=int(round(96+4*sm((T-0.12)/0.45))); full=pct>=100
    pr,scr,port,pd=phone_at(R['top']+Vector((-0.15,-0.25,0)),rot=math.radians(-16),pct=pct,clock="01:52",charging=not full)
    cable(nightstand_cable(R,port,pd),glow=0.0 if full else 1.0); screen_glow(scr)
    alarm_clock(R['top']+Vector((-0.75,0.55,0)))
    lamp_night(R)
    p=R['top']+Vector((-0.15,-0.25,0))
    C=(p+Vector((-0.55,-1.75,1.55)).lerp(Vector((-0.45,-1.45,1.35)),e),p+Vector((0.02,0.02,0)),42); FST=2.4
elif SC==7:    # it learns when you wake: holds at 80 most of the night (moon crosses the window), fills the rest just before the alarm
    mo=sm((T-0.80)/0.2)*0.7
    R=bedroom(moon=min(1,T/0.8),morning=mo); teen_sleep(R)
    if T<0.78: pct=80; clock=tmin(23,40,6,15,T/0.78); paused=True; ch=False
    else:      u=(T-0.78)/0.2; pct=min(100,int(80+20*sm(u))); clock=tmin(6,15,6,30,min(1,u)); paused=False; ch=pct<100
    pr,scr,port,pd=phone_at(R['top']+Vector((-0.15,-0.25,0)),rot=math.radians(-16),pct=pct,clock=clock,charging=ch,paused=paused)
    cable(nightstand_cable(R,port,pd),glow=1.0 if ch else 0.0); screen_glow(scr)
    alarm_clock(R['top']+Vector((-0.75,0.55,0)),shake=sm((T-0.95)/0.04))
    lamp_night(R,1.0,mo)
    C=(Vector((4.3,7.6,4.9)).lerp(Vector((4.3,8.1,4.8)),e),Vector((4.6,12.0,4.15)),28); FST=4.0
elif SC==8:    # morning: he sits on the edge of the bed with the phone at 100
    R=bedroom(morning=1.0)
    Pm=pillow_cloth(Vector((R['bed'].x-0.6,R['bed'].y+R['L']-1.3,R['zm']+0.05)),cols=[R['mattress']],rz=0.25)
    duvet_on_cols(R,[R['mattress'],Pm],None,'morning')
    PS=human("boy",(0,0,0),yaw=90,s=U,bvh='13_01',a=1822,frame=20,suffix="sit"); rig=rig_of(PS)
    bpy.context.view_layer.update(); pv=rig.matrix_world@rig.pose.bones['pelvis'].head
    PS.location+=Vector((R['W']/2-0.55,R['bed'].y+R['L']-4.2,R['zm']+0.35))-pv; bpy.context.view_layer.update()
    pv=rig.matrix_world@rig.pose.bones['pelvis'].head
    for sd_,sy in (('l',1),('r',-1)):
        aim_local(rig,sd_,pv+Vector((0.55,sy*0.85,1.05)),pv+Vector((1.55,sy*0.18,1.85)),0,"hold")
    bpy.context.view_layer.update()
    a=rig.matrix_world@rig.pose.bones['hand_l'].tail; b=rig.matrix_world@rig.pose.bones['hand_r'].tail; hc=(a+b)/2
    nrm=Vector((-0.82,0,0.57)); tp=Vector((0.57,0,0.82)); xx=tp.cross(nrm)
    Mx=Matrix((xx,tp,nrm)).transposed().to_4x4(); Mx.translation=hc+Vector((0.05,0,0.05))-nrm*PH_D*0.5
    phone_at(hc,0,pct=100,clock="06:31",charging=False,M=Mx)
    alarm_clock(R['top']+Vector((-0.75,0.55,0)))
    lamp_night(R,1.0,1.0)
    C=(Vector((10.5,3.2,6.6)).lerp(Vector((9.6,4.0,6.0)),e),Vector((2.4,8.6,4.6)),32); FST=4.0
if os.environ.get('CHK'): exec(open(os.environ['CHK']).read())
finish()
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.02; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.05"))
if SC==3: S.cycles.texture_limit_render='1024'; S.render.use_simplify=True; S.render.simplify_subdivision_render=1
S.view_settings.exposure=float(os.environ.get("EXP","-0.55"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else: bpy.ops.render.render(write_still=True); post()
